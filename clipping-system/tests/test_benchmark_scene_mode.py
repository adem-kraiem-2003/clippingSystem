import numpy as np
import pytest

from benchmark.scene_mode import frame_psnr, summarize


def test_the_summary_gives_the_mean_the_extremes_and_the_count() -> None:
    assert summarize([4.0, 6.0, 8.0]) == {"n": 3, "mean": 6.0, "min": 4.0, "max": 8.0}
    assert summarize([]) == {"n": 0, "mean": None, "min": None, "max": None}


def test_identical_frames_have_the_ceiling_psnr_and_a_known_error_is_measured() -> None:
    frame = np.full((4, 4, 3), 100, np.uint8)
    shifted = frame + 10

    assert frame_psnr(frame, frame.copy()) == 99.0
    assert frame_psnr(frame, shifted) == pytest.approx(10 * np.log10(255**2 / 100), abs=1e-6)
