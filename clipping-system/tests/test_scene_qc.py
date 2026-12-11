import json
from pathlib import Path

import pytest

import clipper.motion_qc as motion_qc
from clipper.motion_qc import motion_asset_checks, scene_check
from tests.test_scene_manifest import plan, spec

GOOD = {"streams": [{"codec_type": "video", "width": 1080, "height": 545, "pix_fmt": "yuva420p",
                     "nb_read_frames": "316"}]}


@pytest.fixture
def clip(tmp_path: Path):
    cache = tmp_path / "motion_cache"
    cache.mkdir()
    return plan(spec("m01", "checklist", 3.6, 8.2, asset=str(cache / "a.webm")),
                spec("m02", "chart_grow", 10.14, 14.14, asset=str(cache / "b.webm"))), cache


def report(cache: Path, fallback: str | None = None, frames: int = 316) -> dict:
    video = cache / "scene_x.webm"
    return {"mode": "hyperframes_scene", "hyperframes_version": "9.9.9", "scenes": [
        {"scene_id": "clip_004_s01", "motions": ["m01", "m02"], "frames": frames, "size": [1080, 545],
         "video": str(video), "cached": False, "render_s": 12.0, "fallback": fallback}]}


def with_probe(monkeypatch, probe: dict) -> None:
    monkeypatch.setattr(motion_qc, "_probe", lambda ffprobe, path: probe)


def test_a_scene_is_checked_once_instead_of_each_of_its_motions(clip, monkeypatch) -> None:
    current, cache = clip
    (cache / "scene_x.webm").write_bytes(b"webm")
    with_probe(monkeypatch, GOOD)

    [check] = motion_asset_checks(current, Path("ffprobe"), report(cache))

    assert (check.name, check.status) == ("vidéos des motions", "ok") and "scène" in check.detail


def test_a_scene_with_the_wrong_frame_count_or_size_fails(clip, monkeypatch) -> None:
    current, cache = clip
    (cache / "scene_x.webm").write_bytes(b"webm")
    with_probe(monkeypatch, {"streams": [{**GOOD["streams"][0], "nb_read_frames": "300", "width": 540}]})

    [check] = motion_asset_checks(current, Path("ffprobe"), report(cache))

    assert check.status == "fail" and "300 images au lieu de 316" in check.detail and "540" in check.detail


def test_a_scene_video_that_disappeared_fails(clip, monkeypatch) -> None:
    current, cache = clip
    with_probe(monkeypatch, GOOD)

    [check] = motion_asset_checks(current, Path("ffprobe"), report(cache))

    assert check.status == "fail" and "scène" in check.detail and "absente" in check.detail


def test_the_motions_of_a_failed_scene_are_checked_one_by_one_again(clip, monkeypatch) -> None:
    current, cache = clip
    (cache / "a.webm").write_bytes(b"webm")
    with_probe(monkeypatch, {"streams": [{**GOOD["streams"][0], "nb_read_frames": "138"}]})

    [check] = motion_asset_checks(current, Path("ffprobe"), report(cache, fallback="chrome introuvable"))

    assert check.status == "fail" and "m02 : vidéo absente" in check.detail and "m01" not in check.detail


def test_without_a_scene_report_every_motion_video_is_checked_as_before(clip, monkeypatch) -> None:
    current, cache = clip
    with_probe(monkeypatch, GOOD)

    [check] = motion_asset_checks(current, Path("ffprobe"), None)

    assert check.status == "fail" and "m01 : vidéo absente" in check.detail and "m02 : vidéo absente" in check.detail


def test_the_scene_mode_is_reported_and_a_fallback_is_a_warning(tmp_path: Path) -> None:
    ok, fallback = tmp_path / "ok.json", tmp_path / "fallback.json"
    ok.write_text(json.dumps(report(tmp_path)), encoding="utf-8")
    fallback.write_text(json.dumps(report(tmp_path, fallback="chrome introuvable")), encoding="utf-8")

    assert scene_check(None) is None and scene_check(tmp_path / "missing.json") is None
    good, degraded = scene_check(ok), scene_check(fallback)
    assert (good.name, good.status) == ("mode scène", "ok") and "1 scène" in good.detail and "2 motions" in good.detail
    assert degraded.status == "warn" and "chrome introuvable" in degraded.detail
