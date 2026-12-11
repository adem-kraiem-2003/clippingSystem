"""Le drapeau `--no-catalog` de « clipper motion verify » doit être l'état par défaut (l'expérimentation n'écrit pas le
catalogue) : régression du pair de drapeaux typer inversé (« --no-catalog » valait vrai et écrivait le fichier réel)."""
from pathlib import Path
import shutil

from typer.testing import CliRunner

import clipper.cli_motion as cli_motion
from tests.test_cli import config_dir_for  # noqa: F401
from tests.conftest import REPO

runner = CliRunner()


def test_verify_chooses_catalog_writing_explicitly(tmp_path: Path, monkeypatch) -> None:
    captures: list[Path | None] = []

    def stub(settings, toolchain, loaded, project_dir, only, file, catalog_file, *args, **kwargs):
        captures.append(catalog_file)
        return {"report": Path("."), "outcomes": {}, "updated": [], "reel": None, "sheets": []}

    (tmp_path / "projects" / "demo").mkdir(parents=True)
    (tmp_path / "projects" / "demo" / "project.json").write_text("{}", encoding="utf-8")
    config = config_dir_for(tmp_path)
    shutil.copy(REPO / "config" / "motions.yaml", config / "motions.yaml")
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config))
    monkeypatch.setattr(cli_motion, "run_verify", stub)
    from clipper.cli import app

    assert runner.invoke(app, ["motion", "verify", "demo", "--no-catalog", "--file", "maquette.yaml"]).exit_code == 0
    assert runner.invoke(app, ["motion", "verify", "demo", "--file", "maquette.yaml"]).exit_code == 0
    assert runner.invoke(app, ["motion", "verify", "demo", "--catalog-update", "--file",
                               "maquette.yaml"]).exit_code == 0

    assert [None, None, tmp_path / "config" / "motions.yaml"] == captures
