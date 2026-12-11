"""Passages candidats à une motion, repérés par des règles sur la transcription (sans LLM).

Ces candidats ne décident rien : Claude les lit dans edit/analysis/<clip>.beats.md, avec le catalogue des motions, et
choisit dans /clip-edit. Les règles et les lexiques sont dans config/beats.yaml ; les mots de l'argent et de la perte
viennent de la section `tones` de config/styles.yaml. Les moments drôles viennent des agents (lecture seule)."""
import math
import re
from collections.abc import Sequence
from pathlib import Path
from typing import Literal, NamedTuple

import numpy as np
import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from clipper.styles import Tones
from clipper.tones import tone_of

NUMERIC = re.compile(r"^\$?\d[\d,.]*(k|m|b|%)?$")
SENTENCE_END = re.compile(r"[.!?…]$")
LONG_PAUSE_S = 1.6
MERGE_GAP_S = 1.5
ENUMERATION_SPAN_S = 40.0
ITEM_WORDS = 5
SENTENCE_SPAN_S = 3.0
BeatKind = Literal["hook", "punchline", "claim", "question", "reaction", "topic_change", "payoff", "context", "number",
                   "comparison", "enumeration", "app_mention", "money", "loss", "person", "place", "event", "quote",
                   "definition", "explanation", "joke", "reveal", "energy_peak"]


class BeatsError(Exception):
    pass


class BeatsConfig(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")
    number_words: tuple[str, ...]
    units: tuple[str, ...]
    enumeration_markers: tuple[str, ...]
    enumeration_announce: tuple[str, ...]
    comparison_markers: tuple[str, ...]
    app_words: tuple[str, ...]
    places: tuple[str, ...]
    claim_markers: tuple[str, ...]
    reveal_markers: tuple[str, ...]
    topic_markers: tuple[str, ...]
    laughter: tuple[str, ...]
    topic_pause_s: float = Field(gt=0)
    hook_window_s: float = Field(gt=0)
    comparison_window_s: float = Field(gt=0)
    energy_z: float = Field(gt=0)


class Beat(NamedTuple):
    kind: str
    first: int
    last: int
    start: float
    end: float
    text: str
    evidence: str
    confidence: float


def load_beats_config(path: Path) -> BeatsConfig:
    try:
        return BeatsConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError, ValidationError) as exc:
        raise BeatsError(f"règles des passages illisibles ({path}) : {exc}") from exc


def _plain(word: str) -> str:
    return re.sub(r"[^a-z0-9$%'\[\]()]", "", word.lower()).strip("'")


class _Words:
    def __init__(self, words: Sequence[dict]) -> None:
        self.words = list(words)
        self.tokens = [_plain(w["word"]) for w in self.words]

    def find(self, phrases: Sequence[str]) -> list[tuple[int, int, str]]:
        hits = []
        for phrase in phrases:
            parts = [_plain(p) for p in phrase.split()]
            for first in range(len(self.tokens) - len(parts) + 1):
                if self.tokens[first:first + len(parts)] == parts:
                    hits.append((first, first + len(parts) - 1, phrase))
        return sorted(hits)

    def text(self, first: int, last: int) -> str:
        return " ".join(w["word"].strip() for w in self.words[first:last + 1])

    def sentence(self, index: int) -> tuple[int, int]:
        """La phrase autour d'un mot, bornée à SENTENCE_SPAN_S de part et d'autre : sans ponctuation dans la
        transcription, une « phrase » couvrirait sinon tout le clip."""
        center = self.words[index]["start"]
        first = index
        while first > 0 and not SENTENCE_END.search(self.words[first - 1]["word"].strip()) and \
                center - self.words[first - 1]["start"] <= SENTENCE_SPAN_S:
            first -= 1
        last = index
        while last < len(self.words) - 1 and not SENTENCE_END.search(self.words[last]["word"].strip()) and \
                self.words[last + 1]["end"] - center <= SENTENCE_SPAN_S:
            last += 1
        return first, last

    def beat(self, kind: str, first: int, last: int, evidence: str, confidence: float) -> Beat:
        return Beat(kind, first, last, self.words[first]["start"], self.words[last]["end"], self.text(first, last),
                    evidence, confidence)


def _is_number(token: str, following: str, config: BeatsConfig) -> bool:
    if NUMERIC.match(token) and any(c.isdigit() for c in token):
        return True
    return token in config.number_words and (following in config.units or following in config.number_words)


def _numbers(words: _Words, config: BeatsConfig) -> list[Beat]:
    beats, index = [], 0
    while index < len(words.tokens):
        following = words.tokens[index + 1] if index + 1 < len(words.tokens) else ""
        if not _is_number(words.tokens[index], following, config):
            index += 1
            continue
        last = index
        while last + 1 < len(words.tokens) and (words.tokens[last + 1] in config.number_words
                                                or words.tokens[last + 1] in config.units
                                                or NUMERIC.match(words.tokens[last + 1])):
            last += 1
        span = words.tokens[index:last + 1]
        money = any(t.startswith("$") for t in span) or any(t in ("dollars", "dollar", "bucks", "grand") for t in span)
        beats.append(words.beat("number", index, last, "montant" if money else "chiffre", 0.8))
        if money:
            beats.append(words.beat("money", index, last, "montant", 0.8))
        index = last + 1
    return beats


def _tones(words: _Words, tones: Tones) -> list[Beat]:
    beats = []
    for index, word in enumerate(words.words):
        tone = tone_of(word["word"], tones)
        if tone is not None:
            kind = "money" if tone == "green" else "loss"
            beats.append(words.beat(kind, index, index, f"mot {'vert' if tone == 'green' else 'rouge'} du lexique",
                                    0.5))
    return beats


def _comparisons(numbers: Sequence[Beat], words: _Words, config: BeatsConfig) -> list[Beat]:
    beats = []
    figures = [b for b in numbers if b.kind == "number"]
    for earlier, later in zip(figures, figures[1:]):
        if later.start - earlier.start <= config.comparison_window_s:
            beats.append(words.beat("comparison", earlier.first, later.last, "deux chiffres rapprochés", 0.7))
    for first, last, phrase in words.find(config.comparison_markers):
        near = [b for b in figures if abs(b.start - words.words[first]["start"]) <= config.comparison_window_s / 2]
        if near:
            beats.append(words.beat("comparison", min(first, near[0].first), max(last, near[0].last),
                                    f"« {phrase} » près d'un chiffre", 0.7))
    return beats


def _enumerations(words: _Words, config: BeatsConfig) -> list[Beat]:
    markers = words.find(config.enumeration_markers)
    announces = words.find(config.enumeration_announce)
    if len(markers) < 2 and not announces:
        return []
    anchors = sorted([*announces, *markers])
    first = anchors[0][0]
    span_end = words.words[first]["start"] + ENUMERATION_SPAN_S
    inside = [m for m in anchors if words.words[m[0]]["start"] <= span_end]
    last = min(words.sentence(inside[-1][1])[1], len(words.words) - 1)
    items = [words.text(m[1] + 1, min(m[1] + ITEM_WORDS, len(words.words) - 1)) for m in markers
             if words.words[m[0]]["start"] <= span_end]
    evidence = f"{len(items)} marqueur(s) : " + " | ".join(items) if items else "annonce d'une liste"
    return [words.beat("enumeration", first, last, evidence, 0.8 if len(items) >= 2 else 0.5)]


def _phrases(words: _Words, phrases: Sequence[str], kind: str, evidence: str, confidence: float,
             sentence: bool = False) -> list[Beat]:
    beats = []
    for first, last, phrase in words.find(phrases):
        if sentence:
            first, last = words.sentence(first)
        beats.append(words.beat(kind, first, last, f"{evidence} « {phrase} »", confidence))
    return beats


def _proper_nouns(words: _Words, config: BeatsConfig) -> list[Beat]:
    beats, index = [], 0
    places = {p for p in config.places}
    while index < len(words.words):
        raw = words.words[index]["word"].strip().strip(".,!?\"'")
        starts_sentence = index == 0 or bool(SENTENCE_END.search(words.words[index - 1]["word"].strip()))
        if len(raw) < 2 or not raw[0].isupper() or raw in ("I", "I'm", "I've", "I'll", "I'd") or starts_sentence:
            index += 1
            continue
        last = index
        while last + 1 < len(words.words) and words.words[last + 1]["word"].strip()[:1].isupper():
            last += 1
        name = words.text(index, last).strip(".,!?")
        kind = "place" if name.lower() in places else "event" if name.isupper() else "person"
        beats.append(words.beat(kind, index, last, f"nom propre « {name} »", 0.5))
        index = last + 1
    return beats


def _questions(words: _Words) -> list[Beat]:
    beats = []
    for index, word in enumerate(words.words):
        if word["word"].strip().endswith("?"):
            first, last = words.sentence(index)
            beats.append(words.beat("question", first, last, "phrase interrogative", 0.6))
    return beats


def _topic_changes(words: _Words, config: BeatsConfig) -> list[Beat]:
    beats = []
    for index in range(1, len(words.words)):
        pause = words.words[index]["start"] - words.words[index - 1]["end"]
        marker = words.tokens[index] in config.topic_markers
        if (pause >= config.topic_pause_s and marker) or pause >= LONG_PAUSE_S:
            evidence = f"pause de {pause:.1f} s" + (f" puis « {words.tokens[index]} »" if marker else "")
            beats.append(words.beat("topic_change", index, min(index + 3, len(words.words) - 1), evidence,
                                    0.6 if marker else 0.4))
    return beats


def _hook(words: _Words, config: BeatsConfig) -> list[Beat]:
    inside = [i for i, w in enumerate(words.words) if w["start"] < config.hook_window_s]
    if not inside:
        return []
    last = min(words.sentence(inside[0])[1], inside[-1])
    return [words.beat("hook", inside[0], last, f"premières {config.hook_window_s:g} s", 0.5)]


def _spans(words: _Words, spans: Sequence[tuple[float, float]], kind: str, evidence: str) -> list[Beat]:
    beats = []
    for start, end in spans:
        inside = [i for i, w in enumerate(words.words) if w["end"] > start and w["start"] < end]
        if inside:
            beats.append(words.beat(kind, inside[0], inside[-1], evidence, 0.7))
    return beats


def energy_peaks(levels_db: Sequence[float], words: Sequence[dict], z: float) -> list[tuple[float, float]]:
    """Mots nettement plus forts que la moyenne du clip (écart réduit au-dessus de `z`), fusionnés s'ils se suivent."""
    values = np.asarray(levels_db, dtype=float)
    finite = values[np.isfinite(values)]
    if len(finite) < 4 or float(finite.std()) == 0:
        return []
    scores = (values - finite.mean()) / finite.std()
    spans: list[list[float]] = []
    for word, score in zip(words, scores):
        if math.isfinite(score) and score > z:
            if spans and word["start"] - spans[-1][1] <= 0.3:
                spans[-1][1] = word["end"]
            else:
                spans.append([word["start"], word["end"]])
    return [(a, b) for a, b in spans]


def _merged(beats: Sequence[Beat], words: _Words) -> list[Beat]:
    """Fusionne les passages de même nature qui se suivent de près (argent, perte, appli, affirmation, énergie) et
    retire les doublons exacts."""
    ordered = sorted(beats, key=lambda b: (b.kind, b.start))
    merged: list[Beat] = []
    for beat in ordered:
        previous = merged[-1] if merged else None
        if previous and previous.kind == beat.kind and beat.start - previous.end <= MERGE_GAP_S \
                and beat.kind in ("money", "loss", "app_mention", "claim", "energy_peak"):
            last = max(previous.last, beat.last)
            merged[-1] = previous._replace(last=last, end=max(previous.end, beat.end),
                                           text=words.text(previous.first, last),
                                           confidence=max(previous.confidence, beat.confidence))
            continue
        if previous and previous.kind == beat.kind and (previous.first, previous.last) == (beat.first, beat.last):
            continue
        merged.append(beat)
    return sorted(merged, key=lambda b: (b.start, b.kind))


def detect_beats(words: Sequence[dict], config: BeatsConfig, tones: Tones,
                 humor_spans: Sequence[tuple[float, float]] = (),
                 energy: Sequence[tuple[float, float]] = ()) -> list[Beat]:
    """Tous les passages candidats d'un clip, dans l'ordre, temps du clip brut."""
    if not words:
        return []
    clip = _Words(words)
    numbers = _numbers(clip, config)
    beats = [*_hook(clip, config), *numbers, *_tones(clip, tones), *_comparisons(numbers, clip, config),
             *_enumerations(clip, config), *_phrases(clip, config.app_words, "app_mention", "mot", 0.6),
             *_proper_nouns(clip, config), *_questions(clip), *_topic_changes(clip, config),
             *_phrases(clip, config.claim_markers, "claim", "marqueur", 0.5, sentence=True),
             *_phrases(clip, config.reveal_markers, "reveal", "marqueur", 0.5, sentence=True),
             *_phrases(clip, config.laughter, "reaction", "rire", 0.6),
             *_spans(clip, humor_spans, "joke", "moment drôle repéré par les agents"),
             *_spans(clip, energy, "energy_peak", "voix plus forte")]
    places = clip.find(config.places)
    beats += [clip.beat("place", first, last, f"lieu « {phrase} »", 0.6) for first, last, phrase in places]
    return _merged(beats, clip)
