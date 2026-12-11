from pathlib import Path

import pytest

from clipper.captions import CaptionWord, apply_case, caption_words, chunk_captions
from clipper.config import CaptionTimingConfig
from clipper.styles import load_styles
from clipper.timeline import MappedWord

STYLES = load_styles(Path(__file__).resolve().parents[1] / "config" / "styles.yaml")
TIMING = CaptionTimingConfig(min_event_s=0.35, max_gap_fill_s=0.6, pause_break_s=0.4, hold_s=0.2)


def mapped(index: int, text: str, start: float, end: float, kind: str = "main") -> MappedWord:
    return MappedWord(f"w_{index:06d}", text, start, end, kind)


def cw(text: str, start: float, end: float, emphasized: bool = False, kind: str = "main") -> CaptionWord:
    return CaptionWord(f"w_{int(start * 100):06d}", text, start, end, emphasized, kind)


def test_caption_words_apply_corrections_hide_spans_and_mark_emphasis() -> None:
    words = [mapped(1, "Speed", 0.0, 0.3), mapped(2, "said", 0.3, 0.6), mapped(3, "lmao", 0.6, 0.9)]

    result = caption_words(words, corrections={"w_000001": "SPEED"}, hidden={"w_000003"}, emphasis={"w_000002"})

    assert [(w.text, w.emphasized) for w in result] == [("SPEED", False), ("said", True)]


def test_caption_words_glue_split_contractions_back_together() -> None:
    words = [mapped(1, "y", 0.0, 0.1), mapped(2, "'all", 0.1, 0.3), mapped(3, "don", 0.4, 0.5),
             mapped(4, "'t", 0.5, 0.6), mapped(5, "know", 0.6, 0.9)]

    result = caption_words(words, corrections={}, hidden=set(), emphasis=set())

    assert [w.text for w in result] == ["y'all", "don't", "know"]
    assert (result[0].start, result[0].end) == (0.0, 0.3)


def test_chunks_respect_max_words_max_chars_and_sentence_ends() -> None:
    preset = STYLES.caption_presets["bold_highlight"]
    words = [cw("This", 0.0, 0.2), cw("discovery", 0.2, 0.6), cw("changed", 0.6, 0.9), cw("everything.", 0.9, 1.4),
             cw("Then", 1.5, 1.7), cw("we", 1.7, 1.8), cw("left", 1.8, 2.1)]

    events = chunk_captions(words, preset, TIMING)

    texts = [" ".join(w.text for w in e.words) for e in events]
    assert texts == ["This discovery", "changed", "everything.", "Then we left"]
    assert all(len(t) <= preset.max_chars for t in texts)


def test_chunks_break_on_pauses_and_between_teaser_and_clip() -> None:
    preset = STYLES.caption_presets["karaoke"]
    words = [cw("go", 0.0, 0.2, kind="teaser"), cw("up", 0.2, 0.4, kind="teaser"), cw("so", 0.4, 0.6),
             cw("we", 0.6, 0.8), cw("wait", 1.6, 1.9)]

    events = chunk_captions(words, preset, TIMING)

    assert [" ".join(w.text for w in e.words) for e in events] == ["go up", "so we", "wait"]


def test_chunk_timing_holds_after_the_last_word_without_ever_delaying_the_next_caption() -> None:
    preset = STYLES.caption_presets["karaoke"]
    words = [cw("Hi.", 0.0, 0.1), cw("Next", 0.3, 0.6), cw("one.", 0.6, 0.8), cw("Late.", 3.0, 3.2)]

    events = chunk_captions(words, preset, TIMING)

    assert events[0].end == pytest.approx(0.3)
    assert events[1].start == pytest.approx(0.3) and events[1].end == pytest.approx(0.8 + TIMING.hold_s)
    assert events[2].end - events[2].start >= TIMING.min_event_s


def test_apply_case_uppercases_only_when_asked() -> None:
    assert apply_case("Hello there", "upper") == "HELLO THERE"
    assert apply_case("Hello there", "sentence") == "Hello there"


def test_a_hyphenated_suffix_is_glued_back_to_its_word() -> None:
    words = [mapped(1, "warm", 0.0, 0.3), mapped(2, "-ups", 0.3, 0.6)]

    assert [w.text for w in caption_words(words, corrections={}, hidden=set(), emphasis=set())] == ["warm-ups"]


def test_dynamic_presets_show_words_without_surrounding_punctuation_but_keep_question_marks() -> None:
    from clipper.captions import display_text

    bold, clean = STYLES.caption_presets["bold_highlight"], STYLES.caption_presets["clean"]

    assert display_text("Bro,", bold) == "BRO"
    assert display_text("(really?)", bold) == "REALLY?"
    assert display_text("J.", bold) == "J"
    assert display_text("Bro,", clean) == "Bro,"
