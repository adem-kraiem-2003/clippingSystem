"""Indices de réaction du streamer, sans modèle : voix plus forte que d'habitude et marqueurs (« no way », « bro »).

Mesuré sur les mots Whisper (horodatages) et le son du projet ; le niveau de chaque mot est comparé au niveau
habituel de la voix (médiane glissante des 300 mots précédents). Un indice n'est qu'une piste pour l'agent `reaction`.
"""
from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from clipper.chat_features import lexicon_regex
from clipper.gta_config import ReactionConfig
from clipper.gta_moment_intelligence.windows import rolling_median
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import load_project, save_project, with_stage
from clipper.signals import _read_wav
from clipper.transcribe import AUDIO_FILE

CUES_FILE = "reaction_cues.json"
WORD_HISTORY = 300
MARKER_MIN_Z = 2.0
DB_FLOOR = 1.0


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ReactionCue(_Strict):
    cue_id: Annotated[str, Field(pattern=r"^rc_\d{4}$")]
    start: float = Field(ge=0)
    end: float = Field(ge=0)
    peak: float = Field(ge=0)
    markers: tuple[str, ...]
    loud_words: int = Field(ge=0)
    energy_z: float
    words_per_s: float = Field(ge=0)
    first_word: Annotated[str, Field(pattern=r"^w_\d{6}$")]
    last_word: Annotated[str, Field(pattern=r"^w_\d{6}$")]


class ReactionCues(_Strict):
    schema_version: Literal[1] = 1
    available: bool
    reason: str | None = None
    cues: tuple[ReactionCue, ...] = ()


def word_levels(words: Sequence[dict], samples: np.ndarray, rate: int) -> np.ndarray:
    audio = samples.astype(np.float64) / 32768.0
    levels = []
    for word in words:
        chunk = audio[int(word["start"] * rate):max(int(word["end"] * rate), int(word["start"] * rate) + 1)]
        rms = float(np.sqrt(np.mean(chunk ** 2))) if len(chunk) else 0.0
        levels.append(20 * np.log10(max(rms, 1e-5)))
    return np.asarray(levels)


def find_cues(words: Sequence[dict], levels: np.ndarray, config: ReactionConfig) -> list[ReactionCue]:
    if not words:
        return []
    median, mad = rolling_median(levels, WORD_HISTORY)
    z = (levels - median) / np.maximum(1.4826 * mad, DB_FLOOR)
    markers = lexicon_regex(config.markers)
    groups: dict[int, list[int]] = {}
    for index, word in enumerate(words):
        groups.setdefault(int(word["start"] // config.window_s), []).append(index)
    hot = []
    for key in sorted(groups):
        indices = groups[key]
        spans, parts, cursor = [], [], 0
        for i in indices:
            token = words[i]["word"].strip()
            spans.append((cursor, cursor + len(token), i))
            parts.append(token)
            cursor += len(token) + 1
        text = " ".join(parts)
        found = set()
        for match in markers.finditer(text):
            # Un marqueur ne compte que si ses propres mots sont dits plus fort que d'habitude.
            inside = [i for a, b, i in spans if a < match.end() and b > match.start()]
            if inside and float(z[inside].max()) >= MARKER_MIN_Z:
                found.add(match.group(0).lower())
        loud = int((z[indices] >= config.energy_z).sum())
        if loud >= config.min_loud_words or found:
            hot.append((key, indices, sorted(found), loud))
    merged: list[list] = []
    for key, indices, found, loud in hot:
        if merged and merged[-1][0] == key - 1:
            merged[-1] = [key, merged[-1][1] + indices, sorted(set(merged[-1][2]) | set(found)), merged[-1][3] + loud]
        else:
            merged.append([key, indices, found, loud])
    cues = []
    for _, indices, found, loud in merged:
        first, last = words[indices[0]], words[indices[-1]]
        peak = indices[int(np.argmax(z[indices]))]
        span = max(last["end"] - first["start"], 1e-3)
        cues.append(ReactionCue(cue_id=f"rc_{len(cues) + 1:04d}", start=round(first["start"], 3),
                                end=round(last["end"], 3), peak=round(words[peak]["start"], 3), markers=tuple(found),
                                loud_words=loud, energy_z=round(float(z[indices].max()), 2),
                                words_per_s=round(len(indices) / span, 2), first_word=first["id"],
                                last_word=last["id"]))
    return cues


def compute_reaction_cues(project_dir: Path, config: ReactionConfig) -> ReactionCues:
    project = load_project(project_dir)
    words_path = project_dir / "transcript" / "words.json"
    wav = project_dir / "transcript" / AUDIO_FILE
    if not words_path.is_file() or not wav.is_file():
        result = ReactionCues(available=False, reason="transcription ou son absents (`clipper transcribe`)")
    else:
        words = read_json(words_path)
        samples, rate = _read_wav(wav)
        result = ReactionCues(available=True, cues=tuple(find_cues(words, word_levels(words, samples, rate), config)))
    (project_dir / "signals").mkdir(exist_ok=True)
    write_json_atomic(project_dir / "signals" / CUES_FILE, result.model_dump(mode="json"))
    save_project(project_dir, with_stage(project, "reaction_cues", {"available": result.available,
                                                                   "cues": len(result.cues)}))
    return result
