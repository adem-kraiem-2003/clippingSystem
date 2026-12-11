"""Formes reconnaissables du Style 2 (HTML/CSS pur, le moteur ne rejoue pas le SVG) : silhouettes d'enfant et d'adulte, bocal, étiquette, machine à sous avec sa manette.

Règle de l'audit du clip 9 : un objet reconnaissable avant toute forme abstraite, grand, et qui revient (fil rouge). Aucune marque, aucun texte inventé.
"""
from v7_kit import GREY, INK, PAPER, SIGNAL
from v8_fx import Stage, typed

GRAY_FIGURE = "#59616A"
FORMES_CSS = """
@keyframes dm25 { to { opacity: .25; } }
"""


def figure_parts(kind: str, h: float, colour: str) -> tuple:
    """Pictogramme debout, de hauteur `h` : tête, buste, deux bras, deux jambes (enfant : grosse tête et jambes courtes). Renvoie (largeur, HTML)."""
    if kind == "kid":
        width, head, tw, th, tt, aw, ah, lw, lh, lt = .62 * h, .30 * h, .40 * h, .36 * h, .33 * h, .08 * h, .30 * h, .15 * h, .31 * h, .70 * h
    else:
        width, head, tw, th, tt, aw, ah, lw, lh, lt = .44 * h, .17 * h, .27 * h, .38 * h, .19 * h, .065 * h, .34 * h, .105 * h, .43 * h, .57 * h
    cx = width / 2
    shoulders = f"{.14 * h:.1f}px {.14 * h:.1f}px {.04 * h:.1f}px {.04 * h:.1f}px"
    small = f"{.04 * h:.1f}px"
    parts = [(cx - head / 2, 0, head, head, "50%"), (cx - tw / 2, tt, tw, th, shoulders),
             (cx - tw / 2 - aw - .015 * h, tt + .02 * h, aw, ah, small), (cx + tw / 2 + .015 * h, tt + .02 * h, aw, ah, small),
             (cx - lw - .01 * h, lt, lw, lh, small), (cx + .01 * h, lt, lw, lh, small)]
    html = "".join(f'<div style="position:absolute;left:{l:.1f}px;top:{t:.1f}px;width:{w:.1f}px;height:{hh:.1f}px;border-radius:{r};background:{colour}"></div>' for l, t, w, hh, r in parts)
    return width, html


def figure_cell(stage: Stage, kind: str, cx: float, bottom: float, h: float, appear: float, gone: float = None, colour: str = PAPER, gray_at: float = None,
                dim_at: float = None, slide_from: float = None) -> str:
    """Une silhouette qui entre en grossissant (0,6 -> 1, depuis ses pieds). `gray_at` : elle passe au gris (victime) en 600 ms ; `dim_at` : elle s'efface à 25 % ;
    `slide_from` : elle arrive en glissant depuis `slide_from` px sur la droite."""
    width, parts = figure_parts(kind, h, colour)
    n = stage.uid()
    anims = [f"hf-in .26s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards"]
    if dim_at is not None:
        anims.append(f"dm25 .4s linear {dim_at:.3f}s forwards")
    if gone is not None:
        anims.append(f"vl-gone .14s ease-in {gone:.3f}s forwards")
    gray = ""
    if gray_at is not None:
        gray = (f'<div style="position:absolute;left:0;top:0;width:{width:.1f}px;height:{h:.1f}px;opacity:0;animation:tk-in .6s ease {gray_at:.3f}s forwards">'
                f'{figure_parts(kind, h, GRAY_FIGURE)[1]}</div>')
    outer_anim = ""
    if slide_from is not None:
        stage.css += f"@keyframes fsl{n}{{from{{transform:translateX({slide_from:.0f}px)}}to{{transform:translateX(0)}}}}\n"
        outer_anim = f"animation:fsl{n} .42s cubic-bezier(.23,1,.32,1) {appear:.3f}s both;"
    return (f'<div style="position:absolute;left:{cx - width / 2:.1f}px;top:{bottom - h:.1f}px;width:{width:.1f}px;height:{h:.1f}px;{outer_anim}">'
            f'<div style="position:absolute;left:0;top:0;width:100%;height:100%;transform-origin:50% 100%;opacity:0;animation:{",".join(anims)}">{parts}{gray}</div></div>')


def jar_cell(stage: Stage, cx: float, bottom: float, w: float, h: float, appear: float, gone: float = None) -> str:
    """Un bocal de verre : corps arrondi à contour crème, couvercle, reflet. Il se pose en grossissant depuis sa base."""
    lid = w * .62
    out = f",vl-gone .14s ease-in {gone:.3f}s forwards" if gone is not None else ""
    body = (f'<div style="position:absolute;left:0;top:26px;width:{w:.1f}px;height:{h - 26:.1f}px;border:8px solid {PAPER};border-radius:44px;box-sizing:border-box;background:rgba(244,241,234,.07)"></div>'
            f'<div style="position:absolute;left:{(w - lid) / 2:.1f}px;top:0;width:{lid:.1f}px;height:30px;border-radius:9px;background:{PAPER}"></div>'
            f'<div style="position:absolute;left:34px;top:90px;width:12px;height:{h * .45:.1f}px;border-radius:6px;background:rgba(244,241,234,.28)"></div>')
    return (f'<div style="position:absolute;left:{cx - w / 2:.1f}px;top:{bottom - h:.1f}px;width:{w:.1f}px;height:{h:.1f}px;transform-origin:50% 100%;opacity:0;'
            f'animation:hf-in .3s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards{out}">{body}</div>')


def tag_cell(stage: Stage, left: float, top: float, w: float, h: float, text: str, fs: float, appear: float, rot: float = -4.0) -> str:
    """Étiquette d'échantillon : un rectangle crème légèrement penché, texte encre tapé dessus."""
    return (f'<div style="position:absolute;left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;transform:rotate({rot}deg);opacity:0;'
            f'animation:tk-in .2s ease {appear:.3f}s forwards"><div style="position:absolute;inset:0;border-radius:12px;background:{PAPER};box-shadow:0 8px 20px rgba(0,0,0,.4)"></div>'
            f'{typed(text, 22.0, h / 2 + .35 * fs, fs, INK, appear + .05)}</div>')


def reel_cell(stage: Stage, left: float, top: float, w: float, h: float, spin_at: float, stop_at: float) -> str:
    """Un rouleau : une fenêtre (w x h) où défile une colonne de formes (carré, triangle, losange, cercle) qui s'arrête sur un cercle."""
    n = stage.uid()
    cell, s = h, .52 * min(w, h)
    shapes = []
    for k in range(9):
        cx, cy = w / 2, k * cell + cell / 2
        kind = k % 4
        if kind == 0:
            shapes.append(f'<div style="position:absolute;left:{cx - s / 2:.1f}px;top:{cy - s / 2:.1f}px;width:{s:.1f}px;height:{s:.1f}px;border:7px solid {PAPER};box-sizing:border-box"></div>')
        elif kind == 1:
            shapes.append(f'<div style="position:absolute;left:{cx - s / 2:.1f}px;top:{cy - s * .45:.1f}px;width:0;height:0;border-left:{s / 2:.1f}px solid transparent;border-right:{s / 2:.1f}px solid transparent;border-bottom:{s * .9:.1f}px solid {PAPER}"></div>')
        elif kind == 2:
            shapes.append(f'<div style="position:absolute;left:{cx - s * .36:.1f}px;top:{cy - s * .36:.1f}px;width:{s * .72:.1f}px;height:{s * .72:.1f}px;background:{PAPER};transform:rotate(45deg)"></div>')
        else:
            shapes.append(f'<div style="position:absolute;left:{cx - s / 2:.1f}px;top:{cy - s / 2:.1f}px;width:{s:.1f}px;height:{s:.1f}px;border-radius:50%;border:7px solid {PAPER};box-sizing:border-box"></div>')
    stage.css += f"@keyframes rl{n}{{from{{transform:translateY(0)}}to{{transform:translateY({-7 * cell:.1f}px)}}}}\n"
    dur = max(stop_at - spin_at, .3)
    return (f'<div style="position:absolute;left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;overflow:hidden">'
            f'<div style="position:absolute;left:0;top:0;width:{w:.1f}px;height:{cell * 9:.1f}px;animation:rl{n} {dur:.2f}s cubic-bezier(.3,.1,.1,1) {spin_at:.3f}s both">{"".join(shapes)}</div></div>')


def slot_machine(stage: Stage, x: float, y: float, w: float, h: float, appear: float, gone: float, lamp_at: float, pull_at: float, spin_at: float, stops: list) -> str:
    """Machine à sous complète : corps arrondi, marquise d'ampoules, lampe rouge (le point rouge), fenêtre de trois rouleaux qui s'arrêtent sur trois cercles, plateau, manette
    qui s'abaisse à `pull_at`. Elle entre en grossissant depuis sa base et sort en fondu à `gone`."""
    n = stage.uid()
    body = (f'<div style="position:absolute;left:0;top:0;width:{w}px;height:{h}px;border:8px solid {PAPER};border-radius:38px;box-sizing:border-box;background:#262A30"></div>'
            f'<div style="position:absolute;left:44px;top:30px;width:{w - 88}px;height:64px;border:4px solid {GREY};border-radius:14px;box-sizing:border-box"></div>')
    for i in range(7):
        body += f'<div style="position:absolute;left:{70 + i * ((w - 160) / 6):.1f}px;top:52px;width:20px;height:20px;border-radius:50%;background:{GREY}"></div>'
    win_w = w - 48
    body += (f'<div style="position:absolute;left:24px;top:130px;width:{win_w}px;height:230px;background:#0E1013;border:4px solid {GREY};border-radius:12px;box-sizing:border-box"></div>')
    reel_w, gap = (win_w - 40 - 2 * 18) / 3, 18
    for i in range(3):
        body += reel_cell(stage, 24 + 20 + i * (reel_w + gap), 143, reel_w, 204, spin_at, stops[i])
    body += (f'<div style="position:absolute;left:{w * .22:.1f}px;top:{h - 140:.1f}px;width:{w * .56:.1f}px;height:70px;border:4px solid {GREY};border-radius:16px;box-sizing:border-box;background:#15181B"></div>'
             f'<div style="position:absolute;left:46px;top:400px;width:50px;height:50px;border-radius:50%;background:{GREY}"></div>'
             f'<div style="position:absolute;left:116px;top:400px;width:50px;height:50px;border-radius:50%;background:{GREY}"></div>')
    lamp = (f'<div style="position:absolute;left:{w / 2 - 24:.1f}px;top:-34px;width:48px;height:48px;border-radius:50%;background:{SIGNAL};opacity:0;'
            f'animation:hf-in .22s cubic-bezier(.23,1,.32,1) {lamp_at:.3f}s forwards"></div>')
    stage.css += (f"@keyframes lv{n}{{0%{{transform:translateY(0)}}45%{{transform:translateY(130px)}}100%{{transform:translateY(0)}}}}\n")
    lever = (f'<div style="position:absolute;left:{w + 10}px;top:130px;width:0;height:0;animation:lv{n} .7s cubic-bezier(.55,0,.3,1) {pull_at:.3f}s both">'
             f'<div style="position:absolute;left:0;top:30px;width:16px;height:240px;border-radius:8px;background:{GREY}"></div>'
             f'<div style="position:absolute;left:-19px;top:-14px;width:54px;height:54px;border-radius:50%;background:{PAPER}"></div></div>')
    return (f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w}px;height:{h}px;transform-origin:50% 100%;opacity:0;'
            f'animation:hf-in .32s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards,vl-gone .16s ease-in {gone:.3f}s forwards">{body}{lamp}{lever}</div>')
