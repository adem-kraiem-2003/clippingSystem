"""Creux sonores autour d'instants de l'épisode (pour placer une coupe sans couper une syllabe).
    python trough.py 01 1941.0 1944.4 ...        épisode et instants (secondes de la source)
Pour chaque instant : les mots de Whisper dans ±RADIUS s (instants décalés de 0,2 à 0,4 s près des pauses), le niveau de la
parole alentour (75e centile), le profil d'énergie par pas de 20 ms (dB, arrondi) et les creux locaux les plus profonds
(instant, dB, largeur à moins de 6 dB du minimum)."""
import json
import sys

import numpy as np

sys.path.insert(0, r"D:\hyperframes-clipping\lhm-shorts\tools")
import build_lhm as B  # noqa: E402

RADIUS, STEP = 0.6, 2
episode = sys.argv[1]
src = B.SOURCE / f"lhm_{int(episode):02d}.mp4"
raw = json.loads((B.SOURCE / f"lhm_{int(episode):02d}_words.json").read_text(encoding="utf-8"))
env = B.energy(src)
for arg in sys.argv[2:]:
    t = float(arg)
    lo, hi = t - RADIUS, t + RADIUS
    a, b = int(lo * 100), int(hi * 100)
    seg = env[a:b]
    smooth = np.array([seg[i:i + STEP].mean() for i in range(0, len(seg) - STEP + 1, STEP)])
    base = a / 100
    level = float(np.percentile(seg, 75))
    words = " ".join(f"{w['text']}[{w['start']:.2f}-{w['end']:.2f}]" for w in raw if lo <= w["start"] < hi)
    minima = []
    for i in range(1, len(smooth) - 1):
        if smooth[i] <= smooth[i - 1] and smooth[i] <= smooth[i + 1] and smooth[i] < level - 14:
            j = i
            while j + 1 < len(smooth) and smooth[j + 1] < smooth[i] + 6:
                j += 1
            k = i
            while k > 0 and smooth[k - 1] < smooth[i] + 6:
                k -= 1
            minima.append((smooth[i], base + i * STEP / 100, (j - k + 1) * STEP * 10))
    minima = sorted(minima)[:5]
    print(f"--- {t:.2f}  (parole ≈ {level:.0f} dB)\n  mots : {words}")
    if len(sys.argv) > 1 and "PROFILE" in __import__("os").environ:
        print("  profil 20 ms depuis", f"{base:.2f} s :", " ".join(f"{v:.0f}" for v in smooth))
    print("  creux :", " | ".join(f"{tt:.2f} s {v:.0f} dB ({w} ms)" for v, tt, w in sorted(minima, key=lambda m: m[1])))
