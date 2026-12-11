"""Facecam (R1) : une facecam fixe est trouvée ; un visage de PNJ, mobile ou central sur un fond qui change, jamais."""
import json
from pathlib import Path

import cv2
import numpy as np
import pytest

from clipper.gta_config import load_gta_config
from clipper.source_layout import (
    LAYOUT_FILE,
    SourceLayout,
    analyse_source_layout,
    approve_layout,
    clip_facecam_presence,
    detect_layout,
)
from tests.gta_synth import HEIGHT, WIDTH, alive, square, texture, write_video

REPO = Path(__file__).resolve().parents[1]
CONFIG = load_gta_config(REPO / "config").source_layout.model_copy(update={"samples": 30})
SCENES = [texture(WIDTH, HEIGHT, seed) for seed in range(20, 40)]
MAGENTA = (255, 0, 255)


def magenta_faces(frame: np.ndarray):
    """Faux détecteur : un carré magenta = un visage (score 0,95)."""
    mask = ((frame[..., 0] > 200) & (frame[..., 1] < 80) & (frame[..., 2] > 200)).astype(np.uint8)
    count, _, stats, _ = cv2.connectedComponentsWithStats(mask)
    height, width = frame.shape[:2]
    return tuple((s[0] / width, s[1] / height, s[2] / width, s[3] / height, 0.95)
                 for s in stats[1:count] if s[4] >= 50)


def gameplay(t: float) -> np.ndarray:
    return SCENES[int(t // 3) % len(SCENES)].copy()


def with_facecam(t: float) -> np.ndarray:
    frame = gameplay(t)
    frame[110:180, 230:320] = (45, 45, 45)
    return alive(square(frame, 260, 125, 30, MAGENTA), t, 1.0)


def with_npc(t: float) -> np.ndarray:
    frame = gameplay(t)
    if int(t // 3) % 3 == 0:  # un PNJ visible dans un plan sur trois
        square(frame, 60, 40, 30, MAGENTA)
    return alive(frame, t, 1.0)


def with_moving_face(t: float) -> np.ndarray:
    frame = gameplay(t)
    rng = np.random.default_rng(int(t // 3))
    return alive(square(frame, int(rng.integers(10, 270)), int(rng.integers(10, 130)), 30, MAGENTA), t, 1.0)


def with_central_cutscene_face(t: float) -> np.ndarray:
    return alive(square(gameplay(t), 145, 75, 30, MAGENTA), t, 1.0)


def samples(frame_at, duration: float = 90.0) -> list[tuple[float, np.ndarray]]:
    return [(float(t), frame_at(float(t))) for t in np.linspace(1, duration - 1, CONFIG.samples)]


def test_a_fixed_facecam_is_found_with_a_region_around_the_face() -> None:
    layout = detect_layout(samples(with_facecam), magenta_faces, CONFIG)

    assert layout.facecam is not None and layout.confidence >= CONFIG.min_confidence
    x, y, w, h = layout.facecam.region
    assert x <= 260 / WIDTH and x + w >= 290 / WIDTH and y <= 125 / HEIGHT and y + h >= 155 / HEIGHT
    assert all(c.passed for c in layout.facecam.criteria.values())


def test_the_region_is_the_whole_webcam_window_not_just_the_face() -> None:
    layout = detect_layout(samples(with_facecam), magenta_faces, CONFIG)

    x, y, w, h = layout.facecam.region
    assert abs(x - 230 / WIDTH) < 0.04 and abs(y - 110 / HEIGHT) < 0.05
    assert x + w == pytest.approx(1.0, abs=0.01) and y + h == pytest.approx(1.0, abs=0.01)


def test_a_face_whose_box_jitters_stays_one_face() -> None:
    """Sur un vrai live, une petite boîte qui varie en taille cassait le recouvrement : trois groupes, aucun à 60 %."""
    def jittering(t: float) -> np.ndarray:
        frame = gameplay(t)
        frame[110:180, 230:320] = (45, 45, 45)
        size = (22, 34, 28)[int(t * 3) % 3]
        return alive(square(frame, 262 + (30 - size) // 2, 128 + (30 - size) // 2, size, MAGENTA), t, 1.0)

    layout = detect_layout(samples(jittering), magenta_faces, CONFIG)

    assert layout.facecam is not None and layout.facecam.hits >= 0.9 * CONFIG.samples


def test_an_npc_face_that_comes_and_goes_with_the_shots_is_never_the_facecam() -> None:
    layout = detect_layout(samples(with_npc), magenta_faces, CONFIG)

    assert layout.facecam is None and layout.confidence == 0.0
    assert not layout.candidates[0].criteria["persistence"].passed


def test_a_moving_face_is_never_the_facecam() -> None:
    layout = detect_layout(samples(with_moving_face), magenta_faces, CONFIG)

    assert layout.facecam is None


def test_a_face_that_drifts_inside_a_fixed_frame_fails_the_stability_criterion() -> None:
    def drifting(t: float) -> np.ndarray:
        frame = gameplay(t)
        frame[110:180, 230:320] = (45, 45, 45)
        return alive(square(frame, 260 if int(t // 3) % 2 else 274, 125, 30, MAGENTA), t, 1.0)

    layout = detect_layout(samples(drifting), magenta_faces, CONFIG)

    candidate = layout.candidates[0]
    assert layout.facecam is None and candidate.criteria["persistence"].passed
    assert not candidate.criteria["position_std"].passed


def test_a_central_face_over_a_changing_background_is_never_the_facecam() -> None:
    layout = detect_layout(samples(with_central_cutscene_face), magenta_faces, CONFIG)

    candidate = layout.candidates[0]
    assert layout.facecam is None and candidate.central
    assert not candidate.criteria["background_ratio"].passed and candidate.confidence <= 0.5


def test_no_face_at_all_means_no_facecam() -> None:
    layout = detect_layout(samples(lambda t: alive(gameplay(t), t, 1.0)), magenta_faces, CONFIG)

    assert layout.facecam is None and layout.candidates == ()


def test_a_clip_where_the_facecam_is_empty_refuses_facecam_layouts() -> None:
    layout = detect_layout(samples(with_facecam), magenta_faces, CONFIG)
    present = [with_facecam(t) for t in np.linspace(10, 20, 10)]
    hidden = [gameplay(t) for t in np.linspace(10, 20, 10)]

    assert clip_facecam_presence(present, magenta_faces, layout, CONFIG) == (1.0, True)
    assert clip_facecam_presence(hidden, magenta_faces, layout, CONFIG) == (0.0, False)


def test_the_layout_file_keeps_its_history_and_waits_for_a_human(toolchain, tmp_path: Path) -> None:
    video = write_video(tmp_path / "live.mp4", with_facecam, 60.0, ffmpeg=str(toolchain.ffmpeg))
    config = CONFIG.model_copy(update={"samples": 12, "detect_width": WIDTH})

    first = analyse_source_layout(tmp_path, toolchain.ffmpeg, video, 60.0, (WIDTH, HEIGHT), magenta_faces, config)
    assert first.facecam is not None and not first.approved and (tmp_path / first.sheet).is_file()
    analyse_source_layout(tmp_path, toolchain.ffmpeg, video, 60.0, (WIDTH, HEIGHT), magenta_faces, config)
    assert len(list((tmp_path / "layout").glob("source_layout.avant_*.json"))) == 1

    approved = approve_layout(tmp_path)
    assert approved.approved and approved.approved_at
    assert SourceLayout.model_validate(json.loads((tmp_path / LAYOUT_FILE).read_text(encoding="utf-8"))).approved


@pytest.mark.parametrize("frame_at", [with_npc, with_moving_face])
def test_low_confidence_layouts_never_mask_the_gameplay(frame_at) -> None:
    layout = detect_layout(samples(frame_at), magenta_faces, CONFIG)
    assert layout.facecam is None
