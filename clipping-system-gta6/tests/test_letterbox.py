from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

from clipper.compositor import LAYOUT_CODES, Composer, FramePlan
from clipper.qc import FACE_SAMPLE_WIDTH, face_sample_filter
from clipper.styles import Letterbox, load_styles

STYLES = load_styles(Path(__file__).resolve().parents[1] / "config" / "styles.yaml")
LETTERBOX = STYLES.identity.letterbox
WIDTH, HEIGHT = 108, 192
GREEN, RED = (30, 200, 10), (0, 0, 255)


def plan_with(*cards) -> SimpleNamespace:
    return SimpleNamespace(cards=list(cards), broll=[], colors=SimpleNamespace(card="#FF0000"),
                           timeline=SimpleNamespace(fps=30.0))


def one_frame(visual: int = -1, overlay: int = -1) -> FramePlan:
    return FramePlan(np.zeros(1, int), np.zeros(1, int), np.full(1, LAYOUT_CODES["center"]), np.ones(1),
                     np.full(1, 0.5), np.full(1, 0.5), np.full(1, visual), np.full(1, overlay), np.zeros(1),
                     np.zeros(1))


def source() -> np.ndarray:
    return np.full((1080, 1920, 3), GREEN, np.uint8)


def composer(plan, styles=STYLES) -> Composer:
    return Composer(plan, styles, WIDTH, HEIGHT, cv2.INTER_LINEAR, 0.2, Path("ffmpeg"))


def band() -> tuple[int, int]:
    return LETTERBOX.band(HEIGHT)


def test_the_reference_frame_is_a_square_band_between_black_bars() -> None:
    assert (LETTERBOX.top, LETTERBOX.top + LETTERBOX.height) == pytest.approx((0.2135, 0.781), abs=1e-3)
    assert LETTERBOX.height * 1920 == pytest.approx(1080, abs=15)


def test_the_picture_is_drawn_in_the_band_and_the_bars_stay_black() -> None:
    top, height = band()

    out = composer(plan_with()).compose(source(), one_frame(), 0)

    assert out.shape == (HEIGHT, WIDTH, 3)
    assert (out[:top] == 0).all() and (out[top + height:] == 0).all()
    assert (out[top:top + height] == GREEN).all()


def test_a_full_screen_visual_fills_the_band_only_and_a_half_visual_the_top_half_of_it() -> None:
    top, height = band()
    card = SimpleNamespace(start=-1.0, end=2.0, layout="full")
    half = SimpleNamespace(start=-1.0, end=2.0, layout="top_half")

    full = composer(plan_with(card)).compose(source(), one_frame(visual=0), 0)
    split = composer(plan_with(half)).compose(source(), one_frame(visual=0), 0)

    assert (full[:top] == 0).all() and (full[top + height:] == 0).all()
    assert (full[top:top + height] == RED).all()
    assert (split[top:top + height // 2] == RED).all() and (split[top + height // 2:top + height] == GREEN).all()


def test_an_overlay_is_screened_over_the_picture_inside_the_band() -> None:
    top, height = band()
    black = SimpleNamespace(start=-1.0, end=2.0, layout="overlay")

    out = composer(plan_with(black)).compose(source(), one_frame(overlay=0), 0)

    assert (out[:top] == 0).all() and (out[top + height:] == 0).all()
    assert (out[top:top + height] == (30, 200, 255)).all()


def test_flash_whitens_the_picture_but_not_the_bars() -> None:
    top, height = band()
    flashing = one_frame()._replace(flash=np.full(1, 1.0))

    out = composer(plan_with()).compose(source(), flashing, 0)

    assert (out[:top] == 0).all() and (out[top:top + height] == 255).all()


def test_without_a_letterbox_the_picture_fills_the_whole_frame() -> None:
    plain = STYLES.model_copy(update={"identity": STYLES.identity.model_copy(update={"letterbox": None})})

    out = composer(plan_with(), plain).compose(source(), one_frame(), 0)

    assert (out == GREEN).all()


@pytest.mark.parametrize("frame_height", [192, 960, 1920])
def test_the_band_height_is_even_whatever_the_frame_size(frame_height: int) -> None:
    top, height = LETTERBOX.band(frame_height)

    assert height % 2 == 0 and top + height <= frame_height
    assert height == pytest.approx(LETTERBOX.height * frame_height, abs=1)


def test_a_band_that_leaves_the_frame_is_refused() -> None:
    with pytest.raises(ValueError, match="dépasse"):
        Letterbox(top=0.6, height=0.5, background="#000000")


def test_the_face_check_looks_at_the_band_only() -> None:
    graph, height = face_sample_filter("eq(n\\,3)", LETTERBOX)
    full_graph, full_height = face_sample_filter("eq(n\\,3)", None)

    frame_height = round(FACE_SAMPLE_WIDTH * 16 / 9 / 2) * 2
    assert full_height == frame_height and "crop" not in full_graph
    assert (round(LETTERBOX.top * frame_height), height) == LETTERBOX.band(frame_height)
    assert graph.endswith(f"crop={FACE_SAMPLE_WIDTH}:{height}:0:{LETTERBOX.band(frame_height)[0]}")
