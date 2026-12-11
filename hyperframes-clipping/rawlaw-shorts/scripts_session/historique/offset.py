import sys
sys.path.insert(0, "tools")
import numpy as np
import check_words_lhm as C
A, B = C.A, C.B
m = A.load_model()
for key in sys.argv[1:]:
    voice = A.read_audio(B.S.ROOT / "clips" / f"lhm_{key}" / "assets" / "sfx" / "voice.wav")
    lp = A.log_probs(voice, m).astype(np.float32)
    words = C.caption_list(key)
    found = A.align_block(lp, 0, words, C.VOCAB)
    cold, main = B.segments(key)
    edges, t = [], 0
    for a, b in cold + main:
        edges.append((round(t, 2), round(t + b - a, 2))); t += b - a
    print(f"== {key} dur voix {len(voice)/16000:.2f} montage {t:.2f}")
    for e0, e1 in edges:
        g = [w["start"] - f[0] for w, f in zip(words, found) if f[0] is not None and f[2] is not None and f[2] >= A.MIN_SCORE and e0 <= w["start"] < e1]
        if g: print(f"   {e0:6.2f}-{e1:6.2f}  n={len(g):3d} décalage signé médian {np.median(g)*1000:6.0f} ms")
