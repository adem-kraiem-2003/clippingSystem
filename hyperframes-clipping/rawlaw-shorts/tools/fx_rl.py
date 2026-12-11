"""Effets du style Ref 1 : texte en pile, mot derrière la tête, arc, monde papier, ruban, cadre de suivi. CSS seul, sans bibliothèque."""
import html

import hybrid_rl as H

GOLD, RED, GREEN, CREAM, INK, BROWN = "#F6B90F", "#E5392F", "#2FA866", "#EFE8DA", "#111111", "#8A5A2B"
COLORS = {"or": GOLD, "rouge": RED, "vert": GREEN}
Z_PAPER, Z_BEHIND, Z_PERSON, Z_FRONT, Z_TEXT = 5, 10, 20, 30, 40
BRACKET = 64
SERIF_RATIO = .56         # largeur moyenne d'un caractère en serif italique grasse, en part de la taille
FINE_RATIO = .56      # `it` suit maintenant le serif gras italique de a14s_v1
MIN_EMPHASIS_PX = 68      # une ligne d'emphase reste plus grande que les sous-titres (60 px) : si elle est trop longue, elle passe sur deux lignes
CONDENSED_RATIO = .5       # capitales condensées (Impact) : largeur moyenne d'un caractère, en part de la taille
SPREAD_RATIO = .95         # capitales fines qui s'écartent jusqu'à .3 em : largeur finale d'un caractère
EMPHASIS_SIZES = ("xl", "vert", "it", "gros", "brut", "espace")
SIZE_CLASS = {"cap": "caps"}      # `.cap` désigne déjà les anciens sous-titres dans build_rl
CAPS_RATIO = .8
TEXT_WIDTH, PAPER_WIDTH = 870, 500
BIG_WIDTH = 880
BIG_TOP = 92
BIG_MAX = 215           # le mot géant s'arrête au-dessus du logo
SIL_SCALE = .72
OUT_W, OUT_H = 1080, 1920
ARC_BASE_Y, ARC_HEIGHT = 520, 370
ARC_FIRST, ARC_LAST = 27, 95       # part de l'arc où se pose le premier et le dernier mot : la phrase se lit de gauche à droite

FX_CSS = f"""
@font-face {{ font-family: "Serif"; src: url("assets/fonts/georgiaz.ttf"); font-weight: 700; font-style: italic; }}
@font-face {{ font-family: "Mono"; src: url("assets/fonts/consolab.ttf"); font-weight: 700; }}
#grade {{ position: absolute; inset: 0; z-index: 3;
  background: radial-gradient(ellipse at 50% 42%, transparent 48%, rgba(18,9,2,.5) 100%),
              linear-gradient(180deg, transparent 58%, rgba(10,5,0,.42) 100%); }}
.stk {{ position: absolute; left: 60px; right: 150px; text-align: center; }}
.stk.paper {{ left: 70px; right: auto; width: {PAPER_WIDTH}px; text-align: left; color: #fff; }}
.stk.paper .vert {{ color: #C04074; }}
.stk .ln {{ display: block; margin: 0; text-wrap: balance; }}
.stk .w {{ display: inline-block; opacity: 0; animation: w-in .17s ease-out var(--a) forwards; }}
.stk .sm {{ font: 900 60px/1.14 "Black"; }}
.stk .md {{ font: 900 80px/1.12 "Black"; }}
.stk .xl {{ font: italic 700 var(--fs, 150px)/1.04 "Serif"; }}
.stk .vert {{ font: italic 700 var(--fs, 150px)/1.04 "Serif"; color: {GREEN}; }}
.stk.real {{ color: #fff; text-shadow: 0 2px 4px rgba(0,0,0,.55), 0 6px 26px rgba(0,0,0,.72); }}
.stk.real .key {{ color: var(--accent, {GOLD}); }}
@keyframes w-in {{ from {{ opacity: 0; filter: blur(7px); transform: translateY(12px); }} to {{ opacity: 1; filter: none; transform: none; }} }}
.big {{ position: absolute; left: 0; right: 0; text-align: center; font: italic 700 var(--fs)/1 "Serif"; color: var(--c);
  animation: big-in .22s ease-out both; text-shadow: 0 10px 50px rgba(0,0,0,.35); }}
@keyframes big-in {{ from {{ opacity: 0; transform: scale(1.1); filter: blur(10px); }} to {{ opacity: 1; transform: none; filter: none; }} }}
.inverted {{ mix-blend-mode: difference; }}
.arcw {{ position: absolute; left: 0; top: 0; font: 900 52px/1 "Black"; color: #fff; white-space: nowrap;
  text-shadow: 0 3px 16px rgba(0,0,0,.7); offset-rotate: auto; offset-anchor: 50% 50%; opacity: 0;
  animation: arc-go .5s cubic-bezier(.2,.7,.2,1) var(--a) forwards; }}
@keyframes arc-go {{ 0% {{ offset-distance: var(--from); opacity: 0; filter: blur(6px); }} 18% {{ opacity: 1; filter: none; }}
  100% {{ offset-distance: var(--to); opacity: 1; }} }}
.paperbg {{ position: absolute; inset: 0; background: var(--paper, {CREAM}); animation: paper-in .13s steps(1, end) both; }}
@keyframes paper-in {{ 0% {{ background: #000; }} 100% {{ background: var(--paper, {CREAM}); }} }}
.fullimg {{ position: absolute; left: 0; width: 1080px; height: auto; animation: img-push 4s linear both; transform-origin: 50% 60%; }}
@keyframes img-push {{ from {{ transform: scale(1); }} to {{ transform: scale(1.05); }} }}
.reveal {{ position: absolute; inset: 0; animation: reveal-in .75s cubic-bezier(.3,.7,.2,1) both; }}
@keyframes reveal-in {{ from {{ clip-path: inset(0 0 44% 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
.fadein {{ position: absolute; inset: 0; animation: fade-in .25s ease-out both; }}
@keyframes fade-in {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}
.credit2 {{ position: absolute; left: 90px; top: 492px; font: 700 30px/1.2 "UI"; color: #fff; text-shadow: 0 2px 8px rgba(0,0,0,.85); }}
.person {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; object-fit: cover; }}
.person.sil {{ filter: brightness(0); animation: sil-in .13s steps(1, end) both; transform-origin: 100% 100%; transform: scale(.72); }}
@keyframes sil-in {{ 0% {{ filter: brightness(0) invert(1); }} 100% {{ filter: brightness(0); }} }}
.person.pop {{ animation: pop-in .13s steps(1, end) both; }}
@keyframes pop-in {{ 0% {{ filter: brightness(0) invert(1); }} 100% {{ filter: none; }} }}
.draw {{ position: absolute; inset: 0; animation: draw-in var(--d) cubic-bezier(.3,.7,.2,1) both; }}
@keyframes draw-in {{ from {{ clip-path: inset(0 100% 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
.down {{ position: absolute; inset: 0; animation: down-in .8s cubic-bezier(.3,.7,.2,1) both; }}
@keyframes down-in {{ from {{ clip-path: inset(0 0 72% 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
.hud {{ position: absolute; left: 0; top: 0; width: var(--w); height: var(--h); margin: calc(var(--h) / -2) 0 0 calc(var(--w) / -2); }}
.hud i {{ position: absolute; width: {BRACKET}px; height: {BRACKET}px; border: 0 solid {GOLD}; filter: drop-shadow(0 0 5px rgba(0,0,0,.7)); }}
.hud i:nth-child(1) {{ left: 0; top: 0; border-width: 8px 0 0 8px; }}
.hud i:nth-child(2) {{ right: 0; top: 0; border-width: 8px 8px 0 0; }}
.hud i:nth-child(3) {{ left: 0; bottom: 0; border-width: 0 0 8px 8px; }}
.hud i:nth-child(4) {{ right: 0; bottom: 0; border-width: 0 8px 8px 0; }}
.hud.under b {{ top: auto; bottom: -62px; }}
.hud b {{ position: absolute; left: 0; top: -62px; font: 700 48px/1 "Mono"; color: {GOLD}; white-space: nowrap;
  text-shadow: 0 2px 8px rgba(0,0,0,.8); }}
"""


def layer(cid: str, start: float, end: float, track: int, z: int, body: str, cls: str = "layer") -> str:
    return (f'<div id="{cid}" class="clip {cls}" data-start="{start:.3f}" data-duration="{end - start:.3f}" data-track-index="{track}" '
            f'style="z-index:{z}">{body}</div>')


def stack(cid: str, lines: list, start: float, end: float, track: int, top: int, world: str, keywords: set, wide: bool = False) -> str:
    """`lines` : [(taille, [(mot, instant)])]. Chaque mot entre sur son instant."""
    out = []
    for size, words in lines:
        spans = []
        for text, at in words:
            key = " key" if "".join(c for c in text.lower() if c.isalpha()) in keywords else ""
            spans.append(f'<span class="w{key}" style="--a:{max(at - start, 0):.3f}s">{html.escape(text)}</span>')
        width = PAPER_WIDTH if world == "paper" and not wide else TEXT_WIDTH
        chars = sum(len(text) + 1 for text, _at in words)
        ratio = {"it": FINE_RATIO, "gros": CONDENSED_RATIO, "brut": CONDENSED_RATIO, "espace": SPREAD_RATIO}.get(size, SERIF_RATIO)
        fit = f' style="--fs:{int(max(min(170, width / (chars * ratio)), MIN_EMPHASIS_PX))}px"' if size in EMPHASIS_SIZES else ""
        out.append(f'<span class="ln {SIZE_CLASS.get(size, size)}"{fit}>{" ".join(spans)}</span>')
    blend = " inverted" if world == "paper" else ""
    return layer(cid, start, end, track, Z_TEXT, f'<div class="stk {world}{" wide" if wide else ""}" style="top:{top}px">{"".join(out)}</div>', f"layer{blend}")


def behind(cid: str, word: str, color: str, start: float, end: float, track: int, head: dict) -> str:
    size = int(min(BIG_WIDTH * .92 / max(H.serif_width(word), 1) * 100, BIG_MAX))
    body = f'<div class="big" style="top:{BIG_TOP}px;--fs:{size}px;--c:{COLORS.get(color, GOLD)}">{html.escape(word)}</div>'
    return layer(cid, start, end, track, Z_BEHIND, body)


def arc(cid: str, words: list, start: float, end: float, track: int, head: dict) -> str:
    """Les mots glissent sur une ellipse qui passe derrière la tête, puis se rangent les uns après les autres."""
    path = f"M 40 {ARC_BASE_Y} A 500 {ARC_HEIGHT} 0 0 1 1040 {ARC_BASE_Y}"
    total = sum(len(text) + 1 for text, _at in words)
    spans, done = [], 0
    for text, at in words:
        goal = ARC_FIRST + (ARC_LAST - ARC_FIRST) * (done + len(text) / 2) / total
        done += len(text) + 1
        spans.append(f'<span class="arcw" style="offset-path:path(\'{path}\');--a:{max(at - start, 0):.3f}s;--from:97%;--to:{goal:.1f}%">'
                     f'{html.escape(text)}</span>')
    return layer(cid, start, end, track, Z_BEHIND, "".join(spans))


def iceberg_svg() -> str:
    return ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
            '<rect x="0" y="1130" width="1080" height="790" fill="#1E2C33"/>'
            '<path d="M150 1130 L230 960 L300 1040 L350 900 L430 1060 L500 1130 Z" fill="#F6F1E6" stroke="#111" stroke-width="6"/>'
            '<path d="M60 1130 L540 1130 L760 1340 L690 1600 L470 1800 L240 1740 L80 1500 L0 1300 Z" fill="#5E7F8E"/>'
            '<rect x="0" y="1122" width="1080" height="14" fill="#F6B90F"/></svg>')


def screen_svg() -> str:
    return ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
            '<rect x="300" y="230" width="700" height="1400" rx="86" fill="none" stroke="#111" stroke-width="22"/>'
            '<rect x="540" y="270" width="220" height="34" rx="17" fill="#111"/></svg>')


def ribbon_svg(color: str, path: str, width: int = 58) -> str:
    return ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
            f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round"/></svg>')


def silhouette_head(head: dict) -> dict:
    """Position de la tête une fois la silhouette réduite vers le coin bas droit (voir `.person.sil`)."""
    return {**head, "x": OUT_W - (OUT_W - head["x"]) * SIL_SCALE, "y": OUT_H - (OUT_H - head["y"]) * SIL_SCALE}


def ribbon_pair(cid: str, start: float, end: float, track: int, head: dict, color: str = BROWN) -> list:
    """Un ruban qui passe derrière le sujet en haut et devant lui à hauteur de poitrine."""
    x, y = head["x"], head["y"]
    back = f"M -60 {y + 180:.0f} C {x - 420:.0f} {y - 420:.0f}, {x + 260:.0f} {y - 520:.0f}, {x + 420:.0f} {y - 120:.0f}"
    front = f"M {x + 420:.0f} {y - 120:.0f} C {x + 560:.0f} {y + 300:.0f}, {x - 240:.0f} {y + 300:.0f}, -80 {y + 560:.0f}"
    rear = f'<div class="draw" style="--d:.55s">{ribbon_svg(color, back)}</div>'
    near = f'<div class="draw" style="--d:.75s;transform:scaleX(-1);animation-delay:.25s">{ribbon_svg(color, front)}</div>'
    return [layer(f"{cid}b", start, end, track, Z_BEHIND, rear), layer(f"{cid}f", start, end, track + 1, Z_FRONT, near)]


def hud(cid: str, label: str, start: float, end: float, track: int, points: list, size: tuple, under: bool = False) -> tuple:
    """Cadre qui suit la zone au fil de `points` [(t, x, y)]. Renvoie le calque et ses images clés."""
    span = max(end - start, .01)
    steps = "".join(f"{(t - start) / span * 100:.2f}% {{ transform: translate({x:.1f}px, {y:.1f}px); }}\n" for t, x, y in points)
    name = f"{cid}-path"
    keyframes = f"@keyframes {name} {{\n{steps}}}\n"
    box = (f'<div class="hud{" under" if under else ""}" style="--w:{size[0]:.0f}px;--h:{size[1]:.0f}px;animation:{name} {span:.3f}s linear both">'
           f'<i></i><i></i><i></i><i></i><b>{html.escape(label)}</b></div>')
    return layer(cid, start, end, track, Z_FRONT, box), keyframes


def person(cid: str, src: str, start: float, end: float, track: int, cls: str) -> str:
    return (f'<video id="{cid}" class="clip person {cls}" src="{src}" muted playsinline data-start="{start:.3f}" '
            f'data-duration="{end - start:.3f}" data-media-start="0" data-track-index="{track}" data-volume="0" '
            f'style="z-index:{Z_PERSON}"></video>')
