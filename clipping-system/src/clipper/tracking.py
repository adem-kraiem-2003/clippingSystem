import logging
import subprocess
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from pydantic import BaseModel, ConfigDict

from clipper.config import TrackingConfig
from clipper.jsonio import read_json, write_json_atomic

THUMB_SIZE = (64, 36)
NMS_THRESHOLD = 0.3
MAX_FACES = 20
FaceBox = tuple[float, float, float, float, float]

log = logging.getLogger(__name__)


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class TrackingSample(_Frozen):
    t: float
    faces: tuple[FaceBox, ...]
    shot_change: bool


class Tracking(_Frozen):
    key: dict[str, Any]
    sample_fps: float
    samples: tuple[TrackingSample, ...]


class FaceDetector:
    def __init__(self, model_path: Path, min_score: float) -> None:
        if not model_path.is_file():
            raise FileNotFoundError(f"modèle de détection de visage introuvable : {model_path}")
        cv2.utils.logging.setLogLevel(cv2.utils.logging.LOG_LEVEL_ERROR)
        self._detector = cv2.FaceDetectorYN.create(str(model_path), "", (320, 320), min_score, NMS_THRESHOLD,
                                                   MAX_FACES)
        self._size: tuple[int, int] | None = None

    def detect(self, frame: np.ndarray) -> tuple[FaceBox, ...]:
        height, width = frame.shape[:2]
        if self._size != (width, height):
            self._detector.setInputSize((width, height))
            self._size = (width, height)
        _, found = self._detector.detect(frame)
        if found is None:
            return ()
        return tuple((float(f[0]) / width, float(f[1]) / height, float(f[2]) / width, float(f[3]) / height,
                      float(f[14])) for f in found)


def sampled_frames(ffmpeg: Path, video: Path, sample_fps: float, width: int, height: int
                   ) -> Iterator[tuple[float, np.ndarray]]:
    command = [str(ffmpeg), "-hide_banner", "-v", "error", "-i", str(video), "-an", "-sn",
               "-vf", f"fps={sample_fps},scale={width}:{height}", "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"]
    frame_bytes = width * height * 3
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        index = 0
        while True:
            data = process.stdout.read(frame_bytes)
            if len(data) < frame_bytes:
                break
            yield index / sample_fps, np.frombuffer(data, np.uint8).reshape(height, width, 3)
            index += 1


def _thumbnail(frame: np.ndarray) -> np.ndarray:
    return cv2.resize(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), THUMB_SIZE, interpolation=cv2.INTER_AREA
                      ).astype(np.float32)


def detection_size(source_width: int, source_height: int, detect_width: int) -> tuple[int, int]:
    height = round(detect_width * source_height / source_width / 2) * 2
    return detect_width, height


def track_video(ffmpeg: Path, video: Path, source_width: int, source_height: int, config: TrackingConfig,
                detector: FaceDetector, key: dict[str, Any]) -> Tracking:
    width, height = detection_size(source_width, source_height, config.detect_width)
    samples, previous = [], None
    for t, frame in sampled_frames(ffmpeg, video, config.sample_fps, width, height):
        thumbnail = _thumbnail(frame)
        change = previous is not None and float(np.mean(np.abs(thumbnail - previous))) > config.shot_change_threshold
        samples.append(TrackingSample(t=round(t, 3), faces=detector.detect(frame), shot_change=change))
        previous = thumbnail
    return Tracking(key=key, sample_fps=config.sample_fps, samples=tuple(samples))


def load_or_track(path: Path, ffmpeg: Path, video: Path, source_width: int, source_height: int,
                  config: TrackingConfig, model_path: Path, key: dict[str, Any], force: bool = False) -> Tracking:
    if not force and path.is_file():
        cached = Tracking.model_validate(read_json(path))
        if cached.key == key:
            return cached
    tracking = track_video(ffmpeg, video, source_width, source_height, config,
                           FaceDetector(model_path, config.min_score), key)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(path, tracking.model_dump(mode="json"))
    log.info("%s : %d échantillons, visage sur %d", video.name, len(tracking.samples),
             sum(bool(s.faces) for s in tracking.samples))
    return tracking
