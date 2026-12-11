"""Repérage (lecture seule) : dans chaque clip LHM, pauses d'au moins MIN_PAUSE s sans parole dans la source (silences de
build_lhm.silences, −42 dB) à l'intérieur des plages gardées, avec la phrase qui précède et ce qui suit. Sert à choisir à
la main les vrais chocs du « faah »."""
import json
import sys

sys.path.insert(0, r"D:\hyperframes-clipping\lhm-shorts\tools")
import build_lhm as B  # noqa: E402

MIN_PAUSE = .6
for n, spec in B.CLIPS.items():
    if n == "01f2":
        continue
    src = B.SOURCE / f"lhm_{B.source_no(n):02d}.mp4"
    raw = json.loads((B.SOURCE / f"lhm_{B.source_no(n):02d}_words.json").read_text(encoding="utf-8"))
    found = []
    for a, b in spec.get("keep") or []:
        for s0, s1 in B.silences(src):
            if s1 - s0 < MIN_PAUSE or not a + 1 <= s0 < b - .3:
                continue
            before = [w["text"] for w in raw if a <= w["start"] < s0 + .1][-14:]
            after = " ".join(w["text"] for w in raw if s0 + .1 <= w["start"] < b)[:70]
            found.append(f"    {s0:7.2f} s  pause {s1 - s0:.2f} s  …{' '.join(before)}  ‖ {after}")
    print(f"lhm_{n} ({len(found)})")
    print("\n".join(found) or "    aucune pause")
