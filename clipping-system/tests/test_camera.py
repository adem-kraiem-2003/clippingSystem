import numpy as np
import pytest

from clipper.camera import choose_subjects, crop_box, subject_path, zoom_curve
from clipper.config import TrackingConfig
from clipper.render_models import ZoomSpec
from clipper.tracking import TrackingSample

CONFIG = TrackingConfig(sample_fps=5, detect_width=640, min_score=0.7, min_face_width=0.03, smooth_sigma_s=0.5,
                        deadzone=0.05, switch_distance=0.15, settle_sigma_s=0.25, settle_speed=0.02, shot_change_threshold=35,
                        headroom=0.38, no_face_min_s=1.0)
FPS = 30


def sample(t: float, *faces: tuple[float, float, float, float, float], shot_change: bool = False) -> TrackingSample:
    return TrackingSample(t=t, faces=faces, shot_change=shot_change)


def face_at(x_center: float, width: float = 0.1, score: float = 0.9) -> tuple[float, float, float, float, float]:
    return (x_center - width / 2, 0.3, width, width * 1.7, score)


def still_samples(x_values: list[float]) -> list[TrackingSample]:
    return [sample(i / CONFIG.sample_fps, face_at(x)) for i, x in enumerate(x_values)]


def test_choose_subjects_keeps_following_the_same_person_when_another_face_appears() -> None:
    samples = [sample(0.0, face_at(0.3)), sample(0.2, face_at(0.31), face_at(0.7, width=0.13)),
               sample(0.4, face_at(0.32), face_at(0.7, width=0.13))]

    chosen = choose_subjects(samples, CONFIG)

    assert [round(f.x + f.w / 2, 2) for f in chosen] == [0.3, 0.31, 0.32]


def test_choose_subjects_ignores_weak_or_tiny_detections() -> None:
    samples = [sample(0.0, face_at(0.5, score=0.4)), sample(0.2, face_at(0.5, width=0.01))]

    assert choose_subjects(samples, CONFIG) == [None, None]


def test_a_jittery_but_still_subject_gives_a_still_camera() -> None:
    rng = np.random.default_rng(1)
    samples = still_samples(list(0.5 + rng.uniform(-0.02, 0.02, 50)))

    path = subject_path(samples, frame_count=300, fps=FPS, config=CONFIG, no_face="hold")

    assert np.ptp(path.x[30:-30]) < 0.01


def test_the_camera_recentres_smoothly_when_the_subject_really_moves() -> None:
    samples = still_samples([0.3] * 25 + [0.7] * 25)

    path = subject_path(samples, frame_count=300, fps=FPS, config=CONFIG, no_face="hold")

    assert path.x[0] == pytest.approx(0.3, abs=0.01) and path.x[-1] == pytest.approx(0.7, abs=0.01)
    assert np.max(np.abs(np.diff(path.x))) < 0.03


def test_missing_faces_are_held_or_centred_as_declared() -> None:
    samples = [sample(i / 5, face_at(0.3)) if i < 10 else sample(i / 5) for i in range(30)]

    held = subject_path(samples, frame_count=180, fps=FPS, config=CONFIG, no_face="hold")
    centred = subject_path(samples, frame_count=180, fps=FPS, config=CONFIG, no_face="center")

    assert held.x[-1] == pytest.approx(0.3, abs=0.01)
    assert centred.x[-1] == pytest.approx(0.5, abs=0.01)
    assert not held.present[-1] and held.present[0]


def test_smoothing_never_crosses_a_shot_change() -> None:
    samples = [sample(i / 5, face_at(0.2 if i < 15 else 0.8), shot_change=(i == 15)) for i in range(30)]

    path = subject_path(samples, frame_count=180, fps=FPS, config=CONFIG, no_face="hold")

    assert path.x[89] == pytest.approx(0.2, abs=0.01)
    assert path.x[90] == pytest.approx(0.8, abs=0.01)


def test_crop_box_fills_the_height_at_zoom_one_and_stays_inside_the_frame() -> None:
    x0, y0, width, height = crop_box(0.02, 0.4, 1.0, 9 / 16, 1920, 1080, 0.38)

    assert (y0, height) == (0, 1080)
    assert width == pytest.approx(607.5)
    assert x0 == 0


def test_crop_box_keeps_headroom_above_the_face_when_zoomed() -> None:
    x0, y0, width, height = crop_box(0.5, 0.5, 1.5, 9 / 16, 1920, 1080, 0.38)

    assert height == pytest.approx(720)
    assert y0 + 0.38 * height == pytest.approx(540)


def test_zoom_curve_eases_in_holds_and_returns() -> None:
    zoom = ZoomSpec(start=1.0, peak_start=1.5, peak_end=3.0, end=3.7, factor=1.2, reason="r")
    times = np.array([0.5, 1.0, 1.25, 1.5, 2.0, 3.0, 3.35, 3.7, 4.0])

    curve = zoom_curve(times, [zoom])

    assert curve[0] == 1.0 and curve[1] == 1.0
    assert 1.0 < curve[2] < 1.2
    assert curve[3] == pytest.approx(1.2) and curve[5] == pytest.approx(1.2)
    assert 1.0 < curve[6] < 1.2 and curve[7] == pytest.approx(1.0)
