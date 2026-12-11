from collections.abc import Sequence
from typing import NamedTuple

import numpy as np

from clipper.config import TrackingConfig
from clipper.render_models import ZoomSpec
from clipper.tracking import TrackingSample
from clipper.vocab import NoFaceFallback

CENTER = 0.5
EPSILON = 1e-6


class Face(NamedTuple):
    x: float
    y: float
    w: float
    h: float
    score: float

    @property
    def center(self) -> tuple[float, float]:
        return self.x + self.w / 2, self.y + self.h / 2


class SubjectPath(NamedTuple):
    x: np.ndarray
    y: np.ndarray
    size: np.ndarray
    present: np.ndarray
    missing: np.ndarray


def choose_subjects(samples: Sequence[TrackingSample], config: TrackingConfig) -> list[Face | None]:
    chosen: list[Face | None] = []
    previous: Face | None = None
    for sample in samples:
        if sample.shot_change:
            previous = None
        faces = [Face(*box) for box in sample.faces if box[4] >= config.min_score and box[2] >= config.min_face_width]
        if not faces:
            chosen.append(None)
            continue
        pick = max(faces, key=lambda f: f.w * f.h)
        if previous is not None:
            nearest = min(faces, key=lambda f: np.hypot(f.center[0] - previous.center[0],
                                                        f.center[1] - previous.center[1]))
            distance = np.hypot(nearest.center[0] - previous.center[0], nearest.center[1] - previous.center[1])
            pick = nearest if distance <= config.switch_distance else pick
        chosen.append(pick)
        previous = pick
    return chosen


def gaussian_smooth(values: np.ndarray, sigma_frames: float) -> np.ndarray:
    radius = int(3 * sigma_frames)
    if len(values) < 2 or radius < 1:
        return values.copy()
    kernel = np.exp(-0.5 * (np.arange(-radius, radius + 1) / sigma_frames) ** 2)
    padded = np.pad(values, radius, mode="edge")
    return np.convolve(padded, kernel / kernel.sum(), mode="valid")


def follow_with_deadzone(values: np.ndarray, deadzone: float, still_step: float) -> np.ndarray:
    out = np.empty_like(values)
    current = previous = float(values[0])
    moving = False
    for index, value in enumerate(values.tolist()):
        if not moving and abs(value - current) > deadzone:
            moving = True
        if moving:
            current = value
            moving = abs(value - previous) >= still_step
        previous = value
        out[index] = current
    return out


def _shot_path(frame_t: np.ndarray, known_t: np.ndarray, known: np.ndarray, config: TrackingConfig,
               no_face: NoFaceFallback) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    interpolated = np.stack([np.interp(frame_t, known_t, known[:, i]) for i in range(3)], axis=1)
    before = np.clip(np.searchsorted(known_t, frame_t, side="right") - 1, 0, len(known_t) - 1)
    after = np.clip(before + 1, 0, len(known_t) - 1)
    nearest = np.minimum(np.abs(frame_t - known_t[before]), np.abs(known_t[after] - frame_t))
    missing = nearest > config.no_face_min_s / 2
    fallback = np.full_like(interpolated, CENTER) if no_face == "center" else known[before]
    fallback[:, 2] = known[before][:, 2]
    values = np.where(missing[:, None], fallback, interpolated)
    return values, nearest <= 1 / config.sample_fps + EPSILON, missing


def subject_path(samples: Sequence[TrackingSample], frame_count: int, fps: float, config: TrackingConfig,
                 no_face: NoFaceFallback) -> SubjectPath:
    chosen = choose_subjects(samples, config)
    sample_t = np.array([s.t for s in samples])
    boundaries = np.array([s.t for s in samples if s.shot_change])
    frame_t = np.arange(frame_count) / fps
    sample_shots = np.searchsorted(boundaries, sample_t, side="right")
    frame_shots = np.searchsorted(boundaries, frame_t, side="right")
    x, y = np.full(frame_count, CENTER), np.full(frame_count, CENTER)
    size, present, missing = np.zeros(frame_count), np.zeros(frame_count, bool), np.ones(frame_count, bool)
    still_step = config.settle_speed / fps
    for shot in np.unique(frame_shots):
        frames = frame_shots == shot
        known = [(t, face) for t, face, s in zip(sample_t, chosen, sample_shots) if s == shot and face is not None]
        if not known:
            continue
        known_t = np.array([t for t, _ in known])
        values = np.array([[*face.center, face.h] for _, face in known])
        shot_values, shot_present, shot_missing = _shot_path(frame_t[frames], known_t, values, config, no_face)
        smoothed_x = gaussian_smooth(shot_values[:, 0], config.smooth_sigma_s * fps)
        followed = follow_with_deadzone(smoothed_x, config.deadzone, still_step)
        x[frames] = gaussian_smooth(followed, config.settle_sigma_s * fps)
        y[frames] = gaussian_smooth(shot_values[:, 1], config.smooth_sigma_s * fps)
        size[frames] = gaussian_smooth(shot_values[:, 2], config.smooth_sigma_s * fps)
        present[frames], missing[frames] = shot_present, shot_missing
    return SubjectPath(x, y, size, present, missing)


def crop_box(x_center: float, y_center: float, zoom: float, aspect: float, width: int, height: int,
             headroom: float) -> tuple[float, float, float, float]:
    crop_h = height / zoom
    crop_w = crop_h * aspect
    if crop_w > width:
        crop_w, crop_h = width, width / aspect
    cx = min(max(x_center * width, crop_w / 2), width - crop_w / 2)
    cy = min(max(y_center * height + crop_h * (0.5 - headroom), crop_h / 2), height - crop_h / 2)
    return cx - crop_w / 2, cy - crop_h / 2, crop_w, crop_h


def _smoothstep(values: np.ndarray) -> np.ndarray:
    clipped = np.clip(values, 0.0, 1.0)
    return clipped * clipped * (3 - 2 * clipped)


def zoom_curve(times: np.ndarray, zooms: Sequence[ZoomSpec]) -> np.ndarray:
    curve = np.ones_like(times, dtype=float)
    for zoom in zooms:
        rise = _smoothstep((times - zoom.start) / max(zoom.peak_start - zoom.start, EPSILON))
        fall = 1 - _smoothstep((times - zoom.peak_end) / max(zoom.end - zoom.peak_end, EPSILON))
        curve = np.maximum(curve, 1 + (zoom.factor - 1) * np.minimum(rise, fall))
    return curve
