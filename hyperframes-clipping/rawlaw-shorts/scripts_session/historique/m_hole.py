import sys, json
sys.path.insert(0, "tools")
import numpy as np
import align_lhm as A, check_words_lhm as C
lp = np.load("review/lhm_01_emissions.npy", mmap_mode="r")
lo, hi = 1392.80, 1394.42
f0, f1 = int(lo / A.FRAME), int(hi / A.FRAME)
for text in ["have nothing to say or they'll come", "have nothing to say for they'll come"]:
    words = [{"text": t} for t in text.split()]
    print(text)
    for w, r in zip(words, A.align_block(np.asarray(lp[f0:f1], dtype=np.float32), f0, words, C.VOCAB)):
        print("  ", w["text"], r)
