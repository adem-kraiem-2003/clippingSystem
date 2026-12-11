import json, sys
words = json.load(open("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/source/words_aligned.json", encoding="utf-8"))
for arg in sys.argv[1:]:
    a, b = map(float, arg.split("-"))
    print(f"\n[{a}-{b}]", " ".join(f"{w['text']}|{w['start']:.2f}" for w in words if a <= w["start"] < b))
