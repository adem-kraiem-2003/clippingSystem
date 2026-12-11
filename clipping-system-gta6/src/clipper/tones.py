"""Couleur d'un mot à l'écran : vert pour ce qui gagne (argent, réussite), rouge pour ce qui perd (échec, danger)."""
import re
from typing import Literal

from clipper.styles import ToneStyle, Tones

Tone = Literal["green", "red"]
TRIMMED = " .,;:!?\"“”()[]*"


def _plain(text: str) -> str:
    return text.lower().strip(TRIMMED).removesuffix("'s")


def _matches(style: ToneStyle, word: str) -> bool:
    return word in style.words or any(re.fullmatch(pattern, word) for pattern in style.patterns)


def tone_of(text: str, tones: Tones) -> Tone | None:
    """Le ton d'un mot d'après le lexique de `config/styles.yaml` ; None pour un mot neutre (rouge l'emporte)."""
    word = _plain(text)
    if not word:
        return None
    if _matches(tones.red, word):
        return "red"
    return "green" if _matches(tones.green, word) else None
