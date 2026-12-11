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
    ('BRACKET = 44\n', 'BRACKET = 64\nSERIF_RATIO = .56         # largeur moyenne d\'un caractère en serif italique grasse, en part de la taille\nCAPS_RATIO = .8\nTEXT_WIDTH, PAPER_WIDTH = 870, 500\nBIG_WIDTH = 1000\nBIG_TOP = 172\n'),
    ('.stk {{ position: absolute; left: 60px; right: 150px; text-align: center; }}\n',
     '.stk {{ position: absolute; left: 60px; right: 150px; text-align: center; }}\n'
     '.stk.paper {{ left: 70px; right: auto; width: {PAPER_WIDTH}px; text-align: left; color: {INK}; }}\n'),
    ('.stk .w {{ display: inline-block; margin: 0 .13em; opacity: 0;', '.stk .w {{ display: inline-block; opacity: 0;'),
    ('.stk .sm {{ font: 900 54px/1.12 "Black"; }}\n.stk .md {{ font: 900 70px/1.1 "Black"; }}\n'
     '.stk .xl {{ font: italic 700 150px/1.02 "Serif"; }}\n.stk .vert {{ font: italic 700 150px/1.02 "Serif"; color: {GREEN}; }}\n',
     '.stk .sm {{ font: 900 60px/1.14 "Black"; }}\n.stk .md {{ font: 900 80px/1.12 "Black"; }}\n'
     '.stk .xl {{ font: italic 700 var(--fs, 150px)/1.04 "Serif"; }}\n.stk .vert {{ font: italic 700 var(--fs, 150px)/1.04 "Serif"; color: {GREEN}; }}\n'),
    ('.stk.paper {{ color: #fff; mix-blend-mode: difference; }}\n.stk.paper .vert {{ color: #fff; }}\n', ''),
    ('text-shadow: 0 3px 16px rgba(0,0,0,.6); offset-rotate: auto; opacity: 0;', 'text-shadow: 0 3px 16px rgba(0,0,0,.7); offset-rotate: auto; offset-anchor: 50% 50%; opacity: 0;'),
    ('.arcw {{ position: absolute; left: 0; top: 0; font: 900 66px/1 "Black";', '.arcw {{ position: absolute; left: 0; top: 0; font: 900 78px/1 "Black";'),
    ('.hud i {{ position: absolute; width: {BRACKET}px; height: {BRACKET}px; border: 0 solid {GOLD}; }}',
     '.hud i {{ position: absolute; width: {BRACKET}px; height: {BRACKET}px; border: 0 solid {GOLD}; filter: drop-shadow(0 0 5px rgba(0,0,0,.7)); }}'),
    ('border-width: 5px 0 0 5px;', 'border-width: 8px 0 0 8px;'),
    ('border-width: 5px 5px 0 0;', 'border-width: 8px 8px 0 0;'),
    ('border-width: 0 0 5px 5px;', 'border-width: 0 0 8px 8px;'),
    ('border-width: 0 5px 5px 0;', 'border-width: 0 8px 8px 0;'),
    ('.hud b {{ position: absolute; left: 0; top: -46px; font: 700 34px/1 "Mono";', '.hud b {{ position: absolute; left: 0; top: -62px; font: 700 48px/1 "Mono";'),
    ('''        out.append(f'<span class="ln {size}">{" ".join(spans)}</span>')
''', '''        width = PAPER_WIDTH if world == "paper" else TEXT_WIDTH
        chars = sum(len(text) + 1 for text, _at in words)
        fit = f' style="--fs:{int(min(170, width / (chars * SERIF_RATIO)))}px"' if size in ("xl", "vert") else ""
        out.append(f'<span class="ln {size}"{fit}>{" ".join(spans)}</span>')
'''),
    ('''    size = int(min(1560 / max(len(word), 1), 330))
    top = int(head["y"] - head["h"] * 1.25)
    body = f'<div class="big" style="top:{max(top, 150)}px;--fs:{size}px;--c:{COLORS.get(color, GOLD)}">{html.escape(word)}</div>'
''', '''    size = int(min(BIG_WIDTH / (max(len(word), 1) * CAPS_RATIO), 330))
    body = f'<div class="big" style="top:{BIG_TOP}px;--fs:{size}px;--c:{COLORS.get(color, GOLD)}">{html.escape(word)}</div>'
'''),
    ('''    x, y = head["x"], head["y"] - head["h"] * .35
    rx, ry = 430, 300
    path = f"M {x - rx:.0f} {y + 120:.0f} A {rx} {ry} 0 0 1 {x + rx:.0f} {y + 120:.0f}"
''', '''    y = head["y"] - head["h"] * .2
    path = f"M 40 {y + 170:.0f} A 500 400 0 0 1 1040 {y + 170:.0f}"
'''),
    ('''        goal = 78 - 56 * i / count
''', '''        goal = 86 - 72 * i / count
'''),
    ('''            '<rect x="0" y="940" width="1080" height="980" fill="#1E2C33"/>'
            '<path d="M120 940 L210 760 L290 840 L350 700 L430 860 L500 940 Z" fill="#F6F1E6" stroke="#111" stroke-width="6"/>'
            '<path d="M70 940 L500 940 L700 1180 L610 1440 L420 1640 L240 1540 L90 1320 L10 1120 Z" fill="#5E7F8E"/>'
            '<rect x="0" y="932" width="1080" height="14" fill="#F6B90F"/></svg>')
''', '''            '<rect x="0" y="1130" width="1080" height="790" fill="#1E2C33"/>'
            '<path d="M150 1130 L230 960 L300 1040 L350 900 L430 1060 L500 1130 Z" fill="#F6F1E6" stroke="#111" stroke-width="6"/>'
            '<path d="M60 1130 L540 1130 L760 1340 L690 1600 L470 1800 L240 1740 L80 1500 L0 1300 Z" fill="#5E7F8E"/>'
            '<rect x="0" y="1122" width="1080" height="14" fill="#F6B90F"/></svg>')
'''),
    ('''            '<rect x="180" y="230" width="720" height="1400" rx="86" fill="none" stroke="#111" stroke-width="22"/>'
            '<rect x="430" y="270" width="220" height="34" rx="17" fill="#111"/></svg>')
''', '''            '<rect x="300" y="230" width="700" height="1400" rx="86" fill="none" stroke="#111" stroke-width="22"/>'
            '<rect x="540" y="270" width="220" height="34" rx="17" fill="#111"/></svg>')
'''),
])
patch("style_rl.py", [('PAPER_TOP = 1180\n', 'PAPER_TOP = 500\n')])
patch("matte_rl.py", [(
    '''    light = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
    covered = scale_texture() * (.55 + .9 * light)
''', '''    light = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY).astype(np.float32)[..., None] / 255
    covered = np.clip(SCALES * (.25 + 1.5 * light), 0, 255)      # les plis, les mains et les ombres restent visibles
'''), (
    '''def with_scales(image''', '''SCALES = scale_texture()


def with_scales(image'''),
])
print("ok")
