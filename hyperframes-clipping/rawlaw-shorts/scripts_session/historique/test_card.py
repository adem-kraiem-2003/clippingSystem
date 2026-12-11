import sys
sys.path.insert(0, r"D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools")
import carte_rl as C
import edit_rl as E

card = C.load("a14")
m = E.build_montage(card)
rows = C.resolve(card, m.words)
print("segments", len(m.segments), "duree", round(m.duration, 2))
print([(round(a - 3117.4, 2), round(b - a, 2)) for a, b in m.segments])
print(" ".join(w["text"] for w in m.words))
for r in rows:
    print(round(r["t0"], 2), round(r["t1"], 2), r["phrase"][:42], r.get("camera"), r.get("son"))
gaps = [round(m.words[i + 1]["start"] - m.words[i]["end"], 2) for i in range(len(m.words) - 1)]
print("pause max", max(gaps), sorted(gaps)[-5:])
