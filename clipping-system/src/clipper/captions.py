from collections.abc import Mapping, Sequence
from typing import NamedTuple

from clipper.config import CaptionTimingConfig
from clipper.styles import CaptionPreset
from clipper.timeline import MappedWord
from clipper.vocab import TextCase

CONTRACTION_PREFIXES = ("'", "’", "-")
CONTRACTION_MAX_GAP_S = 0.25
SENTENCE_ENDS = (".", "?", "!", "…")
CLAUSE_ENDS = (",", ";", ":")
DISPLAY_TRIM = ',.;:"“”()[]'


class CaptionWord(NamedTuple):
    id: str
    text: str
    start: float
    end: float
    emphasized: bool
    kind: str
    tone: str | None = None


class CaptionEvent(NamedTuple):
    start: float
    end: float
    words: tuple[CaptionWord, ...]


def apply_case(text: str, case: TextCase) -> str:
    return text.upper() if case == "upper" else text


def display_text(text: str, preset: CaptionPreset) -> str:
    shown = text.strip(DISPLAY_TRIM) if preset.strip_punctuation else text
    return apply_case(shown, preset.case)


def _glues_to_previous(text: str, word: MappedWord, previous: CaptionWord | None) -> bool:
    return (previous is not None and text.startswith(CONTRACTION_PREFIXES)
            and word.start - previous.end <= CONTRACTION_MAX_GAP_S and word.kind == previous.kind)


def caption_words(words: Sequence[MappedWord], corrections: dict[str, str], hidden: set[str],
                  emphasis: set[str], tones: Mapping[str, str] | None = None) -> list[CaptionWord]:
    result: list[CaptionWord] = []
    for word in words:
        if word.id in hidden:
            continue
        text = corrections.get(word.id, word.text).strip()
        if not text:
            continue
        previous = result[-1] if result else None
        if _glues_to_previous(text, word, previous):
            result[-1] = previous._replace(text=previous.text + text, end=word.end,
                                           emphasized=previous.emphasized or word.id in emphasis)
        else:
            tone = (tones or {}).get(word.id)
            result.append(CaptionWord(word.id, text, word.start, word.end, word.id in emphasis, word.kind,
                                      tone if tone in ("green", "red") else None))
    return result


def _line_length(words: Sequence[CaptionWord]) -> int:
    return len(" ".join(w.text for w in words))


def _starts_new_chunk(current: Sequence[CaptionWord], word: CaptionWord, preset: CaptionPreset,
                      timing: CaptionTimingConfig) -> bool:
    last = current[-1]
    return (len(current) >= preset.max_words
            or _line_length([*current, word]) > preset.max_chars
            or word.start - last.end > timing.pause_break_s
            or word.kind != last.kind
            or (last.text.endswith(CLAUSE_ENDS) and len(current) >= 2))


def _group(words: Sequence[CaptionWord], preset: CaptionPreset, timing: CaptionTimingConfig
           ) -> list[tuple[CaptionWord, ...]]:
    groups: list[tuple[CaptionWord, ...]] = []
    current: list[CaptionWord] = []
    for word in words:
        if current and _starts_new_chunk(current, word, preset, timing):
            groups.append(tuple(current))
            current = []
        current.append(word)
        if word.text.endswith(SENTENCE_ENDS):
            groups.append(tuple(current))
            current = []
    if current:
        groups.append(tuple(current))
    return groups


def chunk_captions(words: Sequence[CaptionWord], preset: CaptionPreset, timing: CaptionTimingConfig
                   ) -> list[CaptionEvent]:
    groups = _group(words, preset, timing)
    events = []
    for position, group in enumerate(groups):
        start = group[0].start
        end = max(group[-1].end + timing.hold_s, start + timing.min_event_s)
        if position + 1 < len(groups):
            next_start = groups[position + 1][0].start
            end = next_start if next_start - end <= timing.max_gap_fill_s else end
            end = min(end, next_start)
        events.append(CaptionEvent(start, end, group))
    return events
