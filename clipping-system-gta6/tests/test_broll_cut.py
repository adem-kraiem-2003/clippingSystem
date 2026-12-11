import json
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml
from typer.testing import CliRunner

from clipper.assets import AssetError, asset_problems, load_library
from clipper.broll_cut import append_broll_entry, cut_broll
from clipper.cli import app
from clipper.config import load_settings
from clipper.probe import probe_media
from clipper.project import Rights, SourceInfo, create_project, load_project, save_project
from tests.conftest import REPO
from tests.test_cli_campaign import config_with_assets

runner = CliRunner()
EMPTY_BROLL_MANIFEST = ("# Images et vidéos d'illustration (B-roll). Rien n'est téléchargé automatiquement.\n"
                        "# Exemple :\n#   - {id: balloons_sky, file: balloons_sky.jpg, kind: image}\nitems: []\n")


def prepare(tmp_path: Path, monkeypatch, sample_video: Path | None = None, toolchain=None, rights: str = "permission",
            campaign: str | None = "juvon") -> Path:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    assets = tmp_path / "assets"
    for kind in ("sfx", "music", "broll"):
        (assets / kind).mkdir(parents=True)
    for kind in ("sfx", "music"):
        shutil.copy(REPO / "assets" / kind / "library.yaml", assets / kind / "library.yaml")
    (assets / "broll" / "library.yaml").write_text(EMPTY_BROLL_MANIFEST, encoding="utf-8")
    source = SourceInfo(kind="file", reference=str(sample_video or "x.mp4"), title="Spending 9,700 in 72 hours",
                        channel="CantFindJuvon")
    project_dir = tmp_path / "projects" / "demo"
    create_project(project_dir, source, Rights(status=rights))
    media = probe_media(toolchain.ffprobe, sample_video) if sample_video else None
    save_project(project_dir, load_project(project_dir).model_copy(update={"media": media, "campaign": campaign}))
    return assets


@pytest.fixture
def assets(tmp_path: Path, sample_video: Path, toolchain, monkeypatch) -> Path:
    return prepare(tmp_path, monkeypatch, sample_video, toolchain)


def cut(at: str, to: str, asset_id: str = "ok_id", description: str = "un plan"):
    return runner.invoke(app, ["assets", "broll-cut", "demo", "--at", at, "--to", to, "--id", asset_id,
                               "--description", description])


def streams_of(toolchain, path: Path) -> dict:
    output = subprocess.run([str(toolchain.ffprobe), "-v", "error", "-show_streams", "-show_format", "-of", "json",
                             str(path)], capture_output=True, text=True, check=True).stdout
    return json.loads(output)


def test_a_cut_makes_a_silent_clip_of_the_requested_length_and_declares_it_in_the_library(assets, toolchain) -> None:
    result = cut("1", "3.5", "pina_colada", "un verre sur la table")

    assert result.exit_code == 0, result.output
    probed = streams_of(toolchain, assets / "broll" / "pina_colada.mp4")
    assert [s["codec_type"] for s in probed["streams"]] == ["video"]
    assert float(probed["format"]["duration"]) == pytest.approx(2.5, abs=0.2)
    item = next(b for b in load_library(assets).broll if b.id == "pina_colada")
    assert (item.kind, item.license, item.file) == ("video", "licensed", "pina_colada.mp4")
    assert "Spending 9,700" in item.source and "juvon" in item.source
    assert asset_problems(item, assets / "broll") == []


def test_the_manifest_keeps_its_comments_and_older_entries(assets) -> None:
    cut("0", "2", "first", "premier")
    cut("2", "4", "second", "deuxième")

    text = (assets / "broll" / "library.yaml").read_text(encoding="utf-8")
    assert text.startswith("# Images et vidéos d'illustration") and "items: []" not in text
    assert [b["id"] for b in yaml.safe_load(text)["items"]] == ["first", "second"]


@pytest.mark.parametrize("at, to, asset_id, message", [
    ("3", "2", "ok_id", "suivre"),
    ("1", "99", "ok_id", "durée de la source"),
    ("-1", "2", "ok_id", "durée de la source"),
    ("abc", "2", "ok_id", "horodatage"),
    ("1", "2", "Bad Id", "identifiant"),
])
def test_invalid_bounds_or_ids_are_refused_without_writing_anything(assets, at, to, asset_id, message) -> None:
    result = cut(at, to, asset_id)

    assert result.exit_code == 1 and message in result.output
    assert not list((assets / "broll").glob("*.mp4"))
    assert "items: []" in (assets / "broll" / "library.yaml").read_text(encoding="utf-8")


def test_an_existing_id_is_never_overwritten(assets) -> None:
    cut("0", "2", "same", "a")
    before = (assets / "broll" / "same.mp4").read_bytes()

    again = cut("1", "3", "same", "b")

    assert again.exit_code == 1 and "existe déjà" in again.output
    assert (assets / "broll" / "same.mp4").read_bytes() == before


@pytest.mark.parametrize("rights", ["unknown", "creative_commons"])
def test_unknown_or_attribution_bound_rights_are_refused(tmp_path, sample_video, toolchain, monkeypatch, rights) -> None:
    assets = prepare(tmp_path, monkeypatch, sample_video, toolchain, rights=rights)

    result = cut("0", "2")

    assert result.exit_code == 1 and "droits" in result.output
    assert not list((assets / "broll").glob("*.mp4"))


def test_own_footage_is_declared_user_owned_even_without_a_campaign(tmp_path, sample_video, toolchain,
                                                                    monkeypatch) -> None:
    assets = prepare(tmp_path, monkeypatch, sample_video, toolchain, rights="own", campaign=None)

    result = cut("0", "2", "mine", "à moi")

    assert result.exit_code == 0, result.output
    item = load_library(assets).broll[0]
    assert item.license == "user-owned" and "sans campagne" in item.source


def test_a_manifest_the_new_entry_would_break_is_left_untouched(tmp_path: Path) -> None:
    manifest = tmp_path / "library.yaml"
    manifest.write_text("# note\nitems:\n  - {id: a, file: a.mp4, kind: video, description: x, license: original, "
                        "source: s}\n", encoding="utf-8")
    before = manifest.read_text(encoding="utf-8")

    with pytest.raises(AssetError):
        append_broll_entry(manifest, {"id": "b", "file": "b.mp4", "kind": "video", "description": "x",
                                      "license": "nonsense", "source": "s", "attribution": None})

    assert manifest.read_text(encoding="utf-8") == before


def test_cutting_needs_a_project_with_its_media_probed(tmp_path, toolchain, monkeypatch) -> None:
    assets = prepare(tmp_path, monkeypatch)

    with pytest.raises(AssetError, match="média"):
        cut_broll(tmp_path / "projects" / "demo", load_settings(REPO / "config"), toolchain, assets, 0.0, 2.0, "x", "x")
