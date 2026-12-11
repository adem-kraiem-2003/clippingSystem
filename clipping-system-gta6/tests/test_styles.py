from pathlib import Path
from typing import get_args

import pytest
import yaml
from pydantic import ValidationError

from clipper.styles import ass_color, load_styles, safe_text_width
from clipper.vocab import CaptionPresetName, OverlayStyleName, ProfileName, StrategyName

REPO_STYLES = Path(__file__).resolve().parents[1] / "config" / "styles.yaml"


def _write_variant(tmp_path: Path, change) -> Path:
    data = yaml.safe_load(REPO_STYLES.read_text(encoding="utf-8"))
    change(data)
    path = tmp_path / "styles.yaml"
    path.write_text(yaml.safe_dump(data, allow_unicode=True), encoding="utf-8")
    return path


def test_repo_styles_define_every_name_of_the_closed_vocabulary() -> None:
    styles = load_styles(REPO_STYLES)

    assert set(styles.profiles) == set(get_args(ProfileName))
    assert set(styles.strategies) == set(get_args(StrategyName))
    assert set(styles.caption_presets) == set(get_args(CaptionPresetName))
    assert set(styles.overlay_styles) == set(get_args(OverlayStyleName))


def test_ass_color_turns_rgb_hex_into_ass_bgr_with_alpha() -> None:
    assert ass_color("#FFD60A") == "&H000AD6FF"
    assert ass_color("#ff0000", alpha=0x80) == "&H800000FF"


def test_styles_reject_a_missing_profile(tmp_path: Path) -> None:
    path = _write_variant(tmp_path, lambda data: data["profiles"].pop("DARK"))

    with pytest.raises(ValidationError, match="DARK"):
        load_styles(path)


def test_styles_reject_a_strategy_that_names_an_unknown_caption_preset(tmp_path: Path) -> None:
    def change(data: dict) -> None:
        data["strategies"]["MINIMAL"]["caption_presets"] = ["clean", "comic_sans"]

    with pytest.raises(ValidationError, match="comic_sans"):
        load_styles(_write_variant(tmp_path, change))


def test_styles_reject_a_badly_written_colour(tmp_path: Path) -> None:
    path = _write_variant(tmp_path, lambda data: data["profiles"]["DEFAULT"].update(accent="yellow"))

    with pytest.raises(ValidationError):
        load_styles(path)


def test_safe_text_width_keeps_centred_text_clear_of_the_widest_side_margin() -> None:
    styles = load_styles(REPO_STYLES)
    zone = styles.identity.safe_zone

    width = safe_text_width(styles, 1080)

    assert width == round(1080 * (1 - 2 * max(zone.left, zone.right)))
