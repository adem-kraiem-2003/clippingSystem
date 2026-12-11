import json
import subprocess
from pathlib import Path

import pytest

from clipper.assets import load_library
from clipper.edit_store import record_approval, render_hash
from clipper.jsonio import read_json
from clipper.project import ProjectError
from clipper.qc import watermark_checks
from clipper.render import render_clip, validate_clip
from clipper.watermark import displayed_size, manifest_path

NAME = "curious_mike"


def test_the_preview_carries_the_watermark_on_every_sampled_frame(campaign_project, campaign_settings, toolchain,
                                                                  library_root) -> None:
    result = render_clip(campaign_project, "clip_001", "preview", campaign_settings, toolchain,
                         load_library(library_root))

    assert result.status == "ok", result.problems
    checks = {c["name"]: c for c in read_json(campaign_project / "qc" / "clip_001_preview.qc.json")["checks"]}
    assert checks["filigrane présent"]["status"] == "ok", checks["filigrane présent"]
    assert checks["filigrane non recouvert"]["status"] == "ok"
    assert "première et dernière comprises" in checks["filigrane présent"]["detail"]


def test_a_render_without_the_watermark_fails_the_presence_check(campaign_project, campaign_settings, toolchain,
                                                                 library_root, tmp_path: Path) -> None:
    plan, _, _ = validate_clip(campaign_project, "clip_001", campaign_settings, toolchain, load_library(library_root))
    bare = tmp_path / "bare.mp4"
    subprocess.run([str(toolchain.ffmpeg), "-y", "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                    "color=c=0x303040:s=540x960:r=30:d=3", "-pix_fmt", "yuv420p", str(bare)], check=True)

    checks = watermark_checks(toolchain.ffmpeg, bare, plan, 540, 960, campaign_settings.pipeline.edit.qc)

    assert checks[0].name == "filigrane présent" and checks[0].status == "fail"


def test_the_final_render_is_refused_until_the_official_watermark_is_installed(
        campaign_project, campaign_settings, toolchain, library_root) -> None:
    rule = campaign_settings.campaigns[NAME].watermark
    manifest = manifest_path(library_root, rule)
    original = manifest.read_text(encoding="utf-8")
    manifest.write_text(json.dumps({**json.loads(original), "origin": "placeholder"}), encoding="utf-8")
    try:
        library = load_library(library_root)
        plan, warnings, _ = validate_clip(campaign_project, "clip_001", campaign_settings, toolchain, library)
        record_approval(campaign_project, "clip_001", render_hash(plan))

        with pytest.raises(ProjectError, match="rendu final refusé.*placeholder"):
            render_clip(campaign_project, "clip_001", "final", campaign_settings, toolchain, library, sync=False)
        assert any("substitution" in w for w in warnings)
    finally:
        manifest.write_text(original, encoding="utf-8")


def test_the_final_render_with_the_official_watermark_passes_the_qc(campaign_project, campaign_settings, toolchain,
                                                                    library_root) -> None:
    library = load_library(library_root)
    plan, _, _ = validate_clip(campaign_project, "clip_001", campaign_settings, toolchain, library)
    record_approval(campaign_project, "clip_001", render_hash(plan))

    result = render_clip(campaign_project, "clip_001", "final", campaign_settings, toolchain, library, sync=False)

    assert result.status == "ok", result.problems
    qc = read_json(campaign_project / "qc" / "clip_001_final.qc.json")
    assert {c["name"] for c in qc["checks"]} >= {"filigrane présent", "filigrane lisible", "filigrane non recouvert"}
    assert qc["status"] in ("ok", "warn")


def test_the_presence_check_measures_a_watermark_drawn_over_a_plain_frame(campaign_project, campaign_settings,
                                                                          toolchain, library_root,
                                                                          tmp_path: Path) -> None:
    plan, _, _ = validate_clip(campaign_project, "clip_001", campaign_settings, toolchain, load_library(library_root))
    mark_width, mark_height = displayed_size(plan.watermark, 540)
    drawn = tmp_path / "drawn.mp4"
    subprocess.run([str(toolchain.ffmpeg), "-y", "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                    "color=c=0x202030:s=540x960:r=30:d=3", "-i", plan.watermark.file, "-filter_complex",
                    f"[1:v]scale={mark_width}:{mark_height}[m];[0:v][m]overlay=x={round(plan.watermark.left * 540)}:"
                    f"y={round(plan.watermark.top * 960)}", "-pix_fmt", "yuv420p", str(drawn)], check=True)

    checks = watermark_checks(toolchain.ffmpeg, drawn, plan, 540, 960, campaign_settings.pipeline.edit.qc)

    assert [c.status for c in checks] == ["ok", "ok"], checks
    assert "100%" in checks[0].detail
