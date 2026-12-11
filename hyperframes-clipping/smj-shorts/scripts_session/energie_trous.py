"""Énergie sonore dans les trous entre mots alignés : repère une parole que l'alignement n'a pas vue (chiffres, rires, mots avalés).

    python -X utf8 scripts_session/energie_trous.py 2062.0 2098.0 [seuil_trou_s]
Pour chaque trou de plus de `seuil_trou_s` (0,30 par défaut), affiche le niveau (dBFS, pas de 100 ms) : un niveau supérieur à -38 dB ressemble à de la voix.
"""
import json
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STEP_S = 0.1
VOICE_DB = -38.0


def load_audio() -> tuple:
    with wave.open(str(ROOT / "source" / "audio_full.wav"), "rb") as handle:
        rate, channels, width = handle.getframerate(), handle.getnchannels(), handle.getsampwidth()
        raw = handle.readframes(handle.getnframes())
    samples = np.frombuffer(raw, np.int16 if width == 2 else np.int32).astype(np.float32)
    samples = samples.reshape(-1, channels).mean(axis=1) / (32768.0 if width == 2 else 2147483648.0)
    return samples, rate


def level_db(samples: np.ndarray, rate: int, start: float, end: float) -> float:
    chunk = samples[int(start * rate):int(end * rate)]
    return float(20 * np.log10(np.sqrt(np.mean(chunk ** 2)) + 1e-9)) if len(chunk) else -99.0


def main(start: float, end: float, threshold: float) -> None:
    words = json.loads((ROOT / "source" / "words_aligned.json").read_text(encoding="utf-8"))
    inside = [w for w in words if start <= w["start"] < end]
    samples, rate = load_audio()
    for before, after in zip(inside, inside[1:]):
        gap = after["start"] - before["end"]
        if gap < threshold:
            continue
        steps = np.arange(before["end"], after["start"], STEP_S)
        levels = [level_db(samples, rate, float(t), float(min(t + STEP_S, after["start"]))) for t in steps]
        loud = sum(level > VOICE_DB for level in levels)
        marks = "".join("#" if level > VOICE_DB else "." for level in levels)
        print(f'{before["text"]}@{before["end"]:.2f} -> {after["text"]}@{after["start"]:.2f}  trou {gap:.2f} s  voix {loud * STEP_S:.1f} s  [{marks}]  max {max(levels):.0f} dB')


if __name__ == "__main__":
    main(float(sys.argv[1]), float(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 0.30)
