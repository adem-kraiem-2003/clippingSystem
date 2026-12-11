import pytest

from clipper.config import PlanConfig, TimelineConfig
from clipper.edit_schema import EditPlan
from clipper.timeline import (
    TimelineError,
    build_timeline,
    frame_time,
    map_source_time,
    map_words,
    output_frame_sources,
    silence_between,
    source_time,
)
from tests.edit_fixtures import CLIP_DURATION, GAPS, WORDS, base_plan

PLAN = PlanConfig(min_words=3, target_min_s=20, target_max_s=60, snap_window_s=1.0, pre_roll_s=0.15,
                  post_roll_s=0.25, fallback_margin_s=0.15)
LIMITS = TimelineConfig(join_fade_ms=6, warn_cut_fraction=0.2, max_cut_fraction=0.4, teaser_max_s=3.5,
                        min_output_s=4, max_output_s=180)
FPS = 30
WORDS_BY_ID = {w["id"]: w for w in WORDS}


def q(seconds: float) -> float:
    return frame_time(seconds, FPS)


def timeline_for(**changes):
    return build_timeline(EditPlan.model_validate(base_plan(**changes)), WORDS, GAPS, CLIP_DURATION, FPS, PLAN,
                          LIMITS)


def spans(timeline) -> list[tuple[str, float, float]]:
    return [(s.kind, round(s.src_start, 4), round(s.src_end, 4)) for s in timeline.segments]


def test_source_time_reads_word_starts_word_ends_and_clip_times() -> None:
    assert source_time("w_000003", WORDS_BY_ID, CLIP_DURATION) == 0.75
    assert source_time("w_000003:end", WORDS_BY_ID, CLIP_DURATION) == 1.10
    assert source_time("t=4.5", WORDS_BY_ID, CLIP_DURATION) == 4.5
    with pytest.raises(TimelineError, match="w_000099"):
        source_time("w_000099", WORDS_BY_ID, CLIP_DURATION)
    with pytest.raises(TimelineError, match="t=30"):
        source_time("t=30", WORDS_BY_ID, CLIP_DURATION)


def test_silence_between_returns_the_measured_pause_between_two_words() -> None:
    assert silence_between(WORDS[4], WORDS[5], GAPS) == (1.95, 2.85)
    assert silence_between(WORDS[0], WORDS[1], GAPS) is None


def test_structure_trims_the_clip_inside_the_measured_silences() -> None:
    timeline, warnings = timeline_for(cuts=[])

    assert spans(timeline) == [("main", round(q(0.13), 4), round(q(9.75), 4))]
    assert timeline.duration == pytest.approx(q(9.75) - q(0.13))
    assert warnings == []


def test_a_word_cut_removes_the_words_from_the_middle_of_one_silence_to_the_middle_of_the_next() -> None:
    timeline, _ = timeline_for()

    assert spans(timeline) == [("main", round(q(0.13), 4), 2.4), ("main", 3.8, round(q(9.75), 4))]
    assert timeline.removals[0].method == "silence"
    assert timeline.segments[1].out_start == pytest.approx(2.4 - q(0.13))


def test_a_pause_cut_keeps_the_requested_silence_split_on_both_sides() -> None:
    cuts = [{"type": "pause", "after": "w_000013", "keep_s": 0.3, "reason": "blanc", "transition": "punch_in"}]

    timeline, _ = timeline_for(cuts=cuts)

    removal = timeline.removals[0]
    assert (removal.start, removal.end) == (q(6.85), q(7.80))
    assert timeline.segments[1].transition == "punch_in"


def test_the_pause_rule_tightens_long_pauses_but_keeps_the_ones_listed() -> None:
    pauses = {"tighten_over_s": 0.8, "keep_s": 0.3, "keep_after": ["w_000013"], "reason": "rythme"}

    timeline, _ = timeline_for(pauses=pauses)

    assert [(r.start, r.end) for r in timeline.removals] == [(q(2.10), q(4.20))]


def test_a_cut_inside_the_protected_payoff_is_refused() -> None:
    cuts = [{"type": "words", "start": "w_000015", "end": "w_000015", "reason": "r", "transition": "cut"}]

    with pytest.raises(TimelineError, match="protég"):
        timeline_for(cuts=cuts)


def test_cutting_the_first_kept_word_must_go_through_structure_start() -> None:
    cuts = [{"type": "words", "start": "w_000001", "end": "w_000002", "reason": "r", "transition": "cut"}]

    with pytest.raises(TimelineError, match="structure.start"):
        timeline_for(cuts=cuts)


def test_removing_too_much_of_the_clip_is_refused() -> None:
    cuts = [{"type": "words", "start": "w_000002", "end": "w_000013", "reason": "r", "transition": "cut"}]

    with pytest.raises(TimelineError, match="40 %"):
        timeline_for(cuts=cuts)


def test_a_teaser_replays_a_later_moment_first_then_the_clip_starts() -> None:
    structure = {**base_plan()["structure"],
                 "teaser": {"start": "w_000014", "end": "w_000016:end", "transition": "flash", "reason": "chute"}}

    timeline, _ = timeline_for(structure=structure)

    assert spans(timeline)[0] == ("teaser", 7.8, round(q(9.75), 4))
    assert timeline.segments[1].kind == "main" and timeline.segments[1].transition == "flash"
    assert timeline.segments[1].out_start == pytest.approx(q(9.75) - 7.8)


def test_a_teaser_longer_than_the_limit_is_refused() -> None:
    structure = {**base_plan()["structure"],
                 "teaser": {"start": "w_000007", "end": "w_000016:end", "transition": "cut", "reason": "r"}}

    with pytest.raises(TimelineError, match="teaser"):
        timeline_for(structure=structure, cuts=[])


def test_a_freeze_ending_holds_the_last_frame() -> None:
    structure = {**base_plan()["structure"], "ending": {"type": "freeze", "duration_s": 1.0}}

    timeline, _ = timeline_for(structure=structure)

    last = timeline.segments[-1]
    assert last.kind == "freeze"
    assert last.out_end - last.out_start == pytest.approx(1.0)
    assert last.src_end == timeline.segments[-2].src_end


def test_a_clip_time_end_after_the_last_word_is_kept_as_requested() -> None:
    structure = {**base_plan()["structure"], "end": "t=11.5"}

    timeline, _ = timeline_for(structure=structure, cuts=[])

    assert timeline.segments[-1].src_end == pytest.approx(11.5)


def test_an_output_shorter_than_the_minimum_is_refused() -> None:
    structure = {**base_plan()["structure"], "start": "w_000014"}

    with pytest.raises(TimelineError, match="court"):
        timeline_for(structure=structure, cuts=[], zooms=[], sfx=[])


def test_words_are_mapped_to_output_times_and_cut_words_disappear() -> None:
    timeline, _ = timeline_for()

    mapped = {m.id: m for m in map_words(WORDS, timeline)}

    assert "w_000006" not in mapped
    assert mapped["w_000007"].start == pytest.approx(2.4 - q(0.13) + 0.6)
    assert map_source_time(3.0, timeline) is None
    assert map_source_time(5.0, timeline) == pytest.approx(2.4 - q(0.13) + 1.2)


def test_every_output_frame_knows_its_segment_and_source_time() -> None:
    timeline, _ = timeline_for()

    segment, source = output_frame_sources(timeline)

    assert len(segment) == round(timeline.duration * FPS)
    assert (segment[0], source[0]) == (0, pytest.approx(q(0.13)))
    boundary = round(timeline.segments[1].out_start * FPS)
    assert (segment[boundary], source[boundary]) == (1, pytest.approx(3.8))
    assert source[boundary - 1] < 2.4


def test_freeze_frames_all_point_at_the_last_source_frame() -> None:
    structure = {**base_plan()["structure"], "ending": {"type": "freeze", "duration_s": 1.0}}
    timeline, _ = timeline_for(structure=structure)

    segment, source = output_frame_sources(timeline)

    frozen = source[segment == len(timeline.segments) - 1]
    assert len(frozen) == FPS and len(set(frozen.round(6))) == 1


def test_silence_between_finds_a_pause_that_whisper_folded_into_the_previous_word() -> None:
    stretched = {"id": "w_000001", "word": "with", "start": 1.35, "end": 2.33}
    following = {"id": "w_000002", "word": "balloons", "start": 2.33, "end": 2.71}

    assert silence_between(stretched, following, [(1.56, 2.20)]) == (1.56, 2.20)


def test_removing_a_large_part_of_the_clip_warns_before_the_hard_limit() -> None:
    cuts = [{"type": "words", "start": "w_000007", "end": "w_000012", "reason": "r", "transition": "cut"}]

    _, warnings = timeline_for(cuts=cuts)

    assert any("bornes" in w for w in warnings)


def test_tightening_the_silence_around_a_teaser_does_not_count_as_cutting_it() -> None:
    structure = {**base_plan()["structure"],
                 "teaser": {"start": "w_000014", "end": "w_000016:end", "transition": "cut", "reason": "r"}}
    pauses = {"tighten_over_s": 0.8, "keep_s": 0.2, "keep_after": [], "reason": "rythme"}

    timeline, _ = timeline_for(structure=structure, pauses=pauses)

    assert timeline.segments[0].kind == "teaser"


def test_a_payoff_whose_first_word_starts_early_in_a_silence_is_not_touched_by_cutting_that_silence() -> None:
    words = [{**w, "start": 7.3} if w["id"] == "w_000014" else w for w in WORDS]
    cuts = [{"type": "words", "start": "w_000013", "end": "w_000013", "reason": "r", "transition": "cut"}]

    timeline, _ = build_timeline(EditPlan.model_validate(base_plan(cuts=cuts)), words, GAPS, CLIP_DURATION, FPS,
                                 PLAN, LIMITS)

    assert all(r.end <= 8.0 for r in timeline.removals)


def test_a_fade_out_ending_is_added_after_the_content_instead_of_eating_it() -> None:
    cut_ending, _ = timeline_for()
    structure = {**base_plan()["structure"], "ending": {"type": "fade_out", "duration_s": 1.0}}

    faded, _ = timeline_for(structure=structure)

    assert faded.duration == pytest.approx(cut_ending.duration + 1.0)
    assert faded.segments[-1].kind == "freeze"


def test_a_word_stretched_over_a_tightened_silence_is_mapped_on_its_voiced_part() -> None:
    pauses = {"tighten_over_s": 0.5, "keep_s": 0.2, "keep_after": [], "reason": "rythme"}
    stretched = [{**w, "start": 6.3, "end": 7.4} if w["id"] == "w_000013" else w for w in WORDS]
    timeline, _ = build_timeline(EditPlan.model_validate(base_plan(pauses=pauses)), stretched, GAPS, CLIP_DURATION,
                                 FPS, PLAN, LIMITS)

    blind = {m.id: m for m in map_words(stretched, timeline)}
    aware = {m.id: m for m in map_words(stretched, timeline, GAPS)}

    assert "w_000013" not in blind
    assert aware["w_000013"].end - aware["w_000013"].start == pytest.approx(0.4, abs=0.05)
    assert aware["w_000013"].start < blind["w_000014"].start


def test_a_silence_before_the_previous_word_is_not_a_silence_after_it() -> None:
    previous = {"id": "w_a", "word": "and", "start": 22.14, "end": 22.66}
    following = {"id": "w_b", "word": "elbow", "start": 22.66, "end": 23.16}

    assert silence_between(previous, following, [(21.89, 22.5)]) is None


def test_excluded_words_never_reach_the_mapping() -> None:
    timeline, _ = timeline_for(cuts=[])

    mapped = {m.id for m in map_words(WORDS, timeline, GAPS, frozenset({"w_000007"}))}

    assert "w_000007" not in mapped and "w_000008" in mapped
