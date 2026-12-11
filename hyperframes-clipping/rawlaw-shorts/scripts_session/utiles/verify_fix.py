"""Vérifie les trois corrections : plus d'images parasites, même durée et même son qu'avant, aucune autre coupe nouvelle."""
import re
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
SCRATCH = Path(sys.argv[1])
SPOTS = {"f06": [(33.08, 33.30)], "f07": [(19.60, 19.90)], "f12": [(7.60, 7.95)]}


def cuts(path: Path) -> list:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-vf", "select='gt(scene,0.25)',showinfo", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    return [float(x) for x in re.findall(r"pts_time:([\d.]+)", log)]


def loudness(path: Path) -> tuple:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af", "ebur128=peak=true", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    return float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1]), float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)[-1])


def duration(path: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout)


def audio_pcm(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32)


rows = []
for clip, spans in SPOTS.items():
    new, old = ROOT / "finals" / f"{clip}_master.mp4", ROOT / "finals" / f"{clip}_v4_avant_correction.mp4"
    c_new, c_old = cuts(new), cuts(old)
    short_new = [(round(a, 3), round(b - a, 3)) for a, b in zip(c_new, c_new[1:]) if b - a < 0.3]
    short_old = [(round(a, 3), round(b - a, 3)) for a, b in zip(c_old, c_old[1:]) if b - a < 0.3]
    a_new, a_old = audio_pcm(new), audio_pcm(old)
    n = min(len(a_new), len(a_old))
    corr = float(np.corrcoef(a_new[:n], a_old[:n])[0, 1]) if n else 0.0
    print(f"{clip}: durée {duration(old):.3f} -> {duration(new):.3f} s | LUFS/crête {loudness(old)} -> {loudness(new)} | corrélation audio {corr:.5f}")
    print(f"   plans < 0,3 s avant: {short_old}\n   plans < 0,3 s après: {short_new}")
    tiles = []
    for lo, hi in spans:
        for t in np.arange(lo, hi, 1 / 24):
            out = SCRATCH / "vf.jpg"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t:.3f}", "-i", str(new), "-frames:v", "1", "-vf", "scale=120:-2", str(out)], check=True)
            im = cv2.imread(str(out)); cv2.putText(im, f"{t:.2f}", (3, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 255, 255), 1); tiles.append(im)
    rows.append(np.hstack(tiles[:12] if len(tiles) >= 12 else tiles + [np.zeros_like(tiles[0])] * (12 - len(tiles))))
cv2.imwrite(str(SCRATCH / "verify_fix.jpg"), np.vstack(rows))
