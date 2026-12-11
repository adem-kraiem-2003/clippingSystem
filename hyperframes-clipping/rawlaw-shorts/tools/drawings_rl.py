"""Scènes dessinées par code pour le style mixte : chemins qui se séparent, église et semaine, terrain de basket, foudre, voleur.
Chaque scène renvoie (calques, images clés). `at(mot)` donne l'instant d'un mot, `every(mot)` celui de toutes ses occurrences."""
import html
import math
import random

from hybrid_rl import CYAN, Z_DRAWING, layer

GOLD, NAVY = "#F6B90F", "#1E2C33"
TREE_ROOT = (540, 1400)
TREE_DEPTH = 6
TREE_LENGTH = 225
WAVE_S = .55
COURT_LEFT, COURT_RIGHT, COURT_TOP, COURT_BOTTOM = 140, 940, 330, 1250
HOOP = (540, 392)
PASS_FROM, PASS_TO = (300, 1190), (640, 470)
THIEF_FROM, THIEF_TAKE, THIEF_TO = 1120, 330, -560
WEEK_LEFT, WEEK_STEP, WEEK_TOP, WEEK_BOX = 140, 116, 1040, 100
WEDNESDAY = 3
WEEK_ZOOM, ZOOM_S = 1.7, .4

SVG = '<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'

DRAW_CSS = f"""
.grow {{ position: absolute; inset: 0; animation: grow-up var(--d) cubic-bezier(.3,.7,.2,1) var(--a) both; }}
@keyframes grow-up {{ from {{ clip-path: inset(100% 0 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
.appear {{ position: absolute; inset: 0; animation: fade-in .18s ease-out var(--a) both; }}
.ball {{ position: absolute; left: -24px; top: -24px; width: 48px; height: 48px; border-radius: 50%; background: radial-gradient(circle at 38% 34%, #FFC27A, #E8741E 70%);
  box-shadow: 0 0 26px 8px rgba(255,160,70,.75); }}
.ring {{ position: absolute; left: {HOOP[0] - 60}px; top: {HOOP[1] - 60}px; width: 120px; height: 120px; border-radius: 50%; border: 8px solid {GOLD};
  animation: ring-out .5s ease-out var(--a) both; }}
@keyframes ring-out {{ from {{ opacity: 0; transform: scale(.3); }} 20% {{ opacity: 1; }} to {{ opacity: 0; transform: scale(3); }} }}
.flash {{ position: absolute; inset: 0; background: #fff; opacity: 0; animation: flash-out .26s ease-out var(--a) forwards; }}
@keyframes flash-out {{ from {{ opacity: .95; }} to {{ opacity: 0; }} }}
.bye {{ position: absolute; inset: 0; animation: bye .01s steps(1, end) var(--a) forwards; }}
@keyframes bye {{ to {{ opacity: 0; }} }}
.walker {{ position: absolute; left: 0; top: 0; }}
.bob {{ animation: bob .34s ease-in-out 40 alternate; }}
@keyframes bob {{ from {{ transform: translateY(0); }} to {{ transform: translateY(-16px); }} }}
"""


def tree_segments(rng: random.Random, x: float, y: float, angle: float, length: float, depth: int, trail: tuple) -> list:
    """Segments d'un arbre de chemins : (x1, y1, x2, y2, suite de virages depuis la racine)."""
    end_x, end_y = x + length * math.cos(angle), y - length * math.sin(angle)
    found = [(x, y, end_x, end_y, trail)]
    if depth == 0:
        return found
    spread = rng.uniform(.34, .6)
    for side, turn in ((0, spread), (1, -spread)):
        found += tree_segments(rng, end_x, end_y, angle + turn, length * rng.uniform(.72, .84), depth - 1, (*trail, side))
    return found


def curve(segment: tuple) -> str:
    x1, y1, x2, y2, _trail = segment
    return f"M {x1:.0f} {y1:.0f} Q {x1:.0f} {(y1 + y2) / 2:.0f} {x2:.0f} {y2:.0f}"


def branches(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Chaque « 1,000 » fait pousser sa part de chemins, puis un seul s'allume en or sur « one »."""
    segments = tree_segments(random.Random(11), *TREE_ROOT, math.pi / 2, TREE_LENGTH, TREE_DEPTH, ())
    left = [s for s in segments if s[2] < TREE_ROOT[0]]
    right = [s for s in segments if s[2] >= TREE_ROOT[0]]
    tips = [s for s in segments if len(s[4]) == TREE_DEPTH]
    loops = "".join(f'<path d="M {s[2]:.0f} {s[3]:.0f} a 24 24 0 1 1 46 0" fill="none" stroke="{CYAN}" stroke-width="4"/>' for s in tips[::2])
    route = (1, 0, 0, 1, 0, 1)
    golden = [s for s in segments if s[4] == route[:len(s[4])]]

    def strokes(group: list) -> str:
        return "".join(f'<path d="{curve(s)}" fill="none" stroke="{CYAN}" stroke-width="4" stroke-dasharray="11 9" stroke-linecap="round"/>' for s in group)

    def wave(content: str, at_time: float, span: float = WAVE_S) -> str:
        return f'<div class="grow" style="--a:{max(at_time - start, 0):.3f}s;--d:{span:.2f}s">{SVG}{content}</svg></div>'

    gold = "".join(f'<path d="{curve(s)}" fill="none" stroke="{GOLD}" stroke-width="11" stroke-linecap="round"/>' for s in golden)
    body = (wave(strokes(left), at("left")) + wave(strokes(right), at("right")) + wave(loops, at("uturns"))
            + f'<div style="position:absolute;inset:0;filter:drop-shadow(0 0 12px {GOLD})">{wave(gold, at("one"), .8)}</div>')
    return [layer(cid, start, end, track, Z_DRAWING, body)], ""


def church_week(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Une petite église, et la semaine dont une seule case s'allume au mot « Wednesday »."""
    boxes = "".join(f'<rect x="{WEEK_LEFT + k * WEEK_STEP}" y="{WEEK_TOP}" width="{WEEK_BOX}" height="{WEEK_BOX}" rx="18" fill="#D9CFBC"/>' for k in range(7))
    lit = (f'{SVG}<rect x="{WEEK_LEFT + WEDNESDAY * WEEK_STEP}" y="{WEEK_TOP}" width="{WEEK_BOX}" height="{WEEK_BOX}" rx="18" fill="{GOLD}" stroke="#111" stroke-width="6"/></svg>')
    art = (f'{SVG}<circle cx="760" cy="520" r="210" fill="{GOLD}" opacity=".28"/>'
           f'<rect x="372" y="560" width="336" height="400" fill="{NAVY}"/><path d="M 350 566 L 540 400 L 730 566 Z" fill="#111"/>'
           f'<rect x="512" y="286" width="56" height="130" fill="#111"/><path d="M 540 196 v 96 M 508 232 h 64" stroke="{GOLD}" stroke-width="14" stroke-linecap="round"/>'
           f'<path d="M 488 960 v -120 a 52 52 0 0 1 104 0 v 120 z" fill="#EFE8DA"/><circle cx="540" cy="650" r="44" fill="{GOLD}"/>'
           f'<rect x="410" y="700" width="50" height="96" rx="24" fill="{GOLD}"/><rect x="620" y="700" width="50" height="96" rx="24" fill="{GOLD}"/>'
           f'<rect x="120" y="958" width="840" height="10" rx="5" fill="#111"/>{boxes}</svg>')
    wednesday, span = at("wednesday") - start, end - start
    box_x, box_y = WEEK_LEFT + WEDNESDAY * WEEK_STEP + WEEK_BOX / 2, WEEK_TOP + WEEK_BOX / 2
    keyframes = (f"@keyframes {cid}-zoom {{ 0% {{ transform: scale(1); }} {wednesday / span * 100:.2f}% {{ transform: scale(1); }} "
                 f"{min((wednesday + ZOOM_S) / span * 100, 100):.2f}% {{ transform: scale({WEEK_ZOOM}); }} 100% {{ transform: scale({WEEK_ZOOM}); }} }}" + chr(10))
    body = (f'<div style="position:absolute;inset:0;transform-origin:{box_x}px {box_y}px;animation:{cid}-zoom {span:.3f}s cubic-bezier(.5,0,.2,1) both">'
            f'<div class="fadein">{art}</div><div class="appear" style="--a:{max(wednesday - .05, 0):.3f}s">{lit}</div></div>')
    return [layer(cid, start, end, track, Z_DRAWING, body)], keyframes


def court_lines() -> str:
    width, height = COURT_RIGHT - COURT_LEFT, COURT_BOTTOM - COURT_TOP
    middle = (COURT_TOP + COURT_BOTTOM) / 2
    return (f'{SVG}<g fill="none" stroke="{CYAN}" stroke-width="5" opacity=".62"><rect x="{COURT_LEFT}" y="{COURT_TOP}" width="{width}" height="{height}" rx="8"/>'
            f'<path d="M {COURT_LEFT} {middle} H {COURT_RIGHT}"/><circle cx="540" cy="{middle}" r="96"/>'
            f'<rect x="400" y="{COURT_TOP}" width="280" height="190"/><rect x="400" y="{COURT_BOTTOM - 190}" width="280" height="190"/>'
            f'<path d="M 230 {COURT_TOP} v 90 a 310 300 0 0 0 620 0 v -90"/><path d="M 230 {COURT_BOTTOM} v -90 a 310 300 0 0 1 620 0 v 90"/>'
            f'<circle cx="{HOOP[0]}" cy="{HOOP[1]}" r="22"/><circle cx="{HOOP[0]}" cy="{COURT_BOTTOM - 62}" r="22"/></g></svg>')


def court(cid: str, start: float, end: float, track: int, marks: list, ring_at: float) -> tuple:
    """Terrain vu de dessus : le ballon suit `marks` [(instant, x, y)], un cercle part du panier quand il y entre."""
    span = end - start
    first = (0.0, *marks[0][1:])
    last = (span, *marks[-1][1:])
    steps = [first, *[(t - start, x, y) for t, x, y in marks], last]
    frames = "".join(f"{min(max(t / span * 100, 0), 100):.2f}% {{ transform: translate({x}px, {y}px); }}\n" for t, x, y in steps)
    keyframes = f"@keyframes {cid}-ball {{\n{frames}}}\n"
    trail_d = "M " + " L ".join(f"{x} {y}" for _t, x, y in marks)
    trail = (f'<div class="grow" style="--a:{max(marks[0][0] - start, 0):.3f}s;--d:{max(marks[-1][0] - marks[0][0], .2):.3f}s">'
             f'{SVG}<path d="{trail_d}" fill="none" stroke="{GOLD}" stroke-width="6" stroke-dasharray="18 13" stroke-linecap="round"/></svg></div>')
    ball = f'<div class="walker" style="animation:{cid}-ball {span:.3f}s ease-in-out both"><i class="ball"></i></div>'
    ring = f'<i class="ring" style="--a:{max(ring_at - start, 0):.3f}s"></i>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{court_lines()}</div>{trail}{ball}{ring}')], keyframes


def court_long(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    shot = at("buzzer")
    return court(cid, start, end, track, [(at("threw"), *PASS_FROM), (at("hit"), *PASS_TO), (shot, *HOOP)], shot)


def court_boom(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    first, second, third = every("boom")[:3]
    marks = [(first - .1, *PASS_FROM), (first + .22, *PASS_TO), (second + .2, 610, 520), (third + .22, *HOOP)]
    return court(cid, start, end, track, marks, third + .22)


def lightning(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un seul éclair, sur le mot, et un flash de quelques images."""
    strike = at("lightning") - start
    cloud = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#3C4854"/>' for x, y, rx, ry in ((400, 470, 190, 96), (610, 440, 220, 118), (780, 490, 150, 84)))
    bolt = (f'{SVG}<path d="M 600 520 L 470 860 L 590 860 L 450 1230 L 730 780 L 600 780 L 700 520 Z" fill="#FFF3C4" stroke="{GOLD}" stroke-width="7" stroke-linejoin="round"/></svg>')
    person = f'{SVG}{cloud}<circle cx="452" cy="1198" r="15" fill="#E8EDF1"/><rect x="438" y="1216" width="28" height="50" rx="12" fill="#E8EDF1"/></svg>'
    body = (f'<div class="fadein">{person}</div><div class="appear" style="--a:{strike:.3f}s;filter:drop-shadow(0 0 26px {GOLD})">{bolt}</div>'
            f'<i class="flash" style="--a:{strike:.3f}s"></i>')
    return [layer(cid, start, end, track, Z_DRAWING, body)], ""


def thief(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le voleur traverse la page, prend le cœur sur « thief » et repart avec."""
    span = end - start
    take = max(at("thief") - start, .1)
    keyframes = (f"@keyframes {cid}-walk {{ 0% {{ transform: translateX({THIEF_FROM}px); }} {take / span * 100:.2f}% {{ transform: translateX({THIEF_TAKE}px); }} "
                 f"100% {{ transform: translateX({THIEF_TO}px); }} }}\n")
    heart = 'M 540 870 C 300 700, 330 500, 460 500 C 510 500, 535 535, 540 560 C 545 535, 570 500, 620 500 C 750 500, 780 700, 540 870 Z'
    alone = f'<div class="bye" style="--a:{take:.3f}s">{SVG}<path d="{heart}" fill="{GOLD}" stroke="#111" stroke-width="8"/></svg></div>'
    figure = ('<svg width="520" height="860" viewBox="0 0 520 860">'
              '<circle cx="250" cy="170" r="84" fill="#111"/><path d="M 160 120 Q 250 40 340 120 L 372 136 L 150 136 Z" fill="#111"/><rect x="172" y="146" width="156" height="42" rx="20" fill="#EFE8DA"/>'
              '<circle cx="214" cy="167" r="11" fill="#111"/><circle cx="286" cy="167" r="11" fill="#111"/>'
              '<path d="M 170 270 Q 250 230 330 270 L 356 560 L 144 560 Z" fill="#111"/>'
              '<path d="M 190 556 L 130 800 M 310 556 L 380 800" stroke="#111" stroke-width="56" stroke-linecap="round"/>'
              '<path d="M 330 300 L 440 240" stroke="#111" stroke-width="44" stroke-linecap="round"/></svg>')
    sack = (f'<svg width="300" height="300" viewBox="0 0 300 300" style="position:absolute;left:330px;top:30px"><path d="M 150 262 C 40 180, 60 80, 118 80 C 138 80, 148 96, 150 106 C 152 96, 162 80, 182 80 C 240 80, 260 180, 150 262 Z" fill="{GOLD}" stroke="#111" stroke-width="7"/></svg>')
    carried = f'<div class="appear" style="--a:{take:.3f}s">{sack}</div>'
    walker = f'<div class="walker" style="top:470px;animation:{cid}-walk {span:.3f}s linear both"><div class="bob" style="position:relative">{figure}{carried}</div></div>'
    return [layer(cid, start, end, track, Z_DRAWING, f'{alone}{walker}')], keyframes


SCENES = {"branches": branches, "eglise": church_week, "terrain_passe": court_long, "terrain_boom": court_boom, "foudre": lightning, "voleur": thief}
SOUND_WORDS = {"branches": (("detail", "left"), ("detail", "right"), ("detail", "uturns"), ("noeud", "one")), "eglise": (("detail", "wednesday"),),
               "terrain_passe": (("detail", "hit"), ("mot", "buzzer")), "terrain_boom": (("mot", "boom"),), "foudre": (("mot", "lightning"),), "voleur": (("detail", "thief"),)}
BIG_WORDS = {"eglise": "wednesday"}


BANK_RING = "M 540 1200 A 400 420 0 0 0 540 360 A 400 420 0 0 0 540 1200 Z"
TELLER = (940, 780)
JAR_LEFT, JAR_TOP, JAR_WIDTH, JAR_HEIGHT = 330, 420, 420, 640
CANDY_COLORS = ("#E5392F", GOLD, "#2F6FB5", "#2FA866", "#E8741E")
ANT_COUNT = 110
CUBE_LEFT, CUBE_RIGHT, CUBE_Y, CUBE_SIZE = 280, 800, 720, 300
PLATE = (540, 800, 340)

DRAW_CSS += f"""
.car.lap {{ left: 0; top: 0; width: 78px; height: 150px; offset-rotate: auto 90deg; offset-anchor: 50% 50%; }}
.coin {{ position: absolute; width: 84px; height: 84px; margin: -42px; border-radius: 50%; background: radial-gradient(circle at 40% 36%, #FFE48F, {GOLD} 62%, #B9830C);
  border: 5px solid #111; animation: node-in .2s ease-out var(--a) both; }}
.candy {{ position: absolute; width: 54px; height: 54px; margin: -27px; border-radius: 50%; background: var(--c); box-shadow: inset -6px -7px 0 rgba(0,0,0,.2);
  animation: node-in .16s ease-out var(--a) both; }}
.ant {{ position: absolute; width: 24px; height: 14px; margin: -7px -12px; border-radius: 50%; background: #111; animation: node-in .12s ease-out var(--a) both; }}
.bar {{ position: absolute; bottom: 780px; width: 104px; height: var(--h); border-radius: 12px 12px 0 0; background: linear-gradient(180deg, {CYAN}, #2F6FB5);
  transform-origin: 50% 100%; animation: bar-up .22s ease-out var(--a) both; }}
@keyframes bar-up {{ from {{ transform: scaleY(0); }} to {{ transform: none; }} }}
.ripple {{ position: absolute; width: 90px; height: 90px; margin: -45px; border-radius: 50%; border: 6px solid {CYAN}; animation: ring-out .42s ease-out var(--a) both; }}
.browser {{ position: absolute; left: 130px; top: 470px; width: 820px; height: 670px; border-radius: 34px; background: rgba(14,18,22,.72); border: 1.5px solid rgba(255,255,255,.26);
  box-shadow: 0 18px 50px rgba(0,0,0,.5); }}
"""


def coin_html(x: float, y: float, delay: float, start: float) -> str:
    """Pièce posée en (x, y) après `delay` secondes de scène. noto_rl remplace cette fonction par l'animation ouverte."""
    return f'<i class="coin" style="left:{x}px;top:{y}px;--a:{delay:.3f}s"></i>'


def bank_art() -> str:
    columns = "".join(f'<rect x="{x}" y="640" width="30" height="280" rx="6" fill="#EFE8DA"/>' for x in (390, 470, 580, 660))
    return (f'{SVG}<path d="{BANK_RING}" fill="none" stroke="#D9CFBC" stroke-width="136"/><path d="{BANK_RING}" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="26 22"/>'
            f'<rect x="350" y="620" width="380" height="320" rx="8" fill="{NAVY}"/><path d="M 330 626 L 540 500 L 750 626 Z" fill="#111"/>{columns}'
            f'<rect x="790" y="720" width="58" height="120" rx="10" fill="#111"/><rect x="800" y="744" width="38" height="70" rx="6" fill="{GOLD}"/></svg>')


def bank_deposit(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """La voiture arrive au guichet sur « teller » et la pièce passe de la voiture au guichet sur « put »."""
    span = end - start
    stop = max(at("teller") - start, .1) / span * 100
    put = max(at("put") - start, .1)
    keyframes = f"@keyframes {cid}-go {{ 0% {{ offset-distance: 0%; }} {stop:.2f}% {{ offset-distance: 25%; }} 100% {{ offset-distance: 25%; }} }}" + chr(10)
    car = f'<i class="car lap" style="offset-path:path(\'{BANK_RING}\');--c:{GOLD};animation:{cid}-go {span:.3f}s ease-out both"></i>'
    coin = coin_html(860, 780, put, start)
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{bank_art()}</div>{car}{coin}')], keyframes


def bank_loop(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """La voiture tourne de plus en plus vite, et chaque tour ajoute une pièce."""
    span = end - start
    laps = 4
    keyframes = f"@keyframes {cid}-laps {{ from {{ offset-distance: 25%; }} to {{ offset-distance: {laps * 100 + 25}%; }} }}" + chr(10)
    car = f'<i class="car lap" style="offset-path:path(\'{BANK_RING}\');--c:{GOLD};animation:{cid}-laps {span:.3f}s cubic-bezier(.5,0,.8,.6) both"></i>'
    coins = "".join(coin_html(420 + k * 80, 790, span * ((k + 1) / (laps + 1)) ** .6, start) for k in range(laps))
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{bank_art()}</div>{coins}{car}')], keyframes


def donuts(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Traces de pneus et voiture qui tourne sur elle-même, au mot « donuts »."""
    span = end - start
    word = max(at("donuts") - start, .1)
    rings = "".join(f'<div class="appear" style="--a:{.25 + k * max(word - .25, .4) / 4:.3f}s">{SVG}<circle cx="540" cy="680" r="{r}" fill="none" stroke="#2B2B2B" stroke-width="20" stroke-dasharray="70 18" opacity=".8"/></svg></div>'
                    for k, r in enumerate((150, 210, 270, 330)))
    keyframes = f"@keyframes {cid}-spin {{ from {{ transform: translate(492px, 582px) rotate(0deg); }} to {{ transform: translate(492px, 582px) rotate(1440deg); }} }}" + chr(10)
    car = f'<i class="car" style="left:0;top:0;--c:{GOLD};animation:{cid}-spin {span:.3f}s ease-in both"></i>'
    return [layer(cid, start, end, track, Z_DRAWING, f'{rings}{car}')], keyframes


def clicks(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Chaque « click » pose une onde et monte une barre : le résultat se mesure sous nos yeux."""
    times = every("click")[:5]
    span = end - start
    spots = [(250 + k * 130, 1060 - k * 90) for k in range(len(times))]
    frames = "".join(f"{max(t - start, 0) / span * 100:.2f}% {{ transform: translate({x}px, {y}px); }}" + chr(10) for t, (x, y) in zip(times, spots))
    keyframes = f"@keyframes {cid}-cursor {{ 0% {{ transform: translate(760px, 1000px); }}" + chr(10) + frames + f"100% {{ transform: translate({spots[-1][0]}px, {spots[-1][1]}px); }} }}" + chr(10)
    bars = "".join(f'<i class="bar" style="left:{198 + k * 130}px;--h:{120 + k * 88}px;--a:{max(t - start, 0):.3f}s"></i>' for k, t in enumerate(times))
    ripples = "".join(f'<i class="ripple" style="left:{x}px;top:{y}px;--a:{max(t - start, 0):.3f}s"></i>' for t, (x, y) in zip(times, spots))
    cursor = (f'<div class="walker" style="animation:{cid}-cursor {span:.3f}s ease-in-out both"><svg width="70" height="92" viewBox="0 0 70 92"><path d="M 6 4 L 6 74 L 24 58 L 38 88 L 52 82 L 38 52 L 62 52 Z" fill="#fff" stroke="#111" stroke-width="5"/></svg></div>')
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein"><div class="browser"></div></div>{bars}{ripples}{cursor}')], keyframes


def jar_art() -> str:
    x, y, w, h = JAR_LEFT, JAR_TOP, JAR_WIDTH, JAR_HEIGHT
    return f'{SVG}<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="56" fill="#fff" fill-opacity=".5" stroke="{NAVY}" stroke-width="12"/><rect x="{x + 30}" y="{y + 50}" width="26" height="{h - 130}" rx="13" fill="#fff"/></svg>'


def lid_art() -> str:
    return f'{SVG}<rect x="{JAR_LEFT + 30}" y="{JAR_TOP - 70}" width="{JAR_WIDTH - 60}" height="84" rx="16" fill="{NAVY}"/></svg>'


def jar_full(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Une pièce, puis le bocal se remplit au mot « jar » : ce qu'on paie, on le voit."""
    rng = random.Random(5)
    fill_at = max(at("jar") - start - .1, .1)
    spots = [(JAR_LEFT + 70 + c * 62 + (r % 2) * 28, JAR_TOP + JAR_HEIGHT - 60 - r * 56) for r in range(10) for c in range(5)]
    candies = "".join(f'<i class="candy" style="left:{x}px;top:{y}px;--c:{CANDY_COLORS[rng.randrange(5)]};--a:{fill_at + k * .012:.3f}s"></i>' for k, (x, y) in enumerate(spots))
    coin = coin_html(170, 980, max(at("dollar") - start, .1), start)
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{jar_art()}{lid_art()}</div>{candies}{coin}')], ""


def jar_blocked(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le même bocal se couvre de noir au mot « blocked »."""
    x, y, w, h = JAR_LEFT, JAR_TOP, JAR_WIDTH, JAR_HEIGHT
    cover = f'<div class="grow" style="--a:{max(at("blocked") - start - .1, .05):.3f}s;--d:.4s">{SVG}<rect x="{x - 6}" y="{y - 6}" width="{w + 12}" height="{h + 12}" rx="60" fill="#111"/></svg></div>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{jar_art()}{lid_art()}</div>{cover}')], ""


def jar_empty(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """On ouvre sur « open » : le couvercle part et le bocal est vide."""
    span = end - start
    opened = max(at("open") - start, .1) / span * 100
    keyframes = (f"@keyframes {cid}-lid {{ 0% {{ transform: none; }} {opened:.2f}% {{ transform: none; }} {min(opened + 14, 100):.2f}% {{ transform: translate(250px, -210px) rotate(24deg); }} "
                 f"100% {{ transform: translate(250px, -210px) rotate(24deg); }} }}" + chr(10))
    lid = f'<div style="position:absolute;inset:0;transform-origin:540px 390px;animation:{cid}-lid {span:.3f}s ease-out both">{lid_art()}</div>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{jar_art()}</div>{lid}')], keyframes


def cube(x: int, y: int, size: int) -> str:
    half = size / 2
    top = f"M {x} {y - half} L {x + size * .86} {y} L {x} {y + half} L {x - size * .86} {y} Z"
    left = f"M {x - size * .86} {y} L {x} {y + half} L {x} {y + half + size} L {x - size * .86} {y + size} Z"
    right = f"M {x + size * .86} {y} L {x} {y + half} L {x} {y + half + size} L {x + size * .86} {y + size} Z"
    return (f'<path d="{left}" fill="#D8D0BF" stroke="#111" stroke-width="6"/><path d="{right}" fill="#BFB6A3" stroke="#111" stroke-width="6"/>'
            f'<path d="{top}" fill="#fff" stroke="#111" stroke-width="6"/>')


def sugar_cubes(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Deux cubes : la foule d'un côté, presque personne de l'autre."""
    rng = random.Random(9)
    size = CUBE_SIZE * .72
    begin = max(at("one") - start, .1)
    ants = []
    for k in range(ANT_COUNT):
        x = CUBE_LEFT + rng.uniform(-1, 1) * size * .8
        y = CUBE_Y + rng.uniform(-.45, 1.3) * size
        ants.append(f'<i class="ant" style="left:{x:.0f}px;top:{y:.0f}px;--a:{begin + k * .03:.3f}s"></i>')
    alone = "".join(f'<i class="ant" style="left:{x}px;top:{y}px;--a:.5s"></i>' for x, y in ((775, 700), (830, 735)))
    art = f'{SVG}{cube(CUBE_LEFT, CUBE_Y, size)}{cube(CUBE_RIGHT, CUBE_Y, size)}</svg>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{art}</div>{"".join(ants)}{alone}')], ""


def sugar_alone(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le cube tranquille, en grand, avec seulement deux fourmis dessus."""
    span = end - start
    keyframes = f"@keyframes {cid}-ant {{ from {{ transform: translate(-90px, 20px); }} to {{ transform: translate(90px, -30px); }} }}" + chr(10)

    def ant(x: int, y: int) -> str:
        legs = "".join(f'<path d="M {x + dx} {y} l {side * 26} {28}" stroke="#111" stroke-width="7" stroke-linecap="round"/>' for dx in (-26, 0, 26) for side in (-1, 1))
        return f'{legs}<ellipse cx="{x - 40}" cy="{y}" rx="26" ry="20" fill="#111"/><ellipse cx="{x}" cy="{y}" rx="24" ry="17" fill="#111"/><ellipse cx="{x + 46}" cy="{y}" rx="34" ry="23" fill="#111"/>'

    art = f'{SVG}{cube(540, 620, 340)}</svg>'
    bugs = f'<div style="position:absolute;inset:0;animation:{cid}-ant {span:.3f}s linear both">{SVG}{ant(470, 600)}{ant(640, 650)}</svg></div>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{art}</div>{bugs}')], keyframes


def sector(index: int, color: str) -> str:
    x, y, r = PLATE
    a, b = math.radians(-90 + index * 120), math.radians(30 + index * 120)
    return f'<path d="M {x} {y} L {x + r * math.cos(a):.0f} {y + r * math.sin(a):.0f} A {r} {r} 0 0 1 {x + r * math.cos(b):.0f} {y + r * math.sin(b):.0f} Z" fill="{color}" stroke="#0E1216" stroke-width="10"/>'


def plate(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """L'assiette se compose d'une part par média, puis tout tourne sur « mix »."""
    x, y, r = PLATE
    span = end - start
    parts = (("radio", "Radio", GOLD, 0), ("television", "Television", CYAN, 1), ("social", "Social", "#EFE8DA", 2))
    slices = ""
    for word, label, color, k in parts:
        angle = math.radians(-30 + k * 120)
        tx, ty = x + r * .58 * math.cos(angle), y + r * .58 * math.sin(angle)
        text = f'<text x="{tx:.0f}" y="{ty + 22:.0f}" text-anchor="middle" font-family="Serif" font-style="italic" font-weight="700" font-size="64" fill="#111">{label}</text>'
        slices += f'<div class="appear" style="--a:{max(at(word) - start, .05):.3f}s">{SVG}{sector(k, color)}{text}</svg></div>'
    mix = max(at("mix") - start, .1) / span * 100
    keyframes = f"@keyframes {cid}-mix {{ 0% {{ transform: rotate(0); }} {mix:.2f}% {{ transform: rotate(0); }} 100% {{ transform: rotate(360deg); }} }}" + chr(10)
    rim = f'{SVG}<circle cx="{x}" cy="{y}" r="{r + 34}" fill="none" stroke="#fff" stroke-width="10" opacity=".85"/></svg>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{rim}</div><div style="position:absolute;inset:0;transform-origin:{x}px {y}px;animation:{cid}-mix {span:.3f}s ease-in-out both">{slices}</div>')], keyframes


SCENES.update({"banque_depot": bank_deposit, "banque_boucle": bank_loop, "donuts": donuts, "clics": clicks, "bocal": jar_full, "bocal_bloque": jar_blocked, "bocal_vide": jar_empty,
               "sucres": sugar_cubes, "sucre_seul": sugar_alone, "assiette": plate})
SOUND_WORDS.update({"banque_depot": (("detail", "teller"), ("detail", "put")), "banque_boucle": (("detail", "circle"),), "donuts": (("mot", "donuts"),), "clics": (("detail", "click"),),
                    "bocal": (("detail", "jar"), ("detail", "dollar")), "bocal_bloque": (("mot", "blocked"),), "bocal_vide": (("detail", "open"), ("mot", "no")),
                    "sucres": (("detail", "ants"),), "sucre_seul": (("detail", "only"),), "assiette": (("noeud", "radio"), ("noeud", "television"), ("noeud", "social"))})


CLIP_TOP, CLIP_STEP, CLIP_ROWS = 480, 96, 7
NAME_WIDTHS = (330, 270, 300, 240, 320, 280, 250)
NO_ROWS, YES_ROWS = (0, 1, 3, 4, 5), (2, 6)
GRAY_S = .5
BOOK = (120, 450, 840, 730)
SEARCH_RESULTS_Y, SEARCH_RESULTS_STEP = 830, 200
NETWORK_HUB, NETWORK_COUNT, NETWORK_STEP_S = (540, 780), 15, .11
BEAM_PIVOT, BEAM_HALF, BEAM_TILT = (540, 640), 330, 12
PAN_DROP = 200

DRAW_CSS += """
.sweep { position: absolute; inset: 0; animation: draw-in var(--d) ease-out var(--a) both; }
.stamp { position: absolute; inset: 0; animation: stamp .24s cubic-bezier(.3,1.6,.5,1) var(--a) both; }
@keyframes stamp { from { opacity: 0; transform: scale(2.4); } to { opacity: 1; transform: none; } }
.grade { position: absolute; top: 470px; width: 260px; height: 330px; border-radius: 38px; display: flex; align-items: center; justify-content: center;
  font: italic 700 240px/1 "Serif"; color: #111; box-shadow: 0 16px 44px rgba(0,0,0,.5); animation: rise-in .22s ease-out var(--a) both; }
.grade.a { left: 150px; background: linear-gradient(160deg, #FFE48F, #F6B90F 55%, #B9830C); }
.grade.b { left: 410px; background: #EFE8DA; }
.grade.c { left: 670px; background: #8E979E; }
.grade.out { animation: rise-in .22s ease-out var(--a) both, grade-out .55s ease-in var(--x) forwards; }
@keyframes grade-out { to { transform: translate(520px, 780px) rotate(38deg); opacity: 0; } }
.halo { position: absolute; left: 130px; top: 450px; width: 300px; height: 370px; border-radius: 52px; border: 9px solid #F6B90F; animation: halo .6s ease-out var(--a) both; }
@keyframes halo { from { opacity: 1; transform: scale(.94); } to { opacity: 0; transform: scale(1.25); } }
.typed span { opacity: 0; animation: type-in .01s steps(1, end) var(--a) forwards; }
@keyframes type-in { to { opacity: 1; } }
.query { position: absolute; left: 270px; top: 548px; width: 620px; font: 700 54px/1.24 "UI"; color: #1B2127; }
.result { position: absolute; left: 110px; width: 860px; height: 170px; border-radius: 30px; background: rgba(255,255,255,.1); border: 1.5px solid rgba(255,255,255,.28);
  animation: rise-in .26s ease-out var(--a) both; }
.weight { position: absolute; width: 170px; height: 120px; margin-left: -85px; border-radius: 26px; display: flex; align-items: center; justify-content: center;
  font: italic 700 58px/1 "Serif"; box-shadow: 0 10px 28px rgba(0,0,0,.45); animation: weight-in .3s cubic-bezier(.3,1.5,.5,1) var(--a) both; }
@keyframes weight-in { from { opacity: 0; transform: translateY(-200px); } to { opacity: 1; transform: none; } }
"""


def row_y(k: int) -> int:
    return CLIP_TOP + k * CLIP_STEP


def clip_art() -> str:
    slots = "".join(f'<circle cx="760" cy="{row_y(k) + 40}" r="34" fill="none" stroke="#CFC6B3" stroke-width="5"/>' for k in range(CLIP_ROWS))
    return (f'{SVG}<rect x="190" y="330" width="700" height="900" rx="42" fill="#C9BFAA" stroke="#111" stroke-width="8"/>'
            f'<rect x="230" y="420" width="620" height="770" rx="14" fill="#fff"/><rect x="400" y="292" width="280" height="96" rx="22" fill="#111"/>'
            f'<rect x="450" y="262" width="180" height="60" rx="26" fill="#444"/>{slots}</svg>')


def names_static() -> str:
    bars = "".join(f'<rect x="270" y="{row_y(k) + 22}" width="{NAME_WIDTHS[k]}" height="36" rx="18" fill="#B7B0A0"/>' for k in range(CLIP_ROWS))
    return f"{SVG}{bars}</svg>"


def name_bar(k: int, when: float, start: float, span: float = .26) -> str:
    return (f'<div class="sweep" style="--a:{max(when - start, 0):.3f}s;--d:{span:.2f}s">{SVG}<rect x="270" y="{row_y(k) + 22}" '
            f'width="{NAME_WIDTHS[k]}" height="36" rx="18" fill="#B7B0A0"/></svg></div>')


def mark(kind: str, k: int, when: float, start: float) -> str:
    cx, cy = 760, row_y(k) + 40
    path = (f'<path d="M {cx - 20} {cy + 2} l 15 18 l 31 -36" fill="none" stroke="#2FA866" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>' if kind == "yes"
            else f'<path d="M {cx - 17} {cy - 17} l 34 34 M {cx + 17} {cy - 17} l -34 34" fill="none" stroke="#E5392F" stroke-width="12" stroke-linecap="round"/>')
    return f'<div class="stamp" style="--a:{max(when - start, 0):.3f}s;transform-origin:{cx}px {cy}px">{SVG}{path}</svg></div>'


def list_names(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """La liste se remplit de noms, ligne après ligne, pendant que John demande d'en faire une."""
    listed, front = at("list"), at("desk")
    pace = max(front - listed, 1.4) / CLIP_ROWS
    bars = "".join(name_bar(k, listed + .1 + k * pace, start) for k in range(CLIP_ROWS))
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{clip_art()}</div>{bars}')], ""


def list_marks(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un oui sur la première ligne au mot « yes », un non sur la deuxième au mot « no »."""
    body = f'<div class="fadein">{clip_art()}{names_static()}</div>{mark("yes", 0, at("yes"), start)}{mark("no", 1, at("no"), start)}'
    return [layer(cid, start, end, track, Z_DRAWING, body)], ""


def list_result(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Beaucoup de non et peu de oui, puis la liste passe en noir et blanc au mot « black »."""
    nos, yeses, black = at("no's"), at("yes's"), at("black")
    marks = "".join(mark("no", k, nos + i * .14, start) for i, k in enumerate(NO_ROWS)) + "".join(mark("yes", k, yeses + i * .18, start) for i, k in enumerate(YES_ROWS))
    keyframes = f"@keyframes {cid}-gray {{ from {{ filter: grayscale(0); }} to {{ filter: grayscale(1) contrast(1.15); }} }}" + chr(10)
    body = (f'<div style="position:absolute;inset:0;animation:{cid}-gray {GRAY_S}s ease-in-out {max(black - start, 0):.3f}s both">'
            f'<div class="fadein">{clip_art()}{names_static()}</div>{marks}</div>')
    return [layer(cid, start, end, track, Z_DRAWING, body)], keyframes


def grade_cards(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Trois cartes A, B, C arrivent chacune sur sa lettre."""
    times = (("a", every("a")[0]), ("b", at("b")), ("c", at("c")))
    cards = "".join(f'<div class="grade {key}" style="--a:{max(when - start, 0):.3f}s">{key.upper()}</div>' for key, when in times)
    return [layer(cid, start, end, track, Z_DRAWING, cards)], ""


def grade_choice(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le C part, le A reste : un halo et un cadenas doré sur le A au mot « never »."""
    gone, kept = max(at("c's") - start, 0), max(at("never") - start, 0)
    cards = (f'<div class="grade a" style="--a:0s">A</div><div class="grade b" style="--a:0s">B</div>'
             f'<div class="grade c out" style="--a:0s;--x:{gone:.3f}s">C</div><i class="halo" style="--a:{kept:.3f}s"></i>')
    lock = (f'<div class="stamp" style="--a:{kept:.3f}s;transform-origin:280px 880px">{SVG}<rect x="230" y="850" width="100" height="80" rx="14" fill="{GOLD}" stroke="#111" stroke-width="6"/>'
            f'<path d="M 252 850 v -26 a 28 28 0 0 1 56 0 v 26" fill="none" stroke="{GOLD}" stroke-width="12" stroke-linecap="round"/></svg></div>')
    return [layer(cid, start, end, track, Z_DRAWING, cards + lock)], ""


def book(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un livre ouvert, sans titre : un surligneur doré balaie une ligne de « important » à « this »."""
    x, y, w, h = BOOK
    rng = random.Random(4)
    lines = "".join(f'<rect x="{page + 20}" y="{y + 90 + k * 52}" width="{rng.randint(250, 340)}" height="14" rx="7" fill="#C9C0AD"/>' for page in (150, 550) for k in range(11))
    art = (f'{SVG}<rect x="{x - 30}" y="{y - 30}" width="{w + 60}" height="{h + 60}" rx="40" fill="#2A3138"/><rect x="150" y="{y}" width="380" height="{h - 60}" rx="10" fill="#F4EEE0"/>'
           f'<rect x="550" y="{y}" width="380" height="{h - 60}" rx="10" fill="#F4EEE0"/><rect x="525" y="{y}" width="30" height="{h - 60}" fill="#D8CFBA"/>{lines}'
           f'<path d="M 760 {y - 30} v 150 l 26 -30 l 26 30 v -150 z" fill="#E5392F"/></svg>')
    begin, stop = at("important") - start, at("this") - start
    marker = (f'<div class="sweep" style="--a:{max(begin, 0):.3f}s;--d:{max(stop - begin + .25, .6):.2f}s">{SVG}'
              f'<rect x="566" y="{y + 90 + 4 * 52 - 10}" width="350" height="34" rx="9" fill="{GOLD}" opacity=".8"/></svg></div>')
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{art}</div>{marker}')], ""


def search_box(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Une barre de recherche où la phrase se tape mot à mot, puis trois résultats : aucune marque, seulement ce qu'il dit."""
    typed = "".join(f'<span style="--a:{max(w["start"] - start, 0):.3f}s">{html.escape(w["text"])} </span>' for w in at.main)
    last = at.main[-1]["start"] - start
    bar = (f'{SVG}<rect x="110" y="500" width="860" height="260" rx="62" fill="#fff" fill-opacity=".96"/><circle cx="200" cy="630" r="34" fill="none" stroke="#2B3238" stroke-width="9"/>'
           f'<path d="M 224 654 L 254 684" stroke="#2B3238" stroke-width="10" stroke-linecap="round"/></svg>')
    results = ""
    for k, size in enumerate((360, 300, 420)):
        top = SEARCH_RESULTS_Y + k * SEARCH_RESULTS_STEP
        when = max(last + .55 + k * .2, 0)
        bars = (f'{SVG}<rect x="150" y="{top + 34}" width="{size}" height="26" rx="13" fill="{CYAN}" opacity=".9"/><rect x="150" y="{top + 82}" width="680" height="16" rx="8" fill="#fff" opacity=".35"/>'
                f'<rect x="150" y="{top + 114}" width="540" height="16" rx="8" fill="#fff" opacity=".25"/></svg>')
        results += f'<div class="result" style="top:{top}px;--a:{when:.3f}s"></div><div class="appear" style="--a:{when + .08:.3f}s">{bars}</div>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{bar}</div><div class="query typed">{typed}</div>{results}')], ""


def network(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un siège au centre et des points qui s'allument de proche en proche à travers le pays, au mot « nationwide »."""
    rng = random.Random(21)
    hub, points = NETWORK_HUB, []
    for _try in range(4000):
        if len(points) == NETWORK_COUNT:
            break
        x, y = rng.uniform(170, 910), rng.uniform(500, 1080)
        if math.hypot(x - hub[0], y - hub[1]) >= 150 and all(math.hypot(x - px, y - py) >= 130 for px, py in points):
            points.append((x, y))
    points.sort(key=lambda p: math.hypot(p[0] - hub[0], p[1] - hub[1]))
    begin = max(at("nationwide") - start, .05)
    nodes, edges = "", ""
    for i, (x, y) in enumerate(points):
        when = begin + i * NETWORK_STEP_S
        older = [hub, *points[:i]]
        near = sorted(older, key=lambda p: math.hypot(p[0] - x, p[1] - y))[:2 if i >= 3 else 1]
        for px, py in near:
            edges += (f'<div class="appear" style="--a:{when:.3f}s">{SVG}<path d="M {px:.0f} {py:.0f} L {x:.0f} {y:.0f}" stroke="{CYAN}" stroke-width="5" stroke-dasharray="14 11" '
                      f'stroke-linecap="round" opacity=".85"/></svg></div>')
        nodes += f'<i class="node" style="left:{x:.0f}px;top:{y:.0f}px;--a:{when:.3f}s"></i>'
    core = f'<div class="stamp" style="--a:0s;transform-origin:{hub[0]}px {hub[1]}px">{SVG}<circle cx="{hub[0]}" cy="{hub[1]}" r="46" fill="{GOLD}" stroke="#fff" stroke-width="9"/></svg></div>'
    return [layer(cid, start, end, track, Z_DRAWING, f'{edges}{core}{nodes}')], ""


DRAW_CSS += """
.runner { position: absolute; width: 52px; height: 98px; }
.runner::before { content: ""; position: absolute; left: 9px; top: 0; width: 34px; height: 34px; border-radius: 50%; background: #EFE8DA; }
.runner::after { content: ""; position: absolute; left: 0; top: 37px; width: 52px; height: 61px; border-radius: 22px 22px 9px 9px; background: #EFE8DA; }
.under { position: absolute; width: 420px; text-align: center; font: italic 700 54px/1.1 "Serif"; color: #fff; text-shadow: 0 4px 16px rgba(0,0,0,.7);
  animation: rise-in .25s ease-out var(--a) both; }
.block { position: absolute; border-radius: 18px; box-shadow: 0 8px 22px rgba(0,0,0,.45); animation: weight-in .3s cubic-bezier(.3,1.5,.5,1) var(--a) both; }
"""
FISH_X = 746
WATER_TOP = 1040
RUNNERS, RUNNER_S, RUNNER_STEP_S = 8, 1.3, .08
ROW_PEAK = (540, 560)
INGOT = "M 250 880 L 350 600 L 730 600 L 830 880 Z"
YOUTH_STEPS = (5, 4, 4, -3)


SCENES.update({"liste_noms": list_names, "liste_marques": list_marks, "liste_bilan": list_result, "notes_debut": grade_cards, "notes_choix": grade_choice,
               "livre": book, "recherche": search_box, "reseau": network})
SOUND_WORDS.update({"liste_noms": (("detail", "list"), ("detail", "desk")), "liste_marques": (("noeud", "yes"), ("noeud", "no")),
                    "liste_bilan": (("mot", "no's"), ("noeud", "yes's"), ("detail", "black")), "notes_debut": (("detail", "b"), ("detail", "c")),
                    "notes_choix": (("mot", "c's"), ("noeud", "never")), "livre": (("detail", "important"), ("mot", "this")),
                    "recherche": (("detail", "what"), ("noeud", "firm")), "reseau": (("noeud", "nationwide"),), "balance": (("mot", "risks"), ("noeud", "luck"))})
BIG_WORDS.update({"liste_bilan": "black", "notes_choix": "c's", "balance": "luck"})



def pct(start: float, span: float, moment: float) -> str:
    return f"{min(max((moment - start) / span * 100, 0), 100):.2f}%"


def scale_frames(cid: str, start: float, span: float, steps: list) -> str:
    """Images clés de la balance. `steps` : [(instant, angle)] ; un angle négatif fait descendre la gauche."""
    reach = BEAM_HALF * math.pi / 180

    def frames(name: str, transform) -> str:
        body = " ".join(f"{pct(start, span, moment)} {{ transform: {transform(angle)}; }}" for moment, angle in steps)
        return (f"@keyframes {cid}-{name} {{ 0% {{ transform: {transform(0)}; }} {body} 100% {{ transform: {transform(steps[-1][1])}; }} }}" + chr(10))

    return (frames("beam", lambda a: f"rotate({a}deg)") + frames("left", lambda a: f"translateY({round(-a * reach)}px)")
            + frames("right", lambda a: f"translateY({round(a * reach)}px)"))


def scale_frame(cid: str, span: float) -> str:
    """Socle, pivot et fléau de la balance ; le fléau suit les images clés `<cid>-beam`."""
    px, py = BEAM_PIVOT
    base = (f'{SVG}<rect x="{px - 17}" y="{py}" width="34" height="560" rx="12" fill="#D9CFBC"/>'
            f'<path d="M {px - 150} 1200 L {px + 150} 1200 L {px + 110} 1160 L {px - 110} 1160 Z" fill="#D9CFBC"/></svg>')
    beam = (f'<div style="position:absolute;inset:0;transform-origin:{px}px {py}px;animation:{cid}-beam {span:.3f}s ease-in-out both">{SVG}'
            f'<rect x="{px - BEAM_HALF - 20}" y="{py - 13}" width="{BEAM_HALF * 2 + 40}" height="26" rx="13" fill="#EFE8DA"/></svg></div>'
            f'{SVG}<circle cx="{px}" cy="{py}" r="28" fill="{GOLD}" stroke="#111" stroke-width="7"/></svg>')
    return f'<div class="fadein">{base}</div>{beam}'


def scale_pan(cid: str, side: str, cx: float, span: float, inner: str) -> str:
    """Un plateau suspendu à son bout de fléau, avec ce qu'il porte."""
    top = BEAM_PIVOT[1]
    cord = f'<path d="M {cx} {top} L {cx - 110} {top + PAN_DROP} M {cx} {top} L {cx + 110} {top + PAN_DROP}" stroke="#D9CFBC" stroke-width="6"/>'
    dish = f'<path d="M {cx - 130} {top + PAN_DROP} h 260 a 130 60 0 0 1 -260 0 z" fill="#EFE8DA" stroke="#111" stroke-width="6"/>'
    return f'<div class="pan" style="animation:{cid}-{side} {span:.3f}s ease-in-out both">{SVG}{cord}{dish}</svg>{inner}</div>'


def balance(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le risque pèse à gauche et la balance penche, puis la chance arrive à droite et la remet à niveau."""
    span, px = end - start, BEAM_PIVOT[0]
    risk, luck = max(at("risks"), start + .05), max(at("luck"), start + .1)
    keyframes = scale_frames(cid, start, span, [(risk, 0), (risk + .4, -BEAM_TILT), (luck, -BEAM_TILT), (luck + .4, 0)])
    top = BEAM_PIVOT[1] + PAN_DROP - 118
    left = f'<div class="weight" style="left:{px - BEAM_HALF:.0f}px;top:{top}px;background:#E5392F;color:#fff;--a:{risk - start:.3f}s">risk</div>'
    right = f'<div class="weight" style="left:{px + BEAM_HALF:.0f}px;top:{top}px;background:{GOLD};color:#111;--a:{luck - start:.3f}s">luck</div>'
    body = scale_frame(cid, span) + scale_pan(cid, "left", px - BEAM_HALF, span, left) + scale_pan(cid, "right", px + BEAM_HALF, span, right)
    return [layer(cid, start, end, track, Z_DRAWING, body)], keyframes


def scale_youth(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """La jeunesse, l'innovation et l'énergie s'empilent à droite : la balance penche de leur côté, l'ancienneté à gauche ne la rattrape pas."""
    span, px = end - start, BEAM_PIVOT[0]
    right_words = [(word, label, color) for word, label, color in (("youth", "youth", GOLD), ("innovation", "innovation", "#EFE8DA"), ("energy", "energy", CYAN))]
    old = max(at("seniority"), start + .2)
    angle, steps, moments = 0, [], []
    for (word, _label, _color), gain in zip(right_words, YOUTH_STEPS):
        moment = max(at(word), start + .05)
        steps += [(moment, angle), (moment + .35, angle + gain)]
        angle += gain
        moments.append(moment)
    steps += [(old, angle), (old + .35, angle + YOUTH_STEPS[3])]
    keyframes = scale_frames(cid, start, span, steps)
    cx_right, cx_left = px + BEAM_HALF, px - BEAM_HALF
    top = BEAM_PIVOT[1] + PAN_DROP
    right = "".join(f'<div class="block" style="left:{cx_right - 98 + k * 98}px;top:{top - 82}px;width:86px;height:80px;background:{color};--a:{moment - start:.3f}s"></div>'
                    f'<div class="under" style="left:{cx_right - 210}px;top:{top + 110 + k * 62}px;--a:{moment - start:.3f}s">{label}</div>'
                    for k, ((_word, label, color), moment) in enumerate(zip(right_words, moments)))
    left = (f'<div class="block" style="left:{cx_left - 43}px;top:{top - 82}px;width:86px;height:80px;background:#E5392F;--a:{old - start:.3f}s"></div>'
            f'<div class="under" style="left:{cx_left - 210}px;top:{top + 110}px;--a:{old - start:.3f}s">seniority</div>')
    body = scale_frame(cid, span) + scale_pan(cid, "left", cx_left, span, left) + scale_pan(cid, "right", cx_right, span, right)
    return [layer(cid, start, end, track, Z_DRAWING, body)], keyframes


def fish_scene(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un poisson vexé au bout d'une ligne : l'œil grossit sur « eye », il plonge dans l'eau sur « back »."""
    span = end - start
    eye, back, water = at("eye"), at("back"), at("water")
    keyframes = (f"@keyframes {cid}-dip {{ 0% {{ transform: translateY(0); }} {pct(start, span, back)} {{ transform: translateY(0); }} "
                 f"{pct(start, span, back + .7)} {{ transform: translateY(430px); }} 100% {{ transform: translateY(430px); }} }}" + chr(10)
                 + f"@keyframes {cid}-eye {{ 0% {{ transform: scale(1); }} {pct(start, span, eye)} {{ transform: scale(1); }} "
                 f"{pct(start, span, eye + .25)} {{ transform: scale(1.6); }} 100% {{ transform: scale(1.6); }} }}" + chr(10))
    line = (f'<path d="M {FISH_X} -200 L {FISH_X} 800 v 36 a 22 22 0 0 1 -44 0" fill="none" stroke="#D9CFBC" stroke-width="6" stroke-linecap="round"/>')
    body = ('<path d="M 340 760 L 190 630 Q 230 760 190 890 Z" fill="#2F6FB5" stroke="#111" stroke-width="7" stroke-linejoin="round"/>'
            '<ellipse cx="530" cy="760" rx="220" ry="135" fill="#2F6FB5" stroke="#111" stroke-width="7"/><ellipse cx="540" cy="830" rx="170" ry="52" fill="#8FC1E8"/>'
            '<path d="M 470 640 Q 540 560 620 636 Z" fill="#245A94" stroke="#111" stroke-width="7" stroke-linejoin="round"/>'
            '<path d="M 738 768 Q 782 790 740 814" fill="none" stroke="#111" stroke-width="8" stroke-linecap="round"/>')
    eye_svg = '<circle cx="650" cy="722" r="46" fill="#fff" stroke="#111" stroke-width="6"/><circle cx="662" cy="726" r="20" fill="#111"/>'
    fish = (f'<div style="position:absolute;inset:0;animation:{cid}-dip {span:.3f}s ease-in both">{SVG}{line}{body}</svg>'
            f'<div style="position:absolute;inset:0;transform-origin:650px 722px;animation:{cid}-eye {span:.3f}s ease-out both">{SVG}{eye_svg}</svg></div></div>')
    sea = (f'<div class="appear" style="--a:{max(back - start - .1, 0):.3f}s">{SVG}<path d="M 0 {WATER_TOP} Q 90 {WATER_TOP - 40} 180 {WATER_TOP} T 360 {WATER_TOP} T 540 {WATER_TOP} '
           f'T 720 {WATER_TOP} T 900 {WATER_TOP} T 1080 {WATER_TOP} V 1400 H 0 Z" fill="#2F6FB5" opacity=".6"/></svg></div>')
    ripples = "".join(f'<i class="ripple" style="left:540px;top:{WATER_TOP}px;--a:{max(water - start + k * .16, 0):.3f}s"></i>' for k in range(3))
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{fish}</div>{sea}{ripples}')], keyframes


def person(x: float, y: float, s: float, ink: str = "#EFE8DA") -> str:
    """Silhouette sans visage : une tête et un buste arrondi, `y` est le centre de la tête. Claire par défaut, pour se poser sur un panneau sombre."""
    return (f'<circle cx="{x}" cy="{y}" r="{40 * s:.0f}" fill="{ink}"/>'
            f'<rect x="{x - 56 * s:.0f}" y="{y + 52 * s:.0f}" width="{112 * s:.0f}" height="{190 * s:.0f}" rx="{44 * s:.0f}" fill="{ink}"/>')


def family(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un grand-parent en silhouette et trois petits qui arrivent un à un sur « grandchildren », chacun avec son cœur doré."""
    when = max(at("grandchildren") - start, .1)
    heart = ('M 0 28 C -46 -4 -34 -40 -12 -40 C -4 -40 0 -34 0 -30 C 0 -34 4 -40 12 -40 C 34 -40 46 -4 0 28 Z')
    base = f'{SVG}<rect x="120" y="1156" width="840" height="8" rx="4" fill="#8E979E"/>{person(290, 1150 - 242 * 1.7, 1.7)}</svg>'
    kids = ""
    for k, x in enumerate((560, 720, 880)):
        at_s = when + k * .22
        kids += (f'<div class="stamp" style="--a:{at_s:.3f}s;transform-origin:{x}px 1150px">{SVG}{person(x, 1150 - 242 * .8, .8)}</svg></div>'
                 f'<div class="stamp" style="--a:{at_s + .18:.3f}s;transform-origin:{x}px 930px">{SVG}<g transform="translate({x} 930)"><path d="{heart}" fill="{GOLD}" stroke="#111" stroke-width="5"/></g></svg></div>')
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{base}</div>{kids}')], ""


def gold_rush(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Une montagne au sommet doré et des silhouettes qui y courent toutes à la fois, au mot « also »."""
    begin = max(at("also") - start, .05)
    peak_x, peak_y = ROW_PEAK
    mountain = (f'{SVG}<path d="M 60 1190 L {peak_x} 520 L 1020 1190 Z" fill="#46586A" stroke="#EFE8DA" stroke-width="7" stroke-linejoin="round"/>'
                f'<path d="M 420 690 L {peak_x} 520 L 660 690 L 600 650 L {peak_x} 700 L 480 650 Z" fill="{GOLD}"/></svg>')
    glow = f'<div class="stamp" style="--a:{max(at("gold") - start, 0):.3f}s;transform-origin:{peak_x}px {peak_y}px">{SVG}<circle cx="{peak_x}" cy="{peak_y}" r="170" fill="{GOLD}" opacity=".32"/></svg></div>'
    runners, keyframes = "", ""
    for k in range(RUNNERS):
        x0, y0 = 150 + k * 112, 1190
        dx, dy = peak_x + (k - RUNNERS / 2) * 18 - x0, 650 + (k % 3) * 24 - y0
        name = f"{cid}-r{k}"
        keyframes += f"@keyframes {name} {{ from {{ transform: translate(0, 0); }} to {{ transform: translate({dx:.0f}px, {dy:.0f}px); }} }}" + chr(10)
        runners += f'<i class="runner" style="left:{x0}px;top:{y0}px;animation:{name} {RUNNER_S}s cubic-bezier(.4,.1,.3,1) {begin + k * RUNNER_STEP_S:.3f}s both"></i>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{mountain}</div>{glow}{runners}')], keyframes


def wood_ingot(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un lingot en bois : la peinture jaune le recouvre au mot « painted », et les éclats laissent voir le bois dessous."""
    paint = max(at("painted") - start, .05)
    grain = "".join(f'<path d="M {262 + k * 8} {640 + k * 36} Q 540 {600 + k * 40} {820 - k * 8} {650 + k * 34}" fill="none" stroke="#8A5F32" stroke-width="5" opacity=".7"/>' for k in range(6))
    wood = f'{SVG}<path d="{INGOT}" fill="#B98A52" stroke="#111" stroke-width="8" stroke-linejoin="round"/>{grain}</svg>'
    yellow = f'{SVG}<path d="{INGOT}" fill="{GOLD}" stroke="#111" stroke-width="8" stroke-linejoin="round"/></svg>'
    chips = f'{SVG}<path d="M 258 868 l 40 -16 l 14 28 z M 760 612 l 52 8 l -20 30 z M 520 880 l 36 -14 l 22 14 z" fill="#B98A52"/></svg>'
    keyframes = f"@keyframes {cid}-brush {{ from {{ transform: translateX(180px); }} to {{ transform: translateX(760px); }} }}" + chr(10)
    brush = ('<svg width="140" height="260" viewBox="0 0 140 260"><rect x="55" y="0" width="30" height="150" rx="12" fill="#4A3526"/><rect x="48" y="150" width="44" height="40" fill="#C9C0AD"/>'
             f'<path d="M 40 190 h 60 l -6 60 h -48 z" fill="{GOLD}" stroke="#111" stroke-width="4"/></svg>')
    layers_html = (f'<div class="fadein">{wood}</div><div class="sweep" style="--a:{paint:.3f}s;--d:.8s">{yellow}</div>'
                   f'<div class="appear" style="--a:{paint + .85:.3f}s">{chips}</div>'
                   f'<div class="appear" style="--a:{paint:.3f}s;top:350px;animation:{cid}-brush .8s ease-out {paint:.3f}s both, fade-in .1s linear {paint:.3f}s both;inset:auto;left:0">{brush}</div>')
    return [layer(cid, start, end, track, Z_DRAWING, layers_html)], keyframes


SCENES.update({"balance": balance, "balance_jeunesse": scale_youth, "poisson": fish_scene, "famille": family, "ruee_or": gold_rush, "lingot_bois": wood_ingot})
SOUND_WORDS.update({"balance_jeunesse": (("noeud", "youth"), ("noeud", "innovation"), ("noeud", "energy"), ("mot", "seniority")), "poisson": (("detail", "eye"), ("mot", "water")),
                    "famille": (("noeud", "grandchildren"),), "ruee_or": (("mot", "gold"), ("detail", "also")), "lingot_bois": (("mot", "painted"),)})
BIG_WORDS.update({"balance_jeunesse": "seniority", "poisson": "back", "famille": "grandchildren", "ruee_or": "gold", "lingot_bois": "painted"})
