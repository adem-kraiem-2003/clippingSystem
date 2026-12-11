from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")


def patch(name: str, pairs: list) -> None:
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {name} : {old[:60]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch("tools/montage_rl.py", [
    ('''    blocks = assign_layouts(split_long(raw_blocks(montage, shots, card), montage.words), montage.words, card)
''', '''    pieces = split_long(raw_blocks(montage, shots, card), montage.words)
    pieces = [{**piece, "who": speaker(piece["src"] + (piece["t1"] - piece["t0"]) / 2, card)} for piece in pieces]
    blocks = assign_layouts(pieces, montage.words, card)
'''),
])
patch("tools/framing_rl.py", [('"host_full": Frame(1080, 1920, 1.45, 0.70, 0.30)', '"host_full": Frame(1080, 1920, 1.45, 0.74, 0.30)')])
patch("cartes/a14.yaml", [("  - [3144.85, 3146.05, host]\n", "  - [3144.85, 3146.05, host]\n  - [3154.10, 3154.75, host]\n")])
print("ok")
