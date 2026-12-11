import sys
sys.path.insert(0, "tools")
import numpy as np
import check_words_lhm as C
A, B = C.A, C.B
m = A.load_model()
SPOTS = {"01a3": [2.9, 8.5, 18.2, 20.2, 23.7], "01b3": [14.4, 19.9], "01c3": [2.2, 3.9], "01d3": [5.3, 46.9], "01e3": [10.5, 13.1],
         "01f3": [6.4, 19.9], "01g3": [18.7, 33.0, 35.1], "01h3": [5.9, 20.8], "01i3": [10.5, 16.2, 18.6, 34.9, 37.3], "01j3": [23.2],
         "01l3": [5.0, 10.1, 20.2, 21.7, 42.2, 43.2], "01m3": [3.9, 24.2], "01o3": [14.0], "01q3": [20.9, 25.4]}
for key, ts in SPOTS.items():
    voice = A.read_audio(B.S.ROOT / "clips" / f"lhm_{key}" / "assets" / "sfx" / "voice.wav")
    lp = A.log_probs(voice, m).astype(np.float32)
    words = C.caption_list(key)
    print("==", key)
    for t in ts:
        lo, hi = max(t - 1.0, 0), t + 1.2
        heard = C.read_letters(lp[int(lo / A.FRAME):int(hi / A.FRAME)])
        cap = " ".join(w["text"] for w in words if lo <= w["start"] < hi)
        print(f"  {t:5.1f} ENTENDU {heard}\n        AFFICHE {cap.upper()}")
