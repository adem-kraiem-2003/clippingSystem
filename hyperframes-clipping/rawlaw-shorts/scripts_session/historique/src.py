import sys, json
sys.path.insert(0, "tools")
import numpy as np
import align_lhm as A, check_words_lhm as C
lp = np.load("review/lhm_01_emissions.npy", mmap_mode="r")
AL = json.load(open("assets/source/lhm_01_words_aligned.json", encoding="utf-8")); W = json.load(open("assets/source/lhm_01_words.json", encoding="utf-8"))
sh = lambda L, lo, hi: " ".join(f"{w['text']}[{w['start']:.2f}{'*' if w.get('interpolated') else ''}]" for w in L if w["end"] > lo and w["start"] < hi)
for name, lo, hi in [("01l no", 1213.6, 1217.2), ("01m trou", 1392.2, 1397.2), ("01q about", 1823.6, 1827.0), ("01q isn't", 1827.8, 1830.4), ("01f 100", 182.2, 184.9)]:
    print("##", name)
    print("  ENTENDU", C.read_letters(np.asarray(lp[int(lo / A.FRAME):int(hi / A.FRAME)], dtype=np.float32)))
    print("  ALIGNE ", sh(AL, lo, hi))
    print("  WHISPER", sh(W, lo, hi))
