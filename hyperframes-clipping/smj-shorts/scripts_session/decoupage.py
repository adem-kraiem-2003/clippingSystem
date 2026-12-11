"""Découpage exact d'un clip : plages de la source gardées, leur place dans le montage, les mots, et ce qui est retiré.

    python -X utf8 scripts_session/decoupage.py s01 > review/s01_decoupage.md
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import carte_rl as C  # noqa: E402
import edit_rl as E  # noqa: E402


def hms(seconds: float) -> str:
    return f"{int(seconds // 60)}:{seconds % 60:05.2f}"


def main(name: str) -> None:
    card = C.load(name)
    montage = E.build_montage(card)
    print(f"Source : 1080p, {hms(card['source'][0])} à {hms(card['source'][1])} (temps de l'interview). Durée montée : {montage.duration:.2f} s dont "
          f"{card.get('queue', 0):.1f} s d'image tenue à la fin.\n")
    print("| # | Source | Durée | Dans le clip | Mots gardés |\n|---|---|---|---|---|")
    cursor = 0.0
    for k, (a, b) in enumerate(montage.segments, 1):
        said = " ".join(w["text"] for w in montage.words if a <= w["source"] < b)
        print(f"| {k} | {hms(a)} – {hms(b)} | {b - a:.2f} s | {cursor:.2f} – {cursor + b - a:.2f} s | {said} |")
        cursor += b - a
    print("\nRetiré :\n")
    for start, end, why in card.get("retirer", []):
        print(f"- {hms(start)} – {hms(end)} ({end - start:.2f} s) : {why}")
    gaps = [round(b["start"] - a["end"], 2) for a, b in zip(montage.words, montage.words[1:])]
    print(f"\nPause la plus longue entre deux mots : {max(gaps):.2f} s (réglage : 0,20 s au plus).")


if __name__ == "__main__":
    main(sys.argv[1])
