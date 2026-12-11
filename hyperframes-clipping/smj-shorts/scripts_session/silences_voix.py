"""Silences réels de la piste de voix montée d'un clip : plages de plus de `durée` secondes sous `seuil` dB (20 ms de pas), hors queue d'image tenue.

    python -X utf8 scripts_session/silences_voix.py s03 [durée 0.25] [seuil -50]
"""
import sys
import wave
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
STEP_S = 0.02


def main(clip: str, minimum: float, threshold: float) -> None:
    with wave.open(str(ROOT / "clips" / clip / "assets" / "sfx" / "voice.wav"), "rb") as handle:
        rate, channels = handle.getframerate(), handle.getnchannels()
        raw = handle.readframes(handle.getnframes())
    samples = np.frombuffer(raw, np.int16).astype(np.float32).reshape(-1, channels).mean(axis=1) / 32768.0
    window = int(rate * STEP_S)
    count = len(samples) // window
    levels = [20 * np.log10(np.sqrt(np.mean(samples[i * window:(i + 1) * window] ** 2)) + 1e-9) for i in range(count)]
    total = count * STEP_S
    print(f"{clip} : {total:.2f} s de voix montée ; silences de plus de {minimum:.2f} s sous {threshold:.0f} dB :")
    start = None
    found = 0
    for i, level in enumerate(levels + [0.0]):
        quiet = level < threshold
        if quiet and start is None:
            start = i
        if not quiet and start is not None:
            length = (i - start) * STEP_S
            if length >= minimum:
                found += 1
                print(f"  {start * STEP_S:6.2f} -> {i * STEP_S:6.2f}  ({length:.2f} s)")
            start = None
    print("  aucun" if not found else f"  {found} silence(s)")


if __name__ == "__main__":
    main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 0.25, float(sys.argv[3]) if len(sys.argv) > 3 else -50.0)
