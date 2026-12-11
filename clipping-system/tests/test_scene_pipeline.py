import json
from pathlib import Path
from types import SimpleNamespace

import pytest

import clipper.render as render
from clipper.config import load_settings
from clipper.scene_render import SceneEntry, SceneOutcome
from tests.test_motion_catalog import REPO
from tests.test_scene_manifest import plan, spec

SCENE_VIDEO = Path("assets/motion_cache/scene_x.webm")


def with_mode(mode: str):
    base = load_settings(REPO / "config")
    edit_render = base.pipeline.edit.render.model_copy(update={"motion_mode": mode})
    edit = base.pipeline.edit.model_copy(update={"render": edit_render})
    return base.model_copy(update={"pipeline": base.pipeline.model_copy(update={"edit": edit})})


@pytest.fixture
def clip(tmp_path: Path):
    return (plan(spec("m01", "checklist", 3.6, 8.2, asset=str(tmp_path / "a.webm")),
                 spec("m02", "chart_grow", 10.14, 14.14, asset=str(tmp_path / "b.webm")),
                 spec("m03", "headline_wipe", 30.0, 32.0, asset=str(tmp_path / "c.webm"))), tmp_path)


@pytest.fixture
def calls(monkeypatch):
    seen = {"scenes": 0, "singles": []}

    def fake_scenes(current, gap, hyperframes, fonts, tones):
        seen["scenes"] += 1
        seen["gap"] = gap
        video = SCENE_VIDEO
        return SceneOutcome({"m01": SceneEntry(video, 0), "m02": SceneEntry(video, 196)}, (),
                            {"mode": "hyperframes_scene", "scenes": [{"scene_id": "clip_004_s01", "fallback": None,
                                                                      "motions": ["m01", "m02"], "render_s": 4.0}]})

    def fake_assets(motions, hyperframes, fonts, tones):
        seen["singles"] = [m.id for m in motions]
        return [Path(m.asset) for m in motions]

    monkeypatch.setattr(render, "prepare_scenes", fake_scenes)
    monkeypatch.setattr(render, "render_motion_assets", fake_assets)
    return seen


def test_the_default_mode_renders_every_motion_alone_and_never_prepares_a_scene(clip, calls) -> None:
    current, work = clip

    entries = render.render_motions(current, with_mode("motion_asset"), work)

    assert entries == {} and calls["scenes"] == 0 and calls["singles"] == ["m01", "m02", "m03"]


def test_the_scene_mode_renders_alone_only_the_motions_outside_a_scene(clip, calls) -> None:
    current, work = clip

    entries = render.render_motions(current, with_mode("hyperframes_scene"), work)

    assert set(entries) == {"m01", "m02"} and calls["scenes"] == 1 and calls["gap"] == 2.0
    assert calls["singles"] == ["m03"]
    report = json.loads((work / f"clip_004{render.SCENE_REPORT}").read_text(encoding="utf-8"))
    assert report["scenes"][0]["scene_id"] == "clip_004_s01"


def test_a_failed_scene_leaves_all_its_motions_to_the_individual_render(clip, monkeypatch, calls) -> None:
    current, work = clip
    monkeypatch.setattr(render, "prepare_scenes", lambda *args: SceneOutcome(
        {}, (), {"mode": "hyperframes_scene", "scenes": [{"scene_id": "clip_004_s01", "fallback": "chrome introuvable",
                                                         "motions": ["m01", "m02"], "render_s": 0.0}]}))

    entries = render.render_motions(current, with_mode("hyperframes_scene"), work)

    assert entries == {} and calls["singles"] == ["m01", "m02", "m03"]


def test_a_scene_report_left_by_an_earlier_run_never_outlives_the_default_mode(clip, calls) -> None:
    current, work = clip
    stale = work / f"clip_004{render.SCENE_REPORT}"
    stale.write_text("{}", encoding="utf-8")

    render.render_motions(current, with_mode("motion_asset"), work)

    assert not stale.exists()


def test_the_render_key_is_unchanged_in_the_default_mode_and_differs_in_the_scene_mode(monkeypatch) -> None:
    monkeypatch.setattr(render, "render_hash", lambda current: "h")
    default = render._render_key(SimpleNamespace(), "preview", with_mode("motion_asset"))
    scene = render._render_key(SimpleNamespace(), "preview", with_mode("hyperframes_scene"))

    assert "motion_mode" not in default and scene["motion_mode"] == "hyperframes_scene"
    assert {k: v for k, v in scene.items() if k != "motion_mode"} == default
