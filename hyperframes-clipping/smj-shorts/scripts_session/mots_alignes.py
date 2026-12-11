"""Affiche les mots alignés d'une plage de la source, avec leurs temps : sert à écrire les cartes mot pour mot.

    python -X utf8 scripts_session/mots_alignes.py 2062.0 2098.0
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(start: float, end: float) -> None:
    words = json.loads((ROOT / "source" / "words_aligned.json").read_text(encoding="utf-8"))
    previous_end = None
    line = []
    for word in words:
        if not (start <= word["start"] < end):
            continue
        gap = 0.0 if previous_end is None else word["start"] - previous_end
        if previous_end is not None and gap >= 0.35 and line:
            print(" ".join(line))
            line = []
        if gap >= 0.35:
            line.append(f"[{gap:.2f}]")
        line.append(f'{word["text"]}@{word["start"]:.2f}-{word["end"]:.2f}')
        previous_end = word["end"]
    if line:
        print(" ".join(line))


if __name__ == "__main__":
    main(float(sys.argv[1]), float(sys.argv[2]))
