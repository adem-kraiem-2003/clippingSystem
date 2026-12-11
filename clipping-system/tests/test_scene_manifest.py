from types import SimpleNamespace

import pytest

from clipper.render_models import MotionEventSpec, MotionSpec
from clipper.scene_manifest import build_manifests, group_motions, validate_manifest
from tests.test_motion_templates import SAMPLES

FPS = 30.0
HALF = (1080, 545)
BAND = (1080, 1090)


def spec(motion_id: str, type_: str, start: float, end: float, layer: str = "half", asset: str | None = "motion_cache/x.webm",
         size: tuple[int, int] = HALF, params: dict | None = None) -> MotionSpec:
    return MotionSpec(id=motion_id, type=type_, start=start, end=end, layer=layer,
                      params=SAMPLES[type_][1] if params is None else params,
                      events=(MotionEventSpec(at="start", t=start),), asset=asset, width=size[0], height=size[1],
                      beat="number", reason="r", priority=2, confidence=0.8, face_cover="partial")


def plan(*motions: MotionSpec, sfx: tuple = ()) -> SimpleNamespace:
    return SimpleNamespace(clip_id="clip_004", motions=tuple(motions), sfx=sfx, timeline=SimpleNamespace(fps=FPS))


FIRST = spec("m01", "checklist", 3.6, 6.33)
SECOND = spec("m02", "chart_grow", 10.14, 17.4)


def test_two_motions_of_the_same_layer_close_enough_make_one_scene() -> None:
    assert group_motions([SECOND, FIRST], max_gap_s=4.0) == [(FIRST, SECOND)]


def test_motions_too_far_apart_stay_alone() -> None:
    assert group_motions([FIRST, SECOND], max_gap_s=2.0) == []


def test_only_motions_with_a_video_on_the_same_layer_and_size_are_grouped() -> None:
    camera = spec("m03", "digital_zoom", 7.0, 8.0, layer="camera", asset=None, size=BAND)
    band = spec("m04", "doodle_boil", 7.0, 8.0, layer="band", size=BAND)

    assert group_motions([FIRST, camera, band, SECOND], max_gap_s=6.0) == [(FIRST, SECOND)]


def test_overlapping_motions_are_never_in_the_same_scene() -> None:
    overlap = spec("m02", "chart_grow", 5.0, 9.0)

    assert group_motions([FIRST, overlap], max_gap_s=6.0) == []


def test_the_scene_offsets_are_whole_frames_from_the_first_layer() -> None:
    [manifest] = build_manifests(plan(FIRST, SECOND), 4.0, "0.8.141")

    first, second = manifest.layers
    assert (manifest.scene_id, manifest.layer, (manifest.width, manifest.height)) == ("clip_004_s01", "half", HALF)
    assert (manifest.start_frame, manifest.frames) == (108, 414)
    assert (first.offset_frames, first.frames) == (0, 82)
    assert (second.offset_frames, second.frames) == (196, 218)
    assert manifest.visible_windows == ((3.6, 6.33), (10.14, 17.4))


def test_the_layers_carry_the_exact_texts_to_display_and_the_sounds_are_only_informative() -> None:
    cue = SimpleNamespace(role="data.ascending", at=15.9, origin="motion:m02")
    unrelated = SimpleNamespace(role="text.pop", at=2.0, origin="plan")

    [manifest] = build_manifests(plan(FIRST, SECOND, sfx=(cue, unrelated)), 4.0, "0.8.141")

    assert "Swim" in manifest.layers[0].texts and "Before" in manifest.layers[1].texts
    assert [(c.role, c.parent) for c in manifest.audio_cues] == [("data.ascending", "m02")]
    assert manifest.render.hyperframes_version == "0.8.141" and manifest.fallback == "motion_asset"


def test_the_manifest_is_deterministic() -> None:
    first = build_manifests(plan(FIRST, SECOND), 4.0, "0.8.141")
    second = build_manifests(plan(SECOND, FIRST), 4.0, "0.8.141")

    assert [m.model_dump_json() for m in first] == [m.model_dump_json() for m in second]


def test_a_manifest_that_drifted_from_the_plan_is_refused() -> None:
    [manifest] = build_manifests(plan(FIRST, SECOND), 4.0, "0.8.141")
    moved = spec("m02", "chart_grow", 10.5, 17.4)
    edited = spec("m02", "chart_grow", 10.14, 17.4, params={**SECOND.params, "title": "Autre"})

    assert validate_manifest(manifest, plan(FIRST, SECOND)) == []
    assert any("m02" in p and "temps" in p for p in validate_manifest(manifest, plan(FIRST, moved)))
    assert any("m02" in p and "paramètres" in p for p in validate_manifest(manifest, plan(FIRST, edited)))
    assert any("m01" in p and "absente" in p for p in validate_manifest(manifest, plan(SECOND)))


@pytest.mark.parametrize("gap", [-1.0])
def test_a_negative_gap_is_a_configuration_error(gap: float) -> None:
    with pytest.raises(ValueError, match="écart"):
        group_motions([FIRST, SECOND], max_gap_s=gap)
