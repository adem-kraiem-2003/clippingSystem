import os
import shutil
import subprocess
import sys
from pathlib import Path

import yaml
from typer.testing import CliRunner

from clipper.cli import app
from tests.conftest import REPO

runner = CliRunner()


def config_dir_for(tmp_path: Path) -> Path:
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    hardware = yaml.safe_load((REPO / "config" / "hardware.yaml").read_text(encoding="utf-8"))
    hardware["paths"]["projects_dir"] = str(tmp_path / "projects")
    (config_dir / "hardware.yaml").write_text(yaml.safe_dump(hardware), encoding="utf-8")
    shutil.copy(REPO / "config" / "pipeline.yaml", config_dir / "pipeline.yaml")
    shutil.copy(REPO / "config" / "styles.yaml", config_dir / "styles.yaml")
    shutil.copy(REPO / "config" / "campaigns.yaml", config_dir / "campaigns.yaml")
    return config_dir


def test_help_prints_unicode_even_on_a_cp1252_console() -> None:
    result = subprocess.run([sys.executable, "-m", "clipper", "--help"], capture_output=True,
                            env={**os.environ, "PYTHONIOENCODING": "cp1252"})

    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")[-400:]
    assert "→" in result.stdout.decode("utf-8")


def test_new_with_a_local_file_creates_a_project(tmp_path: Path, sample_video: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir_for(tmp_path)))

    result = runner.invoke(app, ["new", str(sample_video), "--name", "demo"])

    assert result.exit_code == 0, result.output
    assert (tmp_path / "projects" / "demo" / "project.json").is_file()
    assert "demo" in result.output


def test_new_with_a_missing_file_fails_with_a_readable_message(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir_for(tmp_path)))

    result = runner.invoke(app, ["new", str(tmp_path / "absent.mp4")])

    assert result.exit_code == 1
    assert "introuvable" in result.output
    assert "Traceback" not in result.output


def test_plan_validate_approve_extract_and_status_chain(tmp_path: Path, sample_video: Path, toolchain,
                                                        make_settings, monkeypatch) -> None:
    from tests.test_extract import CLIP, transcribed_project

    config_dir = config_dir_for(tmp_path)
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir))
    transcribed_project(tmp_path, sample_video, toolchain, make_settings(tmp_path / "projects"),
                        {**CLIP, "status": "proposed"})

    validated = runner.invoke(app, ["plan", "validate", "demo"])
    refused = runner.invoke(app, ["extract", "demo"])
    approved = runner.invoke(app, ["plan", "approve", "demo", "--all"])
    extracted = runner.invoke(app, ["extract", "demo"])
    status = runner.invoke(app, ["status", "demo"])

    assert validated.exit_code == 0 and "clip_001" in validated.output
    assert refused.exit_code == 1 and "approuvé" in refused.output
    assert approved.exit_code == 0 and "approuvé" in approved.output
    assert extracted.exit_code == 0 and "ok" in extracted.output
    assert status.exit_code == 0 and "[x] Extraction" in status.output
    assert (tmp_path / "projects" / "demo" / "REPORT.md").is_file()


def test_plan_validate_exits_with_an_error_when_the_plan_is_invalid(tmp_path: Path, sample_video: Path,
                                                                    toolchain, make_settings, monkeypatch) -> None:
    from tests.test_extract import CLIP, transcribed_project

    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir_for(tmp_path)))
    transcribed_project(tmp_path, sample_video, toolchain, make_settings(tmp_path / "projects"),
                        {**CLIP, "start": 5.0, "end": 4.0})

    result = runner.invoke(app, ["plan", "validate", "demo"])

    assert result.exit_code == 1
    assert "ERREUR" in result.output


def test_signals_then_frames_commands(tmp_path: Path, sample_video: Path, toolchain, make_settings,
                                      monkeypatch) -> None:
    from tests.test_signals import project_with_signal_inputs

    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir_for(tmp_path)))
    project_with_signal_inputs(tmp_path, sample_video, toolchain, make_settings(tmp_path / "projects"))

    signals = runner.invoke(app, ["signals", "demo", "--no-comments"])
    zone_sheet = runner.invoke(app, ["frames", "demo", "1"])
    range_sheet = runner.invoke(app, ["frames", "demo", "--at", "0:01", "--to", "0:05"])
    unreadable = runner.invoke(app, ["frames", "demo", "--at", "demain", "--to", "0:05"])

    assert signals.exit_code == 0 and "Zones chaudes" in signals.output
    assert zone_sheet.exit_code == 0 and "zone_01.jpg" in zone_sheet.output
    assert range_sheet.exit_code == 0 and "range_1-5.jpg" in range_sheet.output
    assert unreadable.exit_code == 1 and "illisible" in unreadable.output


def test_projects_lists_existing_projects(tmp_path: Path, sample_video: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir_for(tmp_path)))
    runner.invoke(app, ["new", str(sample_video), "--name", "demo"])

    result = runner.invoke(app, ["projects"])

    assert result.exit_code == 0
    assert "demo" in result.output
