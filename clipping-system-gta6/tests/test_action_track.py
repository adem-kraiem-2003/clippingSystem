"""Suivi de l'action (R2) : confiance par instant, plages suivies seulement si elle tient, sinon fit_blur."""
from pathlib import Path

import numpy as np

from clipper.action_track import track_action
from clipper.gta_config import load_gta_config
from clipper.gta_moment_intelligence import measures
from clipper.gta_moment_intelligence.measures import FrameSignals
from tests.gta_synth import HEIGHT, WIDTH, alive, calm_scene, square, write_video

REPO = Path(__file__).resolve().parents[1]
GTA = load_gta_config(REPO / "config")
FPS = GTA.moments.sample_fps


def signals(count: int, **values) -> FrameSignals:
    base = {"t": np.arange(count) / FPS, "cam_dx": np.zeros(count), "cam_dy": np.zeros(count),
            "cam_response": np.ones(count), "local_motion": np.full(count, 5.0), "moving_share": np.full(count, 0.05),
            "centroid_x": np.linspace(0.2, 0.8, count), "centroid_y": np.full(count, 0.5),
            "global_diff": np.full(count, 5.0), "luma": np.full(count, 100.0), "warm_share": np.zeros(count),
            "red_share": np.zeros(count), "blue_share": np.zeros(count), "audio_flux": np.zeros(count),
            "audio_db": np.full(count, -30.0), "speech": np.zeros(count, bool)}
    return FrameSignals(**{**base, **values})


def test_a_steady_action_is_tracked() -> None:
    track = track_action(signals(80), 0.0, 20.0, GTA.action, FPS)

    assert [s.mode for s in track.spans] == ["track"] or track.fallback_share < 0.1
    assert all(s.x is not None for s in track.samples[2:-2])


def test_a_global_pan_gives_low_confidence_and_fit_blur() -> None:
    track = track_action(signals(80, cam_dx=np.full(80, 0.04)), 0.0, 20.0, GTA.action, FPS)

    assert [s.mode for s in track.spans] == ["fit_blur"] and track.fallback_share == 1.0
    assert max(s.confidence for s in track.samples) == 0.0


def test_short_bursts_of_confidence_never_switch_to_tracking() -> None:
    share = np.where((np.arange(80) // 3) % 2 == 0, 0.05, 0.0)  # 0,75 s sur deux : trop court pour suivre
    track = track_action(signals(80, moving_share=share), 0.0, 20.0, GTA.action, FPS)

    assert [s.mode for s in track.spans] == ["fit_blur"]


def test_black_frames_are_never_tracked() -> None:
    track = track_action(signals(80, luma=np.full(80, 3.0)), 0.0, 20.0, GTA.action, FPS)

    assert track.fallback_share == 1.0


def test_an_object_crossing_the_screen_is_tracked_on_a_real_video(toolchain, tmp_path: Path) -> None:
    background = calm_scene()

    def frame(t: float) -> np.ndarray:
        f = background.copy()
        if 10 <= t < 20:
            square(f, int((t - 10) * 25), 70, 40, (255, 255, 255))
        return alive(f, t)

    video = write_video(tmp_path / "cross.mp4", frame, 30.0, ffmpeg=str(toolchain.ffmpeg))
    measured = measures.measure_source(toolchain.ffmpeg, video, (WIDTH, HEIGHT), FPS, GTA.moments.width, None, (),
                                       None, None, None)

    track = track_action(measured, 0.0, 30.0, GTA.action, FPS)

    tracked = [s for s in track.spans if s.mode == "track"]
    assert tracked and tracked[0].start >= 9.5 and tracked[-1].end <= 21.0
    xs = [s.x for s in track.samples if s.x is not None]
    assert xs[-1] > xs[0]  # le centre suit l'objet de gauche à droite
