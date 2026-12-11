import json

ROOT = "D:/clippingsystem/hyperframes-clipping/rawlaw-shorts"
words = json.load(open(f"{ROOT}/source/words_aligned.json", encoding="utf-8"))
shots = json.load(open(f"{ROOT}/review/shots.json"))
WINDOWS = {"01": (146, 203.5), "02": (232, 310), "03": (366, 472), "04": (488, 557), "06": (808, 890), "07": (1106, 1162), "08": (1262, 1340),
           "09": (1540, 1605), "10": (1700, 1772), "11": (1813, 1900), "12": (2088, 2146), "13": (2960, 3015), "15": (3303, 3368), "16": (3486, 3545)}
for name, (a, b) in WINDOWS.items():
    inside = [w for w in words if a <= w["start"] < b]
    print(f"\n== {name} {a}-{b}")
    print(" ".join(f"{w['text']}|{w['start']:.2f}" for w in inside))
    print("plans:", " ".join(f"{s['start']:.1f}{'J' if s['group'] == 1 else 'W'}" for s in shots if s["end"] > a and s["start"] < b))
