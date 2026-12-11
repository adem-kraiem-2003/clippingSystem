from pathlib import Path

import pytest

from clipper.config import load_settings
from clipper.poi import build_candidates, expand_context, merge_pois, seed_pois

REPO = Path(__file__).resolve().parents[1]
DURATION, WINDOW = 600.0, 10.0
FILLER = "we keep talking about the game and the plan for today"
BUSINESS = "credit is everything, fix your credit before funding the business"
LAUGH = "haha no way bro, haha I'm dead"


@pytest.fixture(scope="module")
def config():
    return load_settings(REPO / "config").pipeline.agents


def segments(special: dict[float, str] | None = None) -> list[dict]:
    special = special or {}
    return [{"start": t, "end": t + 4.5, "text": special.get(t, FILLER)} for t in range(0, int(DURATION), 5)]


def document(energy_peak: int | None = 50, zone: tuple[int, int] | None = (30, 31)) -> dict:
    windows = [{"start": i * WINDOW, "end": (i + 1) * WINDOW, "heat": 0.95 if zone and zone[0] <= i <= zone[1] else 0.2,
                "replay": None, "mentions": None, "energy_db": -10.0 if i == energy_peak else -30.0 - (i % 3),
                "words": 20, "chat": None} for i in range(int(DURATION / WINDOW))]
    zones = [{"rank": 1, "start": zone[0] * WINDOW, "end": (zone[1] + 1) * WINDOW, "windows": list(zone), "heat": 0.95}
             ] if zone else []
    return {"window_s": WINDOW, "duration_s": DURATION, "windows": windows, "hot_zones": zones,
            "sources": {"replay": False, "comments": None, "energy": True, "chat": False}}


def test_a_business_passage_becomes_a_poi_without_any_audience_or_hot_zone(config) -> None:
    seeds = seed_pois(document(energy_peak=None, zone=None), segments({100: BUSINESS, 105: BUSINESS}), config.poi)

    business = [s for s in seeds if "business_marker" in s.categories]
    assert [(s.start, s.end) for s in business] == [(100.0, 110.0)]
    assert "credit" in business[0].triggers[0].detail


def test_hot_zones_audio_peaks_and_keywords_each_seed_pois(config) -> None:
    seeds = seed_pois(document(), segments({450: LAUGH}), config.poi)

    kinds = {c for s in seeds for c in s.categories}
    assert {"hot_zone", "audio", "humor_marker"} <= kinds
    assert "audience" not in kinds


def test_nearby_pois_merge_and_distant_ones_stay_apart(config) -> None:
    seeds = seed_pois(document(energy_peak=32), segments({450: LAUGH}), config.poi)

    pois = merge_pois(seeds, gap_s=20, max_span_s=90, max_pois=60)

    first = next(p for p in pois if p.start == 300.0)
    assert {"hot_zone", "audio"} <= set(first.categories) and first.end == 330.0
    assert any(p.start == 450.0 for p in pois)
    assert [p.poi_id for p in pois] == [f"poi_{i:04d}" for i in range(1, len(pois) + 1)]


def test_the_context_keeps_whole_sentences_before_and_after_the_focus(config) -> None:
    window = expand_context(302.0, 322.0, segments(), DURATION, config.context)

    assert window.start == 240.0 and window.end == 344.5
    assert window.truncated_s == 0


def test_an_over_budget_context_is_trimmed_from_the_far_edges_and_flagged_never_inside_the_focus(config) -> None:
    tight = config.context.model_copy(update={"max_context_tokens": 200})

    window = expand_context(300.0, 320.0, segments(), DURATION, tight)

    assert window.truncated_s > 0
    assert window.start <= 300.0 and window.end >= 320.0
    assert all(line in window.lines for line in segments() if line["end"] > 300 and line["start"] < 320)


def test_silence_before_the_focus_is_not_reported_as_truncation(config) -> None:
    speech = [s for s in segments() if s["start"] >= 290]

    window = expand_context(300.0, 320.0, speech, DURATION, config.context)

    assert window.truncated_s == 0 and window.start == 290.0


def test_candidates_carry_signals_gating_and_skip_wordless_pois_with_a_reason(config) -> None:
    speech = [s for s in segments({100: BUSINESS, 105: BUSINESS}) if not 425 <= s["start"] < 560]

    candidate_set = build_candidates(document(energy_peak=50), speech, config)

    business = next(c for c in candidate_set.candidates if c.focus_start == 100.0)
    assert business.agents == ("business",) and business.signals.audience_score is None
    zone = next(c for c in candidate_set.candidates if "hot_zone" in c.categories)
    assert zone.signals.hot_zone_score == 0.95 and "humor" in zone.agents
    assert any("mots seulement" in s.reason for s in candidate_set.skipped)
