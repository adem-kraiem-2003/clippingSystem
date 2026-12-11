from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")


def patch(name: str, pairs: list) -> None:
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {name} : {old[:70]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch("tools/style_rl.py", [
    ('''            end = block_at(last["t1"] - .02, blocks)["t1"]
            windows.append(''', '''            end = block_at(last["t1"] - WORD_TAIL_S, blocks)["t1"]     # la fin d'un mot peut déborder de quelques images sur le bloc suivant
            windows.append('''),
    ('''    windows = json.loads((clip_dir / "windows.json").read_text(encoding="utf-8"))
    faces = json.loads((clip_dir / "faces.json").read_text(encoding="utf-8"))
    rows, blocks, words, duration = state["rows"], state["blocks"], state["words"], state["duration"]
''', '''    faces = json.loads((clip_dir / "faces.json").read_text(encoding="utf-8"))
    rows, blocks, words, duration = state["rows"], state["blocks"], state["words"], state["duration"]
    windows = fx_windows(rows, blocks)
'''),
    ('HUD_SIDE_MARGIN = 40\n', 'HUD_SIDE_MARGIN = 40\nWORD_TAIL_S = .1\n'),
])
patch("cartes/a14s.yaml", [('mots_cles: [hate, anonymous, mean, thick, thicker, money, green, alligator]', 'mots_cles: [hate, mean, thick, thicker, money, green]')])
print("ok")
