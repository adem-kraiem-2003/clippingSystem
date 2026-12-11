import shutil
from pathlib import Path

import cv2
import numpy as np
import yaml
from typer.testing import CliRunner

from clipper.cli import app
from clipper.project import Rights, SourceInfo, create_project, load_project
from tests.conftest import REPO

runner = CliRunner()


def config_with_assets(tmp_path: Path) -> Path:
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    hardware = yaml.safe_load((REPO / "config" / "hardware.yaml").read_text(encoding="utf-8"))
    hardware["paths"]["projects_dir"] = str(tmp_path / "projects")
    hardware["paths"]["assets_dir"] = str(tmp_path / "assets")
    (config_dir / "hardware.yaml").write_text(yaml.safe_dump(hardware), encoding="utf-8")
    for name in ("pipeline.yaml", "styles.yaml", "campaigns.yaml"):
        shutil.copy(REPO / "config" / name, config_dir / name)
    return config_dir


def project_titled(tmp_path: Path, title: str, rights: str = "permission") -> None:
    create_project(tmp_path / "projects" / "demo", SourceInfo(kind="file", reference="x.mp4", title=title),
                   Rights(status=rights))


def transparent_png(path: Path) -> Path:
    image = np.zeros((250, 1000, 4), np.uint8)
    image[:, :, :3] = 255
    image[80:170, 100:900, 3] = 255
    cv2.imencode(".png", image)[1].tofile(str(path))
    return path


def test_campaign_list_shows_the_rules_and_that_the_watermark_is_missing(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))

    result = runner.invoke(app, ["campaign", "list"])

    assert result.exit_code == 0, result.output
    assert "curious_mike" in result.output and "20 à 60 s" in result.output
    assert "filigrane introuvable" in result.output


def test_campaign_list_describes_juvon_without_a_watermark_and_with_the_face_rule(tmp_path: Path,
                                                                                  monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))

    result = runner.invoke(app, ["campaign", "list"])

    assert "juvon" in result.output and "10 à 90 s" in result.output
    assert "non exigé" in result.output and "au moins 75%" in result.output
    assert "mention obligatoire @dwnengine, @cantfindjuvon" in result.output


def test_a_campaign_without_watermark_refuses_the_watermark_command(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))

    result = runner.invoke(app, ["campaign", "watermark", "juvon", "--placeholder"])

    assert result.exit_code == 1 and "n'exige pas de filigrane" in result.output


def test_using_juvon_accepts_his_channel_or_a_file_name_and_refuses_other_sources(tmp_path: Path,
                                                                                  monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    project_titled(tmp_path, "Some other podcast")
    refused = runner.invoke(app, ["campaign", "use", "demo", "juvon"])
    shutil.rmtree(tmp_path / "projects" / "demo")

    project_titled(tmp_path, "Juvon raw footage 03")
    by_name = runner.invoke(app, ["campaign", "use", "demo", "juvon"])
    shutil.rmtree(tmp_path / "projects" / "demo")

    create_project(tmp_path / "projects" / "demo", SourceInfo(kind="url", reference="https://example.com/v",
                                                              title="How I spend money", channel="CantFindJuvon"),
                   Rights(status="permission"))
    by_channel = runner.invoke(app, ["campaign", "use", "demo", "juvon"])

    assert refused.exit_code == 1 and "hors campagne" in refused.output
    assert by_name.exit_code == 0 and by_channel.exit_code == 0
    assert load_project(tmp_path / "projects" / "demo").campaign == "juvon"


def test_the_placeholder_is_generated_for_previews_and_the_official_file_replaces_it(tmp_path: Path,
                                                                                       toolchain, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))

    placeholder = runner.invoke(app, ["campaign", "watermark", "curious_mike", "--placeholder"])
    official = runner.invoke(app, ["campaign", "watermark", "curious_mike", "--file",
                                   str(transparent_png(tmp_path / "supplied.png"))])
    refused = runner.invoke(app, ["campaign", "watermark", "curious_mike", "--placeholder"])

    assert placeholder.exit_code == 0 and "placeholder" in placeholder.output and "aperçus seulement" in placeholder.output
    assert official.exit_code == 0 and "officiel" in official.output
    assert refused.exit_code == 1 and "déjà installé" in refused.output


def test_file_and_placeholder_cannot_be_combined(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))

    result = runner.invoke(app, ["campaign", "watermark", "curious_mike", "--placeholder", "--file",
                                 str(tmp_path / "x.png")])

    assert result.exit_code == 1 and "s'excluent" in result.output


def test_using_a_campaign_checks_the_episode_and_can_be_switched_off(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    project_titled(tmp_path, "The REAL Sky Bri Why She Quit")

    refused = runner.invoke(app, ["campaign", "use", "demo", "curious_mike"])
    assert refused.exit_code == 1 and "hors campagne" in refused.output
    assert load_project(tmp_path / "projects" / "demo").campaign is None

    shutil.rmtree(tmp_path / "projects" / "demo")
    project_titled(tmp_path, "Trae Young Opens Up About Leaving Atlanta")
    activated = runner.invoke(app, ["campaign", "use", "demo", "curious_mike"])
    shown = runner.invoke(app, ["campaign", "use", "demo"])
    disabled = runner.invoke(app, ["campaign", "use", "demo", "--off"])

    assert activated.exit_code == 0 and "activée" in activated.output
    assert "curious_mike" in shown.output
    assert disabled.exit_code == 0 and load_project(tmp_path / "projects" / "demo").campaign is None


def test_an_unknown_campaign_name_is_reported(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    project_titled(tmp_path, "Trae Young")

    result = runner.invoke(app, ["campaign", "use", "demo", "curious_mik"])

    assert result.exit_code == 1 and "campagne inconnue" in result.output
