"""Contrôle d'une fiche de version 2 sans rendre : chaque moment annoté (beats) se retrouve dans le texte monté, dans l'ordre ;
le graphisme (duo), l'accroche (mots dits), la durée et les sons candidats. python check_v2.py 01a2 01b2 ..."""
import json
import re
import sys

sys.path.insert(0, r"D:\hyperframes-clipping\lhm-shorts\tools")
import build_lhm as B  # noqa: E402
import beats_lhm as BT  # noqa: E402
import build_free as F  # noqa: E402

for key in sys.argv[1:]:
    spec = B.CLIPS[key]
    raw = B.caption_words(key, json.loads((B.SOURCE / f"lhm_{B.source_no(key):02d}_words.json").read_text(encoding="utf-8")))
    cold, main = B.segments(key)
    segs = cold + main
    cold_dur = sum(b - a for a, b in cold)
    dur = sum(b - a for a, b in segs) + B.V2_TAIL
    ws = B.montage_words(raw, segs)
    problems = []
    beats = []
    after = cold_dur - .05
    for phrase, kind, intensity in spec["beats"]:
        try:
            tw = F.find(ws, phrase, after)
        except ValueError:
            problems.append(f"moment « {phrase} » introuvable après {after:.1f} s")
            continue
        after = tw + .01
        beats.append((phrase, kind, intensity, round(tw, 1)))
    for label, said, _acc in spec.get("duo", []):
        try:
            F.find(ws, said, cold_dur - .05)
        except ValueError:
            problems.append(f"graphisme « {label} » : « {said} » introuvable")
    if spec.get("duo"):
        try:
            F.find(ws, spec["duo_until"], cold_dur - .05)
        except ValueError:
            problems.append(f"duo_until « {spec['duo_until']} » introuvable")
    spoken = set(" ".join(w["text"].lower().strip(",.?!\"") for w in raw).split())
    words = re.findall(r"[a-z0-9$']+%?", " ".join(spec["hook"]).lower())
    missing = [w for w in words if w not in spoken]
    if missing:
        problems.append(f"mots d'accroche non dits : {missing}")
    full = " ".join(w["text"] for w in ws).lower()
    hook_a = re.sub(r"[^a-z0-9' ]", "", spec["hook"][0].lower())
    contiguous = all(re.sub(r"[^a-z0-9' ]", "", part.lower()).strip() in re.sub(r"[^a-z0-9' ]", "", full) for part in spec["hook"])
    cands = B.sfx_candidates(cold_dur, max(B.HOOK_MIN_S, cold_dur + .4), [BT.Beat(k, i, p, 0, t, t + 1) for p, k, i, t in beats], [], dur - B.END_S)
    print(f"== {key} : {dur:.1f} s (ouverture {cold_dur:.1f} s), {len(beats)}/{len(spec['beats'])} moments, accroche contiguë dans le texte : {contiguous}")
    print("   moments :", "; ".join(f"{t:.1f} {k[:4]}{i} «{p[:22]}»" for p, k, i, t in beats))
    print("   sons candidats :", ", ".join(f"{r}@{t:.1f}" for r, t in sorted(cands, key=lambda c: c[1])))
    for p in problems:
        print("   !!", p)
