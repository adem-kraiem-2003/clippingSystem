from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools")


def patch(name: str, pairs: list) -> None:
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {name} : {old[:70]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch("fx_rl.py", [
    # Le texte du monde papier s'inverse selon ce qu'il recouvre : noir sur le crème, blanc sur la silhouette.
    ('.stk.paper {{ left: 70px; right: auto; width: {PAPER_WIDTH}px; text-align: left; color: {INK}; }}\n',
     '.stk.paper {{ left: 70px; right: auto; width: {PAPER_WIDTH}px; text-align: left; color: #fff; }}\n'
     '.stk.paper .vert {{ color: #C04074; }}\n'),
    ('.person.sil {{ filter: brightness(0); animation: sil-in .13s steps(1, end) both; }}\n',
     '.person.sil {{ filter: brightness(0); animation: sil-in .13s steps(1, end) both; transform-origin: 100% 100%; transform: scale(.72); }}\n'),
    ('''    return layer(cid, start, end, track, Z_TEXT, f'<div class="stk {world}" style="top:{top}px">{"".join(out)}</div>')
''', '''    blend = " inverted" if world == "paper" else ""
    return layer(cid, start, end, track, Z_TEXT, f'<div class="stk {world}" style="top:{top}px">{"".join(out)}</div>', f"layer{blend}")
'''),
    ('.layer_placeholder', '.layer_placeholder') if False else ('.arcw {{ position: absolute;', '.inverted {{ mix-blend-mode: difference; }}\n.arcw {{ position: absolute;'),
    ('font: 900 78px/1 "Black"; color: #fff; white-space: nowrap;', 'font: 900 62px/1 "Black"; color: #fff; white-space: nowrap;'),
    ('animation: arc-go 1.2s cubic-bezier(.2,.7,.2,1) var(--a) forwards; }}', 'animation: arc-go .5s cubic-bezier(.2,.7,.2,1) var(--a) forwards; }}'),
    ('''    y = head["y"] - head["h"] * .2
    path = f"M 40 {y + 170:.0f} A 500 400 0 0 1 1040 {y + 170:.0f}"
''', '''    path = f"M 40 {ARC_BASE_Y} A 500 {ARC_HEIGHT} 0 0 1 1040 {ARC_BASE_Y}"
'''),
    ('''        goal = 86 - 72 * i / count
''', '''        goal = ARC_FIRST + (ARC_LAST - ARC_FIRST) * i / count
'''),
    ('''--from:4%;--to:{goal:.1f}%">\'''', '''--from:97%;--to:{goal:.1f}%">\''''),
    ('BIG_TOP = 172\n', 'BIG_TOP = 172\nARC_BASE_Y, ARC_HEIGHT = 520, 370\nARC_FIRST, ARC_LAST = 30, 90       # part de l\'arc où se pose le premier et le dernier mot : la phrase se lit de gauche à droite\n'),
])
print("ok")
