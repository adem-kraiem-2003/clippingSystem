import os
import re
import sys
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError
from typer.testing import CliRunner

from clipper.assets import AssetError, load_library
from clipper.cli import app
from clipper.motion_list import FONT_FILES, MotionList, list_html, load_motion_file, render_motion_list
from clipper.styles import load_styles
from tests.test_broll_cut import EMPTY_BROLL_MANIFEST
from tests.test_cli_campaign import config_with_assets

runner = CliRunner()
TONES = load_styles(Path(__file__).resolve().parents[1] / "config" / "styles.yaml").tones

FAKE_RENDER = """import os, pathlib, sys
assert pathlib.Path("index.html").is_file() and pathlib.Path("fonts/ariblk.ttf").is_file()
if os.environ.get("FAKE_HF_FAIL"):
    sys.exit("boom")
pathlib.Path(sys.argv[sys.argv.index("-o") + 1]).write_bytes(b"mp4")
"""


def spec(**changes) -> MotionList:
    base = {"id": "how_it_started", "description": "trois étapes", "duration_s": 6,
            "items": [{"label": "1.", "title": "Clips <on> YouTube", "at_s": 0.3},
                      {"label": "2.", "title": "Views, no money", "at_s": 2.0, "score": 2, "score_text": "$0"},
                      {"label": "3.", "title": "A business model", "at_s": 3.6, "struck_at_s": 5.0}]}
    return MotionList.model_validate({**base, **changes})


def rows(page: str) -> list[str]:
    return re.split(r'<div class="row(?=[ "])', page)[1:]


def test_the_composition_has_the_size_of_the_picture_band_and_the_duration() -> None:
    full = list_html(spec(layout="full"), TONES, 1090)
    half = list_html(spec(layout="top_half"), TONES, 1090)

    assert 'data-width="1080"' in full and 'data-height="1090"' in full and 'data-duration="6"' in full
    assert 'class="full"' in full and 'data-height="545"' in half and "--s: 0.700" in half
    assert 'data-height="1920"' in list_html(spec(), TONES)


def test_each_item_enters_at_its_time_and_a_struck_one_fades_with_its_strike() -> None:
    first, second, third = rows(list_html(spec(), TONES))

    assert "--enter:0.300s" in first and "Clips &lt;on&gt; YouTube" in first and "struck" not in first
    assert "scored" in second and "--score:0.200" in second and "meter low" in second
    assert "struck" in third and "--struck:5.000s" in third and "meter" not in third


def test_a_continuation_shows_earlier_items_at_once_and_only_animates_the_new_one() -> None:
    page = list_html(spec(intro=False, items=[{"label": "1.", "title": "A"}, {"label": "2.", "title": "B"},
                                              {"label": "3.", "title": "C", "at_s": 0.4}]), TONES)

    first, second, third = rows(page)
    assert " enter " not in first + second and " enter " in third


@pytest.mark.parametrize("changes, message", [
    ({"items": [{"label": "01", "title": "A", "at_s": 2}, {"label": "02", "title": "B", "at_s": 1}]}, "ordre"),
    ({"items": [{"label": "01", "title": "A", "at_s": 6}]}, "après la fin"),
    ({"items": [{"label": "01", "title": "A", "struck_at_s": 7}]}, "après la fin"),
    ({"items": [{"label": "01", "title": "X" * 29}]}, "28"),
    ({"id": "Bad Id"}, "pattern"),
    ({"layout": "middle"}, "layout"),
])
def test_impossible_lists_are_refused(changes, message) -> None:
    with pytest.raises(ValidationError, match=message):
        spec(**changes)


def test_an_unreadable_motion_file_is_a_user_error(tmp_path: Path) -> None:
    path = tmp_path / "lists.yaml"
    path.write_text("lists: [{id: x}]\n", encoding="utf-8")

    with pytest.raises(AssetError, match="listes animées illisibles"):
        load_motion_file(path)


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


def test_a_rendered_list_is_declared_as_original_broll(setup) -> None:
    binary, assets, fonts = setup

    output = render_motion_list(spec(), binary, assets, fonts, TONES, 1090)

    assert output == assets / "broll" / "how_it_started.mp4" and output.read_bytes() == b"mp4"
    [item] = load_library(assets).broll
    assert (item.id, item.kind, item.license, item.description) == ("how_it_started", "video", "original",
                                                                     "trois étapes")
    assert (assets / "broll" / ".motion" / "how_it_started" / "index.html").is_file()


def test_an_existing_list_is_only_rerendered_on_request_and_never_declared_twice(setup) -> None:
    binary, assets, fonts = setup
    render_motion_list(spec(), binary, assets, fonts, TONES)

    with pytest.raises(AssetError, match="existe déjà"):
        render_motion_list(spec(), binary, assets, fonts, TONES)
    render_motion_list(spec(), binary, assets, fonts, TONES, replace=True)

    assert [b.id for b in load_library(assets).broll] == ["how_it_started"]


def test_a_failed_render_leaves_no_file_and_no_entry(setup, monkeypatch) -> None:
    binary, assets, fonts = setup
    monkeypatch.setenv("FAKE_HF_FAIL", "1")

    with pytest.raises(AssetError, match="boom"):
        render_motion_list(spec(), binary, assets, fonts, TONES)

    assert not list((assets / "broll").glob("*.mp4")) and load_library(assets).broll == ()


def test_missing_hyperframes_or_fonts_are_reported(setup, tmp_path: Path) -> None:
    binary, assets, fonts = setup

    with pytest.raises(AssetError, match="HyperFrames introuvable"):
        render_motion_list(spec(), None, assets, fonts, TONES)
    with pytest.raises(AssetError, match="polices introuvables"):
        render_motion_list(spec(), binary, assets, tmp_path / "nowhere", TONES)
    assert os.listdir(assets / "broll") == ["library.yaml"]


def test_the_cli_renders_the_requested_lists_and_skips_declared_ones(setup, tmp_path: Path, monkeypatch) -> None:
    binary, assets, fonts = setup
    config_dir = config_with_assets(tmp_path)
    hardware = yaml.safe_load((config_dir / "hardware.yaml").read_text(encoding="utf-8"))
    hardware["paths"].update(hyperframes_bin=str(binary), font_file=str(fonts / FONT_FILES[0]))
    (config_dir / "hardware.yaml").write_text(yaml.safe_dump(hardware), encoding="utf-8")
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir))
    lists = tmp_path / "lists.yaml"
    lists.write_text(yaml.safe_dump({"lists": [spec().model_dump(mode="json"),
                                               spec(id="second").model_dump(mode="json")]}), encoding="utf-8")

    first = runner.invoke(app, ["assets", "motion-list", str(lists), "--only", "second"])
    again = runner.invoke(app, ["assets", "motion-list", str(lists)])
    unknown = runner.invoke(app, ["assets", "motion-list", str(lists), "--only", "nope"])

    assert first.exit_code == 0 and "second" in first.output and "how_it_started" not in first.output
    assert again.exit_code == 0 and "second : déjà déclarée" in again.output
    assert unknown.exit_code == 1 and "absents de" in unknown.output
    assert [b.id for b in load_library(assets).broll] == ["second", "how_it_started"]


def test_each_row_carries_its_tone_and_the_page_its_colours() -> None:
    page = list_html(spec(items=[{"label": "1.", "title": "Won", "tone": "green"},
                                 {"label": "2.", "title": "Lost", "tone": "red", "at_s": 1.0}]), TONES)

    first, second = rows(page)
    assert "tone-green" in first and "tone-red" in second
    assert f"--green: {TONES.green.color}" in page and f"--red: {TONES.red.color}" in page
