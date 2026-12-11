"""Temps montés d'une carte : début et fin de chaque ligne, et des mots demandés (tous les mots avec `--tout`).

    python -X utf8 scripts_session/temps_montes.py s02 [mot ...]
    python -X utf8 scripts_session/temps_montes.py s02 --tout
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))

import carte_rl as C  # noqa: E402
import edit_rl as E  # noqa: E402


def main(name: str, wanted: list) -> None:
    card = C.load(name)
    montage = E.build_montage(card)
    rows = C.resolve(card, montage.words)
    print(f"durée {montage.duration:.2f} s, {len(montage.words)} mots, {len(montage.segments)} morceaux")
    for i, row in enumerate(rows):
        print(f"{i:2d} {row['t0']:6.2f}-{row['t1']:6.2f}  {row['phrase']}")
    show_all = "--tout" in wanted
    tokens = {C.token(w) for w in wanted if not w.startswith("--")}
    for word in montage.words:
        if show_all or C.token(word["text"]) in tokens:
            print(f"   {word['text']:16s} {word['start']:6.2f}-{word['end']:6.2f}  (source {word['source']:.2f})")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
