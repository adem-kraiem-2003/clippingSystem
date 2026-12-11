import sys
from pathlib import Path

import cv2
import numpy as np
import pytest
import yaml
from pydantic import ValidationError
from typer.testing import CliRunner

from clipper.assets import AssetError, load_library
from clipper.broll_cut import append_broll_entry
from clipper.cli import app
from clipper.motion_image import HaloImage, card_size, halo_html, load_halo_file, render_halo_image
from tests.test_broll_cut import EMPTY_BROLL_MANIFEST
from tests.test_cli_campaign import config_with_assets

runner = CliRunner()
FAKE_RENDER = """import pathlib, sys
assert pathlib.Path("index.html").is_file() and pathlib.Path("photo.jpg").is_file()
pathlib.Path(sys.argv[sys.argv.index("-o") + 1]).write_bytes(b"mp4")
"""


def spec(**changes) -> HaloImage:
    return HaloImage.model_validate({"id": "halo_dolphin", "description": "un dauphin", "image": "web_dolphin",
                                     "duration_s": 2.0, **changes})


@pytest.fixture
def setup(tmp_path: Path) -> tuple[Path, Path]:
    assets = tmp_path / "assets"
    (assets / "broll").mkdir(parents=True)
    manifest = assets / "broll" / "library.yaml"
    manifest.write_text(EMPTY_BROLL_MANIFEST, encoding="utf-8")
    cv2.imwrite(str(assets / "broll" / "web_dolphin.jpg"), np.full((100, 150, 3), 90, np.uint8))
    append_broll_entry(manifest, {"id": "web_dolphin", "file": "web_dolphin.jpg", "kind": "image",
                                  "description": "dauphin", "license": "cc-by", "source": "Wikimedia Commons : test",
                                  "attribution": "Photo : Jane Doe, CC BY"})
    script = tmp_path / "fake_hf.py"
    script.write_text(FAKE_RENDER, encoding="utf-8")
    if sys.platform == "win32":
        binary = tmp_path / "hyperframes.cmd"
        binary.write_text(f'@"{sys.executable}" "{script}" %*\n', encoding="utf-8")
    else:
        binary = tmp_path / "hyperframes"
        binary.write_text(f'#!/bin/sh\nexec "{sys.executable}" "{script}" "$@"\n', encoding="utf-8")
        binary.chmod(0o755)
    return binary, assets


def test_the_card_keeps_the_photo_ratio_inside_the_video() -> None:
    wide = card_size((1280, 857), (1080, 545))
    tall = card_size((800, 1200), (1080, 545))

    assert wide[0] <= 0.8 * 1080 + 1 and wide[1] <= 0.84 * 545 + 1
    assert wide[0] / wide[1] == pytest.approx(1280 / 857, abs=0.01)
    assert tall[1] <= 0.84 * 545 + 1 and tall[0] / tall[1] == pytest.approx(800 / 1200, abs=0.01)


def test_the_page_has_the_video_size_the_colour_and_a_centred_card() -> None:
    page = halo_html(spec(color="#39E75F"), "photo.jpg", (1280, 857), 1090)

    card_w, card_h = card_size((1280, 857), (1080, 545))
    assert 'data-width="1080"' in page and 'data-height="545"' in page and 'data-duration="2"' in page
    assert "--halo: #39E75F" in page and "--halo-rgb: 57,231,95" in page
    assert f"left: {(1080 - card_w) // 2}px" in page and f"top: {(545 - card_h) // 2}px" in page
    assert 'src="photo.jpg"' in page


@pytest.mark.parametrize("changes, message", [
    ({"color": "green"}, "pattern"),
    ({"id": "Bad Id"}, "pattern"),
    ({"duration_s": 30}, "less than or equal"),
    ({"layout": "middle"}, "layout"),
])
def test_impossible_images_are_refused(changes, message) -> None:
    with pytest.raises(ValidationError, match=message):
        spec(**changes)


def test_the_video_inherits_the_licence_the_attribution_and_the_source_of_the_photo(setup) -> None:
    binary, assets = setup

    output = render_halo_image(spec(), binary, assets, 1090)

    assert output == assets / "broll" / "halo_dolphin.mp4" and output.read_bytes() == b"mp4"
    video = next(b for b in load_library(assets).broll if b.id == "halo_dolphin")
    assert (video.kind, video.license, video.attribution) == ("video", "cc-by", "Photo : Jane Doe, CC BY")
    assert "web_dolphin" in video.source and "Wikimedia Commons : test" in video.source


def test_an_unknown_or_non_image_asset_is_refused(setup) -> None:
    binary, assets = setup

    with pytest.raises(AssetError, match="absente de la bibliothèque"):
        render_halo_image(spec(image="nope"), binary, assets, 1090)
    assert not list((assets / "broll").glob("halo_*.mp4"))


def test_an_unreadable_images_file_is_a_user_error(tmp_path: Path) -> None:
    path = tmp_path / "images.yaml"
    path.write_text("images: [{id: x}]\n", encoding="utf-8")

    with pytest.raises(AssetError, match="images à halo illisibles"):
        load_halo_file(path)


def test_the_cli_renders_the_requested_images_and_skips_declared_ones(setup, tmp_path: Path, monkeypatch) -> None:
    binary, assets = setup
    config_dir = config_with_assets(tmp_path)
    hardware = yaml.safe_load((config_dir / "hardware.yaml").read_text(encoding="utf-8"))
    hardware["paths"].update(hyperframes_bin=str(binary))
    (config_dir / "hardware.yaml").write_text(yaml.safe_dump(hardware), encoding="utf-8")
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_dir))
    images = tmp_path / "images.yaml"
    images.write_text(yaml.safe_dump({"images": [spec().model_dump(mode="json")]}), encoding="utf-8")

    first = runner.invoke(app, ["assets", "motion-image", str(images)])
    again = runner.invoke(app, ["assets", "motion-image", str(images)])
    unknown = runner.invoke(app, ["assets", "motion-image", str(images), "--only", "nope"])

    assert first.exit_code == 0 and "halo_dolphin" in first.output
    assert again.exit_code == 0 and "déjà déclarée" in again.output
    assert unknown.exit_code == 1 and "absents de" in unknown.output
