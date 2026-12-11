import logging
import re
import time
from collections.abc import Iterable, Sequence
from importlib import metadata
from pathlib import Path
from typing import Any, NamedTuple

from clipper.config import Settings, TranscriptConfig, WhisperConfig
from clipper.env import Toolchain
from clipper.jsonio import read_json, write_json_atomic
from clipper.probe import media_unchanged
from clipper.proc import run_checked
from clipper.project import MediaInfo, Project, ProjectError, load_project, save_project, with_stage, without_stages

SAMPLE_RATE = 16000
PROGRESS_LOG_EVERY_S = 300.0
AUDIO_FILE = "audio_16k.wav"
OUTPUT_FORMAT_VERSION = 2
RECENT_SEGMENTS_FOR_REPEATS = 2

log = logging.getLogger(__name__)


class BuiltTranscript(NamedTuple):
    words: list[dict]
    segments: list[dict]
    dropped: list[dict]
    compressed: list[dict]


def format_timestamp(seconds: float) -> str:
    tenths = round(seconds * 10)
    hours, rest = divmod(tenths, 36000)
    minutes, rest = divmod(rest, 600)
    return f"{hours}:{minutes:02d}:{rest // 10:02d}.{rest % 10}"


def is_implausible(words: Sequence[Any], start: float, end: float, max_words_per_second: float) -> bool:
    if not words or all(w.end - w.start <= 0 for w in words):
        return True
    return len(words) >= 3 and (end - start) < len(words) / max_words_per_second


def _normalised_words(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9']+", text.lower()))


def repeats_recent_text(text: str, recent_texts: Sequence[str]) -> bool:
    candidate = _normalised_words(text)
    return bool(candidate) and f" {candidate} " in f" {_normalised_words(' '.join(recent_texts))} "


def build_transcript(raw_segments: Iterable[Any], max_words_per_second: float) -> BuiltTranscript:
    words: list[dict] = []
    segments: list[dict] = []
    dropped: list[dict] = []
    compressed: list[dict] = []
    for raw in raw_segments:
        raw_words = [w for w in (raw.words or []) if w.word.strip()]
        summary = {"start": round(raw.start, 3), "end": round(raw.end, 3), "text": raw.text.strip()}
        if is_implausible(raw_words, raw.start, raw.end, max_words_per_second):
            recent = [s["text"] for s in segments[-RECENT_SEGMENTS_FOR_REPEATS:]]
            if not raw_words or repeats_recent_text(raw.text, recent):
                dropped.append(summary)
                continue
            compressed.append(summary)
        segment_id = f"s_{len(segments) + 1:05d}"
        first = len(words)
        words.extend({"id": f"w_{first + index + 1:06d}", "word": w.word.strip(), "start": round(w.start, 3),
                      "end": round(w.end, 3), "probability": round(w.probability, 3), "segment": segment_id}
                     for index, w in enumerate(raw_words))
        segments.append({"id": segment_id, "start": round(raw.start, 3), "end": round(raw.end, 3),
                         "text": raw.text.strip(), "first_word": words[first]["id"], "last_word": words[-1]["id"],
                         "avg_logprob": round(raw.avg_logprob, 3), "no_speech_prob": round(raw.no_speech_prob, 3),
                         "compression_ratio": round(raw.compression_ratio, 3)})
    return BuiltTranscript(words, segments, dropped, compressed)


def speech_to_gaps(speech: Sequence[tuple[float, float]], duration: float,
                   min_gap_s: float = 0.0) -> list[tuple[float, float]]:
    gaps: list[tuple[float, float]] = []
    cursor = 0.0
    for start, end in sorted(speech):
        if start - cursor > min_gap_s:
            gaps.append((round(cursor, 3), round(start, 3)))
        cursor = max(cursor, end)
    if duration - cursor > min_gap_s:
        gaps.append((round(cursor, 3), round(duration, 3)))
    return gaps


def compact_transcript(segments: Sequence[dict], paragraph_gap_s: float) -> str:
    lines: list[str] = []
    previous_end: float | None = None
    for seg in segments:
        if previous_end is not None and seg["start"] - previous_end >= paragraph_gap_s:
            lines.append("")
        lines.append(f"[{format_timestamp(seg['start'])}-{format_timestamp(seg['end'])}] {seg['text']}")
        previous_end = seg["end"]
    return "\n".join(lines) + "\n"


def write_srt(segments: Sequence[dict], path: Path) -> None:
    import pysubs2

    subs = pysubs2.SSAFile()
    subs.events.extend(pysubs2.SSAEvent(start=int(seg["start"] * 1000), end=int(seg["end"] * 1000),
                                        text=seg["text"]) for seg in segments)
    subs.save(str(path), format_="srt")


def extract_audio(ffmpeg: Path, media_path: Path, wav_path: Path) -> None:
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", media_path, "-vn", "-ac", "1",
                 "-ar", str(SAMPLE_RATE), "-c:a", "pcm_s16le", wav_path])


def run_whisper(audio_path: Path, config: WhisperConfig) -> tuple[list[Any], Any]:
    from faster_whisper import WhisperModel

    model = WhisperModel(config.model, device=config.device, compute_type=config.compute_type)
    segments, info = model.transcribe(str(audio_path), language=config.language, word_timestamps=True,
                                      vad_filter=config.vad_filter,
                                      condition_on_previous_text=config.condition_on_previous_text)
    collected, next_log = [], PROGRESS_LOG_EVERY_S
    for seg in segments:
        collected.append(seg)
        if seg.end >= next_log:
            log.info("  transcription : %s / %s", format_timestamp(seg.end), format_timestamp(info.duration))
            next_log += PROGRESS_LOG_EVERY_S
    return collected, info


def detect_speech(audio_path: Path, min_silence_ms: int) -> list[tuple[float, float]]:
    from faster_whisper.audio import decode_audio
    from faster_whisper.vad import VadOptions, get_speech_timestamps

    audio = decode_audio(str(audio_path), sampling_rate=SAMPLE_RATE)
    chunks = get_speech_timestamps(audio, VadOptions(min_silence_duration_ms=min_silence_ms, speech_pad_ms=0))
    return [(chunk["start"] / SAMPLE_RATE, chunk["end"] / SAMPLE_RATE) for chunk in chunks]


def cache_key(media: MediaInfo, whisper: WhisperConfig, transcript: TranscriptConfig) -> dict[str, Any]:
    return {"format_version": OUTPUT_FORMAT_VERSION, "media_size": media.size_bytes,
            "media_modified_ns": media.modified_ns, "whisper": whisper.model_dump(),
            "transcript": transcript.model_dump(), "faster_whisper": metadata.version("faster-whisper")}


def _is_cached(transcript_dir: Path, key: dict[str, Any]) -> bool:
    meta_path = transcript_dir / "meta.json"
    outputs = ("words.json", "segments.json", "gaps.json", "transcript.txt")
    return (meta_path.is_file() and read_json(meta_path).get("key") == key
            and all((transcript_dir / name).is_file() for name in outputs))


def _write_outputs(transcript_dir: Path, project: Project, words: list[dict], segments: list[dict],
                   gaps: list[tuple[float, float]], config: TranscriptConfig) -> None:
    write_json_atomic(transcript_dir / "words.json", words)
    write_json_atomic(transcript_dir / "segments.json", segments)
    write_json_atomic(transcript_dir / "gaps.json", [{"start": s, "end": e} for s, e in gaps])
    header = (f"# {project.source.title} | {format_timestamp(project.media.duration_s)} | "
              f"horodatage Whisper approximatif (environ 0,1 s)\n\n")
    (transcript_dir / "transcript.txt").write_text(
        header + compact_transcript(segments, config.paragraph_gap_s), encoding="utf-8")
    write_srt(segments, transcript_dir / "source.srt")


def transcribe_project(project_dir: Path, settings: Settings, toolchain: Toolchain,
                       force: bool = False) -> Project:
    project = load_project(project_dir)
    if project.media is None:
        raise ProjectError("vidéo absente : lancer d'abord `clipper acquire`")
    if not media_unchanged(project.media):
        raise ProjectError("la vidéo source a changé depuis l'acquisition : relancer `clipper acquire`")
    transcript_dir = project_dir / "transcript"
    whisper, transcript_config = settings.hardware.whisper, settings.pipeline.transcript
    key = cache_key(project.media, whisper, transcript_config)
    if not force and _is_cached(transcript_dir, key) and "transcribed" in project.stages:
        log.info("Transcription déjà à jour (cache) : rien à recalculer")
        return project

    started = time.perf_counter()
    audio_path = transcript_dir / AUDIO_FILE
    extract_audio(toolchain.ffmpeg, Path(project.media.path), audio_path)
    log.info("Transcription (%s, %s, %s)…", whisper.model, whisper.device, whisper.compute_type)
    raw_segments, info = run_whisper(audio_path, whisper)
    built = build_transcript(raw_segments, transcript_config.max_words_per_second)
    gaps = speech_to_gaps(detect_speech(audio_path, transcript_config.vad_min_silence_ms),
                          project.media.duration_s)
    _write_outputs(transcript_dir, project, built.words, built.segments, gaps, transcript_config)
    elapsed = time.perf_counter() - started
    details = {"model": whisper.model, "device": whisper.device, "language": info.language,
               "words": len(built.words), "segments": len(built.segments),
               "dropped_segments": len(built.dropped), "compressed_segments": len(built.compressed),
               "silences": len(gaps), "elapsed_s": round(elapsed, 1),
               "speed_x_realtime": round(project.media.duration_s / elapsed, 1)}
    write_json_atomic(transcript_dir / "meta.json", {"key": key, "details": details, "dropped": built.dropped,
                                                     "compressed": built.compressed})
    project = with_stage(without_stages(project, "plan_validated"), "transcribed", details)
    save_project(project_dir, project)
    log.info("Transcription terminée : %d mots, %d segments écartés, %d aux timestamps comprimés, %.0f s",
             len(built.words), len(built.dropped), len(built.compressed), elapsed)
    return project
