"""Variante B des sons du prototype : même rendu, couche de bruitages abaissée de 4 dB (voix inchangée), puis même mastering."""
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"D:\hyperframes-clipping\lhm-shorts")
CLIP = ROOT / "clips" / "lhm_01f2"
SR, DROP_DB = 48000, -4.0


def load(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


render, voice = load(CLIP / "renders" / "lhm_01f2_v1.mp4"), load(CLIP / "assets" / "sfx" / "voice.wav")
n = min(len(render), len(voice))
mix = voice[:n] + (render[:n] - voice[:n]) * 10 ** (DROP_DB / 20)
tmp_wav = ROOT / "review" / "proto" / "b_mix.wav"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(tmp_wav)],
               input=mix.astype(np.float32).tobytes(), check=True)
raw_b = ROOT / "review" / "proto" / "lhm_01f2_B_brut.mp4"
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(CLIP / "renders" / "lhm_01f2_v1.mp4"), "-i", str(tmp_wav), "-map", "0:v",
                "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "320k", str(raw_b)], check=True)
master_b = ROOT / "review" / "proto" / "lhm_01f2_B_master.mp4"
print(subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "master.py"), str(raw_b), str(master_b)],
                     capture_output=True, text=True).stdout.strip().splitlines()[-1])
for src, dst in ((master_b, "lhm_01f2_B_sons_moins4dB_720p.mp4"), (ROOT / "finals_lhm" / "lhm_01f2_master.mp4", "lhm_01f2_A_720p.mp4"),
                 (ROOT / "review" / "proto" / "lhm_01f_v1.mp4", "lhm_01f_v1_720p.mp4")):
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "24",
                    "-preset", "fast", "-c:a", "aac", "-b:a", "192k", str(ROOT / "review" / "proto" / dst)], check=True)
tmp_wav.unlink()
raw_b.unlink()
print("ok")
