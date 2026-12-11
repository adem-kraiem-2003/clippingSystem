import json
from pathlib import Path

import pytest

from clipper.config import PlanConfig
from clipper.plan import (
    Clip,
    ClipPlan,
    PlanError,
    approve,
    format_plan,
    load_plan,
    plan_hash,
    reject,
    save_plan,
    snap_clip,
    validate_plan,
)

CONFIG = PlanConfig(min_words=3, target_min_s=20, target_max_s=60, snap_window_s=1.0,
                    pre_roll_s=0.15, post_roll_s=0.25, fallback_margin_s=0.15)


def w(index: int, text: str, start: float, end: float) -> dict:
    return {"id": f"w_{index:06d}", "word": text, "start": start, "end": end, "probability": 0.9}


WORDS = [w(1, "Before", 9.0, 9.4), w(2, "Hello", 10.0, 10.4), w(3, "world,", 10.5, 10.9),
         w(4, "this", 11.0, 11.2), w(5, "is", 11.2, 11.4), w(6, "the", 11.5, 11.7),
         w(7, "end.", 12.0, 12.3), w(8, "After", 13.0, 13.3)]
GAPS = [(9.5, 10.05), (12.4, 12.95)]


def clip(**changes) -> Clip:
    base = {"id": "clip_001", "start": 10.0, "end": 12.3, "hook": "Hook", "topic": "Topic", "reason": "Why",
            "context_needed": "aucun", "estimated_quality": 8, "title": "Title", "caption": "Caption",
            "text_overlay": "Overlay"}
    return Clip.model_validate({**base, **changes})


def test_snap_clip_cuts_inside_the_measured_silences() -> None:
    snapped, errors = snap_clip(10.0, 12.3, WORDS, GAPS, media_duration=60, config=CONFIG)

    assert errors == []
    assert (snapped.start, snapped.end) == (9.9, 12.65)
    assert (snapped.first_word, snapped.last_word) == ("w_000002", "w_000007")
    assert (snapped.start_method, snapped.end_method) == ("gap", "gap")
    assert snapped.first_words.startswith("Hello world,")
    assert snapped.last_words.endswith("the end.")


def test_snap_clip_falls_back_to_a_margin_in_continuous_speech() -> None:
    snapped, _ = snap_clip(10.0, 12.3, WORDS, [], media_duration=60, config=CONFIG)

    assert (snapped.start, snapped.end) == (9.85, 12.45)
    assert (snapped.start_method, snapped.end_method) == ("margin", "margin")


def test_snap_clip_keeps_a_word_that_the_requested_start_cuts_in_half() -> None:
    snapped, _ = snap_clip(10.2, 12.3, WORDS, GAPS, media_duration=60, config=CONFIG)

    assert snapped.first_word == "w_000002"


def test_snap_clip_ignores_a_silence_that_precedes_the_previous_word() -> None:
    words = [w(1, "Before", 9.3, 9.8), *WORDS[1:]]

    snapped, _ = snap_clip(10.0, 12.3, words, [(9.0, 9.28)], media_duration=60, config=CONFIG)

    assert snapped.start_method == "margin"
    assert snapped.start == 9.9


def test_snap_clip_ignores_a_silence_that_comes_before_the_last_word() -> None:
    snapped, _ = snap_clip(10.0, 12.3, WORDS, [(11.75, 11.98)], media_duration=60, config=CONFIG)

    assert snapped.end_method == "margin"


def test_snap_clip_keeps_a_requested_end_well_past_the_last_word() -> None:
    snapped, _ = snap_clip(10.0, 20.0, WORDS, GAPS, media_duration=60, config=CONFIG)

    assert (snapped.end, snapped.end_method) == (20.0, "requested")
    assert snapped.last_word == "w_000008"


def test_snap_clip_keeps_a_requested_start_well_before_the_first_word() -> None:
    snapped, _ = snap_clip(7.0, 12.3, WORDS, GAPS, media_duration=60, config=CONFIG)

    assert (snapped.start, snapped.start_method) == (7.0, "requested")
    assert snapped.first_word == "w_000001"


def test_snap_clip_rejects_an_interval_with_too_few_words() -> None:
    snapped, errors = snap_clip(10.0, 10.6, WORDS, GAPS, media_duration=60, config=CONFIG)

    assert snapped is None
    assert "2 mots" in errors[0]


def test_snap_clip_stays_inside_the_media() -> None:
    snapped, _ = snap_clip(10.0, 12.3, WORDS, [(12.4, 20.0)], media_duration=12.5, config=CONFIG)

    assert snapped.end == 12.5


def plan(*clips: Clip) -> ClipPlan:
    return ClipPlan(source="source/source.mp4", clips=clips)


def test_validate_plan_fills_snapped_bounds_and_duration() -> None:
    validated, issues = validate_plan(plan(clip()), WORDS, GAPS, 60, CONFIG)

    only = validated.clips[0]
    assert only.snapped.start == 9.9
    assert only.duration == 2.75
    assert [i.level for i in issues] == ["warning"]
    assert "court" in issues[0].message


def test_validate_plan_reports_duplicate_ids() -> None:
    _, issues = validate_plan(plan(clip(), clip()), WORDS, GAPS, 60, CONFIG)

    assert any(i.level == "error" and "clip_001" in i.message for i in issues)


def test_validate_plan_rejects_bounds_outside_the_media() -> None:
    _, issues = validate_plan(plan(clip(start=10.0, end=75.0)), WORDS, GAPS, 60, CONFIG)

    assert any(i.level == "error" and "durée de la vidéo" in i.message for i in issues)


def test_validate_plan_rejects_an_end_before_the_start() -> None:
    _, issues = validate_plan(plan(clip(start=12.0, end=10.0)), WORDS, GAPS, 60, CONFIG)

    assert any(i.level == "error" for i in issues)


def test_validate_plan_warns_about_overlapping_clips() -> None:
    second = clip(id="clip_002", start=11.0, end=13.3)

    _, issues = validate_plan(plan(clip(), second), WORDS, GAPS, 60, CONFIG)

    assert any("chevauche" in i.message for i in issues)


def test_validate_plan_skips_rejected_clips() -> None:
    validated, issues = validate_plan(plan(clip(status="rejected", end=10.3)), WORDS, GAPS, 60, CONFIG)

    assert issues == []
    assert validated.clips[0].snapped is None


def test_approve_marks_selected_clips_and_refuses_unknown_ids() -> None:
    current = plan(clip(), clip(id="clip_002", start=11.0, end=13.3))

    approved = approve(current, {"clip_002"})

    assert [c.status for c in approved.clips] == ["proposed", "approved"]
    assert [c.status for c in approve(current, None).clips] == ["approved", "approved"]
    with pytest.raises(PlanError, match="clip_009"):
        approve(current, {"clip_009"})


def test_approve_all_leaves_rejected_clips_alone() -> None:
    current = plan(clip(status="rejected"), clip(id="clip_002"))

    assert [c.status for c in approve(current, None).clips] == ["rejected", "approved"]


def test_reject_marks_only_the_named_clips() -> None:
    current = plan(clip(status="approved"), clip(id="clip_002"))

    assert [c.status for c in reject(current, {"clip_001"}).clips] == ["rejected", "proposed"]
    with pytest.raises(PlanError, match="clip_007"):
        reject(current, {"clip_007"})


def test_load_plan_explains_schema_errors(tmp_path: Path) -> None:
    path = tmp_path / "clip_plan.json"
    path.write_text(json.dumps({"source": "s.mp4", "clips": [{"id": "clip_1", "start": 1}]}), encoding="utf-8")

    with pytest.raises(PlanError, match="clips.0.id"):
        load_plan(path)


def test_save_plan_keeps_one_copy_of_each_distinct_saved_version(tmp_path: Path) -> None:
    save_plan(tmp_path, plan(clip()))
    save_plan(tmp_path, plan(clip()))
    assert len(list((tmp_path / "history").iterdir())) == 1

    save_plan(tmp_path, plan(clip(title="New title")))

    titles = sorted(json.loads(p.read_text(encoding="utf-8"))["clips"][0]["title"]
                    for p in (tmp_path / "history").iterdir())
    assert titles == ["New title", "Title"]
    assert load_plan(tmp_path / "clip_plan.json").clips[0].title == "New title"


def test_save_plan_archives_a_version_even_after_the_file_was_overwritten_by_hand(tmp_path: Path) -> None:
    save_plan(tmp_path, plan(clip()))
    (tmp_path / "clip_plan.json").write_text("{}", encoding="utf-8")

    save_plan(tmp_path, plan(clip(title="Rewritten")))

    titles = sorted(json.loads(p.read_text(encoding="utf-8"))["clips"][0]["title"]
                    for p in (tmp_path / "history").iterdir())
    assert titles == ["Rewritten", "Title"]


def test_plan_hash_changes_with_any_edit() -> None:
    assert plan_hash(plan(clip())) == plan_hash(plan(clip()))
    assert plan_hash(plan(clip())) != plan_hash(plan(clip(title="Other")))


def test_format_plan_shows_times_status_title_and_opening_words() -> None:
    validated, _ = validate_plan(plan(clip()), WORDS, GAPS, 60, CONFIG)

    text = format_plan(validated)

    assert "clip_001" in text and "proposé" in text and "Title" in text
    assert "0:00:09.9" in text and "Hello world," in text
