"""Suivi du centre de l'action dans le gameplay (révision R2) : seulement quand la confiance tient, sinon fit_blur.

Réutilise les mesures de l'étage 1 du module gta_moment_intelligence (centroïde du mouvement propre, après
compensation de la caméra). Confiance par instant = force du mouvement × cohérence du centroïde dans le temps ×
absence de panoramique global × image exploitable. Recadrage suivi seulement sur les plages où la confiance reste
au-dessus du seuil plus de `min_span_s`, avec hystérésis ; ailleurs, `fit_blur` (l'image entière sur fond flou).
"""
from typing import Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from clipper.gta_config import ActionConfig
from clipper.gta_moment_intelligence.measures import BLACK_LUMA, FrameSignals
from clipper.gta_moment_intelligence.windows import runs

MOTION_FULL_SHARE = 0.01  # 1 % de l'image en mouvement propre suffit pour une confiance pleine sur ce facteur
SMOOTH_S = 1.0


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ActionSpan(_Strict):
    start: float = Field(ge=0)
    end: float = Field(ge=0)
    mode: Literal["track", "fit_blur"]


class ActionSample(_Strict):
    t: float = Field(ge=0)
    x: float | None
    y: float | None
    confidence: float = Field(ge=0, le=1)


class ActionTrack(_Strict):
    start: float = Field(ge=0)
    end: float = Field(ge=0)
    samples: tuple[ActionSample, ...]
    spans: tuple[ActionSpan, ...]
    fallback_share: float = Field(ge=0, le=1)


def _smooth(values: np.ndarray, radius: int) -> np.ndarray:
    filled = np.where(np.isnan(values), np.nanmean(values) if np.isfinite(values).any() else 0.5, values)
    kernel = np.ones(2 * radius + 1) / (2 * radius + 1)
    padded = np.pad(filled, radius, mode="edge")
    return np.convolve(padded, kernel, mode="valid")


def confidence(signals: FrameSignals, config: ActionConfig, fps: float) -> np.ndarray:
    strength = np.clip(signals.moving_share / MOTION_FULL_SHARE, 0, 1)
    radius = max(1, round(SMOOTH_S * fps / 2))
    distance = np.hypot(signals.centroid_x - _smooth(signals.centroid_x, radius),
                        signals.centroid_y - _smooth(signals.centroid_y, radius))
    coherence = np.where(np.isnan(distance), 0.0, np.clip(1 - distance / config.coherence_radius, 0, 1))
    pan = np.clip(np.hypot(signals.cam_dx, signals.cam_dy) / config.pan_limit, 0, 1)
    usable = (signals.luma >= BLACK_LUMA) & np.isfinite(signals.centroid_x)
    return np.where(usable, strength * coherence * (1 - pan), 0.0)


def track_action(signals: FrameSignals, start: float, end: float, config: ActionConfig, fps: float) -> ActionTrack:
    inside = (signals.t >= start) & (signals.t < end)
    times = signals.t[inside]
    score = confidence(signals, config, fps)[inside]
    radius = max(1, round(SMOOTH_S * fps / 2))
    xs, ys = _smooth(signals.centroid_x, radius)[inside], _smooth(signals.centroid_y, radius)[inside]
    # Hystérésis : on entre au-dessus de threshold_on, on reste tant que l'on ne passe pas sous threshold_off.
    tracked = np.zeros(len(score), bool)
    on = False
    for index, value in enumerate(score):
        on = value >= config.threshold_on if not on else value >= config.threshold_off
        tracked[index] = on
    minimum = config.min_span_s * fps
    kept = np.zeros_like(tracked)
    for a, b in runs(tracked):
        if b - a + 1 >= minimum:
            kept[a:b + 1] = True
    spans, cursor = [], start
    for a, b in runs(kept):
        span_start, span_end = float(times[a]), float(min(end, times[b] + 1 / fps))
        if span_start > cursor:
            spans.append(ActionSpan(start=round(cursor, 3), end=round(span_start, 3), mode="fit_blur"))
        spans.append(ActionSpan(start=round(span_start, 3), end=round(span_end, 3), mode="track"))
        cursor = span_end
    if cursor < end:
        spans.append(ActionSpan(start=round(cursor, 3), end=round(end, 3), mode="fit_blur"))
    samples = tuple(ActionSample(t=round(float(t), 3), x=round(float(x), 4) if k else None,
                                 y=round(float(y), 4) if k else None, confidence=round(float(c), 3))
                    for t, x, y, c, k in zip(times, xs, ys, score, kept))
    fallback = sum(s.end - s.start for s in spans if s.mode == "fit_blur") / max(end - start, 1e-6)
    return ActionTrack(start=start, end=end, samples=samples, spans=tuple(spans), fallback_share=round(fallback, 3))
