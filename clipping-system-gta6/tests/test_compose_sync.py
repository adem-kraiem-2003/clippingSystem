import subprocess
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from clipper.compositor import compose_frames

SIZE = 64
LUMA_STEP = 1
OUTPUT_FPS = 30.0


class Sink:
    def __init__(self) -> None:
        self.frames: list[bytes] = []
        self.stdin = SimpleNamespace(write=self.frames.append)


class PassThrough:
    def compose(self, frame: np.ndarray, plan, index: int) -> np.ndarray:
        return frame

    def close(self) -> None:
        pass


def numbered_video(toolchain, tmp_path: Path, fps: str) -> Path:
    """Chaque image a une luminance qui vaut 16 + son numéro : lire un pixel suffit à connaître l'image."""
    path = tmp_path / f"numbered_{fps.replace('/', '_')}.mp4"
    subprocess.run([str(toolchain.ffmpeg), "-y", "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                    f"nullsrc=s={SIZE}x{SIZE}:r={fps}:d=3,geq=lum='16+{LUMA_STEP}*N':cb=128:cr=128",
                    "-c:v", "libx264", "-qp", "0", "-preset", "ultrafast", "-pix_fmt", "yuv420p", str(path)],
                   check=True)
    return path


def shown_source_frames(toolchain, video: Path, source_fps: float, output_frames: int) -> list[float]:
    plan = SimpleNamespace(
        timeline=SimpleNamespace(fps=OUTPUT_FPS, keep_start=0.0, segments=[SimpleNamespace(kind="main", src_start=0.0)]),
        source=str(video), source_fps=source_fps, source_width=SIZE, source_height=SIZE)
    wanted = np.round(np.arange(output_frames) / OUTPUT_FPS * source_fps).astype(int)
    frame_plan = SimpleNamespace(segment=np.zeros(output_frames, int), source_frame=wanted)
    sink = Sink()

    compose_frames(plan, frame_plan, PassThrough(), toolchain.ffmpeg, sink)

    pixels = [np.frombuffer(data, np.uint8).mean() for data in sink.frames]
    return [value * 219 / 255 / LUMA_STEP for value in pixels]


@pytest.mark.parametrize("fps_text, fps", [("24000/1001", 24000 / 1001), ("25", 25.0), ("30", 30.0), ("60", 60.0)])
def test_each_output_frame_shows_the_source_frame_at_the_same_time_whatever_the_source_rate(
        toolchain, tmp_path: Path, fps_text: str, fps: float) -> None:
    video = numbered_video(toolchain, tmp_path, fps_text)

    shown = shown_source_frames(toolchain, video, fps, output_frames=60)

    expected = np.round(np.arange(60) / OUTPUT_FPS * fps)
    assert np.abs(np.array(shown) - expected).max() <= 1.0
