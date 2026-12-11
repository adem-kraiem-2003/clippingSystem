import json
from pathlib import Path

import cv2
import numpy as np
import pytest

from clipper.campaigns import load_campaigns
from clipper.render_models import WatermarkSpec
from clipper.watermark import (
    WatermarkError,
    contrast_masks,
    displayed_size,
    install_watermark,
    load_watermark,
    manifest_path,
    overlay_graph,
    overlay_input,
    placement,
    placement_problems,
    read_rgba,
    resolve_watermark,
    write_placeholder,
)

RULE = load_campaigns(Path(__file__).resolve().parents[1] / "config" / "campaigns.yaml")["curious_mike"].watermark


def write_png(path: Path, image: np.ndarray) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imencode(".png", image)[1].tofile(str(path))
    return path


def mark_image(width: int = 1000, height: int = 250) -> np.ndarray:
    image = np.zeros((height, width, 4), np.uint8)
    image[:, :, :3] = 255
    image[80:170, 100:900, 3] = 255
    return image


def spec(aspect: float = 4.0, **changes) -> WatermarkSpec:
    values = dict(file="mark.png", sha256="x", origin="official", aspect=aspect, width_fraction=0.38, left=0.31,
                  top=0.53, right=0.69, bottom=0.59)
    return WatermarkSpec(**{**values, **changes})


def test_a_transparent_png_is_accepted(tmp_path: Path) -> None:
    path = write_png(tmp_path / "mark.png", mark_image())

    assert read_rgba(path).shape == (250, 1000, 4)


def test_a_png_on_a_solid_background_is_refused(tmp_path: Path) -> None:
    opaque = mark_image()
    opaque[:, :, 3] = 255

    with pytest.raises(WatermarkError, match="fond non transparent"):
        read_rgba(write_png(tmp_path / "opaque.png", opaque))
    with pytest.raises(WatermarkError, match="transparence"):
        read_rgba(write_png(tmp_path / "flat.png", np.full((50, 200, 3), 255, np.uint8)))
    with pytest.raises(WatermarkError, match="illisible"):
        read_rgba(tmp_path / "missing.png")


def test_installing_the_official_file_records_its_origin_and_hash(tmp_path: Path) -> None:
    source = write_png(tmp_path / "download" / "YT MPJ.png", mark_image())

    installed = install_watermark(tmp_path / "assets", RULE, source)

    assert installed.origin == "official"
    assert (tmp_path / "assets" / RULE.file).is_file()
    assert json.loads(manifest_path(tmp_path / "assets", RULE).read_text(encoding="utf-8"))["origin"] == "official"


def test_a_file_changed_after_installation_is_no_longer_official(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    install_watermark(assets, RULE, write_png(tmp_path / "mark.png", mark_image()))

    write_png(assets / RULE.file, mark_image(width=1200))

    assert load_watermark(assets, RULE).origin == "unverified"


def test_a_file_dropped_without_a_manifest_is_unverified(tmp_path: Path) -> None:
    write_png(tmp_path / "assets" / RULE.file, mark_image())

    assert load_watermark(tmp_path / "assets", RULE).origin == "unverified"


def test_a_missing_watermark_points_to_the_install_command(tmp_path: Path) -> None:
    with pytest.raises(WatermarkError, match="clipper campaign watermark"):
        load_watermark(tmp_path, RULE)


def test_the_placeholder_is_marked_as_such_and_never_replaces_the_official_file(tmp_path: Path, toolchain) -> None:
    assets = tmp_path / "assets"

    placeholder = write_placeholder(toolchain.ffmpeg, toolchain.font_file, assets, RULE)

    assert placeholder.origin == "placeholder" and placeholder.image.shape[2] == 4
    install_watermark(assets, RULE, write_png(tmp_path / "official.png", mark_image()))
    with pytest.raises(WatermarkError, match="officiel"):
        write_placeholder(toolchain.ffmpeg, toolchain.font_file, assets, RULE)


def test_the_default_placement_is_inside_the_frame_and_clear_of_the_corners() -> None:
    box = placement(RULE, 1000 / 260)

    assert placement_problems(RULE, box) == []
    assert box.right - box.left == pytest.approx(RULE.width_fraction)


@pytest.mark.parametrize("x, y, message", [
    (0.1, 0.05, "angles"),
    (0.9, 0.95, "angles"),
    (0.5, 0.995, "bord"),
    (0.02, 0.5, "bord"),
])
def test_a_placement_in_a_corner_or_off_the_edge_is_refused(x: float, y: float, message: str) -> None:
    box = placement(RULE.model_copy(update={"x": x, "y": y}), 4.0)

    assert any(message in problem for problem in placement_problems(RULE, box))


def test_resolving_keeps_the_file_identity_and_warns_when_the_png_is_small(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    install_watermark(assets, RULE, write_png(tmp_path / "small.png", mark_image(width=200, height=50)))

    resolution = resolve_watermark(assets, RULE)

    assert resolution.spec.origin == "official" and resolution.spec.aspect == pytest.approx(4.0)
    assert resolution.errors == [] and any("flou" in w for w in resolution.warnings)


def test_the_overlay_graph_scales_the_file_to_the_render_size_and_puts_it_after_the_text() -> None:
    graph = overlay_graph("ass=filename='a.ass'", "format=yuv420p", spec(), 540, 960, 2)

    assert graph.index("ass=filename") < graph.index("overlay=")
    assert "scale=205:51" in graph and "overlay=x=167:y=509" in graph
    assert graph.endswith("[video]")
    assert overlay_input(spec(), 30)[-2:] == ["-i", "mark.png"]
    assert displayed_size(spec(), 1080) == (410, 102)


def test_contrast_masks_separate_the_letters_from_the_clear_background(tmp_path: Path) -> None:
    assets = tmp_path / "assets"
    install_watermark(assets, RULE, write_png(tmp_path / "mark.png", mark_image()))
    resolved = resolve_watermark(assets, RULE).spec

    masks = contrast_masks(resolved, 1080, 1920)

    assert masks.polarity == 1.0
    assert masks.core.sum() > 0 and masks.background.sum() > 0
    assert not (masks.core & masks.background).any()
    assert masks.background[0, 0]
