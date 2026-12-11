from pathlib import Path

from clipper.extract import extract_project
from clipper.plan import validate_project_plan
from clipper.project import Rights, load_project, save_project
from clipper.report import project_summary, write_report
from tests.test_extract import CLIP, transcribed_project


def test_report_warns_first_about_unverified_rights(tmp_path: Path, sample_video: Path, toolchain,
                                                     make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    validate_project_plan(project_dir, settings)

    report = write_report(project_dir).read_text(encoding="utf-8")

    assert report.index("Droits non vérifiés") < report.index("## Clips")
    assert "ne rend pas une vidéo libre de droits" in report
    assert CLIP["title"] in report and CLIP["hook"] in report


def test_report_states_declared_rights_without_the_warning(tmp_path: Path, sample_video: Path, toolchain,
                                                            make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    project = load_project(project_dir)
    save_project(project_dir, project.model_copy(update={"rights": Rights(status="own", notes="Ma chaîne")}))

    report = write_report(project_dir).read_text(encoding="utf-8")

    assert "Droits non vérifiés" not in report
    assert "own" in report and "Ma chaîne" in report


def test_summary_lists_stages_and_extracted_clips(tmp_path: Path, sample_video: Path, toolchain,
                                                  make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    validate_project_plan(project_dir, settings)
    extract_project(project_dir, settings, toolchain)

    summary = project_summary(project_dir)

    assert "[x] Extraction" in summary
    assert "clip_001" in summary and "brut : ok" in summary


def test_summary_flags_a_plan_edited_since_validation(tmp_path: Path, sample_video: Path, toolchain,
                                                      make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    validate_project_plan(project_dir, settings)
    plan_path = project_dir / "clip-plan" / "clip_plan.json"
    plan_path.write_text(plan_path.read_text(encoding="utf-8").replace('"Title"', '"Changed"'), encoding="utf-8")

    assert "modifié depuis la validation" in project_summary(project_dir)
