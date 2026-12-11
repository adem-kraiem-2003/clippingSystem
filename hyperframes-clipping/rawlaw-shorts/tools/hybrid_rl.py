"""Effets du style mixte, Ref 2 greffée sur Ref 1 : mot chromé, puces et cartes en verre, panneau strié avec chemin lumineux, nuée de points, parking dessiné.
CSS seul : les animations SVG ne suivent pas la tête de lecture de cette version de HyperFrames."""
import html
import random

from PIL import ImageFont

CYAN = "#8BE6FF"
Z_PANEL, Z_DRAWING, Z_FRONT = 5, 10, 30
CHROME_LEFT, CHROME_RIGHT = 250, 1040      # à droite du logo, centré sur la tête de John en plein cadre
SERIF_FILE = "C:/Windows/Fonts/georgiaz.ttf"
WORD_FILL = .9         # marge pour la pente de l'italique et le reflet
CHROME_MAX = 260
CHROME_TOP_MIN = 160
HEAD_LEFT = 310      # le texte d'en-tête reste à droite de la colonne du logo (x de 90 à 280)
CHROME_WIDE_LEFT, CHROME_WIDE_RIGHT, ABOVE_LOGO_MAX = 70, 1010, 118
HEAD_TOP = .75
WORD_ABOVE = .7
LEAD_DOT_S = .3
WIPE_S = .42
OPENING_S = .1
SHORT_WORD_S = 1.0
CHAT_TOP, CHAT_STEP = 860, 172
EDGE_TRAVEL = (-324, 1404)                 # centre du trait, du coin bas gauche au coin haut droit
VIGNETTE_TOP = 640
PATH_START = (660, 470)
PATH_FIRST_Y, PATH_STEP, PATH_TAIL_Y = 640, 410, 300
PATH_X = (700, 430)
PATH_SAMPLES = 40
PATH_TAIL_S = .6
GRID_COLUMNS, GRID_ROWS = 20, 24
GRID_LEFT, GRID_TOP, GRID_STEP = 118, 430, 42
GRID_WAVE_S = .42
LOT_COLUMNS = 6
LOT_LEFT, LOT_SLOT = 150, 130
LOT_ROWS = (560, 880)
CAR_COLORS = ("#1E2C33", "#E5392F", "#F6B90F", "#111111", "#5E7F8E", "#8A5A2B")
CAR_ENTRY_S = 1.3
CAR_REST_Y = 700
CAR_LEAVE_LEAD_S = .5

HYBRID_CSS = f"""
@font-face {{ font-family: "Tall"; src: url("assets/fonts/impact.ttf"); }}
@font-face {{ font-family: "Fine"; src: url("assets/fonts/constani.ttf"); font-style: italic; }}
.stk .caps {{ font: 900 60px/1.14 "Black"; }}
.stk.real {{ isolation: isolate; }}
.stk.real::before {{ content: ""; position: absolute; z-index: -1; left: -70px; right: -70px; top: -86px; bottom: -86px; animation: fade-in .16s ease-out both;
  background: radial-gradient(ellipse 56% 56% at 50% 50%, rgba(8,10,12,.56), rgba(8,10,12,.3) 58%, transparent 100%); }}
.stk.real.seam::before {{ left: -60px; right: -150px; top: -44px; bottom: -44px; background: linear-gradient(180deg, transparent, rgba(8,10,12,.6) 28%, rgba(8,10,12,.6) 72%, transparent); }}
.arcw {{ font-size: 62px; }}
.hud b {{ font: 700 44px/1 "UI"; color: #fff; padding: 9px 16px; border-radius: 13px; background: rgba(14,18,22,.74); border: 1.5px solid rgba(255,255,255,.26); text-shadow: none; }}
.scene {{ position: absolute; inset: 0; animation: wipe-in {WIPE_S}s cubic-bezier(.65,0,.2,1) both, wipe-out {WIPE_S}s cubic-bezier(.65,0,.2,1) var(--out) forwards; }}
.scene.first {{ animation: wipe-out {WIPE_S}s cubic-bezier(.65,0,.2,1) var(--out) forwards; }}
.scene.keep {{ animation: wipe-in {WIPE_S}s cubic-bezier(.65,0,.2,1) both; }}
.scene .paperbg, .scene .ribbed {{ animation: none; }}
.person.sil.scene {{ animation: wipe-in {WIPE_S}s cubic-bezier(.65,0,.2,1) both, wipe-out {WIPE_S}s cubic-bezier(.65,0,.2,1) var(--out) forwards; }}
@keyframes wipe-in {{ from {{ clip-path: polygon(-60% 0, 0% 0, -60% 100%, -60% 100%); }} to {{ clip-path: polygon(-60% 0, 160% 0, 100% 100%, -60% 100%); }} }}
@keyframes wipe-out {{ from {{ clip-path: polygon(0% 0, 160% 0, 100% 100%, -60% 100%); }} to {{ clip-path: polygon(160% 0, 160% 0, 100% 100%, 100% 100%); }} }}
.edge {{ position: absolute; left: 0; top: -12%; width: 9px; height: 124%; background: linear-gradient(180deg, transparent, #fff 18%, #fff 82%, transparent);
  box-shadow: 0 0 34px 13px rgba(139,230,255,.7), 0 0 90px 30px rgba(255,255,255,.28); animation: edge-go {WIPE_S}s cubic-bezier(.65,0,.2,1) both; }}
@keyframes edge-go {{ from {{ transform: translateX({EDGE_TRAVEL[0]}px) rotate(18.65deg); }} to {{ transform: translateX({EDGE_TRAVEL[1]}px) rotate(18.65deg); }} }}
.chm.rouge b {{ background: linear-gradient(180deg, #fff1ee 8%, #ff8a7a 34%, #d8392d 52%, #ffb8ad 60%, #ee4a3c 90%); -webkit-background-clip: text; background-clip: text; }}
.chm.or b {{ background: linear-gradient(180deg, #fff4cc 8%, #f8cf55 34%, #96660f 52%, #ffe391 60%, #c48e20 90%); -webkit-background-clip: text; background-clip: text; }}
.draw-back {{ position: absolute; inset: 0; animation: draw-back var(--d) cubic-bezier(.3,.6,.3,1) var(--a) both; }}
@keyframes draw-back {{ from {{ clip-path: inset(0 0 0 100%); }} to {{ clip-path: inset(0 0 0 0); }} }}
.msg {{ position: absolute; max-width: 700px; padding: 14px 26px 18px; border-radius: 28px; color: #fff; background: rgba(14,18,22,.76); border: 1.5px solid rgba(255,255,255,.24);
  backdrop-filter: blur(14px); box-shadow: 0 12px 34px rgba(0,0,0,.45); animation: rise-in .22s ease-out var(--a) both; }}
.msg.right {{ background: rgba(20,62,76,.82); border-color: rgba(139,230,255,.5); }}
.msg small {{ display: block; font: 700 29px/1.2 "UI"; letter-spacing: .04em; text-transform: uppercase; color: {CYAN}; }}
.msg b {{ font: italic 700 56px/1.12 "Serif"; }}
.vcard {{ position: absolute; left: 56px; top: {VIGNETTE_TOP}px; width: 320px; height: 470px; border-radius: 30px; overflow: hidden; background: #EFE8DA;
  border: 2px solid rgba(255,255,255,.75); box-shadow: 0 18px 46px rgba(0,0,0,.5); transform: rotate(-3deg); animation: rise-in .24s ease-out both; }}
.vcard .trunk {{ position: absolute; left: 134px; top: -10px; width: 52px; height: 500px; background: #4A3526; border-radius: 14px; }}
.vcard .climber {{ position: absolute; left: 10px; top: 0; width: 300px; }}
.person.fillgreen {{ filter: brightness(0) invert(38%) sepia(48%) saturate(640%) hue-rotate(96deg) brightness(.95); transform-origin: 100% 100%; transform: scale(.72);
  animation: fill-up var(--d) ease-out var(--a) both; }}
@keyframes fill-up {{ from {{ clip-path: inset(100% 0 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
.stk .it {{ font: italic 700 var(--fs, 150px)/1.04 "Serif"; }}
.stk.paper.wide {{ width: 930px; }}
.stk.paper .caps {{ font-size: 60px; }}
.stk.head .caps {{ font-size: 48px; }}
.stk.head {{ left: {HEAD_LEFT}px; right: 60px; }}
.dim {{ position: absolute; inset: 0; animation: fade-in .18s ease-out both;
  background: linear-gradient(180deg, rgba(6,10,14,.86) 0%, rgba(6,10,14,.66) 42%, rgba(6,10,14,.38) 100%); }}
.sway {{ position: absolute; inset: 0; transform-origin: 540px 340px; animation: sway 3.2s ease-in-out both; }}
@keyframes sway {{ from {{ transform: rotate(-2.2deg); }} to {{ transform: rotate(2.2deg); }} }}
.crown {{ position: absolute; inset: 0; animation: crown-drop .34s cubic-bezier(.3,.8,.3,1) var(--a) both; }}
@keyframes crown-drop {{ from {{ opacity: 0; transform: translateY(-380px); }} to {{ opacity: 1; transform: none; }} }}
.chm {{ position: absolute; font: italic 700 var(--fs)/1.08 "Serif"; white-space: nowrap; text-align: center; transform-origin: 50% 0; animation: ch-out .35s ease-in var(--out) forwards; filter: drop-shadow(0 10px 34px rgba(0,0,0,.5)); }}
.chm.now b {{ animation-delay: -.24s; }}
.dim.now {{ animation-delay: -.18s; }}
.chm .mask {{ display: block; clip-path: inset(-4% -6% -4% -6%); }}
.chm b {{ display: block; font-weight: 400; color: transparent;
  background: linear-gradient(180deg, #fff 10%, #e4eaee 36%, #7d868e 52%, #f3f7f9 60%, #aeb7be 90%);
  -webkit-background-clip: text; background-clip: text; animation: ch-up .3s cubic-bezier(.2,.75,.2,1) both; }}
@keyframes ch-up {{ from {{ transform: translateY(104%); }} to {{ transform: none; }} }}
@keyframes ch-out {{ to {{ opacity: .32; }} }}
.streak {{ position: absolute; left: -9%; right: -9%; height: 6px; top: 26%; opacity: 0; filter: blur(1.4px) drop-shadow(0 0 12px {CYAN});
  background: linear-gradient(90deg, transparent, #c5f3ff 34%, #fff 50%, #c5f3ff 66%, transparent); animation: streak .8s ease-out .16s both; }}
@keyframes streak {{ 0% {{ opacity: 0; transform: scaleX(.2); top: 22%; }} 30% {{ opacity: 1; }} 100% {{ opacity: 0; transform: scaleX(1); top: 64%; }} }}
.glint {{ position: absolute; top: 40%; left: 12%; width: 120px; height: 120px; margin: -60px; opacity: 0;
  background: radial-gradient(closest-side, #fff, transparent) center / 100% 7% no-repeat, radial-gradient(closest-side, #fff, transparent) center / 7% 100% no-repeat;
  animation: glint 1.4s ease-in-out .35s both; }}
@keyframes glint {{ 0% {{ opacity: 0; left: 12%; }} 20% {{ opacity: 1; }} 80% {{ opacity: 1; }} 100% {{ opacity: 0; left: 86%; }} }}
.puce {{ position: absolute; display: flex; align-items: center; gap: 12px; padding: 13px 22px 13px 16px; border-radius: 20px; white-space: nowrap;
  font: 700 42px/1 "UI"; color: #fff; background: rgba(18,22,26,.7); border: 1.5px solid rgba(255,255,255,.26); backdrop-filter: blur(14px);
  box-shadow: 0 10px 30px rgba(0,0,0,.4); animation: rise-in .22s ease-out var(--a) both; }}
.puce svg {{ width: 36px; height: 36px; fill: none; stroke: {CYAN}; stroke-width: 2.4; stroke-linecap: round; stroke-linejoin: round; }}
@keyframes rise-in {{ from {{ opacity: 0; transform: translateY(18px); filter: blur(6px); }} to {{ opacity: 1; transform: none; filter: none; }} }}
.gcard {{ position: absolute; left: 90px; width: 760px; height: 290px; padding: 24px 30px; border-radius: 30px; overflow: hidden; color: #fff;
  background: linear-gradient(0deg, rgba(255,255,255,.05) 1px, transparent 1px) 0 0 / 100% 46px, linear-gradient(90deg, rgba(255,255,255,.05) 1px, transparent 1px) 0 0 / 46px 100%, rgba(14,18,22,.72);
  border: 1.5px solid rgba(255,255,255,.22); backdrop-filter: blur(16px); box-shadow: 0 16px 44px rgba(0,0,0,.5); animation: rise-in .25s ease-out var(--a) both; }}
.gcard .gt {{ display: block; font: 700 31px/1.2 "UI"; letter-spacing: .05em; text-transform: uppercase; opacity: .78; }}
.gcard .gv {{ display: block; position: relative; height: 74px; margin-top: 4px; font: 700 64px/1.14 "UI"; }}
.gcard .gv span {{ position: absolute; left: 0; top: 0; opacity: 0; animation: num-on var(--len) steps(1, end) var(--a); }}
.gcard .gv span.last {{ animation: num-last .01s steps(1, end) var(--a) forwards; }}
@keyframes num-on {{ from {{ opacity: 1; }} to {{ opacity: 1; }} }}
@keyframes num-last {{ to {{ opacity: 1; }} }}
.gplot {{ position: absolute; left: 30px; right: 30px; bottom: 22px; height: 130px; filter: drop-shadow(0 0 8px {CYAN}); }}
.gplot .line {{ position: absolute; inset: 0; animation: draw-in var(--d) cubic-bezier(.4,.1,.3,1) var(--a) both; }}
.gplot i {{ position: absolute; left: 0; top: 0; width: 24px; height: 24px; margin: -12px; border-radius: 50%; background: #fff; box-shadow: 0 0 22px 7px {CYAN};
  offset-rotate: 0deg; offset-anchor: 50% 50%; animation: tip var(--d) cubic-bezier(.4,.1,.3,1) var(--a) both; }}
@keyframes tip {{ from {{ offset-distance: 0%; }} to {{ offset-distance: 100%; }} }}
.ribbed {{ position: absolute; inset: 0; animation: fade-in .2s ease-out both, ribbed-out .16s ease-in var(--out) forwards;
  background: linear-gradient(118deg, transparent 49.85%, rgba(255,255,255,.55) 49.95%, rgba(255,255,255,.09) 50.05%, rgba(255,255,255,.05) 100%),
    radial-gradient(ellipse 58% 30% at 62% 74%, rgba(196,214,228,.26), transparent 72%),
    linear-gradient(180deg, rgba(0,0,0,.42), transparent 28%, transparent 72%, rgba(0,0,0,.5)),
    repeating-linear-gradient(90deg, #0f1215 0, #2a2f35 15px, #0d1013 30px); }}
@keyframes ribbed-out {{ to {{ opacity: 0; }} }}
.pathbox {{ position: absolute; inset: 0; filter: drop-shadow(0 0 7px {CYAN}); }}
.traveller {{ position: absolute; left: 0; top: 0; width: 26px; height: 26px; margin: -13px; border-radius: 50%; background: #fff; box-shadow: 0 0 26px 9px {CYAN};
  offset-rotate: 0deg; offset-anchor: 50% 50%; }}
.node {{ position: absolute; width: 46px; height: 46px; margin: -23px; border-radius: 50%; background: radial-gradient(circle at 42% 38%, #fff, {CYAN} 62%);
  box-shadow: 0 0 30px 9px rgba(139,230,255,.75); animation: node-in .24s ease-out var(--a) both; }}
@keyframes node-in {{ from {{ opacity: 0; transform: scale(.3); }} to {{ opacity: 1; transform: none; }} }}
.nlabel {{ position: absolute; width: 420px; white-space: nowrap; font: italic 700 80px/1.05 "Serif"; color: #fff; text-shadow: 0 0 22px rgba(139,230,255,.55), 0 4px 18px rgba(0,0,0,.7);
  animation: rise-in .28s ease-out var(--a) both; }}
.nlabel.left {{ text-align: right; }}
.pt {{ position: absolute; width: 17px; height: 17px; margin: -8px; border-radius: 50%; background: var(--c); box-shadow: 0 0 10px var(--c);
  animation: node-in .2s ease-out var(--a) both; }}
.car {{ position: absolute; width: 96px; height: 196px; border-radius: 26px; background: var(--c); box-shadow: 0 7px 0 rgba(0,0,0,.14); animation: car-in .2s ease-out var(--a) both; }}
.car::before {{ content: ""; position: absolute; left: 12px; right: 12px; top: 34px; height: 42px; border-radius: 12px 12px 5px 5px; background: rgba(255,255,255,.6); }}
.car::after {{ content: ""; position: absolute; left: 14px; right: 14px; bottom: 26px; height: 26px; border-radius: 5px 5px 10px 10px; background: rgba(255,255,255,.34); }}
@keyframes car-in {{ from {{ opacity: 0; transform: translateY(-34px) scale(.9); }} to {{ opacity: 1; transform: none; }} }}
.fig {{ position: absolute; width: 36px; height: 62px; animation: car-in .2s ease-out var(--a) both; }}
.fig::before {{ content: ""; position: absolute; left: 8px; top: 0; width: 20px; height: 20px; border-radius: 50%; background: #111; }}
.fig::after {{ content: ""; position: absolute; left: 2px; top: 23px; width: 32px; height: 39px; border-radius: 14px 14px 5px 5px; background: #111; }}
.drive {{ position: absolute; left: 492px; top: 0; }}
.drive .car {{ animation: none; }}
"""

ICONS = {
    "horloge": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "dossier": '<path d="M3 7a2 2 0 0 1 2-2h4l2 2h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z"/>',
    "calendrier": '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
    "etoile": '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.9-5.2-2.8-5.2 2.8 1-5.9L3.5 9.7l5.9-.8z"/>',
}


def layer(cid: str, start: float, end: float, track: int, z: int, body: str) -> str:
    return (f'<div id="{cid}" class="clip layer" data-start="{start:.3f}" data-duration="{end - start:.3f}" data-track-index="{track}" '
            f'style="z-index:{z}">{body}</div>')


def serif_width(word: str) -> float:
    """Largeur réelle du mot en Georgia gras italique à 100 px : une estimation par lettre laissait déborder MONEY et BORN."""
    return ImageFont.truetype(SERIF_FILE, 100).getlength(word)


def in_scene(block: str, span: float, first: bool = False, keep: bool = False) -> str:
    """Enveloppe un calque dans le balayage diagonal : tous les calques d'une scène entrent et sortent ensemble."""
    out = max(span - WIPE_S, .2)
    if block.startswith("<video"):
        return block.replace('class="clip person', 'class="scene clip person').replace('style="z-index', f'style="--out:{out:.3f}s;z-index')
    head, body = block.split(">", 1)
    kind = " first" if first else " keep" if keep else ""      # la première image du clip est déjà en place ; la dernière scène reste jusqu'à la fin
    return f'{head}><div class="scene{kind}" style="--out:{out:.3f}s">{body[:-len("</div>")]}</div></div>'


def wipe_edge(cid: str, at: float, track: int) -> str:
    """Le trait de lumière qui porte le balayage, au-dessus de la scène et sous le texte."""
    return layer(cid, max(at, 0), at + WIPE_S + .02, track, Z_FRONT + 5, '<i class="edge"></i>')


def twist(cid: str, start: float, end: float, track: int, head: dict, arrive_at: float) -> list:
    """Le chemin lumineux passe derrière la tête, revient devant lui, et se pose sur lui au mot « here »."""
    x, y = head["x"], head["y"]
    back = f"M -40 {y + 420:.0f} C {x - 520:.0f} {y + 120:.0f}, {x - 430:.0f} {y - 430:.0f}, {x:.0f} {y - 470:.0f} S {x + 470:.0f} {y - 260:.0f}, {x + 400:.0f} {y + 40:.0f}"
    front = f"M {x + 400:.0f} {y + 40:.0f} C {x + 340:.0f} {y + 330:.0f}, {x - 300:.0f} {y + 200:.0f}, {x - 380:.0f} {y + 420:.0f} S {x - 120:.0f} {y + 640:.0f}, {x - 10:.0f} {y + 560:.0f}"
    total = max(arrive_at - start, .6)
    half = total / 2

    def line(path: str) -> str:
        return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0"><path d="{path}" fill="none" stroke="{CYAN}" '
                'stroke-width="9" stroke-dasharray="22 15" stroke-linecap="round"/></svg>')

    rear = (f'<div class="pathbox"><div class="draw" style="--d:{half:.3f}s">{line(back)}</div></div>'
            f'<i class="traveller" style="offset-path:path(\'{back}\');--a:0s;--d:{half:.3f}s;animation:tip var(--d) linear var(--a) both"></i>')
    near = (f'<div class="pathbox"><div class="draw-back" style="--a:{half:.3f}s;--d:{half:.3f}s">{line(front)}</div></div>'
            f'<i class="traveller" style="offset-path:path(\'{front}\');--a:{half:.3f}s;--d:{half:.3f}s;animation:tip var(--d) linear var(--a) both"></i>'
            f'<i class="node" style="left:{x - 10:.0f}px;top:{y + 560:.0f}px;--a:{total:.3f}s"></i>')
    return [layer(f"{cid}b", start, end, track, Z_DRAWING, rear), layer(f"{cid}f", start, end, track + 1, Z_FRONT, near)]


def sloth_card(cid: str, start: float, end: float, track: int, down_at: float, up_at: float) -> tuple:
    """Vignette papier dans un cadre : le paresseux descend de l'arbre quand John le dit, puis remonte."""
    span = end - start
    down, up = max(down_at - start, .05) / span * 100, max(up_at - start, .1) / span * 100
    settle = min(down + 1.6 / span * 100, up - .1)
    climb = min(up + 1.2 / span * 100, 100)
    keyframes = (f"@keyframes {cid}-climb {{ 0% {{ transform: translateY(-30px); }} {down:.2f}% {{ transform: translateY(-30px); }} {settle:.2f}% {{ transform: translateY(170px); }} "
                 f"{up:.2f}% {{ transform: translateY(170px); }} {climb:.2f}% {{ transform: translateY(-30px); }} 100% {{ transform: translateY(-30px); }} }}\n")
    art = sloth_art().replace('width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0"', 'viewBox="120 300 840 860" width="300" height="307"')
    body = (f'<div class="vcard"><i class="trunk"></i><div class="climber" style="animation:{cid}-climb {span:.3f}s ease-in-out both">{art}</div></div>')
    return layer(cid, start, end, track, Z_FRONT, body), keyframes


def chat(cid: str, items: list, start: float, end: float, track: int) -> str:
    """Dialogue en bulles de verre : chaque réplique arrive sur son mot et les précédentes restent. `items` : [(qui, texte, côté, instant)]."""
    bubbles = []
    for k, (who, text, side, at) in enumerate(items):
        place = "left:70px" if side == "gauche" else "right:150px"
        kind = "" if side == "gauche" else " right"
        bubbles.append(f'<div class="msg{kind}" style="{place};top:{CHAT_TOP + k * CHAT_STEP}px;--a:{max(at - start, 0):.3f}s">'
                       f'<small>{html.escape(who)}</small><b>{html.escape(text)}</b></div>')
    return layer(cid, start, end, track, Z_FRONT, "".join(bubbles))


def chrome_word(cid: str, word: str, start: float, end: float, track: int, z: int, head, tint: str = "") -> str:
    """Mot en capitales chromées : il monte d'une ligne, un trait de lumière le balaie, une étoile le traverse, puis il s'éteint avant de partir."""
    if head is None:
        left, right, top, limit = 70, 1010, 640, 460
    else:
        left, right, limit = CHROME_LEFT, CHROME_RIGHT, CHROME_MAX
        wide = int(min((CHROME_WIDE_RIGHT - CHROME_WIDE_LEFT) * WORD_FILL / max(serif_width(word), 1) * 100, limit))
        if wide <= ABOVE_LOGO_MAX:       # un mot long reste assez bas pour passer au-dessus du logo : il peut prendre toute la largeur
            left, right = CHROME_WIDE_LEFT, CHROME_WIDE_RIGHT
    size = int(min((right - left) * WORD_FILL / max(serif_width(word), 1) * 100, limit))
    if head is not None:
        top = max(head["y"] - head["h"] * HEAD_TOP - size * WORD_ABOVE, CHROME_TOP_MIN)    # le haut de la tête mord le bas du mot, le mot reste lisible
    fade_at = max(end - start - .35, .6)
    opening = " now" if start < OPENING_S or end - start < SHORT_WORD_S else ""      # première image du clip ou mot bref : le mot est déjà là, il ne monte pas
    body = (f'<div class="chm {tint}{opening}" style="left:{left}px;width:{right - left}px;top:{top:.0f}px;--fs:{size}px;--out:{fade_at:.3f}s">'
            f'<span class="mask"><b>{html.escape(word)}</b></span><span class="streak"></span><span class="glint"></span></div>')
    return layer(cid, start, end, track, z, body)


def chips(cid: str, items: list, start: float, end: float, track: int) -> str:
    """`items` : [(libellé, x, y, instant, icône)]."""
    spans = "".join(f'<div class="puce" style="left:{x}px;top:{y}px;--a:{max(at - start, 0):.3f}s">'
                    f'<svg viewBox="0 0 24 24">{ICONS[icon]}</svg>{html.escape(label)}</div>' for label, x, y, at, icon in items)
    return layer(cid, start, end, track, Z_FRONT, spans)


def glass_card(cid: str, title: str, values: list, start: float, end: float, track: int, top: int, draw_s: float) -> str:
    """Carte en verre : un titre, une valeur qui peut défiler (`values` : [(texte, instant)]) et une courbe qui monte."""
    curve = "M 0 118 C 120 116, 170 96, 270 84 S 450 62, 700 8"
    numbers = []
    for k, (text, at) in enumerate(values):
        following = values[k + 1][1] if k + 1 < len(values) else None
        if following is None:
            numbers.append(f'<span class="last" style="--a:{max(at - start, 0):.3f}s">{html.escape(text)}</span>')
        else:
            numbers.append(f'<span style="--a:{max(at - start, 0):.3f}s;--len:{following - at:.3f}s">{html.escape(text)}</span>')
    plot = (f'<div class="gplot" style="--a:.2s;--d:{draw_s:.2f}s"><div class="line"><svg width="700" height="130" viewBox="0 0 700 130">'
            f'<path d="{curve}" fill="none" stroke="{CYAN}" stroke-width="5" stroke-linecap="round"/></svg></div>'
            f'<i style="offset-path:path(\'{curve}\')"></i></div>')
    body = f'<div class="gcard" style="top:{top}px;--a:0s"><span class="gt">{html.escape(title)}</span><span class="gv">{"".join(numbers)}</span>{plot}</div>'
    return layer(cid, start, end, track, Z_FRONT, body)


def ribbed(cid: str, start: float, end: float, track: int) -> str:
    return layer(cid, start, end, track, Z_PANEL, f'<div class="ribbed" style="--out:{max(end - start - .16, .2):.3f}s"></div>')


def lead_dot(cid: str, start: float, track: int) -> str:
    """Le point lumineux apparaît sur l'image réelle juste avant le panneau : c'est lui qui annonce le changement de monde."""
    dot = f'<i class="traveller" style="left:{PATH_START[0]}px;top:{PATH_START[1]}px;animation:node-in .16s ease-out both"></i>'
    return layer(cid, max(start - LEAD_DOT_S, 0), start + .1, track, Z_FRONT, dot)


def cubic(a: tuple, b: tuple, c: tuple, d: tuple, t: float) -> tuple:
    u = 1 - t
    return (u ** 3 * a[0] + 3 * u * u * t * b[0] + 3 * u * t * t * c[0] + t ** 3 * d[0],
            u ** 3 * a[1] + 3 * u * u * t * b[1] + 3 * u * t * t * c[1] + t ** 3 * d[1])


def s_curve(points: list) -> tuple:
    """Courbe en S par les `points`, tangentes verticales. Renvoie le tracé et la part de longueur parcourue à chaque point."""
    path, lengths = f"M {points[0][0]} {points[0][1]}", [0.0]
    for a, d in zip(points, points[1:]):
        lift = (d[1] - a[1]) * .5
        b, c = (a[0], a[1] + lift), (d[0], d[1] - lift)
        path += f" C {b[0]} {b[1]:.0f}, {c[0]} {c[1]:.0f}, {d[0]} {d[1]}"
        samples = [cubic(a, b, c, d, k / PATH_SAMPLES) for k in range(PATH_SAMPLES + 1)]
        lengths.append(lengths[-1] + sum(((q[0] - p[0]) ** 2 + (q[1] - p[1]) ** 2) ** .5 for p, q in zip(samples, samples[1:])))
    return path, [length / lengths[-1] * 100 for length in lengths]


def path_nodes(cid: str, nodes: list, start: float, end: float, track: int) -> tuple:
    """Chemin en pointillés lumineux qui descend de nœud en nœud, chacun arrivant sur son mot. `nodes` : [(libellé, instant)]."""
    span = end - start
    count = len(nodes)
    spots = [(PATH_X[k % 2], PATH_FIRST_Y + k * PATH_STEP) for k in range(count)]
    points = [PATH_START, *spots, (560, spots[-1][1] + PATH_TAIL_Y)]
    path, shares = s_curve(points)
    moments = [0.0, *[max(at - start, .02) for _label, at in nodes], min(nodes[-1][1] - start + PATH_TAIL_S, span)]
    moments = [m / span * 100 for m in moments]
    run = "".join(f"{m:.2f}% {{ offset-distance: {share:.2f}%; }}\n" for m, share in zip(moments, shares))
    reveal = "".join(f"{m:.2f}% {{ clip-path: inset(0 0 {100 - y / 19.2:.2f}% 0); }}\n" for m, (_x, y) in zip(moments, points))
    keyframes = (f"@keyframes {cid}-run {{\n{run}100% {{ offset-distance: 100%; }}\n}}\n"
                 f"@keyframes {cid}-show {{\n{reveal}100% {{ clip-path: inset(0 0 0 0); }}\n}}\n")
    line = (f'<div class="pathbox" style="animation:{cid}-show {span:.3f}s linear both"><svg width="1080" height="1920" viewBox="0 0 1080 1920">'
            f'<path d="{path}" fill="none" stroke="{CYAN}" stroke-width="6" stroke-dasharray="16 13" stroke-linecap="round"/></svg></div>')
    dot = f'<i class="traveller" style="offset-path:path(\'{path}\');animation:{cid}-run {span:.3f}s linear both"></i>'
    marks = []
    for (label, at), (x, y), k in zip(nodes, spots, range(count)):
        delay = max(at - start, 0)
        side = "left" if k % 2 == 0 else "right"
        place = f"right:{1080 - x + 44}px;width:auto" if side == "left" else f"left:{x + 44}px"      # ancré près du nœud : un libellé long ne passe jamais dessous
        marks.append(f'<i class="node" style="left:{x}px;top:{y}px;--a:{delay:.3f}s"></i>'
                     f'<span class="nlabel {side}" style="{place};top:{y - 54}px;--a:{delay:.3f}s">{html.escape(label)}</span>')
    return layer(cid, start, end, track, Z_DRAWING, line + dot + "".join(marks)), keyframes


def dot_grid(cid: str, waves: list, start: float, end: float, track: int) -> str:
    """Nuée de points qui se remplit par vagues, une vague par mot : on voit la masse grandir."""
    rng = random.Random(7)
    spots = [(c, r) for r in range(GRID_ROWS) for c in range(GRID_COLUMNS)]
    rng.shuffle(spots)
    colors = (CYAN, "#FFFFFF", "#F6B90F")
    share = len(spots) // len(waves)
    dots = []
    for k, (column, row) in enumerate(spots):
        wave = min(k // share, len(waves) - 1)
        at = waves[wave] - start + rng.random() * GRID_WAVE_S
        dots.append(f'<i class="pt" style="left:{GRID_LEFT + column * GRID_STEP}px;top:{GRID_TOP + row * GRID_STEP - (row % 2) * 6}px;'
                    f'--a:{at:.3f}s;--c:{colors[wave % len(colors)]}"></i>')
    return layer(cid, start, end, track, Z_DRAWING, "".join(dots))


def dim(cid: str, start: float, end: float, track: int, z: int) -> str:
    """Le fond s'assombrit derrière la personne détourée : le mot se lit même devant la fenêtre, et on retrouve la profondeur de la Ref 2."""
    return layer(cid, start, end, track, z, f'<div class="dim{" now" if start < OPENING_S else ""}"></div>')


def sloth_art() -> str:
    fur, face, dark = "#8A6B4F", "#E9D9BF", "#3A2A1E"
    return ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
            f'<path d="M 408 392 C 372 520, 392 640, 440 720" stroke="{fur}" stroke-width="92" fill="none" stroke-linecap="round"/>'
            f'<path d="M 668 344 C 706 500, 690 640, 640 720" stroke="{fur}" stroke-width="92" fill="none" stroke-linecap="round"/>'
            f'<path d="M 340 1000 C 230 860, 250 560, 312 400" stroke="{fur}" stroke-width="84" fill="none" stroke-linecap="round"/>'
            f'<path d="M 750 1000 C 912 860, 890 520, 806 318" stroke="{fur}" stroke-width="84" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="540" cy="860" rx="236" ry="270" fill="{fur}"/><ellipse cx="540" cy="640" rx="172" ry="156" fill="{fur}"/>'
            f'<ellipse cx="540" cy="656" rx="130" ry="108" fill="{face}"/>'
            f'<path d="M 436 662 q 46 -58 96 -14 q -34 52 -96 14 z" fill="{dark}"/><path d="M 644 662 q -46 -58 -96 -14 q 34 52 96 14 z" fill="{dark}"/>'
            f'<path d="M 462 654 q 22 16 44 0" stroke="{face}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<path d="M 574 654 q 22 16 44 0" stroke="{face}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="540" cy="694" rx="22" ry="15" fill="{dark}"/><path d="M 502 730 q 38 26 76 0" stroke="{dark}" stroke-width="8" fill="none" stroke-linecap="round"/></svg>')


def sloth(cid: str, start: float, end: float, track: int) -> str:
    leaves = "".join(f'<path d="{d}" fill="#2F7D55"/>' for d in ("M 860 262 q 96 -96 190 -30 q -74 96 -190 30 z", "M 640 306 q 70 -110 170 -66 q -56 104 -170 66 z", "M 300 372 q 70 -110 170 -66 q -56 104 -170 66 z"))
    art = sloth_art()
    branch = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
              f'<path d="M 262 402 C 440 372, 700 318, 1120 232" stroke="#4A3526" stroke-width="58" fill="none" stroke-linecap="round"/>{leaves}</svg>')
    return layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein"><div class="sway">{art}</div>{branch}</div>')


def lion(cid: str, start: float, end: float, track: int, king_at: float) -> str:
    """Lionceau : la couronne tombe sur le mot « king »."""
    mane = "".join(f'<circle cx="{540 + 236 * x:.0f}" cy="{680 + 236 * y:.0f}" r="84" fill="#B5651D"/>' for x, y in
                   ((1, 0), (.87, .5), (.5, .87), (0, 1), (-.5, .87), (-.87, .5), (-1, 0), (-.87, -.5), (-.5, -.87), (0, -1), (.5, -.87), (.87, -.5)))
    art = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
           f'<circle cx="540" cy="650" r="430" fill="#F6B90F" opacity=".3"/>{mane}<circle cx="540" cy="680" r="250" fill="#B5651D"/>'
           '<circle cx="384" cy="512" r="62" fill="#E8A64B"/><circle cx="696" cy="512" r="62" fill="#E8A64B"/>'
           '<circle cx="384" cy="512" r="32" fill="#B5651D"/><circle cx="696" cy="512" r="32" fill="#B5651D"/>'
           '<circle cx="540" cy="680" r="182" fill="#F2B45A"/><ellipse cx="540" cy="756" rx="96" ry="72" fill="#FBE6C2"/>'
           '<circle cx="468" cy="648" r="22" fill="#111"/><circle cx="612" cy="648" r="22" fill="#111"/><circle cx="476" cy="640" r="7" fill="#fff"/><circle cx="620" cy="640" r="7" fill="#fff"/>'
           '<path d="M 508 716 h 64 l -32 36 z" fill="#5B3A22"/><path d="M 540 752 v 20 M 498 776 q 42 36 42 -4 q 0 40 42 4" stroke="#5B3A22" stroke-width="8" fill="none" stroke-linecap="round"/></svg>')
    crown = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
             '<path d="M 424 476 L 412 320 L 488 398 L 540 286 L 592 398 L 668 320 L 656 476 Z" fill="#F6B90F" stroke="#111" stroke-width="8" stroke-linejoin="round"/>'
             '<circle cx="540" cy="436" r="17" fill="#E5392F"/><circle cx="470" cy="442" r="11" fill="#fff"/><circle cx="610" cy="442" r="11" fill="#fff"/></svg>')
    return layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{art}</div><div class="crown" style="--a:{max(king_at - start, 0):.3f}s">{crown}</div>')


def lot_svg(lit: bool) -> str:
    glow = "#F6B90F" if lit else "#3B4248"
    lines = "".join(f'<path d="M {LOT_LEFT + k * LOT_SLOT} {row - 14} v 226" stroke="#111" stroke-width="7"/>' for row in LOT_ROWS for k in range(LOT_COLUMNS + 1))
    windows = "".join(f'<rect x="{x}" y="330" width="86" height="74" rx="6" fill="{glow}"/>' for x in (330, 438, 646, 754))
    return ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
            '<rect x="290" y="250" width="590" height="190" rx="10" fill="#1E2C33"/>'
            '<rect x="262" y="226" width="646" height="44" rx="8" fill="#111"/>'
            f'{windows}<rect x="546" y="330" width="78" height="110" rx="6" fill="#EFE8DA"/>{lines}</svg>')


def parking_full(cid: str, start: float, end: float, track: int, full_at: float, line_at: float) -> str:
    """Les voitures remplissent chaque place jusqu'au mot « full », puis la file d'attente se forme devant la porte."""
    rng = random.Random(3)
    slots = [(LOT_LEFT + k * LOT_SLOT + 17, row) for row in LOT_ROWS for k in range(LOT_COLUMNS)]
    rng.shuffle(slots)
    first = max(full_at - CAR_ENTRY_S - start, .1)
    pace = (full_at - start - first) / len(slots)
    cars = "".join(f'<i class="car" style="left:{x}px;top:{y}px;--c:{CAR_COLORS[k % len(CAR_COLORS)]};--a:{first + k * pace:.3f}s"></i>' for k, (x, y) in enumerate(slots))
    queue = "".join(f'<i class="fig" style="left:{640 + k * 46}px;top:466px;--a:{line_at - start + k * .09:.3f}s"></i>' for k in range(7))
    return layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{lot_svg(True)}</div>{cars}{queue}')


def parking_empty(cid: str, start: float, end: float, track: int, into_at: float, out_at: float) -> tuple:
    """Parking vide, fenêtres éteintes : une seule voiture entre, s'arrête, et repart sur « you pull out »."""
    span = end - start
    arrive = min(into_at - start + 1.0, span - .6)
    leave = min(max(out_at - start - CAR_LEAVE_LEAD_S, arrive + .1), span - .4)
    points = [(0, 1960), (max(into_at - start, .05), 1960), (arrive, CAR_REST_Y), (leave, CAR_REST_Y), (min(leave + .55, span), 1960), (span, 1960)]
    steps = "".join(f"{t / span * 100:.2f}% {{ transform: translateY({y}px); }}\n" for t, y in points)
    keyframes = f"@keyframes {cid}-drive {{\n{steps}}}\n"
    car = f'<div class="drive" style="animation:{cid}-drive {span:.3f}s ease-in-out both"><i class="car" style="--c:#F6B90F"></i></div>'
    return layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{lot_svg(False)}</div>{car}'), keyframes
