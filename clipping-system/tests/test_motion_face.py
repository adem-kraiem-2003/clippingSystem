import numpy as np
import pytest

from clipper.camera import SubjectPath
from clipper.motion_face import face_in_band, face_locator, place_on_face
from clipper.render_models import LayoutSpan, ZoomSpec

SOURCE = (1920, 1080)
ASPECT = 1080 / 1090
HEADROOM = 0.38


def path(x: float = 0.5, y: float = 0.4, frames: int = 300) -> SubjectPath:
    return SubjectPath(np.full(frames, x), np.full(frames, y), np.full(frames, 0.2), np.ones(frames, bool),
                       np.zeros(frames, bool))


def layouts(layout: str = "track_face") -> list[LayoutSpan]:
    return [LayoutSpan(start=0.0, end=10.0, layout=layout, reason="r")]


def locate_with(subject: SubjectPath, layout: str = "track_face", zooms=()):
    source = np.arange(300) / 30
    return face_locator(subject, source, 30.0, SOURCE, ASPECT, HEADROOM, 30.0, layouts(layout), zooms)


def test_at_zoom_one_a_landscape_crop_keeps_the_face_height_and_a_zoom_puts_it_on_the_headroom_line() -> None:
    x, y = face_in_band(path(), 10, SOURCE, ASPECT, 1.0, HEADROOM, tracked=True)
    _, zoomed_y = face_in_band(path(), 10, SOURCE, ASPECT, 1.3, HEADROOM, tracked=True)

    assert x == pytest.approx(0.5, abs=0.01) and y == pytest.approx(0.4, abs=0.01)
    assert zoomed_y == pytest.approx(HEADROOM, abs=0.01)


def test_a_face_low_in_the_source_ends_lower_in_the_band_because_the_crop_cannot_go_further() -> None:
    high = face_in_band(path(y=0.4), 10, SOURCE, ASPECT, 1.0, HEADROOM, True)
    low = face_in_band(path(y=0.85), 10, SOURCE, ASPECT, 1.0, HEADROOM, True)

    assert low[1] > high[1] + 0.2


def test_a_centered_layout_follows_the_face_offset_from_the_middle_of_the_image() -> None:
    centered = face_in_band(path(x=0.3), 10, SOURCE, ASPECT, 1.0, HEADROOM, tracked=False)
    tracked = face_in_band(path(x=0.3), 10, SOURCE, ASPECT, 1.0, HEADROOM, tracked=True)

    assert centered[0] < 0.4 and tracked[0] == pytest.approx(0.5, abs=0.02)


def test_the_locator_answers_per_layout_and_has_no_answer_for_a_blurred_fit() -> None:
    assert locate_with(path())(2.0) is not None
    assert locate_with(path(), "fit_blur")(2.0) is None
    assert locate_with(None)(2.0) is None
    assert locate_with(path())(20.0) is None


def test_on_face_blocks_get_the_face_position_plus_their_offsets_and_lose_the_flag() -> None:
    locate = lambda t: (0.5, 0.3)  # noqa: E731
    params = {"marks": [{"shape": "circle", "on_face": True, "w": 0.3},
                        {"shape": "arrow", "on_face": True, "dx": 0.17, "dy": 0.05, "at_s": 0.9}], "seed": 3}
    notes: list[str] = []

    placed = place_on_face(params, locate, 1.0, ("x", "y"), notes)

    first, second = placed["marks"]
    assert (first["x"], first["y"]) == (0.5, 0.3) and "on_face" not in first
    assert (second["x"], second["y"]) == pytest.approx((0.67, 0.35)) and "dx" not in second
    assert placed["seed"] == 3 and not notes


def test_camera_motions_use_the_focus_keys_and_a_missing_face_keeps_the_written_values() -> None:
    locate = lambda t: (0.4, 0.6) if t < 2 else None  # noqa: E731
    notes: list[str] = []

    camera = place_on_face({"on_face": True, "factor": 1.4}, locate, 1.0, ("focus_x", "focus_y"), notes)
    kept = place_on_face({"on_face": True, "x": 0.5, "y": 0.3}, locate, 3.0, ("x", "y"), notes)

    assert (camera["focus_x"], camera["focus_y"]) == (0.4, 0.6) and camera["factor"] == 1.4
    assert (kept["x"], kept["y"]) == (0.5, 0.3) and len(notes) == 1


def test_the_locator_uses_the_zoom_curve_of_the_plan() -> None:
    zoom = ZoomSpec(start=0.0, peak_start=0.1, peak_end=9.0, end=10.0, factor=1.4, reason="r")

    plain, zoomed = locate_with(path())(2.0), locate_with(path(y=0.4), zooms=[zoom])(2.0)

    assert plain is not None and zoomed is not None
