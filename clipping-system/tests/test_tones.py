from pathlib import Path

import pytest

from clipper.styles import load_styles
from clipper.tones import tone_of

TONES = load_styles(Path(__file__).resolve().parents[1] / "config" / "styles.yaml").tones


@pytest.mark.parametrize("word, tone", [
    ("MILLIONAIRE", "green"), ("Money,", "green"), ("$10,000.", "green"), ("$9.7k", "green"), ("10k", "green"),
    ("lost", "red"), ("Broke!", "red"), ("undrinkable", "red"), ("failed", "red"),
    ("the", None), ("16", None), ("Dominican", None), ("fool's", None), ("", None), ("...", None),
])
def test_the_lexicon_colours_gain_words_green_and_loss_words_red(word: str, tone: str | None) -> None:
    assert tone_of(word, TONES) == tone


def test_a_possessive_keeps_the_tone_of_its_word() -> None:
    assert tone_of("money's", TONES) == "green"


def test_red_wins_when_a_word_is_in_both_lists() -> None:
    both = TONES.model_copy(update={"green": TONES.green.model_copy(update={"words": (*TONES.green.words, "lost")})})

    assert tone_of("lost", both) == "red"
