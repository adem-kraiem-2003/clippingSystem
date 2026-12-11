"""Texte du montage d'une carte, mot après mot avec le temps source, pour réécrire les phrases d'une carte.

    python -X utf8 scripts_session/mots_montes.py s06_v7
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import carte_rl as C  # noqa: E402
import edit_rl as E  # noqa: E402

if __name__ == "__main__":
    card = C.load(sys.argv[1])
    montage = E.build_montage(card)
    print(f"durée {montage.duration:.2f} s, {len(montage.words)} mots")
    line, start = [], None
    for i, w in enumerate(montage.words):
        if start is None:
            start = w["source"]
        line.append(w["text"])
        if len(line) == 12 or i == len(montage.words) - 1:
            print(f"[{i - len(line) + 1:3d}] src {start:7.2f} : {' '.join(line)}")
            line, start = [], None
