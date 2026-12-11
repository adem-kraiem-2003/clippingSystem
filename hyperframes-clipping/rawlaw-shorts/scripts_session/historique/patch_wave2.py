"""Deuxième vague d'animations ouvertes : coches et croix de la liste (f11), pièces (f08, f09). Aucun antislash dans les motifs."""
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/tools")
NL = chr(10)

# 1. drawings_rl : un crochet `coin_html`, utilisé aux trois endroits où une pièce est posée
drawings = ROOT / "drawings_rl.py"
text = drawings.read_text(encoding="utf-8")
pairs = [
    ("def bank_art() -> str:", 'def coin_html(x: float, y: float, delay: float, start: float) -> str:' + NL
     + '    """Pièce posée en (x, y) après `delay` secondes de scène. noto_rl remplace cette fonction par l\'animation ouverte."""' + NL
     + '    return f\'<i class="coin" style="left:{x}px;top:{y}px;--a:{delay:.3f}s"></i>\'' + NL + NL + NL + "def bank_art() -> str:"),
    ("    coin = f'<i class=\"coin\" style=\"left:860px;top:780px;--a:{put:.3f}s\"></i>'", "    coin = coin_html(860, 780, put, start)"),
    ("    coins = \"\".join(f'<i class=\"coin\" style=\"left:{420 + k * 80}px;top:790px;--a:{span * ((k + 1) / (laps + 1)) ** .6:.3f}s\"></i>' for k in range(laps))",
     "    coins = \"\".join(coin_html(420 + k * 80, 790, span * ((k + 1) / (laps + 1)) ** .6, start) for k in range(laps))"),
    ("    coin = f'<i class=\"coin\" style=\"left:170px;top:980px;--a:{max(at(\"dollar\") - start, .1):.3f}s\"></i>'", "    coin = coin_html(170, 980, max(at(\"dollar\") - start, .1), start)"),
]
for old, new in pairs:
    assert text.count(old) == 1, (old[:70], text.count(old))
    text = text.replace(old, new)
drawings.write_text(text, encoding="utf-8")

# 2. noto_rl : coches et croix animées, pièce animée
noto = ROOT / "noto_rl.py"
body = noto.read_text(encoding="utf-8")
marker = "D.SCENES.update({"
assert body.count(marker) == 1
addition = '''COIN_SIZE, MARK_SIZE = 110, 78


def coin(x: float, y: float, delay: float, start: float) -> str:
    """La pièce animée Noto, posée après `delay` secondes de scène (elle tourne en boucle)."""
    return f'<div class="appear" style="--a:{delay:.3f}s">{LT.box("coin", start + delay, x, y, COIN_SIZE)}</div>'


def mark(kind: str, row: int, when: float, start: float) -> str:
    """Coche ou croix animée Noto dans le rond de la ligne `row` de la liste."""
    name = "check-mark-button" if kind == "yes" else "cross-mark"
    return f'<div class="appear" style="--a:{max(when - start, 0):.3f}s">{LT.box(name, when, 760, D.row_y(row) + 40, MARK_SIZE, loop=False)}</div>'


def list_marks(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un oui sur la première ligne au mot « yes », un non sur la deuxième au mot « no » : coche et croix animées."""
    body = f'<div class="fadein">{D.clip_art()}{D.names_static()}</div>{mark("yes", 0, at("yes"), start)}{mark("no", 1, at("no"), start)}'
    return [LT.scene_layer(cid, start, end, track, body)], ""


def list_result(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Beaucoup de non et peu de oui, puis la liste passe en noir et blanc au mot « black » ; marques animées."""
    nos, yeses, black = at("no's"), at("yes's"), at("black")
    marks = "".join(mark("no", k, nos + i * .14, start) for i, k in enumerate(D.NO_ROWS)) + "".join(mark("yes", k, yeses + i * .18, start) for i, k in enumerate(D.YES_ROWS))
    keyframes = f"@keyframes {cid}-gray {{ from {{ filter: grayscale(0); }} to {{ filter: grayscale(1) contrast(1.15); }} }}" + chr(10)
    wrapper = f'<div style="position:absolute;inset:0;animation:{cid}-gray {D.GRAY_S}s ease-in-out {max(black - start, 0):.3f}s both">'
    return [LT.scene_layer(cid, start, end, track, f'{wrapper}<div class="fadein">{D.clip_art()}{D.names_static()}</div>{marks}</div>')], keyframes


D.coin_html = coin
'''
body = body.replace(marker, addition + NL + marker)
body = body.replace('"foudre_noto": lightning})', '"foudre_noto": lightning, "liste_marques_noto": list_marks, "liste_bilan_noto": list_result})')
body = body.replace('"foudre_noto": (("mot", "lightning"),)})', '"foudre_noto": (("mot", "lightning"),),' + NL + '                      "liste_marques_noto": (("noeud", "yes"), ("noeud", "no")), "liste_bilan_noto": (("mot", "no\'s"), ("noeud", "yes\'s"), ("detail", "black"))})' + NL + 'D.BIG_WORDS.update({"liste_bilan_noto": "black"})')
noto.write_text(body, encoding="utf-8")
print("patch vague 2 écrit")
