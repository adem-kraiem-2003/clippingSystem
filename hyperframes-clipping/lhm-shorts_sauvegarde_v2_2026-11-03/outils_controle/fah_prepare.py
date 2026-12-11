"""Convertit les 3 « faah » Myinstants en WAV 48 kHz (assets/sfx_web/fah_N.wav), les mesure et écrit une écoute à la suite."""
import subprocess
from pathlib import Path

import numpy as np

ROOT = Path(r"D:\hyperframes-clipping\lhm-shorts")
SRC = ROOT / "assets" / "sfx_web" / "src" / "myinstants"
FILES = [("fah_1", "fah-perfect-sync.mp3"), ("fah_2", "faahhh.mp3"), ("fah_3", "faaahhh_771BFVE.mp3")]
SR = 48000


def load(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def db(x):
    return 20 * np.log10(x + 1e-9)


parts = []
for stem, name in FILES:
    out = ROOT / "assets" / "sfx_web" / f"{stem}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(SRC / name), "-ar", str(SR), "-ac", "2", str(out)], check=True)
    x = load(out)
    env = db(np.sqrt(np.convolve(x ** 2, np.ones(480) / 480, mode="same")))[::480]      # pas de 10 ms
    top = env.max()
    active = np.where(env > top - 20)[0]
    above = env > top - 12
    onsets = int(np.sum(above[1:] & ~above[:-1]) + above[0])
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    freqs = np.fft.rfftfreq(len(x), 1 / SR)
    centroid = float((spec * freqs).sum() / spec.sum())
    low = float(spec[freqs < 150].sum() / spec.sum())
    print(f"{stem} ({name}) : {len(x) / SR:.2f} s, crête {db(np.abs(x).max()):.1f} dBFS, son actif {active[0] / 100:.2f}-"
          f"{active[-1] / 100:.2f} s, crête d'enveloppe à {env.argmax() / 100:.2f} s, {onsets} attaque(s), "
          f"centre spectral {centroid:.0f} Hz, part sous 150 Hz {low * 100:.0f} %")
    print("   enveloppe (dB, pas de 100 ms) :", " ".join(f"{v:.0f}" for v in env[::10]))
    parts.append(out)
listen = ROOT / "review" / "proto" / "faah_3_versions.wav"
inputs = sum((["-i", str(p)] for p in parts), [])
filt = "".join(f"[{k}:a]apad=pad_dur=1[a{k}];" for k in range(len(parts))) + "".join(f"[a{k}]" for k in range(len(parts))) + \
    f"concat=n={len(parts)}:v=0:a=1[out]"
subprocess.run(["ffmpeg", "-y", "-v", "error", *inputs, "-filter_complex", filt, "-map", "[out]", "-ar", str(SR), str(listen)], check=True)
print("écoute :", listen)
