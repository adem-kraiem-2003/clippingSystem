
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


def balance(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Une balance : le risque pèse à gauche et la balance penche, puis la chance arrive à droite et la remet à niveau."""
    span = end - start
    px, py = BEAM_PIVOT
    risk, luck = max(at("risks") - start, .05), max(at("luck") - start, .1)
    drop = round(BEAM_HALF * math.sin(math.radians(BEAM_TILT)))
    risk_end, level_end = risk + .4, luck + .4

    def key(moment: float) -> str:
        return f"{min(moment / span * 100, 100):.2f}%"

    keyframes = (f"@keyframes {cid}-beam {{ 0% {{ transform: rotate(0deg); }} {key(risk)} {{ transform: rotate(0deg); }} {key(risk_end)} {{ transform: rotate({-BEAM_TILT}deg); }} "
                 f"{key(luck)} {{ transform: rotate({-BEAM_TILT}deg); }} {key(level_end)} {{ transform: rotate(0deg); }} 100% {{ transform: rotate(0deg); }} }}" + chr(10)
                 + f"@keyframes {cid}-left {{ 0% {{ transform: translateY(0); }} {key(risk)} {{ transform: translateY(0); }} {key(risk_end)} {{ transform: translateY({drop}px); }} "
                 f"{key(luck)} {{ transform: translateY({drop}px); }} {key(level_end)} {{ transform: translateY(0); }} 100% {{ transform: translateY(0); }} }}" + chr(10)
                 + f"@keyframes {cid}-right {{ 0% {{ transform: translateY(0); }} {key(risk)} {{ transform: translateY(0); }} {key(risk_end)} {{ transform: translateY({-drop}px); }} "
                 f"{key(luck)} {{ transform: translateY({-drop}px); }} {key(level_end)} {{ transform: translateY(0); }} 100% {{ transform: translateY(0); }} }}" + chr(10))
    left_x, right_x, top = px - BEAM_HALF, px + BEAM_HALF, py
    base = (f'{SVG}<rect x="{px - 17}" y="{py}" width="34" height="560" rx="12" fill="#D9CFBC"/><path d="M {px - 150} 1200 L {px + 150} 1200 L {px + 110} 1160 L {px - 110} 1160 Z" fill="#D9CFBC"/></svg>')
    beam = (f'<div style="position:absolute;inset:0;transform-origin:{px}px {py}px;animation:{cid}-beam {span:.3f}s ease-in-out both">{SVG}'
            f'<rect x="{left_x - 20}" y="{py - 13}" width="{BEAM_HALF * 2 + 40}" height="26" rx="13" fill="#EFE8DA"/></svg></div>'
            f'{SVG}<circle cx="{px}" cy="{py}" r="28" fill="{GOLD}" stroke="#111" stroke-width="7"/></svg>')

    def pan(cx: float, side: str, label: str, color: str, when: float, ink: str) -> str:
        cord = f'<path d="M {cx} {top} L {cx - 110} {top + PAN_DROP} M {cx} {top} L {cx + 110} {top + PAN_DROP}" stroke="#D9CFBC" stroke-width="6"/>'
        dish = f'<path d="M {cx - 130} {top + PAN_DROP} h 260 a 130 60 0 0 1 -260 0 z" fill="#EFE8DA" stroke="#111" stroke-width="6"/>'
        weight = f'<div class="weight" style="left:{cx:.0f}px;top:{top + PAN_DROP - 118}px;background:{color};color:{ink};--a:{when:.3f}s">{label}</div>'
        return f'<div class="pan" style="position:absolute;inset:0;animation:{cid}-{side} {span:.3f}s ease-in-out both">{SVG}{cord}{dish}</svg>{weight}</div>'

    body = (f'<div class="fadein">{base}</div>{beam}{pan(left_x, "left", "risk", "#E5392F", risk, "#fff")}{pan(right_x, "right", "luck", GOLD, luck, "#111")}')
    return [layer(cid, start, end, track, Z_DRAWING, body)], keyframes


SCENES.update({"liste_noms": list_names, "liste_marques": list_marks, "liste_bilan": list_result, "notes_debut": grade_cards, "notes_choix": grade_choice,
               "livre": book, "recherche": search_box, "reseau": network, "balance": balance})
SOUND_WORDS.update({"liste_noms": (("detail", "list"), ("detail", "desk")), "liste_marques": (("noeud", "yes"), ("noeud", "no")),
                    "liste_bilan": (("mot", "no's"), ("noeud", "yes's"), ("detail", "black")), "notes_debut": (("detail", "b"), ("detail", "c")),
                    "notes_choix": (("mot", "c's"), ("noeud", "never")), "livre": (("detail", "important"), ("mot", "this")),
                    "recherche": (("detail", "what"), ("noeud", "firm")), "reseau": (("noeud", "nationwide"),), "balance": (("mot", "risks"), ("noeud", "luck"))})
BIG_WORDS.update({"liste_bilan": "black", "notes_choix": "c's", "balance": "luck"})
