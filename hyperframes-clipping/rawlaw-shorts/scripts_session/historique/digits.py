import sys, json, re
sys.path.insert(0, "tools")
import numpy as np
import align_lhm as A, check_words_lhm as C
B = C.B
lp = np.load("review/lhm_01_emissions.npy", mmap_mode="r")
AL = json.load(open("assets/source/lhm_01_words_aligned.json", encoding="utf-8"))
seen = set()
for b in "a b c d e f g h i j k1 k2 l m n o p q r".split():
    k = f"01{b}3"
    cold, main = B.segments(k)
    for i, w in enumerate(AL):
        if re.search(r"\d", w["text"]) and any(a <= w["start"] < e for a, e in cold + main) and (k, i) not in seen:
            seen.add((k, i))
            lo, hi = AL[max(i - 2, 0)]["start"], AL[min(i + 2, len(AL) - 1)]["end"]
            ctx = " ".join(x["text"] for x in AL[max(i - 2, 0):i + 3])
            print(f"{k:6s} {w['start']:8.2f}  {ctx.upper():50s} ENTENDU {C.read_letters(np.asarray(lp[int(lo / A.FRAME):int(hi / A.FRAME)], dtype=np.float32))}")
