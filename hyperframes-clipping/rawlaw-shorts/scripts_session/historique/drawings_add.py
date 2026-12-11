
BANK_RING = "M 540 1200 A 400 420 0 0 0 540 360 A 400 420 0 0 0 540 1200 Z"
TELLER = (940, 780)
JAR_LEFT, JAR_TOP, JAR_WIDTH, JAR_HEIGHT = 330, 420, 420, 640
CANDY_COLORS = ("#E5392F", GOLD, "#2F6FB5", "#2FA866", "#E8741E")
ANT_COUNT = 110
CUBE_LEFT, CUBE_RIGHT, CUBE_Y, CUBE_SIZE = 300, 790, 840, 250
PLATE = (540, 800, 340)

DRAW_CSS += f"""
.car.lap {{ left: 0; top: 0; width: 78px; height: 150px; offset-rotate: auto 90deg; offset-anchor: 50% 50%; }}
.coin {{ position: absolute; width: 84px; height: 84px; margin: -42px; border-radius: 50%; background: radial-gradient(circle at 40% 36%, #FFE48F, {GOLD} 62%, #B9830C);
  border: 5px solid #111; animation: node-in .2s ease-out var(--a) both; }}
.candy {{ position: absolute; width: 54px; height: 54px; margin: -27px; border-radius: 50%; background: var(--c); box-shadow: inset -6px -7px 0 rgba(0,0,0,.2);
  animation: node-in .16s ease-out var(--a) both; }}
.ant {{ position: absolute; width: 17px; height: 10px; margin: -5px -8px; border-radius: 50%; background: #111; animation: node-in .12s ease-out var(--a) both; }}
.bar {{ position: absolute; bottom: 780px; width: 104px; height: var(--h); border-radius: 12px 12px 0 0; background: linear-gradient(180deg, {CYAN}, #2F6FB5);
  transform-origin: 50% 100%; animation: bar-up .22s ease-out var(--a) both; }}
@keyframes bar-up {{ from {{ transform: scaleY(0); }} to {{ transform: none; }} }}
.ripple {{ position: absolute; width: 90px; height: 90px; margin: -45px; border-radius: 50%; border: 6px solid {CYAN}; animation: ring-out .42s ease-out var(--a) both; }}
.browser {{ position: absolute; left: 130px; top: 470px; width: 820px; height: 670px; border-radius: 34px; background: rgba(14,18,22,.72); border: 1.5px solid rgba(255,255,255,.26);
  box-shadow: 0 18px 50px rgba(0,0,0,.5); }}
"""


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
    coin = f'<i class="coin" style="left:860px;top:780px;--a:{put:.3f}s"></i>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{bank_art()}</div>{car}{coin}')], keyframes


def bank_loop(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """La voiture tourne de plus en plus vite, et chaque tour ajoute une pièce."""
    span = end - start
    laps = 4
    keyframes = f"@keyframes {cid}-laps {{ from {{ offset-distance: 25%; }} to {{ offset-distance: {laps * 100 + 25}%; }} }}" + chr(10)
    car = f'<i class="car lap" style="offset-path:path(\'{BANK_RING}\');--c:{GOLD};animation:{cid}-laps {span:.3f}s cubic-bezier(.5,0,.8,.6) both"></i>'
    coins = "".join(f'<i class="coin" style="left:{420 + k * 80}px;top:790px;--a:{span * ((k + 1) / (laps + 1)) ** .6:.3f}s"></i>' for k in range(laps))
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{bank_art()}</div>{coins}{car}')], keyframes


def donuts(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Traces de pneus et voiture qui tourne sur elle-même, au mot « donuts »."""
    span = end - start
    word = max(at("donuts") - start, .1)
    rings = "".join(f'<div class="appear" style="--a:{max(word - .5 + k * .18, 0):.3f}s">{SVG}<circle cx="540" cy="680" r="{r}" fill="none" stroke="#2B2B2B" stroke-width="20" stroke-dasharray="70 18" opacity=".8"/></svg></div>'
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
    coin = f'<i class="coin" style="left:170px;top:980px;--a:{max(at("dollar") - start, .1):.3f}s"></i>'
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
    begin = max(at("ants") - start - .3, .1)
    ants = []
    for k in range(ANT_COUNT):
        x = CUBE_LEFT + rng.uniform(-1, 1) * size * .8
        y = CUBE_Y + rng.uniform(-.45, 1.3) * size
        ants.append(f'<i class="ant" style="left:{x:.0f}px;top:{y:.0f}px;--a:{begin + k * .018:.3f}s"></i>')
    alone = "".join(f'<i class="ant" style="left:{x}px;top:{y}px;--a:.5s"></i>' for x, y in ((770, 830), (815, 860)))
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
        text = f'<text x="{tx:.0f}" y="{ty + 22:.0f}" text-anchor="middle" font-family="Fine" font-style="italic" font-size="72" fill="#111">{label}</text>'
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
