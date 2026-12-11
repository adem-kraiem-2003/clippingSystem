"""Traitements variés pour casser la formule (plan du 8 nov. 2026) : chaque clip a sa famille, sa couleur d'accent et sa transition.

Variantes du mot géant derrière la tête (contour, aplat, feutre, découpe, tampon), affiche typographique plein écran (famille C),
image figée annotée au feutre (famille E), transitions par famille. CSS seul, calé sur le temps du rendu comme le reste."""
import html
import math
import random
import shutil
from pathlib import Path

from PIL import ImageFont

from hybrid_rl import CHROME_LEFT, CHROME_RIGHT, CHROME_TOP_MIN, HEAD_TOP, WORD_ABOVE, layer

WINDOWS_FONTS = Path("C:/Windows/Fonts")
EXTRA_FONTS = ("Inkfree.ttf", "impact.ttf", "seguibl.ttf", "georgiaz.ttf", "consolab.ttf", "bahnschrift.ttf")
PALETTE = {"or": "#F6B90F", "rouge": "#E5392F", "cyan": "#5FD3F3", "vert": "#2FA866", "creme": "#EFE8DA", "blanc": "#FFFFFF",
           "orange": "#FF7A1A", "rose": "#FF5FA2", "violet": "#A58BFF", "lime": "#C6F432", "noir": "#111111"}
STYLES = ("contour", "aplat", "feutre", "decoupe", "tampon", "barre")
TRANSITIONS = ("balayage", "coupe", "poussee", "iris", "flash")
Z_FREEZE, Z_POSTER, Z_FLASH = 2, 36, 48
WORD_WIDTH = CHROME_RIGHT - CHROME_LEFT
POSTER_WIDTH, POSTER_MAX, POSTER_MIN = 940, 300, 110
POSTER_LEFT, POSTER_GAP = 70, 6
POSTER_TOP_MIN, POSTER_BOTTOM = 620, 1760       # sous le logo (top 300, ~250 px de haut), au-dessus du bas de l'écran
PAPER_INK = (0xEF, 0xE8, 0xDA)                  # le texte du monde papier est en différence sur la crème
MARK_LEAD_S = .05
MARK_RX, MARK_RY = .62, .6       # la boîte du visage déborde déjà de la tête : le cercle la serre
MARKER_RED = "#E8322A"
UNDERLINE_BELOW_MOUTH = .3       # le trait passe juste sous le menton : bouche + 30 % de la hauteur du visage
DECOUPE_LETTER_PAD = .2           # marge de chaque papier découpé, en part de la taille du mot
DECOUPE_GAP_PX = 6
FLASH_S = .12
CUT_COLORS = ("#EFE8DA", "#111111", "#FFFFFF", "#F6B90F", "#E5392F")
CUT_FONTS = ("Tall", "Black", "Serif", "Mono")

VARIETE_CSS = """
@font-face { font-family: "Ink"; src: url("assets/fonts/Inkfree.ttf"); }
@font-face { font-family: "Tall"; src: url("assets/fonts/impact.ttf"); }
@font-face { font-family: "Black"; src: url("assets/fonts/seguibl.ttf"); font-weight: 900; }
.vg { position: absolute; white-space: nowrap; text-align: center; line-height: 1; }
.vg.contour { font: 400 var(--fs) "Tall"; letter-spacing: .02em; color: transparent; -webkit-text-stroke: 9px var(--accent); animation: v-settle .5s cubic-bezier(.2,.8,.2,1) both;
  filter: drop-shadow(0 2px 6px rgba(0,0,0,.7)); }
.vg.aplat span { display: inline-block; padding: .06em .18em .02em; font: 400 var(--fs) "Tall"; letter-spacing: .02em; color: #111; background: var(--accent);
  animation: v-reveal .3s cubic-bezier(.6,0,.2,1) both; }
.vg.feutre { font: 400 var(--fs) "Ink"; color: var(--accent); transform: rotate(-4deg); animation: v-reveal .55s ease-out both;
  text-shadow: 0 0 6px rgba(0,0,0,.75), 0 4px 14px rgba(0,0,0,.5); }
.vg.decoupe { display: flex; justify-content: center; gap: 6px; }
.vg.decoupe i { display: inline-block; font-style: normal; padding: .02em .08em; font-size: var(--fs); line-height: 1; box-shadow: 0 6px 16px rgba(0,0,0,.4);
  animation: v-pop .12s ease-out var(--a) both; }
.vg.barre { font: 400 var(--fs) "Ink"; color: var(--accent); transform: rotate(-4deg); animation: v-reveal .5s ease-out both;
  text-shadow: 0 0 6px rgba(0,0,0,.75), 0 4px 14px rgba(0,0,0,.5); }
.vg.barre span { position: relative; display: inline-block; }
.vg.barre span::after { content: ""; position: absolute; left: -7%; right: -7%; top: 52%; height: .1em; border-radius: 99px; background: var(--accent); box-shadow: 0 3px 8px rgba(0,0,0,.4);
  transform-origin: 0 50%; transform: rotate(-6deg) scaleX(0); animation: v-strike .22s ease-out var(--strike, .4s) forwards; }
@keyframes v-strike { to { transform: rotate(-6deg) scaleX(1); } }
.vg.tampon span { display: inline-block; padding: .04em .16em; border: 12px solid var(--accent); border-radius: 18px; font: 400 var(--fs) "Tall"; color: var(--accent);
  letter-spacing: .04em; transform: rotate(-7deg); opacity: .94; animation: v-stamp .22s cubic-bezier(.3,1.6,.5,1) both; }
@keyframes v-settle { from { opacity: 0; transform: scale(1.12); } to { opacity: 1; transform: none; } }
@keyframes v-reveal { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }
@keyframes v-pop { from { opacity: 0; transform: translateY(-30px) rotate(var(--r)) scale(1.3); } to { opacity: 1; transform: rotate(var(--r)); } }
@keyframes v-stamp { from { opacity: 0; transform: rotate(-7deg) scale(2.3); } to { opacity: .94; transform: rotate(-7deg); } }
.vposter { position: absolute; inset: 0; background: var(--bg); }
.vposter p { position: absolute; left: 0; margin: 0; white-space: nowrap; font: 400 var(--fs)/.92 "Tall"; letter-spacing: .01em; text-transform: uppercase; color: var(--ink); }
.vposter p.key { color: var(--key, var(--accent)); }
.vposter span { display: inline-block; opacity: 0; animation: v-slam .14s ease-out var(--a) forwards; }
@keyframes v-slam { from { opacity: 0; transform: scale(1.3); } to { opacity: 1; transform: none; } }
.vfreeze { position: absolute; inset: 0; overflow: hidden; }
.vfreeze img { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; animation: v-punch var(--d) ease-out both; transform-origin: var(--ox) var(--oy); }
@keyframes v-punch { from { transform: scale(1); } to { transform: scale(1.07); } }
.stk .gros { font: 400 var(--fs, 120px)/1.02 "Tall"; letter-spacing: .01em; text-transform: uppercase; color: var(--accent); }
.stk.paper .gros, .stk.paper .key { color: var(--accent-paper); }
@font-face { font-family: "Wide"; src: url("assets/fonts/bahnschrift.ttf"); }
.stk .brut { font: 400 var(--fs, 120px)/1.02 "Tall"; text-transform: uppercase; color: #E5392F;
  text-shadow: 4px 0 0 rgba(0,230,255,.5), -4px 0 0 rgba(255,0,40,.55), 0 6px 26px rgba(0,0,0,.7); }
.stk.real .brut .key { color: #E5392F; }
.stk.paper .brut, .stk.paper .brut .key { color: #0AAFAB; text-shadow: none; }
.stk .brut .w { animation: w-in .12s ease-out var(--a) forwards, v-shake .36s steps(9) var(--a) both; }
@keyframes v-shake { 0% { translate: 0 0; } 20% { translate: -9px 4px; } 40% { translate: 8px -5px; } 60% { translate: -6px -3px; }
  80% { translate: 4px 3px; } 100% { translate: 0 0; } }
.stk .espace { font: 300 var(--fs, 90px)/1.1 "Wide"; text-transform: uppercase; color: #FFF8EC; }
.stk .espace .w { animation: w-in .3s ease-out var(--a) forwards, v-spread 1.1s cubic-bezier(.2,.7,.2,1) var(--a) both; }
@keyframes v-spread { from { letter-spacing: .02em; } to { letter-spacing: .3em; } }
.vmark path { fill: none; stroke: var(--marker); stroke-width: 14; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: var(--len); stroke-dashoffset: var(--len);
  animation: v-draw .5s ease-out var(--a) forwards; filter: drop-shadow(0 3px 6px rgba(0,0,0,.45)); }
@keyframes v-draw { to { stroke-dashoffset: 0; } }
.vflash { position: absolute; inset: 0; background: #fff; animation: v-flash .12s linear both; }
@keyframes v-flash { from { opacity: .9; } to { opacity: 0; } }
.scene.t-coupe, .scene.t-coupe.first, .scene.t-coupe.keep, .person.sil.scene.t-coupe,
.scene.t-flash, .scene.t-flash.first, .scene.t-flash.keep, .person.sil.scene.t-flash { animation: none; clip-path: none; }
.scene.t-poussee, .person.sil.scene.t-poussee { animation: v-push-in .3s cubic-bezier(.6,0,.2,1) both, v-push-out .3s cubic-bezier(.6,0,.2,1) var(--out) forwards; clip-path: none; }
.scene.t-poussee.first { animation: v-push-out .3s cubic-bezier(.6,0,.2,1) var(--out) forwards; }
.scene.t-poussee.keep { animation: v-push-in .3s cubic-bezier(.6,0,.2,1) both; }
@keyframes v-push-in { from { translate: 0 100%; } to { translate: 0 0; } }
@keyframes v-push-out { from { translate: 0 0; } to { translate: 0 -100%; } }
.scene.t-iris, .person.sil.scene.t-iris { animation: v-iris-in .4s cubic-bezier(.6,0,.2,1) both, v-iris-out .35s cubic-bezier(.6,0,.2,1) var(--out) forwards; }
.scene.t-iris.first { animation: v-iris-out .35s cubic-bezier(.6,0,.2,1) var(--out) forwards; }
.scene.t-iris.keep { animation: v-iris-in .4s cubic-bezier(.6,0,.2,1) both; }
@keyframes v-iris-in { from { clip-path: circle(0% at 50% 45%); } to { clip-path: circle(80% at 50% 45%); } }
@keyframes v-iris-out { from { clip-path: circle(80% at 50% 45%); } to { clip-path: circle(0% at 50% 45%); } }
"""


def install(clip_dir: Path) -> None:
    """Copie les polices des traitements variés dans le clip : un rendu « page » ne repasse pas par l'étape de base qui le faisait."""
    target = clip_dir / "assets" / "fonts"
    target.mkdir(parents=True, exist_ok=True)
    for name in EXTRA_FONTS:
        if not (target / name).is_file() and (WINDOWS_FONTS / name).is_file():
            shutil.copy(WINDOWS_FONTS / name, target / name)


def colour(name: str, default: str) -> str:
    return PALETTE.get(name, name) if name else default


def on_paper(accent: str) -> str:
    """Couleur à écrire pour que le texte en différence sur la crème ressorte dans la couleur d'accent."""
    rgb = [int(accent.lstrip("#")[k:k + 2], 16) for k in (0, 2, 4)]
    return "#" + "".join(f"{abs(p - c):02X}" for p, c in zip(PAPER_INK, rgb))


def measured(font_file: str, text: str) -> float:
    """Largeur réelle du texte à 100 px dans la police donnée."""
    return ImageFont.truetype(str(WINDOWS_FONTS / font_file), 100).getlength(text)


def giant(cid: str, word: str, style: str, start: float, end: float, track: int, z: int, head, accent: str, top_px: float = None,
          size_limit: float = None, strike_after: float = 0.4) -> str:
    """Mot géant derrière la tête, dans l'une des variantes : contour, aplat, feutre, découpe, tampon."""
    handwritten = style in ("feutre", "barre")
    text = word if handwritten else word.upper()
    left, width, limit = (CHROME_LEFT, WORD_WIDTH, 250) if head is not None else (70, 940, 420)
    limit = size_limit or limit
    if style == "decoupe":
        per_px = measured("seguibl.ttf", text) / 100 + len(text) * DECOUPE_LETTER_PAD
        size = int(min((width * .94 - (len(text) - 1) * DECOUPE_GAP_PX) / max(per_px, .01), limit))
    else:
        font = "Inkfree.ttf" if handwritten else "impact.ttf"
        padding = {"aplat": 1.36, "tampon": 1.5}.get(style, 1.0)
        size = int(min(width * .92 / max(measured(font, text) * padding, 1) * 100, limit))
    if top_px is not None:
        top = top_px
    elif head is not None:
        top = max(head["y"] - head["h"] * HEAD_TOP - size * WORD_ABOVE, CHROME_TOP_MIN)
    else:
        top = 820 - size / 2
    if style == "decoupe":
        rng = random.Random(word)
        letters = []
        for k, letter in enumerate(text):
            back = CUT_COLORS[rng.randrange(len(CUT_COLORS))]
            ink = "#111111" if back in ("#EFE8DA", "#FFFFFF", "#F6B90F") else "#FFFFFF"
            letters.append(f'<i style="background:{back};color:{ink};font-family:{CUT_FONTS[rng.randrange(len(CUT_FONTS))]};--r:{rng.uniform(-8, 8):.1f}deg;'
                           f'--a:{k * .06:.2f}s">{html.escape(letter)}</i>')
        inner = "".join(letters)
    elif style in ("aplat", "tampon", "barre"):
        inner = f"<span>{html.escape(text)}</span>"
    else:
        inner = html.escape(text)
    tint = f";--accent:{accent}" if accent else ""
    body = f'<div class="vg {style}" style="left:{left}px;width:{width}px;top:{top:.0f}px;--fs:{size}px;--strike:{strike_after:.2f}s{tint}">{inner}</div>'
    return layer(cid, start, end, track, z, body)


def stamp(cid: str, word: str, style: str, start: float, end: float, track: int, z: int, top: float, accent: str, size_limit: float = None,
          strike_after: float = 0.4) -> str:
    """Mot géant posé sur l'image, sans détourage : réaction, tampon, gros titre. `top` place le haut du mot."""
    return giant(cid, word, style, start, end, track, z, None, accent, top, size_limit, strike_after)


def poster(cid: str, words: list, start: float, end: float, track: int, background: str, ink: str, keys: set, key_colour: str = "") -> str:
    """Famille C : la phrase prend tout le cadre, une ou deux mots par ligne, chaque ligne à sa taille, chaque mot claque sur son instant."""
    lines, current = [], []
    for text, at in words:
        current.append((text, at))
        if len("".join(t for t, _a in current)) >= 7 or len(current) == 2:
            lines.append(current)
            current = []
    if current:
        lines.append(current)
    sizes = []
    for line in lines:
        label = " ".join(t for t, _a in line).upper()
        sizes.append(int(max(min(POSTER_WIDTH / max(measured("impact.ttf", label), 1) * 100, POSTER_MAX), POSTER_MIN)))
    total = sum(s * .92 + POSTER_GAP for s in sizes)
    y = max(POSTER_TOP_MIN, (POSTER_TOP_MIN + POSTER_BOTTOM) / 2 - total / 2)
    rows = []
    for line, size in zip(lines, sizes):
        is_key = any("".join(c for c in t.lower() if c.isalpha()) in keys for t, _a in line)
        spans = " ".join(f'<span style="--a:{max(at - start, 0):.3f}s">{html.escape(t)}</span>' for t, at in line)
        rows.append(f'<p class="{"key" if is_key else ""}" style="left:{POSTER_LEFT}px;top:{y:.0f}px;--fs:{size}px">{spans}</p>')
        y += size * .92 + POSTER_GAP
    tint = f";--key:{key_colour}" if key_colour else ""
    body = f'<div class="vposter" style="--bg:{background};--ink:{ink}{tint}">{"".join(rows)}</div>'
    return layer(cid, start, end, track, Z_POSTER, body)


def ellipse_path(cx: float, cy: float, rx: float, ry: float) -> tuple:
    """Ellipse tracée à la main : un tour et un peu plus, légèrement penchée, avec sa longueur approchée."""
    points = []
    for k in range(0, 41):
        angle = -1.9 + k / 40 * 6.9
        wobble = 1 + .04 * ((k * 7) % 5 - 2) / 2
        x = cx + rx * wobble * math.cos(angle)
        y = cy + ry * wobble * math.sin(angle) - k * .8
        points.append((x, y))
    path = "M " + " L ".join(f"{x:.0f} {y:.0f}" for x, y in points)
    length = sum(((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** .5 for a, b in zip(points, points[1:]))
    return path, length


def freeze(cid: str, image: str, start: float, end: float, track: int, head: dict, mark_at: float, mark: str) -> str:
    """Famille E : l'image se fige, pousse légèrement, et un cercle (ou un trait) au feutre se trace sur John à son mot."""
    span = end - start
    origin = f'--ox:{head["x"]:.0f}px;--oy:{head["y"]:.0f}px'
    if mark == "aucune":
        path, length = "", 0
    elif mark == "souligne":
        y = head["mouth_y"] + head["h"] * UNDERLINE_BELOW_MOUTH if "mouth_y" in head else head["y"] + head["h"] * .5
        path, length = f'M {head["x"] - head["w"] * .9:.0f} {y:.0f} Q {head["x"]:.0f} {y + 24:.0f} {head["x"] + head["w"] * .95:.0f} {y - 10:.0f}', head["w"] * 1.9
    else:
        path, length = ellipse_path(head["x"], head["y"] - head["h"] * .04, head["w"] * MARK_RX, head["h"] * MARK_RY)
    svg = "" if mark == "aucune" else (f'<svg class="vmark" width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0;--marker:{MARKER_RED}">'
           f'<path d="{path}" style="--len:{length:.0f};--a:{max(mark_at - start - MARK_LEAD_S, 0):.3f}s"/></svg>')
    body = (f'<div class="vfreeze" style="--d:{span:.3f}s;{origin}"><img src="{image}" alt="">{svg}</div><i class="vflash"></i>')
    return layer(cid, start, end, track, Z_FREEZE, body)


def flash(cid: str, at: float, track: int) -> str:
    """Flash blanc de quelques images, pour la transition « flash »."""
    return layer(cid, max(at, 0), at + FLASH_S, track, Z_FLASH, '<i class="vflash"></i>')


def transition_class(block: str, kind: str) -> str:
    """Ajoute la classe de transition de la famille à une scène déjà enveloppée par `hybrid_rl.in_scene`."""
    if "fillgreen" in block:
        return block
    return block.replace('class="scene', f'class="scene t-{kind}', 1)
