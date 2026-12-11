import sys
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError
from typer.testing import CliRunner

from clipper.assets import AssetError, load_library
from clipper.cli import app
from clipper.motion_list import FONT_FILES
from clipper.motion_money import MoneyBurst, load_money_file, money_html, particles, render_money_burst
from tests.test_broll_cut import EMPTY_BROLL_MANIFEST
from tests.test_cli_campaign import config_with_assets

runner = CliRunner()
FAKE_RENDER = """import pathlib, sys
assert pathlib.Path("index.html").is_file() and pathlib.Path("fonts/ariblk.ttf").is_file()
pathlib.Path(sys.argv[sys.argv.index("-o") + 1]).write_bytes(b"mp4")
"""


def burst(**changes) -> MoneyBurst:
    return MoneyBurst.model_validate({"id": "money_burst", "description": "argent", **changes})


@pytest.fixture
def setup(tmp_path: Path) -> tuple[Path, Path, Path]:
    assets = tmp_path / "assets"
    (assets / "broll").mkdir(parents=True)
    (assets / "broll" / "library.yaml").write_text(EMPTY_BROLL_MANIFEST, encoding="utf-8")
    fonts = tmp_path / "fonts"
    fonts.mkdir()
    for name in FONT_FILES:
        (fonts / name).write_bytes(b"font")
    script = tmp_path / "fake_hf.py"
    script.write_text(FAKE_RENDER, encoding="utf-8")
    if sys.platform == "win32":
        binary = tmp_path / "hyperframes.cmd"
        binary.write_text(f'@"{sys.executable}" "{script}" %*\n', encoding="utf-8")
    else:
        binary = tmp_path / "hyperframes"
        binary.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        binary.chmod(0o755)
    return binary, assets, fonts


def test_the_particles_are_reproducible_and_leave_from_the_lower_middle_of_the_picture() -> None:
    first = particles(burst(bills=5, coins=3), 1080, 1090)

    assert first == particles(burst(bills=5, coins=3), 1080, 1090)
    assert first != particles(burst(bills=5, coins=3, seed=8), 1080, 1090)
    assert [p.kind for p in first] == ["bill"] * 5 + ["coin"] * 3
    assert all(abs(p.x0 - 540) <= 60 and p.y0 == round(0.62 * 1090) for p in first)
    assert all(p.y1 < p.y0 and p.y2 > p.y1 and 0 <= p.delay_s <= 0.12 for p in first)
    assert all(0 <= p.x1 <= 1080 and 0 <= p.y1 <= 1090 for p in first)


def test_the_page_has_the_overlay_size_the_duration_and_every_particle() -> None:
    page = money_html(burst(bills=4, coins=2, duration_s=1.2), 1090)

    assert 'data-width="1080"' in page and 'data-height="1090"' in page and 'data-duration="1.2"' in page
    assert page.count('class="p bill"') == 4 and page.count('class="p coin"') == 2
    assert '<div class="mega">$</div>' in page


@pytest.mark.parametrize("changes, message", [
    ({"bills": 99}, "less than or equal"),
    ({"duration_s": 0.2}, "greater than"),
    ({"id": "Bad Id"}, "pattern"),
])
def test_impossible_bursts_are_refused(changes, message) -> None:
    with pytest.raises(ValidationError, match=message):
        burst(**changes)


def test_the_rendered_effect_is_declared_as_original_broll(setup) -> None:
    binary, assets, fonts = setup

    output = render_money_burst(burst(), binary, assets, fonts, 1090)

    assert output == assets / "broll" / "money_burst.mp4" and output.read_bytes() == b"mp4"
    [item] = load_library(assets).broll
    assert (item.id, item.kind, item.license) == ("money_burst", "video", "original")


def test_missing_fonts_are_reported_before_any_render(setup, tmp_path: Path) -> None:
    binary, assets, _ = setup

    with pytest.raises(AssetError, match="polices introuvables"):
        render_money_burst(burst(), binary, assets, tmp_path / "nowhere", 1090)
    assert not list((assets / "broll").glob("*.mp4"))


def test_an_unreadable_effects_file_is_a_user_error(tmp_path: Path) -> None:
    path = tmp_path / "bursts.yaml"
    path.write_text("bursts: [{id: x}]\n", encoding="utf-8")

    with pytest.raises(AssetError, match="effets argent illisibles"):
        load_money_file(path)


def test_the_cli_renders_the_requested_effects(setup, tmp_path: Path, monkeypatch) -> None:
    binary, assets, fonts = setup
    config_dir = config_with_assets(tmp_path)
    hardware = yaml.safe_load((config_dir / "hardware.yaml").read_text(encoding="utf-8"))
    hardware["paths"].update(hyperframes_bin=str(binary), font_file=str(fonts / FONT_FILES[0]))
    (config_dir / "hardware.yaml").write_text(yaml.safe_dump(hardware), encoding="utf-8")
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir))
    bursts = tmp_path / "bursts.yaml"
    bursts.write_text(yaml.safe_dump({"bursts": [burst().model_dump(mode="json")]}), encoding="utf-8")

    first = runner.invoke(app, ["assets", "motion-money", str(bursts)])
    again = runner.invoke(app, ["assets", "motion-money", str(bursts)])

    assert first.exit_code == 0 and "money_burst" in first.output
    assert again.exit_code == 0 and "déjà déclarée" in again.output
