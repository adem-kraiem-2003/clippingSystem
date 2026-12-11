"""Étage 1, mesures : ce qui bouge dans le jeu, la caméra, la lumière, les couleurs et le son, image par image.

Tout est calculé sur la **région gameplay** (facecam et incrustations masquées), en basse définition (4 images/s,
320 px de large par défaut). Le mouvement de la caméra est estimé à part (corrélation de phase) puis compensé :
un panoramique seul ne produit presque pas de mouvement local.
"""
import subprocess
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, fields
from pathlib import Path

import cv2
import numpy as np

from clipper.signals import _read_wav

BLACK_LUMA = 12.0
FROZEN_DIFF = 0.5
MOVING_PIXEL = 25.0
MIN_CENTROID_SHARE = 0.002
MIN_RESPONSE = 0.02
N_FFT, FFT_HOP = 1024, 256
AUDIO_CHUNK_S = 60.0


@dataclass
class FrameSignals:
    """Une valeur par image échantillonnée (même longueur pour chaque tableau)."""
    t: np.ndarray
    cam_dx: np.ndarray            # déplacement global de la caméra, fraction de la largeur
    cam_dy: np.ndarray
    cam_response: np.ndarray      # qualité de l'estimation (≈ 0 sur une coupe)
    local_motion: np.ndarray      # écart moyen après compensation du mouvement global (niveaux 0-255)
    moving_share: np.ndarray      # part de l'image en mouvement propre
    centroid_x: np.ndarray        # centre du mouvement propre (0-1), NaN si trop peu de mouvement
    centroid_y: np.ndarray
    global_diff: np.ndarray       # écart moyen brut, sans compensation (coupes, écrans figés)
    luma: np.ndarray
    warm_share: np.ndarray        # pixels très lumineux et chauds (flash d'explosion)
    red_share: np.ndarray         # rouge et bleu saturés et lumineux (gyrophares)
    blue_share: np.ndarray
    audio_flux: np.ndarray        # flux spectral (transitoires), max sur l'intervalle de l'image
    audio_db: np.ndarray
    speech: np.ndarray            # le streamer parle (d'après les silences mesurés, sans lire le texte)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = path.with_name(path.stem + ".tmp.npz")
        np.savez_compressed(temporary, **{f.name: getattr(self, f.name) for f in fields(self)})
        temporary.replace(path)

    @classmethod
    def load(cls, path: Path) -> "FrameSignals":
        with np.load(path) as data:
            return cls(**{f.name: data[f.name] for f in fields(cls)})

    def __len__(self) -> int:
        return len(self.t)


def frame_size(source_width: int, source_height: int, width: int) -> tuple[int, int]:
    return width, max(2, round(width * source_height / source_width / 2) * 2)


def gameplay_mask(width: int, height: int, masked: Sequence[tuple[float, float, float, float]]) -> np.ndarray:
    """1 sur le gameplay, 0 sur les rectangles masqués (x, y, largeur, hauteur en fractions de l'image)."""
    mask = np.ones((height, width), np.float32)
    for x, y, w, h in masked:
        x0, y0 = max(0, int(x * width)), max(0, int(y * height))
        x1, y1 = min(width, int(np.ceil((x + w) * width))), min(height, int(np.ceil((y + h) * height)))
        mask[y0:y1, x0:x1] = 0.0
    return mask


def decode_frames(ffmpeg: Path, video: Path, fps: float, width: int, height: int,
                  hwaccel: str | None = None) -> Iterator[tuple[float, np.ndarray]]:
    command = [str(ffmpeg), "-hide_banner", "-v", "error"]
    if hwaccel:
        command += ["-hwaccel", hwaccel]
    command += ["-i", str(video), "-an", "-sn", "-vf", f"fps={fps},scale={width}:{height}",
                "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"]
    size = width * height * 3
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        index = 0
        while True:
            data = process.stdout.read(size)
            if len(data) < size:
                break
            yield index / fps, np.frombuffer(data, np.uint8).reshape(height, width, 3)
            index += 1


class _FrameMeter:
    def __init__(self, width: int, height: int, mask: np.ndarray) -> None:
        self.width, self.height, self.mask = width, height, mask
        self.mask_sum = max(float(mask.sum()), 1.0)
        self.window = cv2.createHanningWindow((width, height), cv2.CV_32F)
        self.previous: np.ndarray | None = None
        self.grid_x, self.grid_y = np.meshgrid(np.arange(width, dtype=np.float32), np.arange(height, dtype=np.float32))

    def measure(self, frame: np.ndarray) -> tuple[float, ...]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY).astype(np.float32)
        mask, total = self.mask, self.mask_sum
        luma = float((gray * mask).sum() / total)
        colour = self._colours(frame)
        previous, self.previous = self.previous, gray
        if previous is None:
            return (0.0, 0.0, 1.0, 0.0, 0.0, np.nan, np.nan, 0.0, luma, *colour)
        # Copies : phaseCorrelate applique la fenêtre de Hann dans les tableaux d'entrée quand aucun bourrage n'est
        # nécessaire, ce qui abîmerait l'image gardée pour la comparaison suivante.
        (dx, dy), response = cv2.phaseCorrelate(previous.copy(), gray.copy(), self.window)
        if not np.isfinite(response) or response < MIN_RESPONSE:
            dx = dy = 0.0
            response = 0.0 if not np.isfinite(response) else response
        shifted = cv2.warpAffine(previous, np.float32([[1, 0, dx], [0, 1, dy]]), (self.width, self.height),
                                 borderMode=cv2.BORDER_REPLICATE)
        border = int(min(max(abs(dx), abs(dy)) + 2, min(self.width, self.height) // 4))
        valid = mask.copy()
        if border:
            valid[:border, :] = valid[-border:, :] = 0
            valid[:, :border] = valid[:, -border:] = 0
        count = max(float(valid.sum()), 1.0)
        residual = np.abs(gray - shifted) * valid
        moving = residual > MOVING_PIXEL
        share = float(moving.sum() / count)
        cx = cy = np.nan
        if share >= MIN_CENTROID_SHARE:
            weights = residual * moving
            weight = float(weights.sum())
            cx = float((weights * self.grid_x).sum() / weight / self.width)
            cy = float((weights * self.grid_y).sum() / weight / self.height)
        global_diff = float((np.abs(gray - previous) * mask).sum() / total)
        return (dx / self.width, dy / self.width, float(response), float(residual.sum() / count), share, cx, cy,
                global_diff, luma, *colour)

    def _colours(self, frame: np.ndarray) -> tuple[float, float, float]:
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        hue, sat, val = hsv[..., 0], hsv[..., 1], hsv[..., 2]
        vivid = (sat > 150) & (val > 150) & (self.mask > 0)
        red = vivid & ((hue < 10) | (hue > 170))
        blue = vivid & (hue >= 100) & (hue <= 130)
        b, g, r = (frame[..., i].astype(np.int16) for i in range(3))
        warm = (val > 200) & (r > b + 60) & (r >= g) & (self.mask > 0)
        total = self.mask_sum
        return float(warm.sum() / total), float(red.sum() / total), float(blue.sum() / total)


def measure_frames(frames: Iterator[tuple[float, np.ndarray]], width: int, height: int,
                   mask: np.ndarray) -> dict[str, np.ndarray]:
    meter = _FrameMeter(width, height, mask)
    times, rows = [], []
    for t, frame in frames:
        times.append(t)
        rows.append(meter.measure(frame))
    names = ("cam_dx", "cam_dy", "cam_response", "local_motion", "moving_share", "centroid_x", "centroid_y",
             "global_diff", "luma", "warm_share", "red_share", "blue_share")
    table = np.asarray(rows, np.float64).reshape(-1, len(names))
    return {"t": np.asarray(times, np.float64), **{name: table[:, i] for i, name in enumerate(names)}}


def _spectral(samples: np.ndarray, rate: int) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Flux spectral et niveau (dB) par trame de 64 ms, calculés par blocs pour tenir en mémoire sur 3 h."""
    audio = samples.astype(np.float32) / 32768.0
    window = np.hanning(N_FFT).astype(np.float32)
    chunk = int(AUDIO_CHUNK_S * rate) // FFT_HOP * FFT_HOP
    times, flux, level = [], [], []
    previous = None
    for start in range(0, max(len(audio) - N_FFT, 0) + 1, chunk):
        piece = audio[start:start + chunk + N_FFT]
        if len(piece) < N_FFT:
            break
        frames = np.lib.stride_tricks.sliding_window_view(piece, N_FFT)[::FFT_HOP]
        frames = frames[: max(1, min(len(frames), chunk // FFT_HOP))]
        magnitude = np.abs(np.fft.rfft(frames * window, axis=1))
        stacked = magnitude if previous is None else np.vstack([previous[None, :], magnitude])
        diff = np.maximum(np.diff(stacked, axis=0), 0).mean(axis=1)
        flux.append(diff if previous is not None else np.concatenate([[0.0], diff]))
        rms = np.sqrt(np.mean(frames ** 2, axis=1))
        level.append(20 * np.log10(np.maximum(rms, 1e-5)))
        times.append((start + np.arange(len(frames)) * FFT_HOP + N_FFT / 2) / rate)
        previous = magnitude[-1]
    if not times:
        return np.zeros(0), np.zeros(0), np.zeros(0)
    return np.concatenate(times), np.concatenate(flux), np.concatenate(level)


def measure_audio(wav: Path | None, times: np.ndarray, fps: float) -> tuple[np.ndarray, np.ndarray]:
    if wav is None or not wav.is_file() or not len(times):
        return np.zeros(len(times)), np.full(len(times), -100.0)
    samples, rate = _read_wav(wav)
    stft_t, flux, level = _spectral(samples, rate)
    if not len(stft_t):
        return np.zeros(len(times)), np.full(len(times), -100.0)
    half = 0.5 / fps
    low = np.searchsorted(stft_t, times - half)
    high = np.maximum(np.searchsorted(stft_t, times + half), low + 1)
    low, high = np.minimum(low, len(stft_t) - 1), np.minimum(high, len(stft_t))
    peak_flux = np.array([flux[a:b].max() for a, b in zip(low, high)])
    mean_db = np.array([level[a:b].mean() for a, b in zip(low, high)])
    return peak_flux, mean_db


def speech_mask(times: np.ndarray, gaps: Sequence[dict] | None, speech_span: tuple[float, float] | None
                ) -> np.ndarray:
    """Vrai quand le streamer parle : dans la plage de parole et hors des silences mesurés."""
    if gaps is None or speech_span is None:
        return np.zeros(len(times), bool)
    inside = (times >= speech_span[0]) & (times <= speech_span[1])
    starts = np.array([g["start"] for g in gaps])
    ends = np.array([g["end"] for g in gaps])
    order = np.argsort(starts)
    starts, ends = starts[order], ends[order]
    index = np.searchsorted(starts, times, side="right") - 1
    in_gap = (index >= 0) & (times <= ends[np.clip(index, 0, None)]) if len(starts) else np.zeros(len(times), bool)
    return inside & ~in_gap


def measure_source(ffmpeg: Path, video: Path, source_size: tuple[int, int], fps: float, width: int,
                   hwaccel: str | None, masked: Sequence[tuple[float, float, float, float]], wav: Path | None,
                   gaps: Sequence[dict] | None, speech_span: tuple[float, float] | None) -> FrameSignals:
    width, height = frame_size(*source_size, width)
    mask = gameplay_mask(width, height, masked)
    video_part = measure_frames(decode_frames(ffmpeg, video, fps, width, height, hwaccel), width, height, mask)
    flux, level = measure_audio(wav, video_part["t"], fps)
    return FrameSignals(**video_part, audio_flux=flux, audio_db=level,
                        speech=speech_mask(video_part["t"], gaps, speech_span))
