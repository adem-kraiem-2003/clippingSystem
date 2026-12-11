"""Affiche le texte monté de chaque carte, avec un | à chaque coupe."""
import sys

sys.path[:0] = ["D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools", "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import carte_rl as C
import edit_rl as E

for name in sys.argv[1:]:
    card = C.load(name)
    montage = E.build_montage(card)
    pieces, previous = [], None
    for word in montage.words:
        if previous is not None and abs((word["source"] - previous["source"]) - (word["start"] - previous["start"])) > .02:
            pieces.append("|")
        pieces.append(word["text"])
        previous = word
    print(f"\n== {name} {montage.duration:.1f}s, {len(montage.segments)} segments")
    print(" ".join(pieces))
