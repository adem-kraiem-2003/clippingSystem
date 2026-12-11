"""Les histoires v7 : pour chaque clip, ce que fait le point rouge (et ce qui l'entoure) dans le bandeau. Chaque histoire est choisie par la clé `histoire`
de la carte et renvoie ses calques, son CSS, ses événements graphiques (rythme) et ses événements sonores.

    {"layers": [...], "css": "...", "graphics": [...], "changes": [...], "events": [...], "tracks": n}

Tous les instants viennent des mots dits (alignement de la carte). Voir plans_v7_redesign/fiches/ et 13_REFERENCES_PAR_SCENE.md.
"""
import math

import carte_rl as C
import fx_rl as X
import montage_rl as M
import sfx_lhm as SFX
import style_rl as S0

from v7_kit import (DIAL_FIRST, DIAL_PX, DIAL_SWEEP, PAPER_RGB, dial_cell, BACK_S, BAHN_BASE_EM, CAP_EM, CSS_POP, DOT_BOX, DOT_SMALL, EASE_IN, EASE_POP, EASE_TRAVEL, GAP_DEG, GREY, INK, LEAD_S, LIGHT_GREY, OUT_S, PAPER,
                    RISE_S, SIGNAL, STAGGER_S, TRAVEL_S, Z_PANEL, Z_SHEET, Z_UI, Timeline, bahn_font, bahn_width, circle_grow, dot_layer, fade_box, find_word,
                    keyframes, letter_cell, line_box, panel_cell, pop, pop_cell, pop_state, rule_cell, serif_cell, serif_width, static_cell, word_cell)

PAGE_CSS = f"""
.pgm {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1530px; overflow: hidden; }}
.pgx {{ position: absolute; }}
.pgt {{ font-family: "Narrow"; font-weight: 700; font-stretch: 75%; line-height: .82; text-transform: uppercase; white-space: nowrap; color: {INK}; position: relative; z-index: 1; }}
.hl {{ position: absolute; background: {SIGNAL}; transform-origin: 0 50%; transform: scaleX(0); }}
@keyframes hl-in {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
@keyframes hl-grey {{ from {{ background-color: {SIGNAL}; }} to {{ background-color: {LIGHT_GREY}; }} }}
@keyframes tx-paper {{ from {{ color: {INK}; }} to {{ color: {PAPER}; }} }}
@keyframes tx-ink {{ from {{ color: {PAPER}; }} to {{ color: {INK}; }} }}
"""


def row_word(rows: list, index: int, token: str, nth: int = 1) -> dict:
    """Le `nth`-ième mot dit `token` dans la ligne `index` de la carte."""
    return find_word(rows[index:index + 1], C.token(token), nth)


def window_end(rows: list, index: int, blocks: list) -> float:
    """La coupe de montage qui ferme la ligne `index` : la fin du bloc où elle s'arrête."""
    return S0.block_at(rows[index]["t1"] - .02, blocks)["t1"]


def like_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 2 : un seul point qui arrive, devient le O de JOY, se vide en C de LACK, redevient une pastille grise, monte et descend, revient à « clickbait »
    et se vide à « broken »."""
    cfg = card.get("reglages", {})
    ax, ay = cfg.get("ancre", [540, 326])
    fs = float(cfg.get("taille", 210))
    side = float(cfg.get("ecart", 10))
    home = tuple(cfg.get("maison", [880, 290]))
    drop = float(cfg.get("pouces", 120))
    spreads = cfg.get("ecartement", [52, 26, 26])
    word = lambda token, nth=1: find_word(rows, C.token(token), nth)
    cap = CAP_EM * fs
    base_y = ay + cap / 2
    top = base_y - BAHN_BASE_EM * fs
    d_o = min(float(DOT_BOX), round(.94 * cap))
    t_pop, t_we = word("like")["start"] - LEAD_S, word("we")["start"]
    t_joy, t_lack = word("joy")["start"] - LEAD_S, word("lack")["start"] - LEAD_S
    t_spread, t_close = word("likes")["end"] + .08, word("feel")["start"] - .08
    t_land, t_down, t_up = word("stronger")["start"] + .28, word("down")["start"], word("up")["start"]
    t_exit, t_back, t_broken = word("up")["end"] + .18, word("clickbait")["start"] - LEAD_S, word("broken")["start"]
    t_reset = (t_exit + OUT_S + t_back) / 2
    dist = math.hypot(ax - home[0], ay - home[1])
    start_state = pop_state(home)
    tl = Timeline(start_state)
    pop(tl, t_pop)                                                                         # M1 : sans dépassement (D8)
    travel = TRAVEL_S if dist < 400 else BACK_S                                            # 420 ms sous 400 px, 520 ms au-delà
    tl.tween(t_we, t_we + travel, EASE_TRAVEL, bulge=.12 * dist, x=ax, y=ay, d=d_o)        # M2 : le point devient le O de JOY
    tl.tween(t_lack, t_lack + .2, EASE_POP, fill=0.0, mix=1.0)                             # M3 (a) : plein -> anneau gris
    tl.tween(t_lack + .08, t_lack + .32, EASE_TRAVEL, gap=GAP_DEG)                         # M3 (b) : 80 ms plus tard, l'anneau s'ouvre en C (D1)
    tl.tween(t_close, t_close + .24, EASE_TRAVEL, gap=0.0)                                 # le C se referme
    tl.tween(t_land - BACK_S, t_land, EASE_TRAVEL, bulge=.12 * dist, x=home[0], y=home[1], d=DOT_SMALL)
    tl.tween(t_down - TRAVEL_S, t_down, EASE_TRAVEL, y=home[1] + drop)                     # « thumbs down »
    tl.tween(t_up - TRAVEL_S, t_up, EASE_TRAVEL, y=home[1] - drop)                         # « thumbs up » : il monte, vide
    tl.tween(t_exit, t_exit + OUT_S, EASE_IN, op=0.0)
    tl.tween(t_reset, t_reset + .001, EASE_POP, x=home[0], y=home[1], d=start_state["d"], fill=1.0, mix=0.0, gap=0.0)      # remise à zéro, invisible
    pop(tl, t_back)                                                                        # M1 de retour, à « clickbait » (D11)
    tl.tween(t_broken - .06, t_broken + .14, EASE_POP, fill=0.0, mix=1.0)                  # « broken » : le point se vide en anneau
    layer, css = dot_layer("rd0", tl, t_pop, duration, track)
    layers = [layer]
    width = lambda char: bahn_width(char, fs)
    radius = d_o / 2
    joy_begin, joy_end = t_joy, t_lack + OUT_S + .06
    j_left, y_left = ax - radius - side - width("J"), ax + radius + side
    joy = (letter_cell("J", j_left, top, width("J"), fs, PAPER, 0.0, t_lack - joy_begin)
           + letter_cell("Y", y_left, top, width("Y"), fs, PAPER, STAGGER_S, t_lack - joy_begin))
    layers.append(X.layer("joy0", joy_begin, joy_end, track + 1, Z_UI, joy))
    lack_begin, lack_end = t_lack + .2, t_close + OUT_S + .06
    a_left = ax - radius - side - width("A")
    l_left = a_left - side - width("L")
    k_left = ax + radius + side
    delay = t_spread - lack_begin
    moves = {"L": -spreads[0], "A": -spreads[1], "K": spreads[2]}
    css += "".join(f"@keyframes lk-{k}{{from{{transform:translateX(0)}}to{{transform:translateX({v:.0f}px)}}}}\n" for k, v in moves.items())
    anim = lambda k: f"animation:lk-{k} .52s {CSS_POP} {delay:.3f}s both;"
    lack = (letter_cell("L", l_left, top, width("L"), fs, SIGNAL, 0.0, t_close - lack_begin, anim("L"))
            + letter_cell("A", a_left, top, width("A"), fs, SIGNAL, STAGGER_S, t_close - lack_begin, anim("A"))
            + letter_cell("K", k_left, top, width("K"), fs, SIGNAL, 2 * STAGGER_S, t_close - lack_begin, anim("K")))
    layers.append(X.layer("lack0", lack_begin, lack_end, track + 2, Z_UI, lack))
    moments = [t_pop, t_we, t_joy, t_lack, lack_begin, t_spread, t_close, t_land - BACK_S, t_down - TRAVEL_S, t_up - TRAVEL_S, t_exit, t_back, t_broken - .06]
    events = [("tic", word("like")["start"]), ("tic", word("joy")["start"]), ("tic_vide", word("lack")["start"]), ("tic", t_down), ("tic", word("clickbait")["start"])]
    print(f"point rouge : ancre {ax:.0f},{ay:.0f}, lettres {fs:.0f} px (capitale {cap:.0f} px, ligne de base {base_y:.0f}), O de {d_o:.0f} px, {len(layers)} calques")
    return {"layers": layers, "css": css, "graphics": moments, "changes": [t_joy, t_lack, t_back, t_broken], "events": events, "tracks": len(layers)}


def documents_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 3 : une seule planche claire (l'ouverture, où le point grossit et coupe sur AJ), puis des lignes sur filets dans le bandeau, la voix rapportée
    en italique, le point qui revient, la fenêtre du passage sensible (aucun geste), PROOF derrière la tête (carte) et le point final dans les sous-titres."""
    cfg = card.get("reglages", {})
    home = tuple(cfg.get("maison", [972, 330]))
    layers, css, graphics, events, changes = [], PAGE_CSS, [], [], []
    k = track

    # --- A. la planche d'ouverture (présente dès la première image) ---------------------------------------------------------------
    w0 = rows[0]["_words"]
    lines = ["you're literally", "reading", "their own material", "to them in court"]
    first = [0, 2, 3, 6]                                                  # indice du premier mot de chaque ligne dans la phrase
    arrivals = [0.0] + [w0[i]["start"] - LEAD_S for i in first[1:]]
    fs = min(132.0, math.floor(936 / max(bahn_width(text, 100) / 100 for text in lines)))
    pitch = .9 * fs
    base3 = 1500.0
    top3 = base3 - BAHN_BASE_EM * fs
    t_cut = rows[1]["_words"][0]["start"] + .02
    t_grow = t_cut - .28
    t_dot = t_grow - .10
    t_hl = w0[5]["start"]
    cells = ""
    for n, text in enumerate(lines):
        tl = Timeline({"y": (3 - n) * pitch + (200 if n else 0)})
        if n:
            tl.tween(arrivals[n], arrivals[n] + RISE_S, EASE_POP, y=(3 - n) * pitch)
        for j in range(n + 1, 4):
            tl.tween(arrivals[j], arrivals[j] + RISE_S, EASE_POP, y=(3 - j) * pitch)         # chaque nouvelle ligne pousse les précédentes d'un interligne
        css += keyframes(f"pl{n}", tl, 0, t_cut, lambda t, tl=tl: f"transform:translateY({tl.value('y', t):.2f}px)")
        extra, anim = "", ""
        if n == 2:                                                        # THEIR OWN MATERIAL : surlignage rouge derrière, texte en blanc cassé pendant le passage
            cap = CAP_EM * fs
            width = bahn_width(text, fs)
            extra = (f'<div class="hl" style="left:-8px;top:{BAHN_BASE_EM * fs - cap - 10:.1f}px;width:{width + 16:.1f}px;height:{cap + 20:.1f}px;'
                     f'animation:hl-in .28s {CSS_POP} {t_hl:.3f}s both, hl-grey .12s linear {t_dot:.3f}s forwards"></div>')
            anim = f"animation:tx-paper .28s linear {t_hl:.3f}s forwards, tx-ink .12s linear {t_dot:.3f}s forwards;"
        cells += (f'<div class="pgx" style="left:72px;top:{top3 - (3 - n) * pitch:.1f}px;animation:pl{n} {t_cut:.3f}s linear both">{extra}'
                  f'<div class="pgt" style="font-size:{fs:.1f}px;{anim}">{text.upper()}</div></div>')
    d_page = .2 * fs
    x_dot = 72 + bahn_width(lines[3], fs) + .08 * fs + d_page / 2
    y_dot = base3 - d_page / 2
    body = (f'<div style="position:absolute;inset:0;background:{PAPER}"></div><div class="pgm">{cells}</div>'
            f'<div style="position:absolute;left:0;top:1529px;width:1080px;height:3px;background:{GREY}"></div>'
            f'{pop_cell(x_dot, y_dot, d_page, t_dot)}')
    layers.append(X.layer("pg0", 0.0, t_cut, k, Z_SHEET, body))
    k += 1
    grow, grow_css = circle_grow("pg", x_dot, y_dot, d_page / 2, 1900, t_grow, t_grow, .28, k, t_cut)
    layers.append(grow)
    css += grow_css
    k += 1
    events.append(("tic", t_dot))
    graphics += [0.0, *arrivals[1:], t_hl, t_dot, t_grow]
    changes += [t_cut]

    # --- B. INTERNAL DOCUMENTS / INTERNAL RESEARCH : deux lignes sur deux filets, le point descend de l'une à l'autre -----------------------
    t_docs = row_word(rows, 3, "internal", 1)["start"] - LEAD_S
    t_res = row_word(rows, 3, "internal", 2)["start"] - LEAD_S
    t_out = rows[3]["t1"]
    begin, end = t_docs - .02, t_out + OUT_S + .04
    size = 84.0
    cap = CAP_EM * size
    ys = [250.0, 350.0]
    texts = ["INTERNAL DOCUMENTS", "INTERNAL RESEARCH"]
    rule_x1 = 130 + max(bahn_width(text, size) for text in texts) + 20
    off = t_out - begin
    cells = ""
    for text, y, at in zip(texts, ys, [t_docs, t_res]):
        cells += rule_cell(72, rule_x1, y + 16, at - begin, off) + word_cell(text, 130, y, size, PAPER, at - begin, off)
    layers.append(X.layer("in0", begin, end, k, Z_UI, cells))
    k += 1
    tl = Timeline(pop_state((92, ys[0] - cap / 2)))
    pop(tl, t_docs)
    tl.tween(t_res, t_res + TRAVEL_S, EASE_TRAVEL, y=ys[1] - cap / 2)
    tl.tween(t_out, t_out + OUT_S, EASE_IN, op=0.0)
    layer, extra_css = dot_layer("rd_in", tl, t_docs, end, k, uid="in")
    layers.append(layer)
    css += extra_css
    k += 1
    events.append(("tic", row_word(rows, 3, "internal", 1)["start"]))
    graphics += [t_docs, t_res]

    # --- C. voix rapportée (Georgia italique) : les sous-titres sont masqués, le texte rapporté en tient lieu ---------------------------------
    w6 = rows[6]["_words"]
    quote = [("“we didn't know", 84.0, 230.0, w6[0]["start"]), ("we're not doing this", 72.0, 310.0, w6[3]["start"]), ("on purpose”", 72.0, 390.0, w6[7]["start"])]
    begin, out = quote[0][3] - LEAD_S, rows[6]["t1"] + .25
    cells = "".join(serif_cell(text, 540 - serif_width(text, size) / 2, y, size, PAPER, at - LEAD_S - begin, out - begin) for text, size, y, at in quote)
    layers.append(X.layer("rap0", begin, out + OUT_S + .05, k, Z_UI, cells))
    k += 1
    graphics += [begin, quote[1][3] - LEAD_S, quote[2][3] - LEAD_S]

    # --- D. le point revient (M1) puis sort avant la fenêtre ---------------------------------------------------------------------------
    t_back = row_word(rows, 7, "their")["start"] - LEAD_S
    t_gone = row_word(rows, 7, "saying")["start"] - .12
    tl = Timeline(pop_state(home))
    pop(tl, t_back)
    tl.tween(t_gone, t_gone + OUT_S, EASE_IN, op=0.0)
    layer, extra_css = dot_layer("rd_back", tl, t_back, t_gone + OUT_S + .02, k, uid="back")
    layers.append(layer)
    css += extra_css
    k += 1
    events.append(("tic", row_word(rows, 7, "their")["start"]))
    graphics.append(t_back)

    # --- E. la fenêtre : la scène basse monte, deux blocs immobiles, aucun geste, aucun rouge --------------------------------------------
    t_panel = row_word(rows, 7, "saying")["start"]
    t_shut = window_end(rows, 8, blocks)
    w8 = rows[8]["_words"]
    b1, b2 = w8[0]["start"] - LEAD_S - t_panel, row_word(rows, 8, "body")["start"] - LEAD_S - t_panel
    fsw = 104.0
    pitch_w = .9 * fsw
    base_a = 1235.0
    first_block = (static_cell("CHILDREN WERE", 72, base_a, fsw, PAPER) + static_cell("BEING ADDICTED", 72, base_a + pitch_w, fsw, PAPER)
                   + line_box(72, 1008, base_a + pitch_w + 26))
    base_b = base_a + pitch_w + 26 + 48 + CAP_EM * fsw
    second_block = (static_cell("BODY DYSMORPHIA", 72, base_b, fsw, PAPER) + static_cell("IN YOUNG WOMEN", 72, base_b + pitch_w, fsw, PAPER)
                    + line_box(72, 1008, base_b + pitch_w + 26))
    inner = panel_cell(0.0) + fade_box(first_block, b1) + fade_box(second_block, b2)
    layers.append(X.layer("win0", t_panel, t_shut, k, Z_PANEL, inner))
    k += 1
    events.append(("scene", t_panel))
    graphics += [t_panel, t_panel + b1 + LEAD_S, t_panel + b2 + LEAD_S]
    changes += [t_panel, t_shut]

    # --- F. le point final, posé après « it » dans les sous-titres (position mesurée sur image fixe : `reglages.point_final`) ---------------
    final = cfg.get("point_final")
    if final:
        t_it = rows[-1]["_words"][-1]["end"] + .15
        layers.append(X.layer("pf0", t_it, duration, k, Z_UI, pop_cell(final[0], final[1], float(cfg.get("point_final_d", 30)), 0.0)))
        k += 1
        graphics.append(t_it)
    else:
        print("point final : position non mesurée (reglages.point_final absent)")
    print(f"documents : planche {fs:.0f} px, {len(layers)} calques, fenêtre {t_panel:.2f} -> {t_shut:.2f} s")
    return {"layers": layers, "css": css, "graphics": graphics, "changes": changes, "events": events, "tracks": k - track}


def cadrans_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 4 : quatre cadrans côte à côte dans le bandeau (Ref 5). Le quatrième, sans aiguille, est là dès la première image et pulse une fois à la reprise
    de la phrase ; les trois autres arrivent un par « more », chacun avec son point rouge pour aiguille, qui file à fond sur son nom. Chez Michael, le cadran
    vide revient seul à « their kids » et l'aiguille s'y pose à « back end »."""
    cfg = card.get("reglages", {})
    xs, cy, nd = cfg.get("x", [285, 475, 665, 855]), float(cfg.get("y", 235)), float(cfg.get("aiguille", 30))
    mx, my = cfg.get("michael", [855, 235])
    radius = DIAL_PX / 2 - 1.5
    row = lambda i, token, nth=1: row_word(rows, i, token, nth)["start"]
    t_more = [row(2, "more", n) - LEAD_S for n in (1, 2, 3)]
    t_noun = [row(2, "money"), row(2, "users"), row(2, "time")]
    t_pulse = row(3, "healthy")
    t_out = rows[3]["t1"] + .06
    labels = ["MONEY", "USERS", "TIME ON SITE"]
    layers, css, k = [], "", track

    def needle(cid: str, uid: str, cx: float, cyy: float, begin: float, end: float, t_pop: float, t_go: float, hand_over: float = None) -> None:
        nonlocal css, k
        tl = Timeline({**pop_state((cx, cyy)), "ang": DIAL_FIRST})
        pop(tl, t_pop, nd)
        tl.tween(t_go, t_go + BACK_S, EASE_TRAVEL, ang=DIAL_FIRST + DIAL_SWEEP)               # l'aiguille file à fond (M2), sans rebond
        if hand_over is not None:
            tl.tween(hand_over, hand_over + .2, EASE_POP, mix=1.0)                            # la suivante prend le rouge : celle-ci passe en blanc cassé
        if end < duration:
            tl.tween(t_out, t_out + OUT_S, EASE_IN, op=0.0)
        pos = lambda t: (cx + radius * math.cos(math.radians(tl.value("ang", t))), cyy + radius * math.sin(math.radians(tl.value("ang", t))))
        layer, extra = dot_layer(cid, tl, begin, end, k, uid=uid, pos=pos, tone=PAPER_RGB, disc_follows_mix=True)
        layers.append(layer)
        css += extra
        k += 1

    cells = dial_cell(xs[3], cy, "", .12, t_out, pulse=t_pulse)                  # le cadran vide entre à 0,12 s : le contrôle de rythme veut un événement avant 1 s
    cells += "".join(dial_cell(xs[n], cy, labels[n], t_more[n] - .10, t_out) for n in range(3))
    layers.append(X.layer("cd0", 0.0, t_out + OUT_S + .05, k, Z_UI, cells))
    k += 1
    for n in range(3):
        nxt = t_more[n + 1] if n < 2 else None
        needle(f"nd{n}", f"n{n}", xs[n], cy, t_more[n] - .02, t_out + OUT_S + .05, t_more[n], t_noun[n], nxt)
    t_kids, t_back = row(8, "their") - LEAD_S, row(10, "back") - LEAD_S
    begin = t_kids - .15
    layers.append(X.layer("cdm", begin, duration, k, Z_UI, dial_cell(mx, my, "", t_kids - begin)))
    k += 1
    needle("ndm", "nm", mx, my, t_back - .02, duration, t_back, t_back + .12)
    events = [("tic", row(2, "more", n)) for n in (1, 2, 3)] + [("tic", row(8, "their")), ("tic", row(10, "back"))]
    graphics = [.12, *t_more, *t_noun, t_pulse, t_kids, t_back]
    print(f"cadrans : 4 cadrans de {DIAL_PX:.0f} px, aiguilles de {nd:.0f} px, {len(layers)} calques")
    return {"layers": layers, "css": css, "graphics": graphics, "changes": [t_more[0], t_more[1], t_more[2], t_pulse, t_out, t_kids, t_back], "events": events, "tracks": k - track}


FAUTE_CSS = f"""
.gd {{ position: absolute; border-radius: 50%; background: {GREY}; opacity: 0; animation: gd-in .2s ease var(--a) forwards, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
@keyframes gd-in {{ to {{ opacity: .7; }} }}
.gw {{ position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; animation: gw-slide .42s cubic-bezier(.77,0,.175,1) var(--s) both; }}
@keyframes gw-slide {{ from {{ transform: translateX(0); }} to {{ transform: translateX(32px); }} }}
"""


def faute_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 5 : presque rien. La phrase douce (Georgia italique, sans point) est déjà là à la première image ; un champ de points gris où l'enfant est le seul
    point rouge, qu'on ne peut pas sortir du groupe ; la phrase revient à la fin, et cette fois le point se pose : elle est finie."""
    cfg = card.get("reglages", {})
    fs, base_y = float(cfg.get("voix_taille", 92)), float(cfg.get("voix_y", 330))
    gx, gy = cfg.get("grille", [540, 285])
    d_final = float(cfg.get("point_final_d", 26))
    sentence = "it's not your fault"
    left = 540 - serif_width(sentence, fs) / 2
    css, layers, k = FAUTE_CSS, [], track

    # --- A. la phrase douce, présente dès la première image, qui sort à la coupe ---------------------------------------------------------
    t_gone = rows[0]["t1"]
    layers.append(X.layer("vx0", 0.0, t_gone + OUT_S + .05, k, Z_UI, serif_cell(sentence, left, base_y, fs, PAPER, -1.0, t_gone)))
    k += 1

    # --- B. le champ de points : sept colonnes de trois, par vagues de gauche à droite ; un seul point rouge, au milieu -------------------------
    grid_row = next(i for i, r in enumerate(rows) if " whole " in f" {r['phrase']} ")
    t_grid = row_word(rows, grid_row, "whole")["start"] - LEAD_S
    t_slide = row_word(rows, grid_row, "what")["start"]
    t_out = rows[grid_row]["t1"] + .06
    pitch, gray_d, red_d = 64.0, 18.0, 28.0
    begin = t_grid - .02
    cells = ""
    for col in range(7):
        for line in range(3):
            if (col, line) == (3, 1):
                continue                                                   # la place du point rouge
            x, y = gx + (col - 3) * pitch, gy + (line - 1) * pitch
            cells += (f'<div class="gd" style="left:{x - gray_d / 2:.1f}px;top:{y - gray_d / 2:.1f}px;width:{gray_d}px;height:{gray_d}px;'
                      f'--a:{t_grid + col * .04 - begin:.3f}s;--o:{t_out - begin:.3f}s"></div>')
    layers.append(X.layer("gr0", begin, t_out + OUT_S + .05, k, Z_UI, f'<div class="gw" style="--s:{t_slide + .08 - begin:.3f}s">{cells}</div>'))
    k += 1
    t_red = t_grid + 7 * .04 + .06
    tl = Timeline(pop_state((gx, gy)))
    pop(tl, t_red, red_d)
    tl.tween(t_slide, t_slide + .42, EASE_TRAVEL, x=gx + 32)             # il glisse de 32 px ; toute la grille le suit, 80 ms plus tard
    tl.tween(t_out, t_out + OUT_S, EASE_IN, op=0.0)
    layer, extra = dot_layer("rd_f", tl, t_red - .02, t_out + OUT_S + .05, k, uid="f")
    layers.append(layer)
    css += extra
    k += 1

    # --- C. la phrase revient, et le point se pose après « fault » ---------------------------------------------------------------------------
    w = rows[-1]["_words"]
    t_voice = w[0]["start"] - LEAD_S
    t_dot = w[-1]["end"] + .15
    x_dot = left + serif_width(sentence, fs) + .10 * fs + d_final / 2
    body = serif_cell(sentence, left, base_y, fs, PAPER, 0.0) + pop_cell(x_dot, base_y - d_final / 2, d_final, t_dot - t_voice)
    layers.append(X.layer("vx1", t_voice, duration, k, Z_UI, body))
    k += 1
    events = [("tic", t_red + .04)]
    print(f"faute : phrase {fs:.0f} px, champ de {7 * 3} points, point final {d_final:.0f} px, {len(layers)} calques")
    return {"layers": layers, "css": css, "graphics": [t_grid, t_red, t_slide, t_voice, t_dot], "changes": [t_grid, t_out, t_voice],
            "events": events, "tracks": k - track}


STORIES = {"like_v7": like_v7, "documents_v7": documents_v7, "cadrans_v7": cadrans_v7, "faute_v7": faute_v7}


def build(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    return STORIES[card["histoire"]](card, rows, duration, track, blocks)


def v7_roles() -> dict:
    """Les rôles de son de la chaîne, plus un seul tic de signature (la même recette copiée : un tic par événement, jamais un autre son) et son frère grave."""
    roles = M.event_roles()
    for n in range(8):
        SFX.RECIPES[f"tic_{n}"] = SFX.RECIPES["tick_select"]
    for n in range(3):
        SFX.RECIPES[f"tic_vide_{n}"] = SFX.RECIPES["tick_b"]
    roles["tic"] = ([f"tic_{n}" for n in range(8)], 16, 3, 8)
    roles["tic_vide"] = ([f"tic_vide_{n}" for n in range(3)], 16, 3, 3)
    return roles


import v7_stories2  # noqa: E402,F401  (enregistre les histoires des clips 6 à 10 ; à la fin pour éviter l'import circulaire)
import v8_stories  # noqa: E402,F401  (histoires v8 : prototypes des clips 7 et 8)
import v8_stories_a  # noqa: E402,F401  (histoire v8 du clip 7)
import s2_stories  # noqa: E402,F401  (histoires Style 2 : clip 3 pilote)
import s2_stories_b  # noqa: E402,F401  (histoire Style 2 du clip 8)
import s2_stories_c  # noqa: E402,F401  (histoire Style 2 du clip 2)
import s2_stories_d  # noqa: E402,F401  (histoire Style 2 du clip 9)
import s2_stories_e  # noqa: E402,F401  (histoire Style 2 du clip 10)
import s2_stories_f  # noqa: E402,F401  (histoire Style 2 du clip 10, version 2)
import s2_stories_g  # noqa: E402,F401  (histoire Style 2 du clip N1, id s11 : « combien d'heures »)
import s2_stories_h  # noqa: E402,F401  (histoire Style 2 du clip 12, id s12 : « conçu pour rendre accro »)
import s2_stories_i  # noqa: E402,F401  (histoire Style 2 du clip 12, version 2 après l'audit à 7/10)
