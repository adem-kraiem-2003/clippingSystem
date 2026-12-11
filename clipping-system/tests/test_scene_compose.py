from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
import pytest

import clipper.compositor as compositor
from clipper.compositor import Composer
from clipper.render_models import MotionEventSpec, MotionSpec
from clipper.styles import load_styles

STYLES = load_styles(Path(__file__).resolve().parents[1] / "config" / "styles.yaml")
FPS = 30.0
WIDTH, HEIGHT = 108, 192
SCENE = Path("assets/motion_cache/scene_x.webm")


class RecordingReader:
    opened: list[tuple[Path, int, int]] = []

    def __init__(self, ffmpeg, video: Path, fps: float, width: int, height: int) -> None:
        self.indices: list[int] = []
        RecordingReader.opened.append((video, width, height))

    def frame(self, index: int) -> np.ndarray:
        self.indices.append(index)
        return np.zeros((1, 1, 4), np.uint8)


def motion(motion_id: str, start: float, end: float) -> MotionSpec:
    return MotionSpec(id=motion_id, type="chart_grow", start=start, end=end, layer="half", params={},
                      events=(MotionEventSpec(at="start", t=start),), asset=f"assets/motion_cache/{motion_id}.webm",
                      width=1080, height=545, beat="number", reason="r", priority=2, confidence=0.8,
                      face_cover="partial")


def composer(scenes=None) -> Composer:
    plan = SimpleNamespace(cards=[], broll=[], colors=SimpleNamespace(card="#FF0000"),
                           timeline=SimpleNamespace(fps=FPS), motions=[motion("m01", 3.6, 6.3),
                                                                      motion("m02", 10.14, 14.14)])
    return Composer(plan, STYLES, WIDTH, HEIGHT, cv2.INTER_LINEAR, 0.2, Path("ffmpeg"), scenes)


@pytest.fixture(autouse=True)
def recording_reader(monkeypatch):
    RecordingReader.opened = []
    monkeypatch.setattr(compositor, "AlphaReader", RecordingReader)


def test_a_motion_outside_a_scene_reads_its_own_video_from_its_first_frame() -> None:
    sut = composer()

    sut._motion_layer(1, 1080, 545, round(10.14 * FPS) + 5)

    assert RecordingReader.opened == [(Path("assets/motion_cache/m02.webm"), 1080, 545)]
    assert sut._motions[1].indices == [5]


def test_a_motion_in_a_scene_reads_the_scene_video_at_its_offset() -> None:
    scenes = {"m01": SimpleNamespace(video=SCENE, offset_frames=0), "m02": SimpleNamespace(video=SCENE, offset_frames=196)}
    sut = composer(scenes)

    sut._motion_layer(0, 1080, 545, round(3.6 * FPS) + 7)
    sut._motion_layer(1, 1080, 545, round(10.14 * FPS) + 5)

    assert [opened[0] for opened in RecordingReader.opened] == [SCENE, SCENE]
    assert sut._motions[0].indices == [7] and sut._motions[1].indices == [5 + 196]


def test_only_the_motions_named_in_the_table_leave_their_own_video() -> None:
    sut = composer({"m02": SimpleNamespace(video=SCENE, offset_frames=196)})

    sut._motion_layer(0, 1080, 545, round(3.6 * FPS))
    sut._motion_layer(1, 1080, 545, round(10.14 * FPS))

    assert [opened[0] for opened in RecordingReader.opened] == [Path("assets/motion_cache/m01.webm"), SCENE]
