import sys
from pathlib import Path

import pytest

import clipper.scene_render as scene_render
from clipper.motion_templates import FONT_FILES
from clipper.scene_manifest import build_manifests
from clipper.scene_render import SceneEntry, prepare_scenes, scene_key, scene_page
from clipper.styles import load_styles
from tests.test_motion_catalog import REPO
from tests.test_scene_manifest import plan, spec

TONES = load_styles(REPO / "config" / "styles.yaml").tones
VERSION_AND_RENDER = """import pathlib, sys
calls = pathlib.Path(r"{calls}")
if "--version" in sys.argv:
    print("9.9.9-test")
    raise SystemExit(0)
calls.write_text(calls.read_text() + "render\\n" if calls.is_file() else "render\\n")
{body}
"""
SUCCESS = """page = pathlib.Path("index.html").read_text(encoding="utf-8")
assert 'id="layer-2"' in page and pathlib.Path("fonts").is_dir()
pathlib.Path(sys.argv[sys.argv.index("-o") + 1]).write_bytes(b"webm")"""
FAILURE = 'sys.stderr.write("chrome introuvable")\nraise SystemExit(3)'


def fake_hyperframes(tmp_path: Path, body: str) -> Path:
    script = tmp_path / "fake_hf.py"
    script.write_text(VERSION_AND_RENDER.format(calls=tmp_path / "calls.txt", body=body), encoding="utf-8")
    if sys.platform == "win32":
        binary = tmp_path / "hyperframes.cmd"
        binary.write_text(f'@"{sys.executable}" "{script}" %*\n', encoding="utf-8")
    else:
        binary = tmp_path / "hyperframes"
        binary.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        binary.chmod(0o755)
    return binary


def renders(tmp_path: Path) -> int:
    calls = tmp_path / "calls.txt"
    return calls.read_text().count("render") if calls.is_file() else 0


@pytest.fixture
def fonts(tmp_path: Path) -> Path:
    directory = tmp_path / "fonts"
    directory.mkdir()
    for name in FONT_FILES:
        (directory / name).write_bytes(b"font")
    return directory


@pytest.fixture
def scene_plan(tmp_path: Path):
    cache = tmp_path / "assets" / "motion_cache"
    return plan(spec("m01", "checklist", 3.6, 8.2, asset=str(cache / "a.webm")),
                spec("m02", "chart_grow", 10.14, 14.14, asset=str(cache / "b.webm")))


def manifest_of(scene_plan):
    [manifest] = build_manifests(scene_plan, 4.0, "9.9.9-test")
    return manifest


def test_the_scene_page_isolates_each_layer_and_keeps_the_global_rules_once(scene_plan) -> None:
    page = scene_page(manifest_of(scene_plan), TONES)

    assert "#layer-1 {" in page and "#layer-2 {" in page
    assert page.count("@property --n") == 1 and page.index("@property --n") < page.index("#layer-1 {")
    assert page.count("@keyframes m-exit") == 1 and page.count('font-family: "Pop"') == 1
    assert 'data-duration="10.5333"' in page and "data-no-timeline" in page and 'data-width="1080"' in page


def test_the_scene_page_shifts_each_layer_by_whole_frames(scene_plan) -> None:
    page = scene_page(manifest_of(scene_plan), TONES)

    assert '"layer-1": 0.0' in page and '"layer-2": 6.5333' in page
    assert "updateTiming" in page and 'animation-delay:6.5333s' in page


def test_the_scene_key_follows_every_input_that_changes_the_render(scene_plan, fonts, monkeypatch) -> None:
    manifest = manifest_of(scene_plan)
    base = scene_key(manifest, TONES, fonts)

    other_params = manifest.layers[0].model_copy(update={"params": {**manifest.layers[0].params, "title": "Autre"}})
    changed_layer = manifest.model_copy(update={"layers": (other_params, manifest.layers[1])})
    newer = manifest.model_copy(update={"render": manifest.render.model_copy(update={"hyperframes_version": "9.9.10"})})
    (fonts / FONT_FILES[0]).write_bytes(b"autre police")

    assert scene_key(manifest, TONES, fonts) != base
    (fonts / FONT_FILES[0]).write_bytes(b"font")
    assert scene_key(manifest, TONES, fonts) == base
    assert scene_key(changed_layer, TONES, fonts) != base and scene_key(newer, TONES, fonts) != base
    monkeypatch.setattr(scene_render, "SCENE_VERSION", scene_render.SCENE_VERSION + 1)
    assert scene_key(manifest, TONES, fonts) != base


def test_one_video_is_rendered_for_the_group_and_each_motion_points_into_it(tmp_path, scene_plan, fonts) -> None:
    binary = fake_hyperframes(tmp_path, SUCCESS)

    outcome = prepare_scenes(scene_plan, 4.0, binary, fonts, TONES)

    first, second = outcome.entries["m01"], outcome.entries["m02"]
    assert first.video == second.video and first.video.name.startswith("scene_") and first.video.is_file()
    assert first.video.parent == tmp_path / "assets" / "motion_cache"
    assert (first.offset_frames, second.offset_frames) == (0, 196)
    [video] = outcome.videos
    assert (video.frames, video.width, video.height) == (316, 1080, 545)
    assert renders(tmp_path) == 1 and outcome.report["scenes"][0]["fallback"] is None


def test_a_scene_already_in_the_cache_is_not_rendered_again(tmp_path, scene_plan, fonts) -> None:
    prepare_scenes(scene_plan, 4.0, fake_hyperframes(tmp_path, SUCCESS), fonts, TONES)

    again = prepare_scenes(scene_plan, 4.0, fake_hyperframes(tmp_path, SUCCESS), fonts, TONES)

    assert renders(tmp_path) == 1 and again.report["scenes"][0]["cached"] is True
    assert set(again.entries) == {"m01", "m02"}


def test_a_failing_render_falls_back_to_the_individual_motions(tmp_path, scene_plan, fonts) -> None:
    outcome = prepare_scenes(scene_plan, 4.0, fake_hyperframes(tmp_path, FAILURE), fonts, TONES)

    assert outcome.entries == {} and outcome.videos == ()
    [scene] = outcome.report["scenes"]
    assert "chrome introuvable" in scene["fallback"] and scene["motions"] == ["m01", "m02"]
    assert not list((tmp_path / "assets" / "motion_cache").glob("scene_*.webm"))


def test_a_missing_hyperframes_falls_back_without_failing(tmp_path, scene_plan, fonts) -> None:
    outcome = prepare_scenes(scene_plan, 4.0, None, fonts, TONES)

    assert outcome.entries == {} and "HyperFrames introuvable" in outcome.report["scenes"][0]["fallback"]


def test_an_invalid_manifest_is_refused_before_any_render(tmp_path, scene_plan, fonts, monkeypatch) -> None:
    binary = fake_hyperframes(tmp_path, SUCCESS)
    monkeypatch.setattr(scene_render, "validate_manifest", lambda manifest, plan: ["motion m02 : temps différents"])

    outcome = prepare_scenes(scene_plan, 4.0, binary, fonts, TONES)

    assert outcome.entries == {} and renders(tmp_path) == 0
    assert "temps différents" in outcome.report["scenes"][0]["fallback"]


def test_a_plan_without_a_group_never_calls_hyperframes(tmp_path, fonts) -> None:
    lone = plan(spec("m01", "checklist", 3.6, 6.33, asset=str(tmp_path / "a.webm")))

    outcome = prepare_scenes(lone, 4.0, None, fonts, TONES)

    assert outcome.entries == {} and outcome.report["scenes"] == []


def test_the_scene_entry_is_a_plain_pair() -> None:
    entry = SceneEntry(Path("scene_x.webm"), 196)

    assert entry.video == Path("scene_x.webm") and entry.offset_frames == 196
