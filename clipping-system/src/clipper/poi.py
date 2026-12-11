import re
from collections.abc import Sequence
from typing import NamedTuple

import numpy as np

from clipper.agent_contracts import (
    CandidateSet,
    CandidateSignals,
    HumorCandidate,
    Poi,
    SkippedPoi,
    TranscriptLine,
    Trigger,
)
from clipper.config import AgentsConfig, ContextConfig, PoiConfig
from clipper.signals import peak_01, rank_01

AGENT_ORDER = ("humor", "business", "story")
DETAIL_MATCHES = 3


class RawPoi(NamedTuple):
    start: float
    end: float
    categories: frozenset[str]
    triggers: tuple[Trigger, ...]


class Window(NamedTuple):
    start: float
    end: float
    lines: tuple[dict, ...]
    truncated_s: float


def window_signals(document: dict) -> dict[str, list[float] | None]:
    windows = document["windows"]
    replay = [w["replay"] for w in windows] if document["sources"].get("replay") else None
    mentions = peak_01([w["mentions"] or 0 for w in windows]) if document["sources"].get("comments") else None
    chat = peak_01([w["chat"] or 0 for w in windows]) if document["sources"].get("chat") else None
    present = [values for values in (replay, mentions, chat) if values is not None]
    audience = [max(v[i] or 0 for v in present) for i in range(len(windows))] if present else None
    return {"heat": [w["heat"] for w in windows], "audience": audience, "replay": replay, "comments": mentions,
            "chat": chat, "audio": rank_01([w["energy_db"] for w in windows])}


def keyword_hits(segments: Sequence[dict], count: int, window_s: float, patterns: Sequence[str]
                 ) -> tuple[list[int], list[list[str]]]:
    compiled = [re.compile(p, re.IGNORECASE) for p in patterns]
    hits, found = [0] * count, [[] for _ in range(count)]
    for segment in segments:
        index = min(int((segment["start"] + segment["end"]) / 2 // window_s), count - 1)
        for pattern in compiled:
            matches = [m.group(0).lower() for m in pattern.finditer(segment["text"])]
            hits[index] += len(matches)
            found[index] += matches[:DETAIL_MATCHES]
    return hits, found


def _top(values: Sequence[float], keep: Sequence[bool], limit: int) -> list[int]:
    ranked = sorted((i for i, ok in enumerate(keep) if ok), key=lambda i: -values[i])
    return sorted(ranked[:limit])


def _audience_signal(signals: dict, index: int) -> str:
    present = {name: signals[name][index] or 0 for name in ("replay", "comments", "chat") if signals[name] is not None}
    return max(present, key=present.get)


def seed_pois(document: dict, segments: Sequence[dict], config: PoiConfig) -> list[RawPoi]:
    windows, window_s = document["windows"], document["window_s"]
    signals = window_signals(document)
    seeds = [RawPoi(z["start"], z["end"], frozenset({"hot_zone"}),
                    (Trigger(signal="hot_zone", value=z["heat"], detail=f"zone chaude {z['rank']}"),))
             for z in document["hot_zones"]]
    audience = signals["audience"]
    if audience is not None:
        threshold = float(np.quantile(audience, config.audience_quantile))
        for i in _top(audience, [v > 0 and v > threshold for v in audience], config.per_category):
            seeds.append(RawPoi(windows[i]["start"], windows[i]["end"], frozenset({"audience"}),
                                (Trigger(signal=_audience_signal(signals, i), value=audience[i], detail="audience"),)))
    audio = signals["audio"]
    threshold = float(np.quantile(audio, config.audio_quantile))
    for i in _top(audio, [v > threshold for v in audio], config.per_category):
        seeds.append(RawPoi(windows[i]["start"], windows[i]["end"], frozenset({"audio"}),
                            (Trigger(signal="audio_energy", value=audio[i], detail="énergie audio"),)))
    for category, patterns in config.keywords.items():
        hits, found = keyword_hits(segments, len(windows), window_s, patterns)
        peak = max(hits, default=0) or 1
        for i in _top(hits, [h >= config.min_keyword_hits for h in hits], config.per_category):
            detail = ", ".join(dict.fromkeys(found[i]))[:120]
            seeds.append(RawPoi(windows[i]["start"], windows[i]["end"], frozenset({category}),
                                (Trigger(signal="keyword", value=round(hits[i] / peak, 3), detail=detail),)))
    return seeds


def merge_pois(seeds: Sequence[RawPoi], gap_s: float, max_span_s: float, max_pois: int) -> list[Poi]:
    merged: list[RawPoi] = []
    for seed in sorted(seeds, key=lambda s: (s.start, s.end)):
        last = merged[-1] if merged else None
        if last and seed.start - last.end <= gap_s and max(seed.end, last.end) - last.start <= max_span_s:
            merged[-1] = RawPoi(last.start, max(last.end, seed.end), last.categories | seed.categories,
                                last.triggers + seed.triggers)
        else:
            merged.append(seed)
    strongest = sorted(merged, key=lambda p: -max(t.value for t in p.triggers))[:max_pois]
    kept = sorted(strongest, key=lambda p: p.start)
    return [Poi(poi_id=f"poi_{i:04d}", start=round(p.start, 3), end=round(p.end, 3),
                categories=tuple(sorted(p.categories)), triggers=p.triggers) for i, p in enumerate(kept, start=1)]


def _words(lines: Sequence[dict]) -> int:
    return sum(len(line["text"].split()) for line in lines)


def expand_context(focus_start: float, focus_end: float, segments: Sequence[dict], duration: float,
                   config: ContextConfig) -> Window:
    low, high = max(0.0, focus_start - config.before_s), min(duration, focus_end + config.after_s)
    planned = [s for s in segments if s["end"] > low and s["start"] < high]
    lines = list(planned)

    def in_focus(line: dict) -> bool:
        return line["end"] > focus_start and line["start"] < focus_end

    def too_big(kept: Sequence[dict]) -> bool:
        span = kept[-1]["end"] - kept[0]["start"] if kept else 0.0
        return _words(kept) * config.tokens_per_word > config.max_context_tokens or span > config.max_window_s

    centre = (focus_start + focus_end) / 2
    while lines and too_big(lines):
        edges = [line for line in (lines[0], lines[-1]) if not in_focus(line)]
        if not edges:
            break
        lines.remove(max(edges, key=lambda line: abs((line["start"] + line["end"]) / 2 - centre)))
    start = min([focus_start, *[s["start"] for s in lines]])
    end = max([focus_end, *[s["end"] for s in lines]])
    trimmed = sum(s["end"] - s["start"] for s in planned if s not in lines)
    return Window(round(max(0.0, start), 3), round(min(duration, end), 3), tuple(lines), round(trimmed, 3))


def _overlap(a: tuple[float, float], b: tuple[float, float]) -> float:
    shorter = min(a[1] - a[0], b[1] - b[0])
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0])) / shorter if shorter > 0 else 0.0


def _group_pois(pois: Sequence[Poi], segments: Sequence[dict], duration: float, config: ContextConfig
                ) -> list[tuple[list[Poi], Window]]:
    groups: list[tuple[list[Poi], Window]] = []
    for poi in pois:
        window = expand_context(poi.start, poi.end, segments, duration, config)
        if groups:
            members, previous = groups[-1]
            if _overlap((previous.start, previous.end), (window.start, window.end)) >= config.merge_overlap:
                union = expand_context(members[0].start, max(poi.end, members[-1].end), segments, duration, config)
                if union.end - union.start <= config.max_window_s and not union.truncated_s:
                    groups[-1] = ([*members, poi], union)
                    continue
        groups.append(([poi], window))
    return groups


def _peak(values: list[float] | None, document: dict, start: float, end: float) -> float | None:
    if values is None:
        return None
    window_s = document["window_s"]
    inside = [values[i] for i in range(len(values)) if (i + 1) * window_s > start and i * window_s < end]
    return round(max(inside), 3) if inside else None


def build_candidates(document: dict, segments: Sequence[dict], config: AgentsConfig) -> CandidateSet:
    duration = document["duration_s"]
    pois = merge_pois(seed_pois(document, segments, config.poi), config.poi.merge_gap_s,
                      config.context.max_window_s / 2, config.poi.max_pois)
    signals = window_signals(document)
    candidates, skipped = [], []
    for members, window in _group_pois(pois, segments, duration, config.context):
        ids = tuple(p.poi_id for p in members)
        if _words(window.lines) < config.context.min_words:
            skipped.append(SkippedPoi(poi_ids=ids, reason=f"{_words(window.lines)} mots seulement : rien à analyser "
                                                          "sans l'image"))
            continue
        categories = tuple(sorted({c for p in members for c in p.categories}))
        focus = (members[0].start, max(p.end for p in members))
        candidates.append(HumorCandidate(
            candidate_id=f"cand_{len(candidates) + 1:04d}", poi_ids=ids, start=window.start, end=window.end,
            focus_start=focus[0], focus_end=focus[1], context_truncated=window.truncated_s > 0,
            truncated_s=window.truncated_s, categories=categories,
            agents=tuple(a for a in AGENT_ORDER if set(config.gating.get(a, ())) & set(categories)),
            signals=CandidateSignals(hot_zone_score=_peak(signals["heat"], document, *focus),
                                     audience_score=_peak(signals["audience"], document, *focus),
                                     audio_score=_peak(signals["audio"], document, *focus), laughter_score=None),
            transcript=tuple(TranscriptLine(start=round(s["start"], 3), end=round(s["end"], 3), text=s["text"].strip())
                             for s in window.lines)))
    return CandidateSet(duration_s=duration, pois=tuple(pois), candidates=tuple(candidates), skipped=tuple(skipped))
