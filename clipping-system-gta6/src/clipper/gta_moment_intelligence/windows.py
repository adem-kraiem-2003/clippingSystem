"""Étage 1, décisions : quelles fenêtres méritent un regard, sans aucun modèle.

Une fenêtre ne s'ouvre que si **deux familles de signaux** s'accordent (mouvement propre, choc lumineux, son,
gyrophares, coupe). Un panoramique seul, un menu, un écran de chargement ou une coupe isolée n'en ouvrent jamais.
Chaque valeur est comparée à la ligne de base des 60 s précédentes (médiane et écart absolu médian).
"""
import math
from collections import defaultdict
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

from clipper.gta_config import MomentsConfig
from clipper.gta_moment_intelligence.contracts import CandidateWindow, SignalEvidence
from clipper.gta_moment_intelligence.measures import BLACK_LUMA, FROZEN_DIFF, FrameSignals

FAMILIES = ("motion", "shock", "audio", "police", "cut")
Z_CAP = 10.0
CUT_RESPONSE = 0.1
MIN_HISTORY_SHARE = 0.2


def rolling_median(values: np.ndarray, history: int) -> tuple[np.ndarray, np.ndarray]:
    """Médiane et écart absolu médian des `history` valeurs précédentes (début du live : valeurs globales)."""
    count = len(values)
    global_median = float(np.median(values))
    global_mad = float(np.median(np.abs(values - global_median)))
    median, mad = np.empty(count), np.empty(count)
    stride = max(1, history // 20)
    for index in range(0, count, stride):
        segment = values[max(0, index - history):index]
        if len(segment) < max(8, history * MIN_HISTORY_SHARE):
            m, d = global_median, global_mad
        else:
            m = float(np.median(segment))
            d = float(np.median(np.abs(segment - m)))
        median[index:index + stride], mad[index:index + stride] = m, d
    return median, mad


def robust_z(values: np.ndarray, history: int, floor: float) -> np.ndarray:
    """Écart à la ligne de base des valeurs précédentes, en écarts absolus médians (plancher `floor`)."""
    if not len(values):
        return np.zeros(0)
    median, mad = rolling_median(values, history)
    return (values - median) / np.maximum(1.4826 * mad, floor)


def baseline(values: np.ndarray, history: int) -> np.ndarray:
    return rolling_median(values, history)[0] if len(values) else np.zeros(0)


def dilate(flags: np.ndarray, radius: int) -> np.ndarray:
    if radius <= 0 or not flags.any():
        return flags.copy()
    return np.convolve(flags.astype(float), np.ones(2 * radius + 1), mode="same") > 0


def runs(flags: np.ndarray) -> list[tuple[int, int]]:
    """Plages [début, fin] (incluses) des valeurs vraies."""
    padded = np.concatenate([[False], flags, [False]]).astype(int)
    edges = np.flatnonzero(np.diff(padded))
    return [(int(a), int(b) - 1) for a, b in zip(edges[::2], edges[1::2])]


@dataclass
class Stage1:
    families: dict[str, np.ndarray]
    contributions: dict[str, np.ndarray]
    strength: np.ndarray
    excluded: np.ndarray
    z_local: np.ndarray
    z_global: np.ndarray
    audio_score: np.ndarray
    loud_jump: np.ndarray
    flash_jump: np.ndarray
    flips: np.ndarray


def _excluded(signals: FrameSignals, config: MomentsConfig) -> np.ndarray:
    fps = config.sample_fps
    black = signals.luma < BLACK_LUMA
    frozen = np.zeros(len(signals), bool)
    for a, b in runs(signals.global_diff < FROZEN_DIFF):
        if (b - a + 1) / fps >= config.menu_min_s:
            frozen[a:b + 1] = True
    return dilate(black | frozen, round(fps))


def _flash(signals: FrameSignals, config: MomentsConfig) -> np.ndarray:
    """Saut de lumière qui retombe dans la seconde (un flash, pas un retour d'écran noir)."""
    luma = signals.luma
    jump = np.concatenate([[0.0], np.diff(luma)])
    ahead = round(config.sample_fps)
    later = np.array([luma[min(i + 1, len(luma) - 1):i + 1 + ahead].min() if i + 1 < len(luma) else luma[i]
                      for i in range(len(luma))])
    falls_back = (luma - later) >= jump / 2
    return np.where((jump > 0) & falls_back, jump, 0.0)


def _police_flips(signals: FrameSignals, config: MomentsConfig) -> np.ndarray:
    """Changements de dominance rouge / bleu (gyrophares), comptés sur une fenêtre glissante.

    On compare l'excès de rouge et de bleu vifs à leur moyenne des secondes voisines : les couleurs fixes du décor
    (voitures, enseignes) s'annulent, seule l'alternance reste. À 4 images/s, un gyrophare de 2 à 4 Hz est vu
    par repliement comme des changements de dominance irréguliers, ce qui suffit."""
    width = max(1, round(config.police_window_s * config.sample_fps))
    kernel = np.ones(width) / width
    red = signals.red_share - np.convolve(signals.red_share, kernel, mode="same")
    blue = signals.blue_share - np.convolve(signals.blue_share, kernel, mode="same")
    floor = config.police_min_share
    # Alternance : le rouge monte pendant que le bleu baisse (et inversement), pas deux couleurs qui bougent au hasard.
    dominance = np.where((red >= floor) & (blue <= -floor / 2), 1,
                         np.where((blue >= floor) & (red <= -floor / 2), -1, 0))
    flips = np.zeros(len(dominance))
    last = 0
    for index, value in enumerate(dominance):
        if value:
            if last and value != last:
                flips[index] = 1
            last = value
    return np.convolve(flips, np.ones(width), mode="same")


def stage1(signals: FrameSignals, config: MomentsConfig) -> Stage1:
    fps, history = config.sample_fps, max(1, round(config.baseline_s * config.sample_fps))
    excluded = _excluded(signals, config)
    z_local = robust_z(signals.local_motion, history, 0.5)
    z_global = robust_z(signals.global_diff, history, 1.0)
    positive = signals.audio_flux[signals.audio_flux > 0]
    flux_floor = max(1e-6, 0.05 * float(np.median(positive))) if len(positive) else 1e-6
    attenuation = np.where(signals.speech, config.speech_attenuation, 1.0)
    audio_score = np.maximum(robust_z(signals.audio_flux, history, flux_floor), 0) * attenuation
    loud_jump = np.maximum(signals.audio_db - baseline(signals.audio_db, history), 0) * attenuation
    flash_jump = _flash(signals, config)
    flips = _police_flips(signals, config)
    families = {
        "motion": (z_local >= config.z_on) & (signals.moving_share >= config.min_moving_share),
        "shock": (flash_jump >= config.flash_min_jump)
        | ((signals.warm_share >= config.warm_min_share) & (flash_jump >= config.flash_min_jump / 2)),
        "audio": (audio_score >= config.z_on) | (loud_jump >= config.loudness_jump_db),
        "police": flips >= config.police_min_flips,
        "cut": (z_global >= config.z_on) & (signals.cam_response < CUT_RESPONSE),
    }
    contributions = {
        "motion": np.where(families["motion"], np.minimum(z_local, Z_CAP), 0.0),
        "shock": np.where(families["shock"], np.minimum(3 * flash_jump / config.flash_min_jump, Z_CAP), 0.0),
        "audio": np.where(families["audio"], np.minimum(np.maximum(audio_score, loud_jump / 2), Z_CAP), 0.0),
        "police": np.where(families["police"], np.minimum(3.0 * flips / config.police_min_flips, Z_CAP), 0.0),
        "cut": np.where(families["cut"], 0.5 * np.minimum(z_global, Z_CAP), 0.0),
    }
    strength = np.where(excluded, 0.0, sum(contributions.values()))
    return Stage1(families, contributions, strength, excluded, z_local, z_global, audio_score, loud_jump,
                  flash_jump, flips)


def _evidence(signals: FrameSignals, stage: Stage1, a: int, b: int, families: Sequence[str]) -> list[SignalEvidence]:
    t = signals.t
    found = []

    def at(values: np.ndarray) -> int:
        return a + int(np.argmax(values[a:b + 1]))

    if "motion" in families:
        i = at(stage.contributions["motion"])
        found.append(SignalEvidence(signal="local_motion", t=round(t[i], 3), value=round(float(signals.local_motion[i]), 3),
                                    z=round(float(stage.z_local[i]), 2)))
    if "shock" in families:
        i = at(stage.contributions["shock"])
        warm = signals.warm_share[i] > 0
        found.append(SignalEvidence(signal="warm_flash" if warm else "flash", t=round(t[i], 3),
                                    value=round(float(stage.flash_jump[i]), 2)))
    if "audio" in families:
        i = at(stage.contributions["audio"])
        if stage.audio_score[i] >= stage.loud_jump[i] / 2:
            found.append(SignalEvidence(signal="audio_transient", t=round(t[i], 3),
                                        value=round(float(signals.audio_flux[i]), 6), z=round(float(stage.audio_score[i]), 2)))
        else:
            found.append(SignalEvidence(signal="loudness_jump", t=round(t[i], 3), value=round(float(stage.loud_jump[i]), 2)))
    if "police" in families:
        i = at(stage.flips)
        found.append(SignalEvidence(signal="police_lights", t=round(t[i], 3), value=float(stage.flips[i])))
    if "cut" in families:
        i = at(stage.contributions["cut"])
        found.append(SignalEvidence(signal="cut", t=round(t[i], 3), value=round(float(signals.global_diff[i]), 2),
                                    z=round(float(stage.z_global[i]), 2)))
    shift = np.hypot(signals.cam_dx[a:b + 1], signals.cam_dy[a:b + 1])
    i = a + int(np.argmax(shift))
    found.append(SignalEvidence(signal="camera_motion", t=round(t[i], 3), value=round(float(shift.max()), 4)))
    return found


def detect_windows(signals: FrameSignals, config: MomentsConfig) -> tuple[list[CandidateWindow], Stage1]:
    stage = stage1(signals, config)
    if not len(signals):
        return [], stage
    fps = config.sample_fps
    radius = round(config.dilate_s * fps)
    # Une famille active pendant un menu, un écran noir ou figé ne compte pas, même par débordement sur ses voisines.
    stage.families = {name: flags & ~stage.excluded for name, flags in stage.families.items()}
    count = sum(dilate(stage.families[name], radius).astype(int) for name in FAMILIES)
    count = np.where(stage.excluded, 0, count)
    spans = [(a, b) for a, b in runs(count >= 1) if (count[a:b + 1] >= config.min_families).any()]
    merged: list[list[int]] = []
    for a, b in spans:
        if merged and (a - merged[-1][1]) / fps < config.merge_gap_s:
            merged[-1][1] = b
        else:
            merged.append([a, b])
    windows = []
    for a, b in merged:
        peak = a + int(np.argmax(stage.strength[a:b + 1]))
        limit = round(config.max_window_s * fps / 2)
        if b - a > 2 * limit:
            a, b = max(a, peak - limit), min(b, peak + limit)
        active = [name for name in FAMILIES if stage.families[name][a:b + 1].any()]
        if len(active) < min(config.min_families, len(FAMILIES)):
            continue
        near = slice(max(a, peak - round(fps)), min(b, peak + round(fps)) + 1)
        primary = max(active, key=lambda name: float(stage.contributions[name][near].max()))
        hint = "police_chase" if "police" in active else (
            "crash_explosion" if "shock" in active and (signals.warm_share[a:b + 1] >= config.warm_min_share).any()
            else None)
        windows.append(CandidateWindow(
            window_id=f"gtw_{len(windows) + 1:04d}", start=round(float(signals.t[a]), 3),
            end=round(float(signals.t[b]) + 1 / fps, 3), peak=round(float(signals.t[peak]), 3), families=tuple(active),
            primary=primary, strength=round(float(stage.strength[a:b + 1].max()), 3), hint=hint,
            evidence=tuple(_evidence(signals, stage, a, b, active))))
    return windows, stage


def shortlist(windows: Sequence[CandidateWindow], duration: float, per_hour: int) -> list[CandidateWindow]:
    """Au plus `per_hour` fenêtres par heure, à tour de rôle par famille principale (quota : pas tout aux explosions)."""
    total = max(1, math.ceil(per_hour * duration / 3600))
    groups: dict[str, list[CandidateWindow]] = defaultdict(list)
    for window in sorted(windows, key=lambda w: (-w.strength, w.start)):
        groups[window.primary].append(window)
    order = sorted(groups, key=lambda name: -groups[name][0].strength)
    chosen: list[CandidateWindow] = []
    while len(chosen) < total and any(groups.values()):
        for name in order:
            if groups[name] and len(chosen) < total:
                chosen.append(groups[name].pop(0))
    return sorted(chosen, key=lambda w: w.start)
