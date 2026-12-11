from clipper.edit_store import analysis_file
from clipper.prepare import prepare_clip


def test_prepare_writes_the_analysis_pack_claude_reads_before_editing(mini_project, edit_settings,
                                                                      toolchain) -> None:
    path = prepare_clip(mini_project, "clip_001", edit_settings, toolchain)

    text = path.read_text(encoding="utf-8")
    assert "## Image" in text and "## Voix" in text and "## Mots (pour les ancres)" in text
    assert "w_000011   4.60   4.90 Nobody" in text
    assert "après w_000005 « simple. » : 0.70 s (1.85-2.55)" in text
    assert analysis_file(mini_project, "clip_001", "_frames.jpg").is_file()
    assert analysis_file(mini_project, "clip_001", ".tracking.json").is_file()


def test_prepare_reuses_the_face_tracking_cache(mini_project, edit_settings, toolchain) -> None:
    prepare_clip(mini_project, "clip_001", edit_settings, toolchain)
    tracking = analysis_file(mini_project, "clip_001", ".tracking.json")
    first = tracking.stat().st_mtime_ns

    prepare_clip(mini_project, "clip_001", edit_settings, toolchain)

    assert tracking.stat().st_mtime_ns == first
