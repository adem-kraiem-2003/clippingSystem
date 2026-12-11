import json
from pathlib import Path

from clipper.assets import load_library
from clipper.edit_store import edit_file, record_approval, render_hash
from clipper.project import Project, Rights, SourceInfo, now_iso, save_project
from clipper.render import validate_clip
from clipper.report import write_report
from tests.conftest import MINI_PLAN


def prepared(mini_project: Path, edit_settings, toolchain, library_root: Path, plan: dict, campaign=None):
    save_project(mini_project, Project(name="demo", created_at=now_iso(), rights=Rights(status="permission"),
                                       source=SourceInfo(kind="file", reference="x.mp4", title="Episode"),
                                       campaign=campaign))
    edit_file(mini_project, "clip_001").write_text(json.dumps(plan), encoding="utf-8")
    return validate_clip(mini_project, "clip_001", edit_settings, toolchain, load_library(library_root))[0]


def test_the_report_lists_each_edit_with_its_assets_and_licences(mini_project, edit_settings, toolchain,
                                                                 library_root) -> None:
    plan = prepared(mini_project, edit_settings, toolchain, library_root, MINI_PLAN)
    record_approval(mini_project, "clip_001", render_hash(plan))

    report = write_report(mini_project).read_text(encoding="utf-8")

    assert "## Montage" in report and "| clip_001 | FAST_PACED / ENERGETIC |" in report
    assert "| oui |" in report
    assert "pulse_upbeat (original)" in report and "whoosh" in report
    assert "Transformation surtout technique" not in report


def test_a_purely_technical_edit_is_flagged_as_such(mini_project, edit_settings, toolchain, library_root) -> None:
    technical = {**MINI_PLAN, "broll": [], "sfx": [], "music": {"enabled": False, "reason": "voix seule"}}

    prepared(mini_project, edit_settings, toolchain, library_root, technical)
    report = write_report(mini_project).read_text(encoding="utf-8")

    assert "Transformation surtout technique" in report
    assert "aucun (audio et image du podcast seuls)" in report


def test_a_campaign_project_gets_a_watermark_section(campaign_project, campaign_settings, toolchain,
                                                     library_root) -> None:
    validate_clip(campaign_project, "clip_001", campaign_settings, toolchain, load_library(library_root))

    report = write_report(campaign_project).read_text(encoding="utf-8")

    assert "## Campagne" in report and "| clip_001 |" in report and "| official |" in report
    assert "Filigrane non officiel" not in report
