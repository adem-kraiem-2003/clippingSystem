"""Variantes d'écoute du prototype 2 (01e2) : même rendu, seule la couche du « faah » change, puis même mastering.
  sans  : le « faah » retiré (les autres sons sont intacts)
  A     : le rendu tel quel (partie forte du « faah » 6 dB sous la voix de la phrase qui précède : la règle)
  B     : « faah » relevé de BOOST_DB (6 dB) : partie forte au niveau de la voix de la phrase"""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"D:\hyperframes-clipping\lhm-shorts")
CLIP = ROOT / "clips" / "lhm_01e2"
PROTO = ROOT / "review" / "proto"
SR, FAH_LEN, BOOST_DB = 48000, 1.25, 6.0


def load(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


report = (ROOT / "review" / "sfx" / "lhm_01e2.txt").read_text(encoding="utf-8").splitlines()
line = next(x for x in report if " fah " in x)
start = float(re.match(r"\s+([\d.]+) s", line).group(1))
gain = float(re.search(r"gain\s+(-?[\d.]+) dB", line).group(1))
print(f"faah à {start:.2f} s, gain {gain:+.1f} dB ; variante B : {BOOST_DB:+.1f} dB (gain {gain + BOOST_DB:+.1f} dB)")

render_path = CLIP / "renders" / "lhm_01e2_v1.mp4"
render, voice = load(render_path), load(CLIP / "assets" / "sfx" / "voice.wav")
n = min(len(render), len(voice))
render, voice = render[:n], voice[:n]
sfx = render - voice
a, b = int((start - .1) * SR), int((start + FAH_LEN + .1) * SR)
outside = np.abs(np.concatenate([sfx[:a], sfx[b:]])).max()
print(f"crête de la couche sons hors fenêtre du faah (riser et impact de 39 s, whoosh de 0,3 s) : {20 * np.log10(outside + 1e-9):.1f} dBFS")
others_in = [t for t in (0.3, 39.4) if a / SR <= t <= b / SR]
assert not others_in, f"un autre son tombe dans la fenêtre du faah : {others_in}"

variants = {}
for key, factor in (("sans", 0.0), ("B", 10 ** (BOOST_DB / 20))):
    scaled = sfx.copy()
    scaled[a:b] *= factor
    mix = voice + scaled
    print(f"{key} : crête du mélange {20 * np.log10(np.abs(mix).max()):.1f} dBFS")
    tmp = PROTO / f"_faah_{key}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", str(tmp)],
                   input=mix.astype(np.float32).tobytes(), check=True)
    raw = PROTO / f"_faah_{key}_brut.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(render_path), "-i", str(tmp), "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "320k", str(raw)], check=True)
    master = PROTO / f"lhm_01e2_{key}_master.mp4"
    print(subprocess.run([sys.executable, "-X", "utf8", str(ROOT / "tools" / "master.py"), str(raw), str(master)],
                         capture_output=True, text=True).stdout.strip().splitlines()[-1])
    variants[key] = master
    tmp.unlink()
    raw.unlink()
variants["A"] = ROOT / "finals_lhm" / "lhm_01e2_master.mp4"
names = {"sans": "lhm_01e2_sans_faah_720p.mp4", "A": "lhm_01e2_faah_A_sous_la_voix_720p.mp4",
         "B": "lhm_01e2_faah_B_niveau_de_la_voix_720p.mp4"}
for key, dst in names.items():
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(variants[key]), "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "24",
                    "-preset", "fast", "-c:a", "aac", "-b:a", "192k", str(PROTO / dst)], check=True)
print("ok")
