import sys, json, difflib
sys.path.insert(0, "tools")
import build_lhm as B
def caps(k):
    raw = B.caption_words(k, B.source_words(k))
    cold, main = B.segments(k)
    return [w["text"] for w in B.montage_words(raw, cold + main)], B.filler_cuts
bases = "a b c d e f g h i j k1 k2 l m n o p q r".split()
for b in bases:
    v2, _ = caps(f"01{b}2"); v3, _ = caps(f"01{b}3")
    sm = difflib.SequenceMatcher(a=v2, b=v3, autojunk=False)
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            out.append(f"   ...{' '.join(v2[max(0,i1-3):i1])} [v2: {' '.join(v2[i1:i2])} | v3: {' '.join(v3[j1:j2])}] {' '.join(v2[i2:i2+3])}...")
    print(f"== 01{b}  mots v2 {len(v2)} / v3 {len(v3)}, {len(out)} écart(s)")
    print("\n".join(out))
