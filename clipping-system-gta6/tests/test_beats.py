from pathlib import Path

import numpy as np
import pytest

from clipper.beats import BeatsError, detect_beats, energy_peaks, load_beats_config
from clipper.beats_project import beats_markdown, humor_spans, suggestions, word_levels
from clipper.jsonio import write_json_atomic
from clipper.motion_catalog import load_catalog
from clipper.styles import load_styles
from tests.test_motion_catalog import CATALOG, REPO

CONFIG = load_beats_config(REPO / "config" / "beats.yaml")
TONES = load_styles(REPO / "config" / "styles.yaml").tones


def words_of(text: str, start: float = 0.0, step: float = 0.4, pauses: dict[int, float] | None = None) -> list[dict]:
    words, t = [], start
    for index, word in enumerate(text.split()):
        t += (pauses or {}).get(index, 0.0)
        words.append({"id": f"w_{index + 1:06d}", "word": word, "start": round(t, 2), "end": round(t + 0.3, 2)})
        t += step
    return words


def kinds(beats) -> list[str]:
    return [b.kind for b in beats]


def test_amounts_become_number_and_money_beats_and_two_close_figures_a_comparison() -> None:
    beats = detect_beats(words_of("I went from $500 to $9,700 in 72 hours"), CONFIG, TONES)

    numbers = [b for b in beats if b.kind == "number"]
    assert [b.text for b in numbers] == ["$500", "$9,700", "72 hours"]
    assert [b.text for b in beats if b.kind == "money"] == ["$500 to $9,700"]
    assert any(b.kind == "comparison" and b.text.startswith("$500") for b in beats)


def test_number_words_need_a_unit_so_one_of_them_is_not_a_figure() -> None:
    beats = detect_beats(words_of("one of them said seven minutes away"), CONFIG, TONES)

    assert [b.text for b in beats if b.kind == "number"] == ["seven minutes"]


def test_two_markers_make_an_enumeration_with_its_items() -> None:
    text = "first you plan the trip. second you book the hotel. then you go"
    [beat] = [b for b in detect_beats(words_of(text), CONFIG, TONES) if b.kind == "enumeration"]

    assert beat.text.startswith("first") and beat.text.endswith("hotel.")
    assert "you plan the trip." in beat.evidence and beat.confidence == 0.8


def test_apps_questions_claims_and_proper_nouns_are_found() -> None:
    beats = detect_beats(words_of("I posted it on YouTube. Do you know Juvon? I promise you it works. "
                                  "We landed in Puerto Rico"), CONFIG, TONES)

    found = set(kinds(beats))
    assert {"app_mention", "question", "claim", "person", "place", "hook"} <= found
    assert any(b.kind == "person" and "Juvon" in b.text for b in beats)
    assert any(b.kind == "place" and b.text == "Puerto Rico" for b in beats)


def test_without_punctuation_a_claim_stays_around_its_marker() -> None:
    text = " ".join(["word"] * 30 + ["i", "promise", "it", "works"] + ["word"] * 30)

    [claim] = [b for b in detect_beats(words_of(text), CONFIG, TONES) if b.kind == "claim"]

    assert claim.end - claim.start <= 6.5 and "promise" in claim.text


def test_a_long_pause_followed_by_a_marker_is_a_topic_change() -> None:
    beats = detect_beats(words_of("that was it so anyway the next day", pauses={3: 1.2}), CONFIG, TONES)

    [change] = [b for b in beats if b.kind == "topic_change"]
    assert change.text.startswith("so") and "pause de 1.3 s" in change.evidence


def test_money_and_loss_words_follow_the_tones_lexicon_and_merge_when_close() -> None:
    beats = detect_beats(words_of("I was broke and lost everything"), CONFIG, TONES)

    [loss] = [b for b in beats if b.kind == "loss"]
    assert loss.text == "broke and lost"


def test_energy_peaks_stand_out_from_the_clip_mean() -> None:
    words = words_of("a b c d e f g h")

    peaks = energy_peaks([-30, -31, -29, -30, -12, -30, -31, -30], words, 1.6)

    assert peaks == [(words[4]["start"], words[4]["end"])]
    assert energy_peaks([-30, -30, -30, -30], words[:4], 1.6) == []


def test_word_levels_measure_each_word_and_silence_is_very_low() -> None:
    rate = 1000
    samples = np.concatenate([np.zeros(500), 0.5 * np.ones(500)])
    words = [{"start": 0.0, "end": 0.4}, {"start": 0.6, "end": 0.9}]

    quiet, loud = word_levels(samples, words, rate)

    assert quiet == -120.0 and loud == pytest.approx(20 * np.log10(0.5), abs=0.01)


def test_agent_humor_events_are_mapped_into_clip_time_and_read_only(tmp_path: Path) -> None:
    events = {"humor_events": [
        {"is_humorous": True, "structure": {"setup_start": 100.0, "payoff_start": 104.0, "payoff_end": 105.0,
                                            "reaction_end": 106.5}},
        {"is_humorous": False, "structure": {"payoff_start": 101.0, "payoff_end": 102.0}},
        {"is_humorous": True, "structure": {"payoff_start": 300.0, "payoff_end": 301.0}}]}
    (tmp_path / "agents").mkdir()
    write_json_atomic(tmp_path / "agents" / "candidate_map.json", events)

    assert humor_spans(tmp_path, 100.0, 130.0) == [(4.0, 6.5)]
    assert humor_spans(tmp_path / "nowhere", 0, 10) == []


def test_each_beat_lists_motions_of_the_catalog_that_fit_it_available_first() -> None:
    catalog = load_catalog(CATALOG)
    [number] = [b for b in detect_beats(words_of("we made $9,700"), CONFIG, TONES) if b.kind == "number"]

    proposed = suggestions(number, catalog)

    assert proposed and all("number" in catalog.motions[m].good_for for m in proposed)
    # utilisable d'abord : disponible ou vérifiée ; une motion jamais branchée (« planned ») arrive en dernier.
    assert catalog.motions[proposed[0]].status in ("available", "verified") or all(
        catalog.motions[m].status == "planned" for m in proposed)
    assert "| number |" in beats_markdown("clip_001", [number], catalog)


def test_an_unreadable_rule_file_is_a_user_error(tmp_path: Path) -> None:
    path = tmp_path / "beats.yaml"
    path.write_text("units: [x]\n", encoding="utf-8")

    with pytest.raises(BeatsError, match="règles des passages"):
        load_beats_config(path)
