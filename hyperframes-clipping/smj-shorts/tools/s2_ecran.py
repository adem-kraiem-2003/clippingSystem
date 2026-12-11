"""Pièces du monde « Écran » du Style 2 : téléphone générique sans marque, cœur, pouce, balance, fil de cartes, grille de pubs, réticule, fissure.

Tout est en HTML/CSS (le moteur ne rejoue pas le SVG) ; `@keyframes` propres à chaque instance. Texte d'interface = barres grises : aucun mot inventé, aucune marque.
Voir style2_premium_storytelling/PRODUCTION_SHEETS/S02_LIKE_STYLE2.md (« La pièce P9 »).
"""
import html

import fx_rl as X
from v7_kit import CSS_POP, GREY, INK, PAPER, SIGNAL, bahn_width
from v8_fx import Stage

PHONE_W, PHONE_H = 520.0, 1060.0
CARD = "#3A4048"
BAR = "#59616A"

S2E_CSS = """
.hrt { position: absolute; font-family: "Segoe UI Symbol"; line-height: 1; white-space: nowrap; }
@keyframes hf-in { from { opacity: 0; transform: scale(.6); } to { opacity: 1; transform: scale(1); } }
@keyframes hf-out { to { opacity: 0; } }
@keyframes rip { from { opacity: .7; transform: scale(.3); } to { opacity: 0; transform: scale(1.5); } }
.ec { position: absolute; }
@keyframes strk { to { transform: rotate(-30deg) scaleX(1); } }
"""


def heart_cell(left: float, top: float, fs: float, fill_at: float = None, empty_at: float = None, colour: str = PAPER) -> str:
    """Un cœur : le contour (♡) est toujours là, le cœur plein rouge (♥) entre à `fill_at` (échelle 0,6 -> 1) et part à `empty_at`."""
    out = f'<span class="hrt" style="left:{left:.1f}px;top:{top:.1f}px;font-size:{fs:.1f}px;color:{colour};opacity:.92">♡</span>'
    if fill_at is not None:
        anims = [f"hf-in .24s cubic-bezier(.23,1,.32,1) {fill_at:.3f}s forwards"]
        if empty_at is not None:
            anims.append(f"hf-out .2s linear {empty_at:.3f}s forwards")
        out += (f'<span class="hrt" style="left:{left:.1f}px;top:{top:.1f}px;font-size:{fs:.1f}px;color:{SIGNAL};opacity:0;animation:{",".join(anims)}">♥</span>')
    return out


def ripple(cx: float, cy: float, appear: float, d: float = 110.0) -> str:
    """Un toucher : un point crème puis une onde qui s'élargit (300 ms)."""
    return (f'<div class="ec" style="left:{cx - d / 2:.1f}px;top:{cy - d / 2:.1f}px;width:{d}px;height:{d}px;border-radius:50%;border:4px solid {PAPER};box-sizing:border-box;'
            f'opacity:0;animation:rip .3s ease-out {appear:.3f}s forwards"></div>'
            f'<div class="ec" style="left:{cx - 18:.1f}px;top:{cy - 18:.1f}px;width:36px;height:36px;border-radius:50%;background:{PAPER};opacity:0;'
            f'animation:tk-in .08s linear {appear:.3f}s forwards,vl-gone .2s linear {appear + .25:.3f}s forwards"></div>')


def phone_inner(heart_fill: float = None, heart_empty: float = None, gray_at: float = None) -> str:
    """Le téléphone (520 x 1060, coins 64 px, aucun bouton ni encoche) avec une carte de publication : bloc gris, deux barres, cœur ; le gris gagne l'écran à `gray_at`."""
    body = (f'<div class="ec" style="left:0;top:0;width:{PHONE_W}px;height:{PHONE_H}px;background:#323940;border-radius:64px"></div>'
            f'<div class="ec" style="left:14px;top:14px;width:{PHONE_W - 28}px;height:{PHONE_H - 28}px;background:#171A1E;border-radius:52px;overflow:hidden">'
            f'<div class="ec" style="left:30px;top:90px;width:{PHONE_W - 88}px;height:400px;background:{CARD};border-radius:18px"></div>'
            f'<div class="ec" style="left:30px;top:520px;width:300px;height:14px;background:{BAR};border-radius:3px"></div>'
            f'<div class="ec" style="left:30px;top:552px;width:210px;height:14px;background:{BAR};border-radius:3px"></div>'
            f'<div class="ec" style="left:30px;top:750px;width:{PHONE_W - 88}px;height:400px;background:{CARD};border-radius:18px"></div>')
    body += heart_cell(30.0 - 14, 586.0 - 14, 66.0, heart_fill, heart_empty)
    if gray_at is not None:
        body += f'<div class="ec" style="left:0;top:0;width:100%;height:100%;background:#8A9099;opacity:0;animation:wash-in .4s ease {gray_at:.3f}s forwards"></div>'
    return body + "</div>"


def keyed(stage: Stage, name: str, begin: float, end: float, stops: list) -> str:
    """`@keyframes` à partir d'arrêts (instant absolu, translation x, y, échelle) : une courbe douce entre chaque arrêt ; renvoie le nom."""
    span = end - begin
    body = "".join(f"{(t - begin) / span * 100:.3f}%{{transform:translate({x:.1f}px,{y:.1f}px) scale({s:.3f});animation-timing-function:cubic-bezier(.23,1,.32,1)}}" for t, x, y, s in stops)
    stage.css += f"@keyframes {name}{{{body}}}\n@keyframes wash-in{{to{{opacity:.55}}}}\n"
    return name


def phone_layer(stage: Stage, cid: str, begin: float, end: float, stops: list, inner: str, z: int = 13) -> None:
    n = stage.uid()
    name = keyed(stage, f"phm{n}", begin, end, stops)
    body = (f'<div class="ec" style="left:0;top:0;width:{PHONE_W}px;height:{PHONE_H}px;transform-origin:0 0;animation:{name} {end - begin:.3f}s linear both">{inner}</div>')
    stage.layer(cid, begin, end, body, z=z)


def thumb_cell(stage: Stage, cx: float, cy: float, appear: float, flip_at: float = None, colour_after: str = SIGNAL, strike_at: float = None, colour: str = PAPER, scale: float = 1.0) -> str:
    """Un pouce levé en aplat (paume, pouce, manchette) ; à `flip_at` il pivote de 180° (380 ms) et passe en rouge ; `strike_at` : un trait fin le barre."""
    s = scale
    shapes = (f'<div class="ec" style="left:{40 * s:.1f}px;top:{58 * s:.1f}px;width:{84 * s:.1f}px;height:{66 * s:.1f}px;border-radius:{14 * s:.1f}px;background:{{c}}"></div>'
              f'<div class="ec" style="left:{52 * s:.1f}px;top:{2 * s:.1f}px;width:{34 * s:.1f}px;height:{70 * s:.1f}px;border-radius:{17 * s:.1f}px {17 * s:.1f}px {6 * s:.1f}px {6 * s:.1f}px;background:{{c}}"></div>'
              f'<div class="ec" style="left:{8 * s:.1f}px;top:{64 * s:.1f}px;width:{26 * s:.1f}px;height:{60 * s:.1f}px;border-radius:{6 * s:.1f}px;background:{{c}}"></div>')
    n = int(appear * 1000)
    anims = [f"tk-in .2s ease {appear:.3f}s forwards"]
    if flip_at is not None:
        anims.append(f"tflip{n} .38s cubic-bezier(.77,0,.175,1) {flip_at:.3f}s forwards")
        stage.css += f"@keyframes tflip{n}{{from{{transform:rotate(0deg)}}to{{transform:rotate(180deg)}}}}\n"
    out = ""
    first = shapes.replace("{c}", colour)
    second = shapes.replace("{c}", colour_after)
    out += (f'<div class="ec" style="left:{cx - 70 * s:.1f}px;top:{cy - 66 * s:.1f}px;width:{140 * s:.1f}px;height:{132 * s:.1f}px;opacity:0;animation:{",".join(anims)}">{first}'
            + (f'<div class="ec" style="left:0;top:0;width:100%;height:100%;opacity:0;animation:tk-in .1s linear {flip_at + .2:.3f}s forwards">{second}</div>' if flip_at is not None else "") + '</div>')
    if strike_at is not None:
        out += (f'<div class="ec" style="left:{cx - 90 * s:.1f}px;top:{cy:.1f}px;width:{180 * s:.1f}px;height:5px;background:{PAPER};transform-origin:0 50%;transform:rotate(-30deg) scaleX(0);'
                f'animation:strk .3s cubic-bezier(.23,1,.32,1) {strike_at:.3f}s forwards"></div>')
    return out


def balance_cell(stage: Stage, cx: float, y: float, tilt_at: float, appear: float, angle: float = 12.0, beam: float = 640.0) -> str:
    """Balance au trait : pied, fléau (640 px), deux plateaux suspendus. Plateau gauche : cœur plein rouge ; plateau droit : cœur vide. À `tilt_at`, le fléau penche
    de `angle`° vers le plateau droit (le cœur vide pèse plus), les plateaux restent à l'horizontale."""
    n = stage.uid()
    stage.css += (f"@keyframes bm{n}{{from{{transform:rotate(0deg)}}to{{transform:rotate({angle}deg)}}}}\n"
                  f"@keyframes bp{n}{{from{{transform:rotate(0deg)}}to{{transform:rotate({-angle}deg)}}}}\n@keyframes strk{{to{{transform:rotate(-30deg) scaleX(1)}}}}\n")
    half = beam / 2

    def pan(x_off: float, heart: str) -> str:
        return (f'<div class="ec" style="left:{x_off - 100:.1f}px;top:5px;width:200px;height:290px;transform-origin:100px 0;animation:bp{n} .6s cubic-bezier(.23,1,.32,1) {tilt_at:.3f}s both">'
                f'<div class="ec" style="left:99px;top:0;width:3px;height:170px;background:{PAPER}"></div>'
                f'<div class="ec" style="left:10px;top:170px;width:180px;height:12px;background:{PAPER};border-radius:6px"></div>{heart}</div>')

    left_heart = f'<span class="hrt" style="left:62px;top:84px;font-size:88px;color:{SIGNAL}">♥</span>'
    right_heart = f'<span class="hrt" style="left:62px;top:84px;font-size:88px;color:{PAPER}">♡</span>'
    return (f'<div class="ec" style="left:{cx - 10:.1f}px;top:{y:.1f}px;width:0;height:0;border-left:30px solid transparent;border-right:30px solid transparent;border-bottom:170px solid {PAPER};'
            f'margin-left:-20px;opacity:0;animation:tk-in .3s ease {appear:.3f}s forwards"></div>'
            f'<div class="ec" style="left:{cx - half:.1f}px;top:{y - 5:.1f}px;width:{beam}px;height:10px;background:{PAPER};border-radius:5px;transform-origin:50% 50%;'
            f'opacity:0;animation:tk-in .3s ease {appear:.3f}s forwards,bm{n} .6s cubic-bezier(.23,1,.32,1) {tilt_at:.3f}s both">{pan(0, left_heart)}{pan(beam, right_heart)}</div>')


def feed_cells(stage: Stage, begin_scroll: float, scroll_end: float, flags: list, touch: tuple, lift: tuple, grow_at: float, x: float = 110.0, y0: float = 150.0) -> str:
    """Un fil de 7 cartes (860 x 250) qui défile vers le haut et ralentit ; `flags` : [(index, instant, instant de passage au gris ou None)] : bord gauche rouge + étiquette
    NEGATIVE ; `touch` : (index, instant) ; `lift` : (index, instant) la carte remonte d'un cran ; `grow_at` : la carte levée grandit, les autres s'assombrissent."""
    n = stage.uid()
    pitch = 274.0
    stage.css += (f"@keyframes sc{n}{{from{{transform:translateY(0)}}to{{transform:translateY(-250px)}}}}\n"
                  f"@keyframes lf{n}{{from{{transform:translateY(0)}}to{{transform:translateY({-pitch}px)}}}}\n"
                  f"@keyframes lg{n}{{from{{transform:translateY({-pitch}px) scale(1)}}to{{transform:translateY({-pitch}px) scale(1.1)}}}}\n"
                  f"@keyframes dn{n}{{from{{transform:translateY(0)}}to{{transform:translateY({pitch}px)}}}}\n"
                  f"@keyframes dim{n}{{to{{opacity:.45}}}}\n")
    cards = ""
    for i in range(7):
        top = y0 + i * pitch
        flag = next((f for f in flags if f[0] == i), None)
        extra = ""
        if flag:
            at, grey = flag[1], flag[2]
            col_anim = f"animation:tk-in .2s ease {at:.3f}s forwards" + (f",wlg .15s linear {grey:.3f}s forwards" if grey else "")
            extra = (f'<div class="ec" style="left:0;top:0;width:10px;height:250px;background:{SIGNAL};border-radius:6px 0 0 6px;opacity:0;{col_anim}"></div>'
                     f'<div class="ec" style="left:240px;top:24px;padding:4px 14px;border:3px solid {SIGNAL};border-radius:20px;font-family:Narrow;font-weight:700;font-stretch:75%;font-size:34px;color:{SIGNAL};opacity:0;'
                     f'{col_anim}">NEGATIVE</div>')
        anim = ""
        if i == lift[0]:
            anim = f"animation:lf{n} .35s cubic-bezier(.23,1,.32,1) {lift[1]:.3f}s forwards,lg{n} .3s cubic-bezier(.23,1,.32,1) {grow_at:.3f}s forwards;z-index:3;"
        elif i == lift[0] - 1:
            anim = f"animation:dn{n} .35s cubic-bezier(.23,1,.32,1) {lift[1]:.3f}s forwards,dim{n} .3s linear {grow_at:.3f}s forwards;"
        else:
            anim = f"animation:dim{n} .3s linear {grow_at:.3f}s forwards;"
        cards += (f'<div class="ec" style="left:{x}px;top:{top}px;width:860px;height:250px;background:{CARD};border-radius:18px;{anim}">'
                  f'<div class="ec" style="left:30px;top:30px;width:190px;height:190px;background:{BAR};border-radius:12px"></div>'
                  f'<div class="ec" style="left:240px;top:90px;width:420px;height:16px;background:{BAR};border-radius:3px"></div>'
                  f'<div class="ec" style="left:240px;top:126px;width:300px;height:16px;background:{BAR};border-radius:3px"></div>{extra}</div>')
    stage.css += "@keyframes wlg{to{background:#8A9099;color:#8A9099;border-color:#8A9099}}\n"
    ti, tt = touch
    touch_html = ripple(x + 430, y0 + ti * pitch - 250 + 125, tt)
    return (f'<div class="ec" style="left:0;top:0;width:1080px;height:1920px;animation:sc{n} {scroll_end - begin_scroll:.3f}s cubic-bezier(.23,1,.32,1) {begin_scroll:.3f}s both">{cards}</div>'
            + touch_html)


def grid_cells(stage: Stage, appear: float, zoom_at: float = None, focus: int = 4, hearts: bool = True, cell: float = 280.0, x0: float = 100.0, y0: float = 190.0) -> str:
    """Grille de pubs 3 x 4 (cases grises, une barre chacune) ; la case `focus` porte le cœur vide. `zoom_at` : la grille commence zoomée (×3,05 sur la case focus) et recule en 600 ms."""
    n = stage.uid()
    gap = 20.0
    cols = 3
    fx = x0 + (focus % cols) * (cell + gap) + cell / 2
    fy = y0 + (focus // cols) * (cell + gap) + cell / 2
    cells = ""
    for i in range(12):
        cx, cy = x0 + (i % cols) * (cell + gap), y0 + (i // cols) * (cell + gap)
        inner = f'<div class="ec" style="left:30px;top:{cell - 44:.0f}px;width:150px;height:12px;background:{BAR};border-radius:3px"></div>'
        if i == focus and hearts:
            inner += heart_cell(24.0, 150.0, 70.0)
        cells += f'<div class="ec" style="left:{cx:.1f}px;top:{cy:.1f}px;width:{cell}px;height:{cell}px;background:{CARD};border-radius:16px">{inner}</div>'
    if zoom_at is not None:
        stage.css += f"@keyframes gz{n}{{from{{transform:scale(3.05)}}to{{transform:scale(1)}}}}\n"
        anim = f"animation:gz{n} .6s cubic-bezier(.77,0,.175,1) {zoom_at:.3f}s both;"
    else:
        anim = f"opacity:0;animation:tk-in .3s ease {appear:.3f}s forwards;"
    return f'<div class="ec" style="left:0;top:0;width:1080px;height:1920px;transform-origin:{fx:.1f}px {fy:.1f}px;{anim}">{cells}</div>', (fx, fy, x0, y0, cell, gap)


def reticle(cx: float, cy: float, appear: float, d: float = 150.0) -> str:
    """Réticule rouge : un cercle de 6 px et quatre repères, qui se pose en 250 ms."""
    ticks = "".join(f'<div class="ec" style="left:{d / 2 - 3 + dx:.1f}px;top:{d / 2 - 3 + dy:.1f}px;width:{w}px;height:{h}px;background:{SIGNAL}"></div>'
                    for dx, dy, w, h in ((-d / 2 - 14, 0, 28, 6), (d / 2 - 14, 0, 28, 6), (0, -d / 2 - 14, 6, 28), (0, d / 2 - 14, 6, 28)))
    return (f'<div class="ec" style="left:{cx - d / 2:.1f}px;top:{cy - d / 2:.1f}px;width:{d}px;height:{d}px;opacity:0;animation:hf-in .25s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards">'
            f'<div class="ec" style="left:0;top:0;width:{d}px;height:{d}px;border:6px solid {SIGNAL};border-radius:50%;box-sizing:border-box"></div>{ticks}</div>')


def crack_cell(stage: Stage, cx: float, cy: float, appear: float, length: float = 150.0) -> str:
    """Fissure : six traits crème de 3 px qui partent d'un point (250 ms)."""
    n = stage.uid()
    stage.css += f"@keyframes ck{n}{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}\n"
    out = ""
    for k, ang in enumerate((-70, -20, 25, 80, 140, 200)):
        ln = length * (.7 + .3 * ((k * 37) % 10) / 10)
        out += (f'<div class="ec" style="left:{cx:.1f}px;top:{cy - 1.5:.1f}px;width:{ln:.1f}px;height:3px;background:{PAPER};transform-origin:0 50%;'
                f'transform:rotate({ang}deg) scaleX(0);animation:ck{n}r{k} .25s ease-out {appear + k * .02:.3f}s forwards"></div>')
        stage.css += f"@keyframes ck{n}r{k}{{from{{transform:rotate({ang}deg) scaleX(0)}}to{{transform:rotate({ang}deg) scaleX(1)}}}}\n"
    return out


def ring_spin(stage: Stage, cx: float, cy: float, d: float, appear: float, turns: float, dur: float, gone: float) -> str:
    """Un anneau ouvert (trait de 5 px, quart transparent) qui tourne `turns` tours : « optimiser en boucle »."""
    n = stage.uid()
    stage.css += f"@keyframes rs{n}{{from{{transform:rotate(0deg)}}to{{transform:rotate({360 * turns:.0f}deg)}}}}\n"
    return (f'<div class="ec" style="left:{cx - d / 2:.1f}px;top:{cy - d / 2:.1f}px;width:{d}px;height:{d}px;border:5px solid {PAPER};border-top-color:transparent;border-radius:50%;box-sizing:border-box;'
            f'opacity:0;animation:tk-in .2s ease {appear:.3f}s forwards,rs{n} {dur:.2f}s cubic-bezier(.45,0,.2,1) {appear:.3f}s forwards,vl-gone .14s ease-in {gone:.3f}s forwards"></div>')
