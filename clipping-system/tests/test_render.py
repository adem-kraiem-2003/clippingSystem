import pytest

from clipper.assets import load_library
from clipper.edit_store import record_approval, render_hash
from clipper.jsonio import read_json
from clipper.probe import probe_media
from clipper.project import ProjectError
from clipper.render import render_clip, validate_clip


def test_validate_writes_the_resolved_plan_the_subtitles_and_a_history_copy(mini_project, edit_settings, toolchain,
                                                                            library_root) -> None:
    plan, _, _ = validate_clip(mini_project, "clip_001", edit_settings, toolchain, load_library(library_root))

    assert (mini_project / "edit" / "clip_001.render.json").is_file()
    assert "Dialogue:" in (mini_project / "edit" / "clip_001.ass").read_text(encoding="utf-8")
    shown = (mini_project / "edit" / "clip_001.captions.txt").read_text(encoding="utf-8")
    assert "*fly.*" in shown and shown.splitlines()[0].strip().startswith("0.")
    assert len(list((mini_project / "edit" / "history").iterdir())) == 1
    assert plan.music.asset.asset_id == "pulse_upbeat"
    assert plan.timeline.segments[-1].kind == "freeze"
    assert plan.timeline.duration - plan.timeline.segments[-1].out_start == pytest.approx(0.5)


def test_preview_then_approval_then_final_render(mini_project, edit_settings, toolchain, library_root) -> None:
    library = load_library(library_root)

    preview = render_clip(mini_project, "clip_001", "preview", edit_settings, toolchain, library)

    assert preview.status == "ok", preview.problems
    media = probe_media(toolchain.ffprobe, preview.path)
    plan, _, _ = validate_clip(mini_project, "clip_001", edit_settings, toolchain, library)
    assert (media.width, media.height) == (540, 960)
    assert media.duration_s == pytest.approx(plan.timeline.duration, abs=0.1)
    assert (mini_project / "previews" / "clip_001_preview_sheet.jpg").is_file()
    assert (mini_project / "previews" / "clip_001_compare.jpg").is_file()
    assert read_json(mini_project / "qc" / "clip_001_preview.qc.json")["status"] == "ok"
    assert render_clip(mini_project, "clip_001", "preview", edit_settings, toolchain, library).status == "skipped"

    with pytest.raises(ProjectError, match="approuvé"):
        render_clip(mini_project, "clip_001", "final", edit_settings, toolchain, library)
    record_approval(mini_project, "clip_001", render_hash(plan))
    final = render_clip(mini_project, "clip_001", "final", edit_settings, toolchain, library, sync=False)

    assert final.status == "ok", final.problems
    final_media = probe_media(toolchain.ffprobe, final.path)
    assert (final_media.width, final_media.height, final_media.video_codec, final_media.audio_codec) == (
        1080, 1920, "h264", "aac")
