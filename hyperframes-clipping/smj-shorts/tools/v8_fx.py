"""Effets v8 « un effet par mot » : la boîte d'effets qui s'ajoute au kit v7 (rien du kit v7 n'est modifié).

Tout est en HTML (le moteur de rejeu ne traite pas le SVG) ; chaque animation est un `@keyframes` propre à son instance, avec des valeurs écrites en toutes
lettres (pas de `var()` dans les images clés). Les temps passés aux fonctions de cellule sont relatifs au calque qui les porte ; `Stage` regroupe les calques,
le CSS, les événements graphiques (rythme), les « grands changements » et les sons d'une histoire.
"""
import html

import fx_rl as X
from v7_kit import (BAHN_BASE_EM, BAHN_BOX_EM, CAP_EM, CSS_POP, CSS_TRAVEL, GREY, INK, OUT_S, PAPER, SIGNAL, Z_UI, bahn_width, letter_cells, rule_cell)

Z_FLASH = 37

FX8_CSS = f"""
@keyframes shk {{ 0% {{ transform: translate(0,0); }} 14% {{ transform: translate(-7px,3px); }} 28% {{ transform: translate(6px,-4px); }} 42% {{ transform: translate(-5px,-2px); }}
  57% {{ transform: translate(4px,3px); }} 71% {{ transform: translate(-3px,1px); }} 85% {{ transform: translate(2px,-1px); }} 100% {{ transform: translate(0,0); }} }}
.sk {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }}
.fl {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }}
.stp {{ position: absolute; box-sizing: border-box; display: flex; align-items: center; justify-content: center; font-family: "Narrow"; font-weight: 700;
  font-stretch: 75%; text-transform: uppercase; white-space: nowrap; line-height: 1; opacity: 0; }}
.wd {{ position: absolute; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; line-height: {BAHN_BOX_EM}; text-transform: uppercase; white-space: nowrap; opacity: 0; }}
.cnt {{ position: absolute; overflow: hidden; opacity: 0; }}
.cc {{ position: absolute; left: 0; top: 0; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; text-transform: uppercase; white-space: nowrap; }}
.hd {{ position: absolute; width: 0; height: 0; opacity: 0; }}
.slb {{ position: absolute; opacity: 0; }}
"""


class Stage:
    """Les calques, le CSS, les événements graphiques, les changements d'écran et les sons d'une histoire."""

    def __init__(self, track: int):
        self.track, self.k = track, track
        self.layers, self.css, self.graphics, self.changes, self.events = [], FX8_CSS, [], [], []
        self._n = 0

    def uid(self) -> int:
        self._n += 1
        return self._n

    def layer(self, cid: str, begin: float, end: float, body: str, z: int = Z_UI) -> None:
        """`end` : l'instant où le contenu s'efface (la marge de sortie est ajoutée)."""
        self.layers.append(X.layer(cid, begin, end + OUT_S + .05, self.k, z, body))
        self.k += 1

    def beat(self, t: float, sound: str = None, change: bool = False) -> None:
        self.graphics.append(t)
        if change:
            self.changes.append(t)
        if sound:
            self.events.append((sound, t))

    def result(self) -> dict:
        return {"layers": self.layers, "css": self.css, "graphics": self.graphics, "changes": self.changes, "events": self.events, "tracks": self.k - self.track}


def _fade_out(gone: float) -> str:
    return f",vl-gone {OUT_S}s ease-in {gone:.3f}s forwards" if gone is not None else ""


def shake(inner: str, times: list, dur: float = .25) -> str:
    """Secousse de 7 px du groupe, une fois par instant donné (les éléments du groupe seulement : jamais la vidéo)."""
    if not times:
        return inner
    anim = ",".join(f"shk {dur}s linear {t:.3f}s" for t in times)
    return f'<div class="sk" style="animation:{anim}">{inner}</div>'


def flashes(stage: Stage, cid: str, specs: list) -> None:
    """Éclairs plein cadre : `specs` = [(instant, images, couleur, opacité maximale)]. Un seul calque pour tous."""
    begin = min(t for t, *_ in specs) - .02
    end = max(t + f / 30 for t, f, *_ in specs) + .04
    body = ""
    for t, frames, colour, peak in specs:
        n = stage.uid()
        stage.css += f"@keyframes fl{n}{{0%{{opacity:0}}1%{{opacity:{peak}}}100%{{opacity:0}}}}\n"
        body += f'<div class="fl" style="background:{colour};animation:fl{n} {frames / 30:.3f}s linear {t - begin:.3f}s forwards"></div>'
    stage.layers.append(X.layer(cid, begin, end, stage.k, Z_FLASH, body))
    stage.k += 1


def stamp(stage: Stage, text: str, cx: float, cy: float, fs: float, colour: str, appear: float, gone: float = None, rot: float = -4.0, border: float = 7.0) -> str:
    """Tampon : un cadre qui s'abat (échelle 1,9 -> 1 en 200 ms, légère rotation)."""
    n = stage.uid()
    w, h = bahn_width(text, fs) + 2 * (border + 18), fs * BAHN_BOX_EM + 2 * (border + 10)
    stage.css += f"@keyframes sp{n}{{from{{opacity:0;transform:scale(1.9) rotate({-2.5 * rot:.1f}deg)}}to{{opacity:1;transform:scale(1) rotate({rot:.1f}deg)}}}}\n"
    return (f'<div class="stp" style="left:{cx - w / 2:.1f}px;top:{cy - h / 2:.1f}px;width:{w:.1f}px;height:{h:.1f}px;font-size:{fs:.1f}px;color:{colour};'
            f'border:{border:.0f}px solid {colour};animation:sp{n} .2s cubic-bezier(.2,.9,.3,1) {appear:.3f}s forwards{_fade_out(gone)}">{html.escape(text)}</div>')


def num_width(value: int, fs: float) -> float:
    return max(bahn_width(str(v), fs) for v in range(value + 1)) + 6


def counter(stage: Stage, value: int, left: float, base_y: float, fs: float, colour: str, appear: float, gone: float = None, dur: float = .7) -> str:
    """Compteur : une colonne de 0 à `value` qui défile dans une fenêtre, courbe douce en fin de course."""
    n = stage.uid()
    h = BAHN_BOX_EM * fs
    column = "".join(f'<div style="height:{h:.1f}px;line-height:{h:.1f}px">{v}</div>' for v in range(value + 1))
    stage.css += f"@keyframes cn{n}{{from{{transform:translateY(0)}}to{{transform:translateY({-value * h:.1f}px)}}}}\n"
    return (f'<div class="cnt" style="left:{left:.1f}px;top:{base_y - BAHN_BASE_EM * fs:.1f}px;width:{num_width(value, fs):.1f}px;height:{h:.1f}px;'
            f'animation:tk-in .1s ease {appear:.3f}s forwards{_fade_out(gone)}"><div class="cc" style="font-size:{fs:.1f}px;color:{colour};'
            f'animation:cn{n} {dur:.2f}s cubic-bezier(.23,1,.32,1) {appear:.3f}s both">{column}</div></div>')


def typed(text: str, left: float, base_y: float, fs: float, colour: str, appear: float, gap: float = .035, gone: float = None) -> str:
    """Machine à écrire : une lettre toutes les 35 ms."""
    count = len(text)
    return letter_cells(text, left, base_y, fs, colour, [appear + gap * i for i in range(count)], [gone] * count if gone is not None else None)


def redact(text: str, left: float, base_y: float, fs: float, appear: float, bar_at: float, gone: float = None, colour: str = GREY) -> str:
    """Un mot que le trait de censure recouvre."""
    from v7_kit import word_cell
    width, cap = bahn_width(text, fs), CAP_EM * fs
    return word_cell(text, left, base_y, fs, PAPER, appear, gone) + rule_cell(left - 6, left + width + 6, base_y - cap / 2, bar_at, gone, colour=colour, thick=cap + 16, duration=.22)


def arrow(x0: float, x1: float, y: float, appear: float, gone: float = None, colour: str = PAPER, thick: float = 6.0, head: float = 18.0) -> str:
    """Flèche horizontale qui se trace (vers la droite si x1 > x0, vers la gauche sinon), pointe à la fin du tracé."""
    right = x1 > x0
    half = head * .62
    if right:
        shaft = rule_cell(x0, x1 - head, y, appear, gone, colour=colour, thick=thick)
        tip = f"left:{x1 - head:.1f}px;top:{y - half:.1f}px;border-left:{head:.1f}px solid {colour};"
    else:
        shaft = rule_cell(x1 + head, x0, y, appear, gone, colour=colour, thick=thick, origin="right")
        tip = f"left:{x1:.1f}px;top:{y - half:.1f}px;border-right:{head:.1f}px solid {colour};"
    return shaft + f'<div class="hd" style="{tip}border-top:{half:.1f}px solid transparent;border-bottom:{half:.1f}px solid transparent;animation:tk-in .1s ease {appear + .26:.3f}s forwards{_fade_out(gone)}"></div>'


def slam(stage: Stage, x0: float, x1: float, y: float, thick: float, colour: str, appear: float, gone: float = None) -> str:
    """Une barre qui tombe d'en haut et s'écrase sur sa ligne (180 ms, courbe d'accélération)."""
    n = stage.uid()
    stage.css += f"@keyframes sl{n}{{from{{opacity:0;transform:translateY(-170px)}}25%{{opacity:1}}to{{opacity:1;transform:translateY(0)}}}}\n"
    return (f'<div class="slb" style="left:{x0:.1f}px;top:{y - thick / 2:.1f}px;width:{x1 - x0:.1f}px;height:{thick:.1f}px;background:{colour};'
            f'animation:sl{n} .18s cubic-bezier(.55,0,1,.45) {appear:.3f}s forwards{_fade_out(gone)}"></div>')


def drop(stage: Stage, text: str, left: float, base_y: float, fs: float, colour: str, appear: float, fall_at: float = None, rot: float = 6.0) -> str:
    """Un mot qui tombe avec du poids (se pose avec un petit rebond de 12 px), puis, à `fall_at`, qui s'effondre en tournant."""
    n = stage.uid()
    stage.css += (f"@keyframes dp{n}{{0%{{opacity:0;transform:translateY(-240px);animation-timing-function:cubic-bezier(.55,0,1,.45)}}"
                  f"12%{{opacity:1;animation-timing-function:cubic-bezier(.55,0,1,.45)}}62%{{opacity:1;transform:translateY(0);animation-timing-function:cubic-bezier(.2,.8,.4,1)}}"
                  f"80%{{opacity:1;transform:translateY(-12px);animation-timing-function:cubic-bezier(.55,0,1,.45)}}100%{{opacity:1;transform:translateY(0)}}}}\n"
                  f"@keyframes fa{n}{{from{{opacity:1;transform:translateY(0) rotate(0deg)}}to{{opacity:0;transform:translateY(130px) rotate({rot:.1f}deg)}}}}\n")
    fall = f",fa{n} .3s cubic-bezier(.55,0,1,.45) {fall_at:.3f}s forwards" if fall_at is not None else ""
    return (f'<div class="wd" style="left:{left:.1f}px;top:{base_y - BAHN_BASE_EM * fs:.1f}px;font-size:{fs:.1f}px;color:{colour};'
            f'animation:dp{n} .42s linear {appear:.3f}s forwards{fall}">{html.escape(text)}</div>')


def slide_move(stage: Stage, dx: float, start: float, dur: float = .38) -> str:
    """Valeur d'animation (`move` de `word_cell`) : le mot glisse de `dx` px."""
    n = stage.uid()
    stage.css += f"@keyframes sm{n}{{from{{transform:translateX(0)}}to{{transform:translateX({dx:.1f}px)}}}}\n"
    return f"sm{n} {dur:.2f}s {CSS_TRAVEL} {start:.3f}s both"


def fall_anim(stage: Stage, at: float, rot: float = 6.0, dur: float = .22) -> str:
    """Valeur d'animation (`extra` de `word_cell`) : le mot s'effondre en tournant et disparaît (à passer avec `gone=None`)."""
    n = stage.uid()
    stage.css += f"@keyframes fz{n}{{from{{opacity:1;transform:translateY(0) rotate(0deg)}}to{{opacity:0;transform:translateY(110px) rotate({rot:.1f}deg)}}}}\n"
    return f"fz{n} {dur:.2f}s cubic-bezier(.55,0,1,.45) {at:.3f}s forwards"


def spread_word(stage: Stage, text: str, centre: float, base_y: float, fs: float, colour: str, appear: float, spread_at: float, step: float, dur: float = 1.0,
                gone: float = None, gap: float = 6.0) -> str:
    """Un mot dont les lettres s'écartent du centre (`espace`) : chaque lettre glisse de (rang - milieu) x `step` px, à partir de `spread_at`."""
    from v7_kit import STAGGER_S, letter_cell
    widths = [bahn_width(c, fs) for c in text]
    total = sum(widths) + gap * (len(text) - 1)
    left, out = centre - total / 2, ""
    for n, (char, width) in enumerate(zip(text, widths)):
        shift = (n - (len(text) - 1) / 2) * step
        stage.css += f"@keyframes sw{stage.uid()}{{from{{transform:translateX(0)}}to{{transform:translateX({shift:.1f}px)}}}}\n"
        move = f"animation:sw{stage._n} {dur:.2f}s {CSS_POP_} {spread_at:.3f}s both;"
        out += letter_cell(char, left, base_y - BAHN_BASE_EM * fs, width, fs, colour, appear + n * STAGGER_S, gone if gone is not None else 999.0, move)
        left += width + gap
    return out


CSS_POP_ = "cubic-bezier(.23,1,.32,1)"


def bars(stage: Stage, x0: float, heights: list, base_y: float, width: float, colour: str, appear: float, step: float = .1, gone: float = None, gap: float = 12.0) -> str:
    """Des barres qui montent depuis la ligne de base (échelle verticale), l'une après l'autre."""
    out = ""
    for i, h in enumerate(heights):
        n = stage.uid()
        stage.css += f"@keyframes bg{n}{{from{{transform:scaleY(0)}}to{{transform:scaleY(1)}}}}\n"
        out += (f'<div style="position:absolute;left:{x0 + i * (width + gap):.1f}px;top:{base_y - h:.1f}px;width:{width:.1f}px;height:{h:.1f}px;background:{colour};'
                f'transform-origin:50% 100%;transform:scaleY(0);animation:bg{n} .3s cubic-bezier(.23,1,.32,1) {appear + i * step:.3f}s forwards{_fade_out(gone)}"></div>')
    return out


def ring_pulse(stage: Stage, cx: float, cy: float, diameter: float, at: float, colour: str = SIGNAL) -> str:
    """Un anneau qui s'élargit et s'efface (400 ms) : la réaction d'un anneau quand le point y tombe."""
    n = stage.uid()
    stage.css += f"@keyframes rp{n}{{from{{opacity:.9;transform:scale(1)}}to{{opacity:0;transform:scale(1.6)}}}}\n"
    return (f'<div style="position:absolute;left:{cx - diameter / 2:.1f}px;top:{cy - diameter / 2:.1f}px;width:{diameter:.1f}px;height:{diameter:.1f}px;box-sizing:border-box;'
            f'border:5px solid {colour};border-radius:50%;opacity:0;animation:rp{n} .4s ease-out {at:.3f}s forwards"></div>')


def pulse_anim(stage: Stage, at: float, loops: int = 3, scale: float = 1.1, dur: float = .5) -> str:
    """Valeur d'animation (`extra` de `word_cell`) : le mot gonfle et se dégonfle `loops` fois (addiction, boucle)."""
    n = stage.uid()
    stage.css += f"@keyframes pu{n}{{0%{{transform:scale(1)}}50%{{transform:scale({scale})}}100%{{transform:scale(1)}}}}\n"
    return f"pu{n} {dur:.2f}s ease-in-out {at:.3f}s {loops}"


def shrink_anim(stage: Stage, at: float, to: float = .78, dur: float = .6) -> str:
    """Valeur d'animation (`extra` de `word_cell`) : le mot rétrécit (YOUNGER)."""
    n = stage.uid()
    stage.css += f"@keyframes sh{n}{{from{{transform:scale(1)}}to{{transform:scale({to})}}}}\n"
    return f"sh{n} {dur:.2f}s cubic-bezier(.23,1,.32,1) {at:.3f}s forwards"
