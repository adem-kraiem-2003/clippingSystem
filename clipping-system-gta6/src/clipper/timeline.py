from collections.abc import Sequence
from typing import Literal, NamedTuple

import numpy as np
from pydantic import BaseModel, ConfigDict

from clipper.config import PlanConfig, TimelineConfig
from clipper.edit_schema import EditPlan, PauseCut, PauseRule, WordsCut
from clipper.plan import snap_clip, snap_end, snap_start
from clipper.vocab import Transition

Gap = tuple[float, float]
SegmentKind = Literal["teaser", "main", "freeze"]
STRETCHED_WORD_S = 0.8
LATE_START_SLACK_S = 0.6
WORD_EDGE_S = 0.05
KEPT_VOICE_SHARE = 0.5
EPSILON = 1e-6


class TimelineError(Exception):
    def __init__(self, messages: Sequence[str]) -> None:
        self.messages = list(messages)
        super().__init__(" ; ".join(self.messages))


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Removal(_Frozen):
    start: float
    end: float
    origin: str
    kind: Literal["words", "silence"]
    method: Literal["silence", "word_times"]
    transition: Transition = "cut"


class Segment(_Frozen):
    kind: SegmentKind
    src_start: float
    src_end: float
    out_start: float
    out_end: float
    transition: Transition


class Timeline(_Frozen):
    fps: float
    keep_start: float
    keep_end: float
    keep_methods: tuple[str, str]
    removals: tuple[Removal, ...]
    segments: tuple[Segment, ...]
    duration: float


class MappedWord(NamedTuple):
    id: str
    text: str
    start: float
    end: float
    kind: SegmentKind


def frame_time(seconds: float, fps: float) -> float:
    return round(seconds * fps) / fps


def source_time(anchor: str, words_by_id: dict[str, dict], clip_duration: float) -> float:
    if anchor.startswith("t="):
        value = float(anchor[2:])
        if value > clip_duration + EPSILON:
            raise TimelineError([f"ancre {anchor} au-delà de la durée du clip ({clip_duration:.2f} s)"])
        return value
    if anchor.startswith("w_"):
        word_id, _, edge = anchor.partition(":")
        word = words_by_id.get(word_id)
        if word is None:
            raise TimelineError([f"ancre {anchor} : le mot {word_id} n'est pas dans ce clip"])
        return word["end"] if edge == "end" else word["start"]
    raise TimelineError([f"ancre {anchor} : @start et @end ne désignent pas un instant du clip brut"])


def silences_between(previous: dict, following: dict, gaps: Sequence[Gap]) -> list[Gap]:
    low = max(previous["end"] - STRETCHED_WORD_S, previous["start"] + WORD_EDGE_S)
    low = max([low, *(end for start, end in gaps if start <= previous["start"] < end < previous["end"])])
    high = min(following["start"] + LATE_START_SLACK_S, following["end"] - WORD_EDGE_S)
    clipped = [(max(a, low), min(b, high)) for a, b in gaps]
    return [(a, b) for a, b in clipped if b - a >= WORD_EDGE_S]


def silence_between(previous: dict, following: dict, gaps: Sequence[Gap]) -> Gap | None:
    candidates = silences_between(previous, following, gaps)
    return max(candidates, key=lambda gap: gap[1] - gap[0]) if candidates else None


def _cut_point(previous: dict, following: dict, gaps: Sequence[Gap], near: float) -> tuple[float, bool]:
    candidates = silences_between(previous, following, gaps)
    if candidates:
        nearest = min(candidates, key=lambda gap: min(abs(gap[0] - near), abs(gap[1] - near)))
        return (nearest[0] + nearest[1]) / 2, True
    return (previous["end"] + following["start"]) / 2, False


def _words_removal(cut: WordsCut, words: Sequence[dict], index: dict[str, int], gaps: Sequence[Gap]) -> Removal:
    first, last = index[cut.start], index[cut.end]
    cut_in, in_silence = _cut_point(words[first - 1], words[first], gaps, words[first]["start"])
    cut_out, out_silence = _cut_point(words[last], words[last + 1], gaps, words[last]["end"])
    return Removal(start=cut_in, end=cut_out, origin=f"coupe {cut.start}-{cut.end} ({cut.reason})", kind="words",
                   method="silence" if in_silence and out_silence else "word_times", transition=cut.transition)


def _pause_removal(previous: dict, following: dict, keep_s: float, gaps: Sequence[Gap], fps: float, origin: str,
                   transition: Transition = "cut") -> Removal | None:
    silence = silence_between(previous, following, gaps)
    if silence is None or silence[1] - silence[0] <= keep_s + 1 / fps:
        return None
    return Removal(start=silence[0] + keep_s / 2, end=silence[1] - keep_s / 2, origin=origin, kind="silence",
                   method="silence", transition=transition)


def _rule_removals(rule: PauseRule, words: Sequence[dict], keep: Gap, protected: Gap, gaps: Sequence[Gap],
                   fps: float) -> list[Removal]:
    removals = []
    for previous, following in zip(words, words[1:]):
        inside_keep = previous["start"] >= keep[0] and following["end"] <= keep[1]
        inside_payoff = previous["start"] >= protected[0] - EPSILON and following["end"] <= protected[1] + EPSILON
        if not inside_keep or inside_payoff or previous["id"] in rule.keep_after:
            continue
        silence = silence_between(previous, following, gaps)
        if silence is not None and silence[1] - silence[0] > rule.tighten_over_s:
            removal = _pause_removal(previous, following, rule.keep_s, gaps, fps,
                                     f"pause après {previous['id']} ({rule.reason})")
            if removal is not None:
                removals.append(removal)
    return removals


def _merge(removals: Sequence[Removal], fps: float) -> list[Removal]:
    merged: list[Removal] = []
    for removal in sorted(removals, key=lambda r: r.start):
        quantized = removal.model_copy(update={"start": frame_time(removal.start, fps),
                                               "end": frame_time(removal.end, fps)})
        if quantized.end <= quantized.start:
            continue
        if merged and quantized.start <= merged[-1].end + EPSILON:
            last = merged[-1]
            transition = last.transition if last.transition != "cut" else quantized.transition
            merged[-1] = last.model_copy(update={
                "end": max(last.end, quantized.end), "origin": f"{last.origin} + {quantized.origin}",
                "kind": "silence" if last.kind == quantized.kind == "silence" else "words",
                "method": "silence" if last.method == quantized.method == "silence" else "word_times",
                "transition": transition})
        else:
            merged.append(quantized)
    return merged


def _explicit_removals(plan: EditPlan, words: Sequence[dict], index: dict[str, int], keep_ids: tuple[str, str],
                       gaps: Sequence[Gap], fps: float) -> tuple[list[Removal], list[str], list[str]]:
    removals, errors, warnings = [], [], []
    first_kept, last_kept = index[keep_ids[0]], index[keep_ids[1]]
    for cut in plan.cuts:
        if isinstance(cut, WordsCut):
            missing = [w for w in (cut.start, cut.end) if w not in index]
            if missing:
                errors.append(f"coupe : mot(s) inconnu(s) {missing}")
            elif index[cut.start] > index[cut.end]:
                errors.append(f"coupe {cut.start}-{cut.end} : début après la fin")
            elif index[cut.start] <= first_kept or index[cut.end] >= last_kept:
                errors.append(f"coupe {cut.start}-{cut.end} : touche le premier ou le dernier mot gardé, "
                              "déplacer structure.start ou structure.end à la place")
            else:
                removals.append(_words_removal(cut, words, index, gaps))
        else:
            removals.extend(_explicit_pause(cut, words, index, gaps, fps, errors, warnings))
    return removals, errors, warnings


def _explicit_pause(cut: PauseCut, words: Sequence[dict], index: dict[str, int], gaps: Sequence[Gap], fps: float,
                    errors: list[str], warnings: list[str]) -> list[Removal]:
    position = index.get(cut.after)
    if position is None or position + 1 >= len(words):
        errors.append(f"pause après {cut.after} : mot inconnu ou dernier mot du clip")
        return []
    removal = _pause_removal(words[position], words[position + 1], cut.keep_s, gaps, fps,
                             f"pause après {cut.after} ({cut.reason})", cut.transition)
    if removal is None:
        warnings.append(f"pause après {cut.after} : pas de silence mesuré plus long que {cut.keep_s:.2f} s, "
                        "rien retiré")
        return []
    return [removal]


def _intersects(removal: Removal, span: Gap) -> bool:
    return removal.start < span[1] - EPSILON and removal.end > span[0] + EPSILON


def _middle(word: dict) -> float:
    return (word["start"] + word["end"]) / 2


def _cuts_into(span: Gap, removals: Sequence[Removal], words: Sequence[dict]) -> list[Removal]:
    inside = [w for w in words if span[0] - EPSILON <= _middle(w) <= span[1] + EPSILON]
    if not inside:
        return [r for r in removals if _intersects(r, span)]
    return [r for r in removals if any(r.start <= _middle(w) < r.end for w in inside)]


def _keep_pieces(keep: Gap, removals: Sequence[Removal]) -> list[tuple[float, float, Transition]]:
    pieces, cursor, transition = [], keep[0], "cut"
    for removal in removals:
        if removal.start > cursor + EPSILON:
            pieces.append((cursor, min(removal.start, keep[1]), transition))
        cursor, transition = max(cursor, removal.end), removal.transition
    if keep[1] > cursor + EPSILON:
        pieces.append((cursor, keep[1], transition))
    return pieces


def _teaser_span(plan: EditPlan, words: Sequence[dict], index: dict[str, int], words_by_id: dict[str, dict],
                 gaps: Sequence[Gap], clip_duration: float, config: PlanConfig, fps: float) -> Gap | None:
    teaser = plan.structure.teaser
    if teaser is None:
        return None
    start = source_time(teaser.start, words_by_id, clip_duration)
    end = source_time(teaser.end, words_by_id, clip_duration)
    if teaser.start.startswith("w_"):
        position = index[teaser.start.partition(":")[0]]
        start = snap_start(words[position], words[position - 1] if position else None, gaps, config)[0]
    if teaser.end.startswith("w_"):
        position = index[teaser.end.partition(":")[0]]
        following = words[position + 1] if position + 1 < len(words) else None
        end = snap_end(words[position], following, gaps, config)[0]
    return frame_time(start, fps), frame_time(min(end, clip_duration), fps)


def _assemble(pieces: Sequence[tuple[float, float, Transition]], teaser: Gap | None, teaser_transition: Transition,
              ending_type: str, ending_s: float, fps: float) -> list[Segment]:
    segments: list[Segment] = []
    cursor = 0.0
    if teaser is not None:
        segments.append(Segment(kind="teaser", src_start=teaser[0], src_end=teaser[1], out_start=0.0,
                                out_end=teaser[1] - teaser[0], transition="cut"))
        cursor = teaser[1] - teaser[0]
    for position, (start, end, transition) in enumerate(pieces):
        entry = teaser_transition if position == 0 and teaser is not None else transition
        segments.append(Segment(kind="main", src_start=start, src_end=end, out_start=cursor,
                                out_end=cursor + end - start, transition=entry))
        cursor += end - start
    if ending_type in ("freeze", "fade_out"):
        last_end = segments[-1].src_end
        segments.append(Segment(kind="freeze", src_start=last_end - 1 / fps, src_end=last_end, out_start=cursor,
                                out_end=cursor + ending_s, transition="cut"))
    return segments


def _check_limits(keep: Gap, removals: Sequence[Removal], teaser: Gap | None, duration: float,
                  limits: TimelineConfig, words: Sequence[dict], warnings: list[str]) -> list[str]:
    errors = []
    removed = sum(r.end - r.start for r in removals)
    fraction = removed / (keep[1] - keep[0])
    if fraction > limits.max_cut_fraction:
        errors.append(f"coupes : {round(fraction * 100)} % du clip retirés, maximum "
                      f"{round(limits.max_cut_fraction * 100)} %")
    elif fraction > limits.warn_cut_fraction:
        warnings.append(f"coupes : {round(fraction * 100)} % du clip retirés : envisager de resserrer les bornes "
                        "du clip dans le plan de clips")
    if teaser is not None:
        if teaser[1] - teaser[0] > limits.teaser_max_s:
            errors.append(f"teaser de {teaser[1] - teaser[0]:.1f} s, maximum {limits.teaser_max_s:.1f} s")
        if teaser[0] < keep[0] - EPSILON or teaser[1] > keep[1] + EPSILON:
            errors.append("teaser : le moment rejoué doit aussi rester dans le clip")
        if _cuts_into(teaser, [r for r in removals if r.kind == "words"], words):
            errors.append("teaser : le moment rejoué est en partie coupé plus loin")
    if duration < limits.min_output_s:
        errors.append(f"Short trop court : {duration:.1f} s (minimum {limits.min_output_s:.0f} s)")
    if duration > limits.max_output_s:
        errors.append(f"Short trop long : {duration:.1f} s (maximum {limits.max_output_s:.0f} s)")
    return errors


def build_timeline(plan: EditPlan, words: Sequence[dict], gaps: Sequence[Gap], clip_duration: float, fps: float,
                   plan_config: PlanConfig, limits: TimelineConfig) -> tuple[Timeline, list[str]]:
    words_by_id = {w["id"]: w for w in words}
    index = {w["id"]: i for i, w in enumerate(words)}
    structure = plan.structure
    start = source_time(structure.start, words_by_id, clip_duration)
    end = source_time(structure.end, words_by_id, clip_duration)
    snapped, snap_errors = snap_clip(start, end, words, gaps, clip_duration, plan_config)
    if snapped is None:
        raise TimelineError(snap_errors)
    keep = (frame_time(snapped.start, fps), frame_time(snapped.end, fps))
    protected = (source_time(structure.payoff.start, words_by_id, clip_duration),
                 source_time(structure.payoff.end, words_by_id, clip_duration))
    explicit, errors, warnings = _explicit_removals(plan, words, index, (snapped.first_word, snapped.last_word),
                                                    gaps, fps)
    errors += [f"{r.origin} : retire une partie de la chute protégée (structure.payoff)"
               for r in _cuts_into(protected, explicit, words)]
    unknown_keeps = [w for w in (plan.pauses.keep_after if plan.pauses else ()) if w not in index]
    errors += [f"pauses.keep_after : mot inconnu {w}" for w in unknown_keeps]
    rule = _rule_removals(plan.pauses, words, keep, protected, gaps, fps) if plan.pauses else []
    removals = _merge([*explicit, *rule], fps)
    teaser = _teaser_span(plan, words, index, words_by_id, gaps, clip_duration, plan_config, fps)
    pieces = _keep_pieces(keep, [r for r in removals if r.end > keep[0] and r.start < keep[1]])
    teaser_transition = structure.teaser.transition if structure.teaser else "cut"
    segments = _assemble(pieces, teaser, teaser_transition, structure.ending.type, structure.ending.duration_s, fps)
    duration = segments[-1].out_end if segments else 0.0
    errors += _check_limits(keep, removals, teaser, duration, limits, words, warnings)
    if errors:
        raise TimelineError(errors)
    return Timeline(fps=fps, keep_start=keep[0], keep_end=keep[1],
                    keep_methods=(snapped.start_method, snapped.end_method), removals=tuple(removals),
                    segments=tuple(segments), duration=duration), warnings


def map_source_time(seconds: float, timeline: Timeline, kinds: tuple[SegmentKind, ...] = ("main",)) -> float | None:
    for segment in timeline.segments:
        if segment.kind in kinds and segment.src_start - EPSILON <= seconds <= segment.src_end + EPSILON:
            return segment.out_start + seconds - segment.src_start
    return None


def map_source_time_forward(seconds: float, timeline: Timeline) -> float | None:
    exact = map_source_time(seconds, timeline)
    if exact is not None:
        return exact
    later = [s for s in timeline.segments if s.kind == "main" and s.src_start > seconds]
    return min(later, key=lambda s: s.src_start).out_start if later else None


def _without_silence(piece: Gap, gap: Gap) -> list[Gap]:
    (start, end), (gap_start, gap_end) = piece, gap
    if gap_end <= start or gap_start >= end:
        return [piece]
    return [part for part in ((start, min(end, gap_start)), (max(start, gap_end), end))
            if part[1] - part[0] > EPSILON]


def voiced_pieces(word: dict, gaps: Sequence[Gap]) -> list[Gap]:
    pieces = [(word["start"], word["end"])]
    for gap in gaps:
        pieces = [part for piece in pieces for part in _without_silence(piece, gap)]
    return sorted(pieces) or [(word["start"], word["end"])]


def _best_segment(pieces: Sequence[Gap], timeline: Timeline) -> tuple[float, Segment | None, float, float]:
    best: tuple[float, Segment | None, float, float] = (0.0, None, 0.0, 0.0)
    for segment in timeline.segments:
        if segment.kind == "freeze":
            continue
        inside = [(max(a, segment.src_start), min(b, segment.src_end)) for a, b in pieces
                  if min(b, segment.src_end) > max(a, segment.src_start)]
        overlap = sum(b - a for a, b in inside)
        if inside and overlap > best[0]:
            best = (overlap, segment, inside[0][0], inside[-1][1])
    return best


def map_words(words: Sequence[dict], timeline: Timeline, gaps: Sequence[Gap] = (),
              excluded: frozenset[str] = frozenset()) -> list[MappedWord]:
    mapped = []
    for word in words:
        if word["id"] in excluded:
            continue
        pieces = voiced_pieces(word, gaps)
        overlap, segment, first, last = _best_segment(pieces, timeline)
        if segment is None or overlap < KEPT_VOICE_SHARE * sum(b - a for a, b in pieces):
            continue
        mapped.append(MappedWord(word["id"], word["word"], segment.out_start + first - segment.src_start,
                                 segment.out_start + last - segment.src_start, segment.kind))
    return sorted(mapped, key=lambda m: m.start)


def frame_count(timeline: Timeline) -> int:
    return round(timeline.duration * timeline.fps)


def output_frame_sources(timeline: Timeline) -> tuple[np.ndarray, np.ndarray]:
    times = np.arange(frame_count(timeline)) / timeline.fps
    starts = np.array([s.out_start for s in timeline.segments])
    index = np.clip(np.searchsorted(starts, times + EPSILON, side="right") - 1, 0, len(starts) - 1)
    segments = timeline.segments
    offsets = times - starts[index]
    source = np.array([segments[i].src_start + (0.0 if segments[i].kind == "freeze" else offset)
                       for i, offset in zip(index.tolist(), offsets.tolist())])
    return index, source
