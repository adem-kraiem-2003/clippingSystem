"""Boîte à outils v7 « le point rouge » (prototype du clip 2 et clips suivants). Voir plans_v7_redesign/14_PLAN_DE_CONSTRUCTION_S02.md.

Tout est en HTML : le moteur de rejeu CSS de HyperFrames ne traite que les éléments HTML ; une animation posée sur un <svg> n'est pas rejouée à l'image près.
Les valeurs qui changent dans le temps (position, taille, remplissage, ouverture du C) viennent d'une `Timeline` calculée en Python avec la vraie courbe de
Bézier ; le navigateur n'interpole qu'en ligne droite entre deux images clés (une toutes les 1/60 s dans un mouvement).
"""
import html
import math
from pathlib import Path

from PIL import ImageFont

import carte_rl as C
import fx_rl as X

PAPER, INK, SIGNAL, GREY, LIGHT_GREY = "#F4F1EA", "#0B0D0E", "#FF3B30", "#8A9099", "#D9D4C8"
FONTS = Path("C:/Windows/Fonts")
EASE_POP, EASE_TRAVEL, EASE_IN, EASE_LATE = (.23, 1, .32, 1), (.77, 0, .175, 1), (.42, 0, 1, 1), (.3, 0, .8, .15)
CSS_POP, CSS_TRAVEL, CSS_LATE = "cubic-bezier(.23,1,.32,1)", "cubic-bezier(.77,0,.175,1)", "cubic-bezier(.3,0,.8,.15)"
LEAD_S, OUT_S, STAGGER_S = .04, .14, .05
POP_S, POP_FADE_S, TRAVEL_S, BACK_S, SPREAD_S, RISE_S = .22, .12, .42, .52, .52, .26
Z_PANEL, Z_UI, Z_DOT, Z_SHEET = 33, 34, 35, 36
DOT_BOX = 138                                   # le point est dessiné une fois, à sa plus grande taille, puis mis à l'échelle
DOT_SMALL, DOT_POP_FROM = 40.0, .6              # 28 px (plan) ne fait que 1,8 mm sur un téléphone : une poussière ; 40 px = 2,6 mm
RING_RATIO, GAP_DEG = .12, 70.0                 # contour = 12 % du diamètre à toute taille ; secteur vide du C, centré sur 3 heures
SAMPLE_S = 1 / 60
RED_RGB, GREY_RGB, PAPER_RGB = (255, 59, 48), (138, 144, 153), (244, 241, 234)
CAP_EM = .70                                    # hauteur de capitale / corps (Bahnschrift)
BAHN_BOX_EM, BAHN_BASE_EM = .82, .76            # boîte d'interligne .82 : capitales entre .06 et .76 em depuis le haut (calibré sur le mot d'affiche)
SERIF_BASE_EM = .849                            # Georgia, interligne 1 : ligne de base à .849 em du haut (ascendante .917, descendante .219)
RING_PX = DOT_BOX * RING_RATIO
CONIC_MASK = ("conic-gradient(#000 0deg calc(90deg - var(--g) / 2), transparent calc(90deg - var(--g) / 2) calc(90deg + var(--g) / 2), "
              "#000 calc(90deg + var(--g) / 2) 360deg)")

KIT_CSS = f"""
@property --g {{ syntax: "<angle>"; inherits: false; initial-value: 0deg; }}
.rd {{ position: absolute; left: 0; top: 0; width: {DOT_BOX}px; height: {DOT_BOX}px; transform-origin: {DOT_BOX / 2}px {DOT_BOX / 2}px; }}
.rdd {{ position: absolute; left: {RING_PX - 1:.2f}px; top: {RING_PX - 1:.2f}px; width: {DOT_BOX - 2 * RING_PX + 2:.2f}px; height: {DOT_BOX - 2 * RING_PX + 2:.2f}px;
  border-radius: 50%; background: {SIGNAL}; }}
.rdr {{ position: absolute; inset: 0; box-sizing: border-box; border-radius: 50%; border: {RING_PX:.2f}px solid {SIGNAL};
  -webkit-mask-image: {CONIC_MASK}; mask-image: {CONIC_MASK}; }}
.vlx {{ position: absolute; }}
.vlm {{ overflow: hidden; }}
.vli {{ display: block; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: var(--fs); line-height: {BAHN_BOX_EM}; text-transform: uppercase; color: var(--c);
  white-space: nowrap; animation: vl-rise {RISE_S}s {CSS_POP} var(--a) both, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
@keyframes vl-rise {{ from {{ transform: translateY(108%); }} to {{ transform: none; }} }}
@keyframes vl-gone {{ to {{ opacity: 0; }} }}
@keyframes vl-up {{ to {{ transform: translateY(-108%); }} }}
.rpx {{ position: absolute; white-space: nowrap; }}
.rpi {{ display: block; font-family: "Serif"; font-weight: 700; font-style: italic; font-size: var(--fs); line-height: 1; color: var(--c); opacity: 0;
  animation: rp-in .3s ease var(--a) forwards, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
@keyframes rp-in {{ from {{ opacity: 0; filter: blur(3px); }} to {{ opacity: 1; filter: none; }} }}
.rl {{ position: absolute; background: var(--c); transform-origin: 0 50%; transform: scaleX(0);
  animation: rl-in .32s {CSS_POP} var(--a) both, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
@keyframes rl-in {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
@keyframes rl-to-grey {{ to {{ background: {GREY}; }} }}
@keyframes tx-grey {{ to {{ color: {GREY}; }} }}
@keyframes tx-paper2 {{ to {{ color: {PAPER}; }} }}
@keyframes tx-dim {{ to {{ opacity: .3; }} }}
.lt {{ position: absolute; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; line-height: {BAHN_BOX_EM}; white-space: nowrap; opacity: 0; }}
@keyframes lt-in {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: none; }} }}
@keyframes lt-out {{ from {{ opacity: 1; transform: none; }} to {{ opacity: 0; transform: translateY(-8px); }} }}
.tk {{ position: absolute; background: var(--c); opacity: 0; animation: tk-in .2s ease var(--a) forwards, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
@keyframes tk-in {{ to {{ opacity: 1; }} }}
.fd {{ position: absolute; opacity: 0; animation: tk-in .3s ease var(--a) forwards, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
.dlx {{ position: absolute; width: 190px; height: 210px; opacity: 0; animation: dl-in .24s {CSS_POP} var(--a) forwards, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
.dlx.now {{ opacity: 1; animation: vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
@keyframes dl-in {{ from {{ opacity: 0; transform: translateY(12px); }} to {{ opacity: 1; transform: none; }} }}
.dlr {{ position: absolute; left: 20px; top: 0; width: 150px; height: 150px; transform-origin: 75px 75px; }}
.dlr.pulse {{ animation: dpulse .4s ease-in-out var(--p) 1 both; }}
@keyframes dpulse {{ 0% {{ transform: scale(1); }} 40% {{ transform: scale(1.15); }} 100% {{ transform: scale(1); }} }}
.dlr .rg {{ position: absolute; inset: 0; box-sizing: border-box; border-radius: 50%; border: 3px solid rgba(244,241,234,.55); }}
.dlr .tc {{ position: absolute; width: 2px; height: 12px; background: rgba(244,241,234,.55); }}
.dlb {{ position: absolute; left: 0; top: 166px; width: 190px; text-align: center; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: 30px;
  letter-spacing: .04em; text-transform: uppercase; white-space: nowrap; color: {PAPER}; }}
.pn {{ position: absolute; left: 0; top: 1100px; width: 1080px; height: 820px; background: {INK}; border-top: 2px solid {GREY};
  animation: pn-in .46s {CSS_TRAVEL} var(--a) both; }}
@keyframes pn-in {{ from {{ clip-path: inset(100% 0 0 0); }} to {{ clip-path: inset(0); }} }}
.st {{ position: absolute; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; line-height: {BAHN_BOX_EM}; text-transform: uppercase; white-space: nowrap; }}
.pop {{ position: absolute; border-radius: 50%; background: {SIGNAL}; opacity: 0; animation: pop-in {POP_S}s {CSS_POP} var(--a) forwards; }}
@keyframes pop-in {{ from {{ opacity: 0; transform: scale({DOT_POP_FROM}); }} to {{ opacity: 1; transform: none; }} }}
"""


def bezier_y(curve: tuple, x: float) -> float:
    """Valeur de `cubic-bezier(a, b, c, d)` à l'abscisse x (de 0 à 1), par dichotomie : la courbe exacte du navigateur."""
    p1x, p1y, p2x, p2y = curve
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    low, high = 0.0, 1.0
    for _ in range(40):
        mid = (low + high) / 2
        if 3 * (1 - mid) ** 2 * mid * p1x + 3 * (1 - mid) * mid ** 2 * p2x + mid ** 3 < x:
            low = mid
        else:
            high = mid
    t = (low + high) / 2
    return 3 * (1 - t) ** 2 * t * p1y + 3 * (1 - t) * t ** 2 * p2y + t ** 3


class Timeline:
    """Les valeurs d'un objet au cours du temps : des interpolations successives par propriété, chacune avec sa courbe de Bézier.
    Deux interpolations d'une même propriété ne se chevauchent jamais (une erreur sinon)."""

    def __init__(self, initial: dict):
        self.initial = dict(initial)
        self.cursor = dict(initial)
        self.moves = {name: [] for name in initial}
        self.bulges = []

    def tween(self, t0: float, t1: float, curve: tuple = EASE_POP, bulge: float = 0.0, **to) -> None:
        for name, target in to.items():
            if self.moves[name] and t0 < self.moves[name][-1][1] - 1e-9:
                raise ValueError(f"« {name} » : deux interpolations se chevauchent à {t0:.3f} s")
            self.moves[name].append((t0, t1, self.cursor[name], target, curve))
            self.cursor[name] = target
        if bulge:
            self.bulges.append((t0, t1, curve, bulge))

    def value(self, name: str, t: float) -> float:
        value = self.initial[name]
        for t0, t1, v0, v1, curve in self.moves[name]:
            if t < t0:
                break
            value = v1 if t >= t1 else v0 + (v1 - v0) * bezier_y(curve, (t - t0) / (t1 - t0))
        if name == "y":
            for t0, t1, curve, dy in self.bulges:
                if t0 <= t < t1:
                    value += dy * math.sin(math.pi * bezier_y(curve, (t - t0) / (t1 - t0)))
        return value

    def times(self, begin: float, end: float) -> list:
        """Instants des images clés : les bords de chaque interpolation et, dedans, un instant toutes les 1/60 s."""
        cuts = {begin, end}
        for items in self.moves.values():
            for t0, t1, *_rest in items:
                steps = max(int(math.ceil((t1 - t0) / SAMPLE_S)), 1)
                cuts |= {t0 + (t1 - t0) * k / steps for k in range(steps + 1)}
        return sorted({round(t, 5) for t in cuts if begin <= t <= end})


def keyframes(name: str, timeline: Timeline, begin: float, end: float, render) -> str:
    """`@keyframes name` : une image clé par instant de la timeline, `render(t)` donne les déclarations."""
    span = end - begin
    stops = "".join(f"{(t - begin) / span * 100:.5f}%{{{render(t)}}}" for t in timeline.times(begin, end))
    return f"@keyframes {name}{{{stops}}}\n"


def mix(a: tuple, b: tuple, k: float) -> str:
    return "#%02X%02X%02X" % tuple(round(x + (y - x) * k) for x, y in zip(a, b))


def dot_layer(cid: str, timeline: Timeline, begin: float, end: float, track: int, uid: str = "", pos=None, z: int = Z_DOT, tone: tuple = GREY_RGB,
              disc_follows_mix: bool = False) -> tuple:
    """Le point : (calque HTML, CSS). `pos(t) -> (x, y)` remplace x et y de la timeline (point qui tourne autour d'un cadran). `tone` : la couleur où
    mène `mix` (gris pour l'anneau vide, blanc cassé pour un point qui n'est plus l'accent) ; `disc_follows_mix` : le disque plein prend aussi cette couleur."""
    suffix = f"-{uid}" if uid else ""
    centre = DOT_BOX / 2

    def place(t: float) -> tuple:
        return pos(t) if pos else (timeline.value("x", t), timeline.value("y", t))

    def pose(t: float) -> str:
        x, y = place(t)
        return (f"transform:translate({x - centre:.2f}px,{y - centre:.2f}px) scale({timeline.value('d', t) / DOT_BOX:.4f});"
                f"opacity:{timeline.value('op', t):.4f}")

    css = (keyframes(f"rd-pose{suffix}", timeline, begin, end, pose)
           + keyframes(f"rd-fill{suffix}", timeline, begin, end,
                       lambda t: f"opacity:{timeline.value('fill', t):.4f}" + (f";background-color:{mix(RED_RGB, tone, timeline.value('mix', t))}" if disc_follows_mix else ""))
           + keyframes(f"rd-ring{suffix}", timeline, begin, end,
                       lambda t: f"border-color:{mix(RED_RGB, tone, timeline.value('mix', t))};--g:{timeline.value('gap', t):.3f}deg"))
    span = f"{end - begin:.3f}s linear both"
    body = (f'<div class="rd" style="animation:rd-pose{suffix} {span}"><div class="rdd" style="animation:rd-fill{suffix} {span}"></div>'
            f'<div class="rdr" style="animation:rd-ring{suffix} {span}"></div></div>')
    return X.layer(cid, begin, end, track, z, body), css


def pop_state(home: tuple) -> dict:
    """État de départ d'un point qui va arriver (M1) : petit, invisible, plein, rouge, fermé."""
    return dict(x=home[0], y=home[1], d=DOT_SMALL * DOT_POP_FROM, op=0.0, fill=1.0, mix=0.0, gap=0.0)


def pop(tl: Timeline, t: float, size: float = DOT_SMALL) -> None:
    """M1 : le point arrive, sans dépassement (recette `spring-pop-entrance` de HyperFrames : le rebond est le premier motif de rejet)."""
    tl.tween(t, t + POP_S, EASE_POP, d=size)
    tl.tween(t, t + POP_FADE_S, EASE_POP, op=1.0)


def bahn_font() -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONTS / "bahnschrift.ttf"), 100)
    font.set_variation_by_axes([700, 75])
    return font


def serif_font() -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / "georgiaz.ttf"), 100)


def bahn_width(text: str, fs: float) -> float:
    return bahn_font().getlength(text.upper()) / 100 * fs


def serif_width(text: str, fs: float) -> float:
    return serif_font().getlength(text) / 100 * fs


def find_word(rows: list, token: str, nth: int = 1, first: int = 0, last: int = None) -> dict:
    """Le `nth`-ième mot dit `token`, dans les lignes `first` à `last` (toutes par défaut), d'après l'alignement de la carte."""
    seen = 0
    for row in rows[first:(last + 1) if last is not None else None]:
        for word in row["_words"]:
            if C.token(word["text"]) == token:
                seen += 1
                if seen == nth:
                    return word
    raise ValueError(f"mot absent : « {token} » (n° {nth}, lignes {first} à {last})")


def letter_cell(char: str, left: float, top: float, width: float, fs: float, colour: str, appear: float, gone: float, spread: str = "") -> str:
    """Une lettre sous son masque : elle monte de sa propre hauteur (M6), puis s'efface en 140 ms. `spread` : animation d'écartement (M7, `espace`)."""
    pad = 8
    inner = (f'<div class="vlm" style="width:{width + 2 * pad:.1f}px;height:{BAHN_BOX_EM * fs:.1f}px">'
             f'<div class="vli" style="--fs:{fs:.0f}px;--c:{colour};--a:{appear:.3f}s;--o:{gone:.3f}s;margin-left:{pad}px">{html.escape(char)}</div></div>')
    return f'<div class="vlx" style="left:{left - pad:.1f}px;top:{top:.1f}px;{spread}">{inner}</div>'


def word_cell(text: str, left: float, base_y: float, fs: float, colour: str, appear: float, gone: float = None, up: float = None, extra: str = "",
              mask_extra: float = 0.0, move: str = "") -> str:
    """Un mot (capitales Bahnschrift) sous son masque : il monte de sa hauteur (M6). `gone` : fondu de sortie ; `up` : sortie vers le haut (roulement) ;
    `extra` : animations CSS supplémentaires sur le mot, séparées par des virgules (couleur, interlettrage) ; `mask_extra` : largeur ajoutée au masque (un mot
    qui s'écarte déborde de sa largeur de départ) ; `move` : animation de déplacement de l'ensemble (propriété `animation:` complète, sans point-virgule)."""
    pad = 8
    width = bahn_width(text, fs)
    anims = [f"vl-rise {RISE_S}s {CSS_POP} {appear:.3f}s both"]
    if up is not None:
        anims.append(f"vl-up .22s ease-in {up:.3f}s forwards")
    if gone is not None:
        anims.append(f"vl-gone {OUT_S}s ease-in {gone:.3f}s forwards")
    if extra:
        anims.append(extra)
    inner = (f'<div class="vlm" style="width:{width + 2 * pad + 40 + mask_extra:.1f}px;height:{BAHN_BOX_EM * fs:.1f}px">'
             f'<div class="vli" style="--fs:{fs:.1f}px;--c:{colour};animation:{", ".join(anims)};margin-left:{pad}px">{html.escape(text)}</div></div>')
    shift = f"animation:{move};" if move else ""
    return f'<div class="vlx" style="left:{left - pad:.1f}px;top:{base_y - BAHN_BASE_EM * fs:.1f}px;{shift}">{inner}</div>'


def letter_cells(text: str, left: float, base_y: float, fs: float, colour: str, enter_at: list = None, leave_at: list = None) -> str:
    """Un mot lettre par lettre : chaque lettre a son instant d'entrée (monte de 8 px en fondu, 90 ms) et/ou de sortie (monte de 8 px en s'effaçant, 90 ms).
    Sert à réécrire un mot en un autre (MUSICALLY -> TIKTOK)."""
    font = bahn_font()
    out, x = "", left
    for n, char in enumerate(text.upper()):
        advance = font.getlength(text.upper()[:n + 1]) / 100 * fs - font.getlength(text.upper()[:n]) / 100 * fs
        anims = []
        if enter_at is not None:
            anims.append(f"lt-in .09s ease-out {enter_at[n]:.3f}s both")
        if leave_at is not None:
            anims.append(f"lt-out .09s ease-in {leave_at[n]:.3f}s forwards")
        style = f"animation:{', '.join(anims)};" if anims else ""
        out += (f'<div class="lt" style="left:{x:.1f}px;top:{base_y - BAHN_BASE_EM * fs:.1f}px;font-size:{fs:.1f}px;color:{colour};{style}">'
                f'{html.escape(char)}</div>')
        x += advance
    return out


def serif_cell(text: str, left: float, base_y: float, fs: float, colour: str, appear: float, gone: float = None) -> str:
    """Un mot ou une ligne en voix « rapportée » (Georgia gras italique) : fondu avec un flou de 3 px qui se dissipe en 300 ms."""
    out = f"--o:{gone:.3f}s;" if gone is not None else ""
    return (f'<div class="rpx" style="left:{left:.1f}px;top:{base_y - SERIF_BASE_EM * fs:.1f}px"><div class="rpi" '
            f'style="--fs:{fs:.1f}px;--c:{colour};--a:{appear:.3f}s;{out}">{html.escape(text)}</div></div>')


def rule_cell(x0: float, x1: float, y: float, appear: float, gone: float = None, colour: str = PAPER, thick: float = 3.0, origin: str = "left",
              grey_at: float = None, duration: float = .32) -> str:
    """M5 : un filet qui se trace en 320 ms (échelle horizontale ; jamais la largeur). `origin` : « left » (de gauche à droite) ou « right » ; `grey_at` : instant
    où il passe en gris (un seul rouge à l'écran)."""
    anims = [f"rl-in {duration:.2f}s {CSS_POP} {appear:.3f}s both"]
    if gone is not None:
        anims.append(f"vl-gone {OUT_S}s ease-in {gone:.3f}s forwards")
    if grey_at is not None:
        anims.append(f"rl-to-grey .12s linear {grey_at:.3f}s forwards")
    return (f'<div class="rl" style="left:{x0:.1f}px;top:{y - thick / 2:.1f}px;width:{x1 - x0:.1f}px;height:{thick:.1f}px;--c:{colour};'
            f'transform-origin:{"100%" if origin == "right" else "0"} 50%;animation:{", ".join(anims)}"></div>')


def tick_cells(xs: list, y: float, appear: float, gone: float = None, colour: str = GREY, height: float = 14.0) -> str:
    """Graduations de 14 px posées sur un filet (M8)."""
    out = f"--o:{gone:.3f}s;" if gone is not None else ""
    return "".join(f'<div class="tk" style="left:{x - 1:.1f}px;top:{y - height / 2:.1f}px;width:2px;height:{height:.1f}px;--c:{colour};--a:{appear:.3f}s;{out}"></div>'
                   for x in xs)


def fade_box(inner: str, appear: float, gone: float = None) -> str:
    """Un bloc qui apparaît en fondu simple de 300 ms, sans déplacement (passages sensibles)."""
    out = f"--o:{gone:.3f}s;" if gone is not None else ""
    return f'<div class="fd" style="left:0;top:0;width:1080px;height:1920px;--a:{appear:.3f}s;{out}">{inner}</div>'


def static_cell(text: str, left: float, base_y: float, fs: float, colour: str) -> str:
    """Une ligne de capitales sans animation propre (elle apparaît avec son bloc)."""
    return f'<div class="st" style="left:{left:.1f}px;top:{base_y - BAHN_BASE_EM * fs:.1f}px;font-size:{fs:.1f}px;color:{colour}">{html.escape(text)}</div>'


def line_box(x0: float, x1: float, y: float, colour: str = GREY, thick: float = 2.0) -> str:
    """Un filet fixe (sans tracé) : il apparaît avec son bloc."""
    return f'<div style="position:absolute;left:{x0:.1f}px;top:{y - thick / 2:.1f}px;width:{x1 - x0:.1f}px;height:{thick:.1f}px;background:{colour}"></div>'


def panel_cell(appear: float) -> str:
    """M11 simplifié : la scène basse (noir, filet gris sur la couture) monte du bas en 460 ms ; l'image d'AJ reste en place au-dessus."""
    return f'<div class="pn" style="--a:{appear:.3f}s"></div>'


def pop_cell(cx: float, cy: float, diameter: float, appear: float) -> str:
    """Un point simple qui arrive (M1), sans timeline : pour les points posés sur une page."""
    return (f'<div class="pop" style="left:{cx - diameter / 2:.1f}px;top:{cy - diameter / 2:.1f}px;width:{diameter:.1f}px;height:{diameter:.1f}px;'
            f'--a:{appear:.3f}s"></div>')


def circle_grow(uid: str, cx: float, cy: float, r0: float, r1: float, begin: float, appear: float, duration: float, track: int, end: float) -> tuple:
    """Le point qui grossit jusqu'à couvrir l'écran (inverse de M10) : un aplat rouge dont le `clip-path` circulaire passe de r0 à r1."""
    name = f"cg-{uid}"
    css = (f"@keyframes {name}{{from{{clip-path:circle({r0:.1f}px at {cx:.1f}px {cy:.1f}px)}}to{{clip-path:circle({r1:.1f}px at {cx:.1f}px {cy:.1f}px)}}}}\n")
    body = (f'<div style="position:absolute;inset:0;background:{SIGNAL};clip-path:circle({r0:.1f}px at {cx:.1f}px {cy:.1f}px);'
            f'animation:{name} {duration:.3f}s {CSS_LATE} {appear - begin:.3f}s both"></div>')
    return X.layer(f"cg_{uid}", begin, end, track, Z_SHEET + 1, body), css


DIAL_PX, DIAL_FIRST, DIAL_SWEEP = 150.0, 135.0, 270.0          # diamètre ; angle de départ (en bas à gauche) ; balayage de 270° dans le sens des aiguilles d'une montre


def dial_cell(cx: float, cy: float, label: str = "", appear: float = None, gone: float = None, pulse: float = None) -> str:
    """Un cadran : un anneau fin gradué (9 graduations sur 270°) et son libellé dessous. Le point rouge qui sert d'aiguille est un calque à part (`dot_layer`).
    `appear` None : présent dès la première image ; `pulse` : instant (relatif au calque) où l'anneau gonfle une fois (1 -> 1,15 -> 1, 400 ms)."""
    r = DIAL_PX / 2
    ticks = "".join(f'<div class="tc" style="left:{r - 1:.1f}px;top:3px;transform-origin:1px {r - 3:.1f}px;'
                    f'transform:rotate({DIAL_FIRST + DIAL_SWEEP * n / 8 - 270:.2f}deg)"></div>' for n in range(9))
    out = f"--o:{gone:.3f}s;" if gone is not None else ""
    entry = "dlx now" if appear is None else "dlx"
    delay = f"--a:{appear:.3f}s;" if appear is not None else ""
    pulse_class, pulse_style = (" pulse", f' style="--p:{pulse:.3f}s"') if pulse is not None else ("", "")
    text = f'<div class="dlb">{html.escape(label)}</div>' if label else ""
    return (f'<div class="{entry}" style="left:{cx - 95:.1f}px;top:{cy - r:.1f}px;{delay}{out}">'
            f'<div class="dlr{pulse_class}"{pulse_style}><div class="rg"></div>{ticks}</div>{text}</div>')
