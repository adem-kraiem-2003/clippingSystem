"""Lecture d'un clip LHM pour annoter la version 2 : texte de l'épisode autour des plages gardées, découpé aux vraies pauses
(silences mesurés à -42 dB, pas les instants de Whisper), plages actuelles marquées, plans (qui est à l'écran).
    python outline.py 01a [avant] [après]     (secondes de contexte avant le début et après la fin, 6 et 4 par défaut)"""
import json
import sys

sys.path.insert(0, r"D:\hyperframes-clipping\lhm-shorts\tools")
import build_lhm as B  # noqa: E402

key = sys.argv[1]
before = float(sys.argv[2]) if len(sys.argv) > 2 else 6.0
after = float(sys.argv[3]) if len(sys.argv) > 3 else 4.0
spec = B.CLIPS[key]
src = B.SOURCE / f"lhm_{B.source_no(key):02d}.mp4"
raw = json.loads((B.SOURCE / f"lhm_{B.source_no(key):02d}_words.json").read_text(encoding="utf-8"))
keep = spec.get("keep") or [(0.0, B.duration(src))]
cold = spec.get("cold")
lo, hi = min(a for a, _b in keep) - before, max(b for _a, b in keep) + after
if cold:
    c = cold if isinstance(cold[0], (tuple, list)) else [cold]
    lo, hi = min(lo, min(a for a, _b in c) - 1), max(hi, max(b for _a, b in c) + 1)
lo = max(lo, 0.0)
gaps = [(s0, s1) for s0, s1 in B.silences(src) if s1 > lo and s0 < hi and s1 - s0 >= .45]


def where(t):
    marks = [f"K{i}" for i, (a, b) in enumerate(keep) if a <= t < b]
    if cold:
        for a, b in (cold if isinstance(cold[0], (tuple, list)) else [cold]):
            if a <= t < b:
                marks.append("COLD")
    return "+".join(marks) or "  "


words = []
for w in raw:
    if not lo <= w["start"] < hi:
        continue
    st = w["start"]
    straddle = [s1 for s0, s1 in gaps if s0 - .6 < st < s1 - .05 and w["end"] > s1 + .05]
    words.append({**w, "start": round(straddle[-1], 3) if straddle else st})
print(f"== {key}  keep {keep}  cold {cold}  fenêtre {lo:.1f}-{hi:.1f}")
chunk, out = [], []
gi = 0
for w in words:
    while gi < len(gaps) and gaps[gi][1] <= w["start"] + .001:
        if chunk:
            out.append((chunk, gaps[gi]))
            chunk = []
        gi += 1
    chunk.append(w)
if chunk:
    out.append((chunk, None))
for chunk, gap in out:
    t0 = chunk[0]["start"]
    text = " ".join(w["text"] for w in chunk)
    tail = f" ‖ pause {gap[1] - gap[0]:.2f} s ({gap[0]:.2f}-{gap[1]:.2f})" if gap else ""
    print(f"{t0:8.2f} [{where(t0 + .05):6s}] {text}{tail}")
shots = json.loads((B.S.ROOT / "review" / f"lhm_{B.source_no(key):02d}_shots.json").read_text(encoding="utf-8"))
print("plans :", " | ".join(f"{max(a, lo):.1f}-{min(b, hi):.1f} {w}" for a, b, _x, w in shots if b > lo and a < hi))
