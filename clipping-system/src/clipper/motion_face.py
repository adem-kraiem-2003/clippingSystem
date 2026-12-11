"""Où se trouve le visage dans la bande à un instant du clip monté : même recadrage que le compositeur (suivi du
visage, centre, zoom, marge au-dessus de la tête). Sert à poser une annotation, une orbite ou un mouvement de caméra
sur le visage (`on_face` dans les paramètres d'une motion) au lieu d'une position écrite à la main."""
from collections.abc import Callable, Sequence
from typing import Any

import numpy as np

from clipper.camera import SubjectPath, crop_box, zoom_curve
from clipper.render_models import LayoutSpan, ZoomSpec

FaceAt = Callable[[float], tuple[float, float] | None]
LAYOUT_TRACKED = "track_face"
LAYOUT_CENTERED = "center"
EPSILON = 1e-6
FACE_KEYS = ("x", "y")
CAMERA_FACE_KEYS = ("focus_x", "focus_y")
OFFSET_KEYS = ("dx", "dy")


def face_in_band(path: SubjectPath, index: int, source_size: tuple[int, int], band_aspect: float, zoom: float,
                 headroom: float, tracked: bool) -> tuple[float, float]:
    """Centre du visage en fractions de la bande (0-1), pour un zoom donné."""
    width, height = source_size
    face_x, face_y = float(path.x[index]), float(path.y[index])
    center = (face_x, face_y) if tracked else (0.5, 0.5)
    x0, y0, crop_w, crop_h = crop_box(center[0], center[1], zoom, band_aspect, width, height, headroom)
    return (min(max((face_x * width - x0) / crop_w, 0.0), 1.0), min(max((face_y * height - y0) / crop_h, 0.0), 1.0))


def face_locator(path: SubjectPath | None, source_frames: np.ndarray, source_fps: float,
                 source_size: tuple[int, int], band_aspect: float, headroom: float, output_fps: float,
                 layouts: Sequence[LayoutSpan], zooms: Sequence[ZoomSpec]) -> FaceAt:
    """Fonction instant du clip monté -> position du visage dans la bande, ou None (pas de visage suivi, plan
    « image entière sur fond flou » où la bande ne montre pas le visage au même endroit)."""

    def locate(time: float) -> tuple[float, float] | None:
        if path is None or len(source_frames) == 0:
            return None
        span = next((s for s in layouts if s.start - EPSILON <= time < s.end + EPSILON), None)
        if span is None or span.layout not in (LAYOUT_TRACKED, LAYOUT_CENTERED):
            return None
        frame = min(max(round(time * output_fps), 0), len(source_frames) - 1)
        index = min(max(round(float(source_frames[frame]) * source_fps), 0), len(path.x) - 1)
        zoom = float(zoom_curve(np.array([time]), zooms)[0])
        return face_in_band(path, index, source_size, band_aspect, zoom, headroom, span.layout == LAYOUT_TRACKED)

    return locate


def place_on_face(value: Any, locate: FaceAt, start: float, keys: tuple[str, str], notes: list[str]) -> Any:
    """Dans les paramètres, tout bloc `on_face: true` reçoit la position du visage (plus `dx`, `dy`) à l'instant du
    bloc (début de la motion plus son `at_s`). Sans visage repéré, le bloc garde ses valeurs et une note est ajoutée."""
    if isinstance(value, list):
        return [place_on_face(item, locate, start, keys, notes) for item in value]
    if not isinstance(value, dict):
        return value
    result = {key: place_on_face(item, locate, start, keys, notes) for key, item in value.items()}
    if not result.pop("on_face", False):
        return result
    offsets = [float(result.pop(key, 0.0)) for key in OFFSET_KEYS]
    face = locate(start + float(result.get("at_s", 0.0)))
    if face is None:
        notes.append("visage non repéré à cet instant : position écrite dans les paramètres conservée")
        return result
    result[keys[0]] = round(min(max(face[0] + offsets[0], 0.0), 1.0), 4)
    result[keys[1]] = round(min(max(face[1] + offsets[1], 0.0), 1.0), 4)
    return result
