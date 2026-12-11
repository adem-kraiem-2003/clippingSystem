"""Contrôle des coupes d'un clip LHM (version 2) : pour chaque borne de morceau de la source, niveau sonore minimal à ± 30 ms
comparé à la parole locale (90e centile à ± 3 s) ; une coupe est « propre » si ce minimum est au moins 22 dB sous la
parole locale (vrai silence). Signale aussi les mots que Whisper place de part et d'autre.
    python cutcheck.py 01a2 01b2 ..."""
import json
import sys

import numpy as np

sys.path.insert(0, r"D:\hyperframes-clipping\lhm-shorts\tools")
import build_lhm as B  # noqa: E402

CLEAN_DB = 22
for key in sys.argv[1:]:
    spec = B.CLIPS[key]
    src = B.SOURCE / f"lhm_{B.source_no(key):02d}.mp4"
    env = B.energy(src)
    raw = B.caption_words(key, json.loads((B.SOURCE / f"lhm_{B.source_no(key):02d}_words.json").read_text(encoding="utf-8")))
    cold, main = B.segments(key)
    print(f"== {key}")
    for label, segs in (("ouverture", cold), ("corps", main)):
        for i, (a, b) in enumerate(segs):
            for side, t in (("début", a), ("fin", b)):
                lo, hi = int(t * 100) - 3, int(t * 100) + 4
                around = env[max(lo, 0):hi]
                local = float(np.percentile(env[max(int((t - 3) * 100), 0):int((t + 3) * 100)], 90))
                low = float(around.min())
                before = " ".join(w["text"] for w in raw if t - 1.2 <= w["start"] < t + .05)[-34:]
                after = " ".join(w["text"] for w in raw if t - .05 <= w["start"] < t + 1.2)[:34]
                clean = low <= local - CLEAN_DB
                tag = "ok " if clean else "!! "
                # un début ou une fin de chaîne de plages jointes (même source) n'est pas une vraie coupe : ignorée si contiguë
                print(f"  {tag}{label[:3]} {i} {side:5s} {t:9.2f} s  min {low:6.1f} dB  parole {local:6.1f} dB  …{before} ‖ {after}…")
