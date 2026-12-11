"""Calques des motions dans le compositeur : vidéos transparentes (WebM alpha), demi-bande avec le présentateur
recadré dessous, et mouvements de caméra (zoom numérique, traversée par zoom, recul) calculés image par image."""
import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

from clipper.render_models import MotionSpec

GLITCH_S = 0.13
DIGITAL_RETURN_S = 0.38
THROUGH_OUT_S, THROUGH_IN_S = 0.26, 0.34
THROUGH_PEAK, THROUGH_LANDING = 1.7, 1.25
THROUGH_BLUR = 16.0
PIXEL_BLOCKS = 54
RGB_SHIFT = 0.015
SCANLINE_PERIOD = 7
HALF_DIM = 0.5
HALF_FADE_S = 0.12


class CameraCurves(NamedTuple):
    zoom: np.ndarray
    blur: np.ndarray
    glitch: np.ndarray
    focus_x: np.ndarray
    focus_y: np.ndarray
    focus_weight: np.ndarray


def _ease_in(p: np.ndarray) -> np.ndarray:
    return np.clip(p, 0, 1) ** 3


def _ease_out(p: np.ndarray) -> np.ndarray:
    return 1 - (1 - np.clip(p, 0, 1)) ** 4


def _event(motion: MotionSpec, name: str, default: float) -> float:
    return next((e.t for e in motion.events if e.at == name), default)


def camera_curves(motions: Sequence[MotionSpec], times: np.ndarray, blur_scale: float = 1.0) -> CameraCurves:
    """Multiplicateur de zoom, flou, intensité du glitch et point visé (fractions de la bande) des motions de caméra."""
    zoom, blur, glitch = np.ones_like(times), np.zeros_like(times), np.zeros_like(times)
    fx, fy, weight = np.full_like(times, 0.5), np.full_like(times, 0.5), np.zeros_like(times)
    for motion in motions:
        if motion.layer != "camera":
            continue
        inside = (times >= motion.start) & (times < motion.end)
        params = motion.params
        if motion.type == "digital_zoom":
            factor = float(params.get("factor", 1.35))
            snap, back = _event(motion, "start", motion.start), _event(motion, "end", motion.end)
            held = (times >= snap) & (times < back)
            returning = (times >= back) & (times < back + DIGITAL_RETURN_S)
            zoom = np.where(held, zoom * factor, zoom)
            ramp = 1 + (factor - 1) * (1 - _ease_out((times - back) / DIGITAL_RETURN_S))
            zoom = np.where(returning, zoom * ramp, zoom)
            burst = (times >= snap) & (times < snap + GLITCH_S)
            glitch = np.where(burst, np.maximum(glitch, 1 - (times - snap) / GLITCH_S), glitch)
        elif motion.type == "zoom_through":
            cut = _event(motion, "peak", (motion.start + motion.end) / 2)
            out = (times >= cut - THROUGH_OUT_S) & (times < cut)
            land = (times >= cut) & (times < cut + THROUGH_IN_S)
            p_out = _ease_in((times - (cut - THROUGH_OUT_S)) / THROUGH_OUT_S)
            p_in = _ease_out((times - cut) / THROUGH_IN_S)
            zoom = np.where(out, zoom * (1 + (THROUGH_PEAK - 1) * p_out), zoom)
            zoom = np.where(land, zoom * (THROUGH_LANDING + (1 - THROUGH_LANDING) * p_in), zoom)
            blur = np.where(out, np.maximum(blur, THROUGH_BLUR * p_out * blur_scale), blur)
            blur = np.where(land, np.maximum(blur, THROUGH_BLUR * (1 - p_in) * blur_scale), blur)
        elif motion.type == "pull_back_reveal":
            factor = float(params.get("factor", 1.35))
            begin = _event(motion, "start", motion.start)
            move = float(params.get("hold_s", 0.9))
            p = _ease_out((times - begin) / max(move, 1e-6))
            factor_now = np.where(times < begin, factor, 1 + (factor - 1) * (1 - p))
            zoom = np.where(inside, zoom * factor_now, zoom)
            fx = np.where(inside, float(params.get("focus_x", 0.5)), fx)
            fy = np.where(inside, float(params.get("focus_y", 0.3)), fy)
            weight = np.where(inside, 1.0, weight)
    return CameraCurves(zoom, blur, glitch, fx, fy, weight)


def focus_shift(x: float, y: float, zoom: float, focus: tuple[float, float], weight: float, aspect: float,
                source_size: tuple[int, int]) -> tuple[float, float]:
    """Centre de recadrage qui garde le point visé (fraction de la bande à zoom 1) au même endroit pendant un zoom."""
    if weight <= 0 or zoom <= 1:
        return x, y
    width, height = source_size
    crop_w = min(1.0, aspect * height / width)
    crop_h = min(1.0, width / (aspect * height))
    shrink = 1 - 1 / zoom
    return (x + (focus[0] - 0.5) * crop_w * shrink * weight, y + (focus[1] - 0.5) * crop_h * shrink * weight)


def blurred(image: np.ndarray, sigma: float) -> np.ndarray:
    return image if sigma <= 0.3 else cv2.GaussianBlur(image, (0, 0), sigma)


def glitched(image: np.ndarray, strength: float) -> np.ndarray:
    """Zoom numérique : pixellisation, décalage rouge/bleu et lignes d'écran, qui s'effacent avec `strength`."""
    if strength <= 0:
        return image
    height, width = image.shape[:2]
    small = cv2.resize(image, (PIXEL_BLOCKS, max(round(PIXEL_BLOCKS * height / width), 1)), interpolation=cv2.INTER_AREA)
    pixels = cv2.resize(small, (width, height), interpolation=cv2.INTER_NEAREST)
    shift = max(round(RGB_SHIFT * width), 1)
    split = pixels.copy()
    split[:, shift:, 2] = pixels[:, :-shift, 2]
    split[:, :-shift, 0] = pixels[:, shift:, 0]
    split[::SCANLINE_PERIOD] = (split[::SCANLINE_PERIOD] * 0.6).astype(np.uint8)
    return cv2.addWeighted(split, strength, image, 1 - strength, 0)


class AlphaReader:
    """Lit une vidéo WebM transparente image par image, à la taille voulue, en BGRA."""

    def __init__(self, ffmpeg: Path, video: Path, fps: float, width: int, height: int) -> None:
        graph = f"fps={fps:g},scale={width}:{height}:flags=bicubic,format=bgra"
        command = [str(ffmpeg), "-hide_banner", "-v", "error", "-c:v", "libvpx-vp9", "-i", str(video), "-an",
                   "-vf", graph, "-f", "rawvideo", "pipe:1"]
        self._process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self._shape = (height, width, 4)
        self._size = width * height * 4
        self._index = -1
        self._frame = np.zeros(self._shape, np.uint8)

    def frame(self, index: int) -> np.ndarray:
        while self._index < index:
            data = self._process.stdout.read(self._size)
            if len(data) < self._size:
                break
            self._frame = np.frombuffer(data, np.uint8).reshape(self._shape)
            self._index += 1
        return self._frame

    def close(self) -> None:
        self._process.stdout.close()
        self._process.kill()
        self._process.wait()


def alpha_over(base: np.ndarray, layer: np.ndarray, opacity: float = 1.0) -> np.ndarray:
    """Pose un calque BGRA (alpha non prémultiplié) sur une image BGR de même taille."""
    alpha = layer[:, :, 3:4].astype(np.float32) * (opacity / 255.0)
    if not alpha.any():
        return base
    mixed = layer[:, :, :3].astype(np.float32) * alpha + base.astype(np.float32) * (1 - alpha)
    return mixed.astype(np.uint8)


def half_backdrop(band: np.ndarray, half_height: int, sigma: float) -> np.ndarray:
    """Fond de la demi-bande du haut : l'image du moment, très floue et assombrie (effet verre)."""
    top = cv2.resize(band, (band.shape[1], half_height), interpolation=cv2.INTER_AREA)
    return (blurred(top, sigma) * HALF_DIM).astype(np.uint8)


def split_opacity(motion: MotionSpec, time: float) -> float:
    return float(np.clip(min(time - motion.start, motion.end - time) / HALF_FADE_S, 0.0, 1.0))
