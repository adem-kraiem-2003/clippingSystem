import json
import logging
import math
import re
import wave
from collections.abc import Iterable, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from clipper.acquire import SourceError
from clipper.config import Settings, SignalsConfig
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import Project, ProjectError, load_project, save_project, with_stage
from clipper.transcribe import AUDIO_FILE, compact_transcript, format_timestamp

TIMESTAMP_PATTERN = re.compile(r"(?<![\d:])(?:(\d{1,2}):)?(\d{1,2}):(\d{2})(?![\d:])")
SILENCE_FLOOR_DB = -100.0
LOW_SPEECH_WORDS_PER_S = 0.5
EXCERPT_WORDS = 30

log = logging.getLogger(__name__)


def parse_timestamps(text: str, max_s: float | None = None) -> list[float]:
    found = []
    for hours, minutes, seconds in TIMESTAMP_PATTERN.findall(text):
        if int(seconds) >= 60 or (hours and int(minutes) >= 60):
            continue
        total = float(int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds))
        if max_s is None or total <= max_s:
            found.append(total)
    return found


def parse_clock(text: str) -> float:
    parts = text.strip().split(":")
    try:
        values = [float(part) for part in parts]
    except ValueError as exc:
        raise ValueError(f"horodatage illisible : {text}") from exc
    if not 1 <= len(values) <= 3:
        raise ValueError(f"horodatage illisible : {text}")
    seconds = 0.0
    for value in values:
        seconds = seconds * 60 + value
    return seconds


def window_count(duration: float, window_s: float) -> int:
    return max(1, math.ceil(duration / window_s))


def _window_index(time_s: float, count: int, window_s: float) -> int:
    return min(int(time_s // window_s), count - 1)


def heatmap_windows(heatmap: Sequence[dict] | None, duration: float, window_s: float) -> list[float] | None:
    if not heatmap:
        return None
    values = []
    for index in range(window_count(duration, window_s)):
        start, end = index * window_s, min((index + 1) * window_s, duration)
        values.append(max((p["value"] for p in heatmap if p["end_time"] > start and p["start_time"] < end),
                          default=0.0))
    return values


def mention_weights(comments: Sequence[dict], duration: float, window_s: float) -> list[float]:
    weights = [0.0] * window_count(duration, window_s)
    for comment in comments:
        weight = 1 + math.log10(1 + comment["likes"])
        for time_s in parse_timestamps(comment["text"], duration):
            weights[_window_index(time_s, len(weights), window_s)] += weight
    return weights


def words_per_window(words: Sequence[dict], duration: float, window_s: float) -> list[int]:
    counts = [0] * window_count(duration, window_s)
    for word in words:
        middle = (word["start"] + word["end"]) / 2
        if 0 <= middle <= duration:
            counts[_window_index(middle, len(counts), window_s)] += 1
    return counts


def energy_per_window(samples: np.ndarray, sample_rate: int, window_s: float) -> list[float]:
    length = max(1, int(sample_rate * window_s))
    audio = samples.astype(np.float64) / 32768.0
    levels = []
    for start in range(0, len(audio), length):
        chunk = audio[start:start + length]
        rms = math.sqrt(float(np.mean(chunk ** 2))) if len(chunk) else 0.0
        levels.append(round(max(20 * math.log10(rms), SILENCE_FLOOR_DB) if rms > 0 else SILENCE_FLOOR_DB, 2))
    return levels


def rank_01(values: Sequence[float]) -> list[float]:
    if len(values) < 2:
        return [0.5] * len(values)
    order = np.argsort(np.asarray(values), kind="stable")
    ranks = np.empty(len(values))
    ranks[order] = np.arange(len(values))
    for value in set(values):
        tied = [i for i, v in enumerate(values) if v == value]
        ranks[tied] = ranks[tied].mean()
    return [round(float(r) / (len(values) - 1), 3) for r in ranks]


def peak_01(values: Sequence[float]) -> list[float]:
    peak = max(values, default=0)
    return [round(math.sqrt(v / peak), 3) if peak > 0 else 0.0 for v in values]


def combine_heat(signals: dict[str, list[float] | None], weights: dict[str, float], windows: int) -> list[float]:
    available = {name: values for name, values in signals.items() if values is not None and weights.get(name, 0) > 0}
    total = sum(weights[name] for name in available)
    if not total:
        return [0.0] * windows
    return [round(sum(weights[name] * values[i] for name, values in available.items()) / total, 3)
            for i in range(windows)]


def find_hot_zones(heat: Sequence[float], quantile: float, max_zones: int) -> list[tuple[int, int]]:
    threshold = float(np.quantile(np.asarray(heat), quantile))
    zones: list[tuple[int, int]] = []
    for index, value in enumerate(heat):
        if value <= 0 or value < threshold:
            continue
        if zones and zones[-1][1] == index - 1:
            zones[-1] = (zones[-1][0], index)
        else:
            zones.append((index, index))
    zones.sort(key=lambda zone: -max(heat[zone[0]:zone[1] + 1]))
    return zones[:max_zones]


def annotate_transcript(segments: Sequence[dict], zones: Sequence[dict], window_s: float,
                        paragraph_gap_s: float) -> str:
    def zone_at(time_s: float) -> dict | None:
        return next((z for z in zones if z["start"] <= time_s < z["end"]), None)

    entries = []
    for seg in segments:
        zone = zone_at((seg["start"] + seg["end"]) / 2)
        suffix = f"  <- zone chaude {zone['rank']} (chaleur {zone['heat']:.2f})" if zone else ""
        entries.append({"start": seg["start"], "end": seg["end"], "text": seg["text"] + suffix})
    for zone in zones:
        for index, heat in sorted(zone["window_heat"].items()):
            start, end = index * window_s, (index + 1) * window_s
            if not any(seg["end"] > start and seg["start"] < end for seg in segments):
                entries.append({"start": start, "end": end, "text": f"(sans parole, zone chaude {zone['rank']}, "
                                                                     f"chaleur {heat:.2f} : regarder les images)"})
    return compact_transcript(sorted(entries, key=lambda e: e["start"]), paragraph_gap_s)


def chat_offsets(lines: Iterable[str]) -> list[float]:
    offsets = []
    for line in lines:
        try:
            item = json.loads(line)
        except ValueError:
            continue
        offset = item.get("replayChatItemAction", {}).get("videoOffsetTimeMsec") if isinstance(item, dict) else None
        if offset is not None:
            offsets.append(int(offset) / 1000)
    return offsets


def comments_from_info(info: dict[str, Any]) -> list[dict]:
    return [{"text": c.get("text") or "", "likes": int(c.get("like_count") or 0)} for c in info.get("comments") or []]


def evidence_for(document: dict | None, start: float, end: float) -> dict[str, float | None] | None:
    if not document:
        return None
    window_s = document["window_s"]
    inside = [w for i, w in enumerate(document["windows"]) if (i + 1) * window_s > start and i * window_s < end]
    if not inside:
        return None

    def highest(key: str) -> float | None:
        values = [w[key] for w in inside if w.get(key) is not None]
        return max(values) if values else None

    mentions = [w["mentions"] for w in inside if w.get("mentions") is not None]
    return {"heat_max": highest("heat"), "replay_max": highest("replay"),
            "comment_mentions": round(sum(mentions), 2) if mentions else None, "energy_max_db": highest("energy_db")}


def fetch_comments(url: str, max_comments: int) -> list[dict]:
    import yt_dlp

    limit = str(max_comments)
    options = {"quiet": True, "no_warnings": True, "skip_download": True, "getcomments": True, "noplaylist": True,
               "extractor_args": {"youtube": {"max_comments": [limit, limit, "0", "0"], "comment_sort": ["top"]}}}
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            return comments_from_info(ydl.extract_info(url, download=False))
    except yt_dlp.utils.DownloadError as exc:
        raise SourceError(f"lecture des commentaires impossible : {exc}") from exc


def fetch_chat(url: str, signals_dir: Path) -> Path | None:
    import yt_dlp

    options = {"quiet": True, "no_warnings": True, "skip_download": True, "noplaylist": True,
               "writesubtitles": True, "subtitleslangs": ["live_chat"], "outtmpl": str(signals_dir / "chat.%(ext)s")}
    try:
        with yt_dlp.YoutubeDL(options) as ydl:
            info = ydl.extract_info(url, download=False, process=False)
            if "live_chat" not in (info.get("subtitles") or {}):
                return None
            ydl.process_ie_result(info, download=True)
    except yt_dlp.utils.DownloadError as exc:
        raise SourceError(f"lecture du chat impossible : {exc}") from exc
    return next(iter(sorted(signals_dir.glob("chat*.live_chat.json"))), None)


def _read_wav(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wav:
        if wav.getsampwidth() != 2:
            raise ProjectError(f"{path.name} : audio 16 bits attendu")
        rate, channels = wav.getframerate(), wav.getnchannels()
        samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.int16)
    return (samples.reshape(-1, channels).mean(axis=1) if channels > 1 else samples), rate


def _load_comments(project: Project, signals_dir: Path, config: SignalsConfig, fetch: bool,
                   refresh: bool) -> list[dict] | None:
    cache = signals_dir / "comments.json"
    if cache.is_file() and not refresh:
        return read_json(cache)
    if not fetch or project.source.kind != "url" or config.max_comments == 0:
        return None
    log.info("Lecture des commentaires les plus populaires (jusqu'à %d)…", config.max_comments)
    comments = fetch_comments(project.source.reference, config.max_comments)
    write_json_atomic(cache, comments)
    return comments


def _load_chat(project: Project, signals_dir: Path, fetch: bool, refresh: bool) -> list[float] | None:
    existing = next(iter(sorted(signals_dir.glob("chat*.live_chat.json"))), None)
    path = existing if existing and not refresh else None
    if path is None and fetch and project.source.kind == "url":
        log.info("Lecture du chat du live…")
        path = fetch_chat(project.source.reference, signals_dir)
    if path is None:
        return None
    with path.open(encoding="utf-8") as lines:
        return chat_offsets(lines)


def _counts_per_window(times: Sequence[float], duration: float, window_s: float) -> list[float]:
    counts = [0.0] * window_count(duration, window_s)
    for time_s in times:
        if 0 <= time_s <= duration:
            counts[_window_index(time_s, len(counts), window_s)] += 1
    return counts


def _describe_zones(ranges: Sequence[tuple[int, int]], windows: Sequence[dict], segments: Sequence[dict],
                    duration: float) -> list[dict]:
    zones = []
    for rank, (first, last) in enumerate(ranges, start=1):
        inside = windows[first:last + 1]
        start, end = inside[0]["start"], min(inside[-1]["end"], duration)
        text = " ".join(s["text"] for s in segments if s["end"] > start and s["start"] < end)
        words = sum(w["words"] for w in inside)
        mentions = [w["mentions"] for w in inside if w["mentions"] is not None]
        zones.append({"rank": rank, "start": start, "end": end, "windows": [first, last],
                      "heat": max(w["heat"] for w in inside),
                      "replay_max": max((w["replay"] for w in inside if w["replay"] is not None), default=None),
                      "comment_mentions": round(sum(mentions), 2) if mentions else None,
                      "energy_max_db": max(w["energy_db"] for w in inside), "words": words,
                      "low_speech": words / max(end - start, 1e-6) < LOW_SPEECH_WORDS_PER_S,
                      "excerpt": " ".join(text.split()[:EXCERPT_WORDS])})
    return zones


def _format_source_line(sources: dict[str, Any]) -> str:
    comments = sources["comments"]
    return (f"Signaux : revisionnage YouTube {'oui' if sources['replay'] else 'non'} ; commentaires "
            f"{f'{comments['read']} lus, {comments['timestamps']} horodatages' if comments else 'non'} ; "
            f"énergie audio oui ; chat {'oui' if sources['chat'] else 'non'}.")


def format_hot_zones(project: Project, document: dict[str, Any]) -> str:
    lines = [f"# Zones chaudes : {project.source.title}", "", _format_source_line(document["sources"]),
             "Chaleur = moyenne pondérée des signaux disponibles (config/pipeline.yaml). Des indices, pas des règles.",
             ""]
    for zone in document["hot_zones"]:
        replay = f"{zone['replay_max']:.2f}" if zone["replay_max"] is not None else "-"
        mentions = f"{zone['comment_mentions']:.1f}" if zone["comment_mentions"] is not None else "-"
        speech = (f"PEU DE PAROLE : regarder `clipper frames {project.name} {zone['rank']}`" if zone["low_speech"]
                  else f"{zone['words']} mots")
        lines.append(f"{zone['rank']}. {format_timestamp(zone['start'])}-{format_timestamp(zone['end'])} | chaleur "
                     f"{zone['heat']:.2f} | revu {replay} | mentions {mentions} | énergie {zone['energy_max_db']:.1f} dB"
                     f" | {speech}")
        lines.append(f"   « {zone['excerpt'] or '(aucun mot transcrit)'} »")
    return "\n".join(lines) + "\n"


def _window_table(duration: float, window_s: float, replay: list[float] | None, mentions: list[float] | None,
                  energy_db: list[float], speech: list[int], chat: list[float] | None, heat: list[float]) -> list[dict]:
    return [{"start": round(i * window_s, 3), "end": round(min((i + 1) * window_s, duration), 3), "heat": heat[i],
             "replay": replay[i] if replay else None, "mentions": round(mentions[i], 2) if mentions else None,
             "energy_db": energy_db[i], "words": speech[i], "chat": chat[i] if chat else None}
            for i in range(len(heat))]


def compute_signals(project_dir: Path, settings: Settings, fetch_comments_enabled: bool = True,
                    fetch_chat_enabled: bool = False, refresh: bool = False) -> dict[str, Any]:
    project = load_project(project_dir)
    if "transcribed" not in project.stages:
        raise ProjectError("transcription absente : lancer d'abord `clipper transcribe`")
    config, duration = settings.pipeline.signals, project.media.duration_s
    window_s, count = config.window_s, window_count(project.media.duration_s, config.window_s)
    signals_dir = project_dir / "signals"
    signals_dir.mkdir(exist_ok=True)
    info_path = project_dir / "source" / "source.info.json"
    replay = heatmap_windows(read_json(info_path).get("heatmap") if info_path.is_file() else None, duration, window_s)
    comments = _load_comments(project, signals_dir, config, fetch_comments_enabled, refresh)
    mentions = mention_weights(comments, duration, window_s) if comments else None
    chat_times = _load_chat(project, signals_dir, fetch_chat_enabled, refresh)
    chat = _counts_per_window(chat_times, duration, window_s) if chat_times else None
    energy_db = energy_per_window(*_read_wav(project_dir / "transcript" / AUDIO_FILE), window_s)
    energy_db = (energy_db + [SILENCE_FLOOR_DB] * count)[:count]
    segments = read_json(project_dir / "transcript" / "segments.json")
    speech = words_per_window(read_json(project_dir / "transcript" / "words.json"), duration, window_s)
    heat = combine_heat({"replay": replay, "comments": peak_01(mentions) if mentions else None,
                         "energy": rank_01(energy_db), "chat": peak_01(chat) if chat else None},
                        config.weights.model_dump(), count)
    windows = _window_table(duration, window_s, replay, mentions, energy_db, speech, chat, heat)
    zones = _describe_zones(find_hot_zones(heat, config.hot_quantile, config.max_hot_zones), windows, segments,
                            duration)
    timestamps = sum(len(parse_timestamps(c["text"], duration)) for c in comments or [])
    sources = {"replay": replay is not None, "comments": {"read": len(comments), "timestamps": timestamps}
               if comments is not None else None, "energy": True, "chat": chat is not None}
    document = {"window_s": window_s, "duration_s": duration, "sources": sources,
                "weights": config.weights.model_dump(), "windows": windows, "hot_zones": zones}
    write_json_atomic(signals_dir / "signals.json", document)
    (signals_dir / "hot_zones.md").write_text(format_hot_zones(project, document), encoding="utf-8")
    annotated_zones = [{**z, "window_heat": {i: windows[i]["heat"] for i in range(z["windows"][0], z["windows"][1] + 1)}}
                       for z in zones]
    header = f"# {project.source.title} | transcription annotée avec les zones chaudes (voir signals/hot_zones.md)\n\n"
    (project_dir / "transcript" / "transcript_annotated.txt").write_text(
        header + annotate_transcript(segments, annotated_zones, window_s, settings.pipeline.transcript.paragraph_gap_s),
        encoding="utf-8")
    save_project(project_dir, with_stage(project, "signals", {"sources": sources, "hot_zones": len(zones)}))
    return document
