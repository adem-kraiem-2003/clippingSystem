"""Histoires v7, clips 6 à 10 (suite de v7_stories.py) : `filles_v7`, `produit_v7`, `verdict_v7`, `enfants_v7`, `pub_v7`.

Chaque histoire a la même forme que celles du clip 2 à 5 : elle renvoie ses calques, son CSS, ses événements graphiques (rythme), ses changements (grands
changements d'écran) et ses événements sonores. Tous les instants viennent des mots dits (alignement de la carte). Voir plans_v7_redesign/13_REFERENCES_PAR_SCENE.md.
"""
import carte_rl as C
import fx_rl as X

from v7_kit import (BACK_S, BAHN_BASE_EM, BAHN_BOX_EM, CAP_EM, CSS_POP, DOT_SMALL, EASE_IN, EASE_POP, EASE_TRAVEL, GAP_DEG, GREY, INK, LEAD_S, OUT_S, PAPER, SIGNAL, STAGGER_S, TRAVEL_S,
                    Z_PANEL, Z_UI, Timeline, bahn_width, dot_layer, fade_box, find_word, letter_cell, letter_cells, line_box, panel_cell, pop, pop_cell,
                    pop_state, rule_cell, serif_cell, serif_width, static_cell, tick_cells, word_cell)
from v7_stories import STORIES, window_end

STORIES2_CSS = f"""
.rgx {{ position: absolute; box-sizing: border-box; border: 5px solid {PAPER}; border-radius: 50%; background: {INK}; opacity: 0;
  animation: pop-in .22s {CSS_POP} var(--a) forwards, vl-gone {OUT_S}s ease-in var(--o, 999s) forwards; }}
.rgs {{ position: absolute; box-sizing: border-box; border: 4px solid rgba(244,241,234,.55); border-radius: 50%; }}
.gp {{ position: absolute; background: {INK}; transform: scaleX(0); transform-origin: 50% 50%; animation: gp-in .3s {CSS_POP} var(--a) forwards; }}
@keyframes gp-in {{ to {{ transform: scaleX(1); }} }}
.tn {{ position: absolute; animation: tn-turn .5s {CSS_POP} var(--a) forwards; }}
@keyframes tn-turn {{ to {{ transform: rotate(180deg); }} }}
"""


def W(rows: list, token: str, nth: int = 1, first: int = 0, last: int = None) -> dict:
    """Le `nth`-ième mot dit `token`, dans les lignes `first` à `last` de la carte."""
    return find_word(rows, C.token(token), nth, first, last)


def row_with(rows: list, token: str) -> int:
    """Indice de la première ligne de la carte où `token` est dit."""
    for index, row in enumerate(rows):
        if any(C.token(word["text"]) == token for word in row["_words"]):
            return index
    raise ValueError(f"mot absent : « {token} »")


def centred(text: str, fs: float) -> float:
    return 540 - bahn_width(text, fs) / 2


def age_rule_cells(x_age, begin: float, draw_at: float, off: float, y: float = 300.0) -> str:
    """Un filet de 10 à 20 ans avec onze graduations (M8) : seuls les âges dits sont écrits."""
    return rule_cell(x_age(10), x_age(20), y, draw_at - begin, off) + tick_cells([x_age(a) for a in range(10, 21)], y, draw_at - begin + .1, off, height=16)


def ring_cell(x: float, y: float, diameter: float, appear: float, gone: float) -> str:
    return (f'<div class="rgx" style="left:{x - diameter / 2:.1f}px;top:{y - diameter / 2:.1f}px;width:{diameter:.1f}px;height:{diameter:.1f}px;'
            f'--a:{appear:.3f}s;--o:{gone:.3f}s"></div>')


# ---------------------------------------------------------------------------------------------------------------------------------------------
def filles_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 6 : un aveu, donc presque rien. Une frise d'âges (12 et 13 en anneaux vides, 19 en point rouge) ; DIFFERENT devient DELAY, qui s'étire pendant que le
    point s'éloigne ; la frise revient avec les anneaux ; « we didn't know » en voix rapportée, et le point se pose."""
    cfg = card.get("reglages", {})
    x_age = lambda age: 140.0 + (age - 10) * 80.0
    y_rule, ring_d, label_fs, label_y = 300.0, 34.0, 52.0, 372.0
    css, layers, graphics, events, changes, k = STORIES2_CSS, [], [], [], [], track

    def frise(cid: str, begin: float, end: float, draw_at: float, rings: list, dot_age: tuple = None) -> None:
        nonlocal k
        off = end - begin
        cells = age_rule_cells(x_age, begin, draw_at, off, y_rule)
        for age, t in rings:
            cells += ring_cell(x_age(age), y_rule, ring_d, t - begin, off)
            cells += word_cell(str(age), x_age(age) - bahn_width(str(age), label_fs) / 2, label_y, label_fs, PAPER, t - begin, off)
        if dot_age:
            age, t = dot_age
            cells += word_cell(str(age), x_age(age) - bahn_width(str(age), label_fs) / 2, label_y, label_fs, PAPER, t - begin, off)
        layers.append(X.layer(cid, begin, end + OUT_S + .05, k, Z_UI, cells))
        k += 1

    # --- A. la frise de l'ouverture et des trois filles : 12 et 13 anneaux vides, 19 point rouge ------------------------------------------------
    end_a = rows[1]["t1"] + .06
    t12, t13 = W(rows, "12", 1, 0, 0)["start"] - LEAD_S, W(rows, "13", 1, 0, 0)["start"] - LEAD_S
    t19 = W(rows, "19")["start"] - LEAD_S
    frise("fr0", 0.0, end_a, .12, [(12, t12), (13, t13)], (19, t19))
    tl = Timeline(pop_state((x_age(19), y_rule)))
    pop(tl, t19)
    tl.tween(end_a, end_a + OUT_S, EASE_IN, op=0.0)
    layer, extra = dot_layer("rd_19", tl, t19 - .02, end_a + OUT_S + .05, k, uid="f19")
    layers.append(layer)
    css += extra
    k += 1
    events += [("tic", t12 + LEAD_S), ("tic", t13 + LEAD_S), ("tic", t19 + LEAD_S)]
    graphics += [.12, t12, t13, t19]
    changes += [.12, t19]

    # --- B. DIFFERENT devient DELAY, qui s'étire ; le point s'éloigne (« as long as possible ») --------------------------------------------------
    r_delay = row_with(rows, "delay")
    t_diff, t_delay = W(rows, "different")["start"] - LEAD_S, W(rows, "delay")["start"] - LEAD_S
    t_long, t_poss = W(rows, "long", 1, r_delay, r_delay)["start"], W(rows, "possible")["end"]
    end_b = rows[r_delay]["t1"] + .06
    begin_b = t_diff - .02
    off = end_b - begin_b
    fs, base_y, spread = 132.0, 330.0, 22.0
    cap = CAP_EM * fs
    cells = word_cell("DIFFERENT", centred("DIFFERENT", fs), base_y, fs, PAPER, t_diff - begin_b, None, up=t_delay - begin_b - .06)
    letters, gap = "DELAY", 12.0
    widths = [bahn_width(c, fs) for c in letters]
    total = sum(widths) + gap * (len(letters) - 1)
    left = 540 - total / 2
    offsets = [-2 * spread, -spread, 0.0, spread, 2 * spread]
    start = t_long - begin_b
    for n, (char, width, shift) in enumerate(zip(letters, widths, offsets)):
        css += f"@keyframes dl-{n}{{from{{transform:translateX(0)}}to{{transform:translateX({shift:.0f}px)}}}}\n"
        move = f"animation:dl-{n} 1.1s {CSS_POP} {start:.3f}s both;"
        cells += letter_cell(char, left, base_y - BAHN_BASE_EM * fs, width, fs, PAPER, t_delay - begin_b + n * STAGGER_S, off, move)
        left += width + gap
    layers.append(X.layer("dy0", begin_b, end_b + OUT_S + .05, k, Z_UI, cells))
    k += 1
    x_start, y_cap = 540 + total / 2 + 2 * spread + 56, base_y - cap / 2
    tl = Timeline(pop_state((x_start, y_cap)))
    t_pop = t_delay + .18
    pop(tl, t_pop)
    tl.tween(t_long, max(t_poss, t_long + .5), EASE_TRAVEL, x=1030.0)
    tl.tween(end_b, end_b + OUT_S, EASE_IN, op=0.0)
    layer, extra = dot_layer("rd_dl", tl, t_pop - .02, end_b + OUT_S + .05, k, uid="dl")
    layers.append(layer)
    css += extra
    k += 1
    events += [("tic", t_delay + LEAD_S), ("tic", t_long)]
    graphics += [t_diff, t_delay, t_long]
    changes += [t_diff, t_delay]

    # --- C. la frise revient (les âges refusés), avec les deux anneaux --------------------------------------------------------------------------
    r6 = row_with(rows, "accounts")
    begin_c, end_c = rows[r6]["t0"], rows[r6]["t1"] + .06
    t12b, t13b = W(rows, "12", 1, r6, r6)["start"] - LEAD_S, W(rows, "13", 1, r6, r6)["start"] - LEAD_S
    frise("fr1", begin_c, end_c, begin_c + .1, [(12, t12b), (13, t13b)])
    events += [("tic", t12b + LEAD_S), ("tic", t13b + LEAD_S)]
    graphics += [begin_c + .1, t12b, t13b]
    changes += [begin_c + .1, t12b, t13b, end_c]

    # --- D. la phrase rapportée à la fin ; le point se pose après « know » -----------------------------------------------------------------------
    w = rows[-1]["_words"]
    sentence, fs_v, d_final = "we didn't know", 92.0, float(cfg.get("point_final_d", 26))
    t_voice, t_dot = w[1]["start"] - LEAD_S, w[-1]["end"] + .15
    left_v = 540 - serif_width(sentence, fs_v) / 2
    body = serif_cell(sentence, left_v, 330.0, fs_v, PAPER, 0.0) + pop_cell(left_v + serif_width(sentence, fs_v) + .10 * fs_v + d_final / 2, 330.0 - d_final / 2, d_final, t_dot - t_voice)
    layers.append(X.layer("vx6", t_voice, duration, k, Z_UI, body))
    k += 1
    graphics += [t_voice, t_dot]
    changes += [t_voice]
    print(f"filles : frises {len(layers)} calques, DELAY {fs:.0f} px, point final {d_final:.0f} px")
    return {"layers": layers, "css": css, "graphics": graphics, "changes": changes, "events": events, "tracks": k - track}


# ---------------------------------------------------------------------------------------------------------------------------------------------
def produit_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 7 : THE CONTENT barré par un filet rouge, THE PRODUCT dessous avec le point ; la fenêtre (le mécanisme : une rangée d'anneaux où le point tombe au
    hasard) ; la règle d'âge où le point glisse vers 15, se vide à « harder », puis recule de deux pas à « younger and younger »."""
    css, layers, graphics, events, changes, k = STORIES2_CSS, [], [], [], [], track

    # --- A. content / product ------------------------------------------------------------------------------------------------------------------
    end_a = rows[0]["t1"] + .06
    t_content = W(rows, "content")["start"] - LEAD_S
    t_about = W(rows, "about", 2, 0, 0)["start"]
    t_product = W(rows, "product", 1, 0, 0)["start"] - LEAD_S
    fs, x0, base1, base2 = 96.0, 130.0, 250.0, 360.0
    cap = CAP_EM * fs
    off = end_a - 0.0
    width1, width2 = bahn_width("THE CONTENT", fs), bahn_width("THE PRODUCT", fs)
    cells = rule_cell(72, 1008, base1 + 14, .12, off)
    cells += word_cell("THE CONTENT", x0, base1, fs, PAPER, t_content, off, extra=f"tx-grey .25s linear {t_about + .3:.3f}s forwards")
    cells += rule_cell(x0 - 12, x0 + width1 + 12, base1 - cap / 2, t_about, off, colour=SIGNAL, thick=8.0, grey_at=t_product)
    cells += rule_cell(72, 1008, base2 + 14, t_product - .05, off)
    cells += word_cell("THE PRODUCT", x0, base2, fs, PAPER, t_product, off)
    cells += pop_cell(x0 + width2 + 50, base2 - cap / 2, DOT_SMALL, t_product + .3)
    layers.append(X.layer("cp0", 0.0, end_a + OUT_S + .05, k, Z_UI, cells))
    k += 1
    events += [("tic", t_content + LEAD_S), ("tic", t_product + LEAD_S)]
    graphics += [.12, t_content, t_about, t_product, t_product + .3]
    changes += [.12, t_content, t_about, t_product]

    # --- B. la fenêtre : le mécanisme (le point tombe, au hasard, d'un anneau à l'autre) ----------------------------------------------------------
    rp = row_with(rows, "intermittent")
    t_panel, t_shut = rows[rp]["t0"], window_end(rows, rp, blocks)
    hops = [("intermittent", 1), ("variable", 4), ("reward", 2), ("systems", 5), ("likes", 0), ("notifications", 3)]
    when = [W(rows, token, 1, rp, rp)["start"] for token, _ in hops]
    fs_w, y_ring, ring_d = 104.0, 1470.0, 88.0
    base_a, pitch_w = 1215.0, .9 * 104.0
    ring_x = [150.0 + 156.0 * i for i in range(6)]
    t_b1, t_b2 = when[0] - LEAD_S - t_panel, when[4] - LEAD_S - t_panel
    sep = line_box(72, 1008, base_a + pitch_w + 26)
    block1a = static_cell("INTERMITTENT", 72, base_a, fs_w, PAPER)
    block1b = static_cell("VARIABLE REWARD", 72, base_a + pitch_w, fs_w, PAPER) + sep
    t_vr = when[1] - LEAD_S - t_panel
    block2 = static_cell("LIKES AND", 72, base_a, fs_w, PAPER) + static_cell("NOTIFICATIONS", 72, base_a + pitch_w, fs_w, PAPER) + sep
    rings = "".join(f'<div class="rgs" style="left:{x - ring_d / 2:.1f}px;top:{y_ring - ring_d / 2:.1f}px;width:{ring_d}px;height:{ring_d}px"></div>' for x in ring_x)
    inner = panel_cell(0.0) + fade_box(block1a, t_b1, t_b2) + fade_box(block1b, t_vr, t_b2) + fade_box(block2, t_b2) + fade_box(rings, t_b1)
    layers.append(X.layer("win0", t_panel, t_shut, k, Z_PANEL, inner))
    k += 1
    tl = Timeline(pop_state((ring_x[hops[0][1]], y_ring)))
    pop(tl, when[0] - LEAD_S)
    previous = when[0]
    for t, (_token, index) in zip(when[1:], hops[1:]):
        duration_hop = min(TRAVEL_S, t - previous - .06)
        tl.tween(t - duration_hop, t, EASE_TRAVEL, x=ring_x[index])
        previous = t
    layer, extra = dot_layer("rd_win", tl, when[0] - LEAD_S - .02, t_shut, k, uid="win")
    layers.append(layer)
    css += extra
    k += 1
    events += [("scene", t_panel), ("tic", when[0]), ("tic", when[2]), ("tic", when[5])]
    graphics += [t_panel, t_panel + t_b1 + LEAD_S, *when[1:]]
    changes += [t_panel, t_panel + t_vr, t_panel + t_b2, t_shut]

    # --- C. la règle d'âge : le point glisse vers 15, se vide à « harder », recule de deux pas ------------------------------------------------------
    r5, r6 = row_with(rows, "neuroscience"), row_with(rows, "optimizing")
    begin_d = rows[r5]["t0"]
    x_age = lambda age: 140.0 + (age - 10) * 80.0
    t_neuro = W(rows, "neuroscience")["start"]
    t15 = W(rows, "15", 1, r5, r5)["start"]
    t_harder, t_opt = W(rows, "harder")["start"], W(rows, "optimizing")["start"]
    y1, y2 = W(rows, "younger", 1, r6, r6)["start"], W(rows, "younger", 2, r6, r6)["start"]
    cells = age_rule_cells(x_age, begin_d, begin_d + .05, duration - begin_d + 1.0)
    cells += word_cell("15", x_age(15) - bahn_width("15", 52) / 2, 372.0, 52.0, PAPER, t15 - LEAD_S - begin_d)
    layers.append(X.layer("ag0", begin_d, duration, k, Z_UI, cells))
    k += 1
    tl = Timeline(pop_state((x_age(19), 300.0)))
    pop(tl, t_neuro - LEAD_S)
    tl.tween(t15 - TRAVEL_S, t15, EASE_TRAVEL, x=x_age(15))
    tl.tween(t_harder, t_harder + .22, EASE_POP, fill=0.0, mix=1.0)
    tl.tween(t_harder + .08, t_harder + .3, EASE_TRAVEL, gap=GAP_DEG)
    tl.tween(t_opt - .3, t_opt - .06, EASE_TRAVEL, gap=0.0)
    tl.tween(t_opt - .26, t_opt - .04, EASE_POP, fill=1.0, mix=0.0)
    tl.tween(y1 - TRAVEL_S, y1, EASE_TRAVEL, x=x_age(13))
    tl.tween(y2 - min(TRAVEL_S, y2 - y1 - .06), y2, EASE_TRAVEL, x=x_age(11))
    layer, extra = dot_layer("rd_age", tl, t_neuro - LEAD_S - .02, duration, k, uid="age")
    layers.append(layer)
    css += extra
    k += 1
    events += [("tic", t_neuro), ("tic", t15), ("tic_vide", t_harder), ("tic", t_opt), ("tic", y1), ("tic", y2)]
    graphics += [begin_d + .05, t_neuro, t15, t_harder, t_opt, y1, y2]
    changes += [t_neuro, t15, t_harder, t_opt, y1]
    print(f"produit : {len(layers)} calques, fenêtre {t_panel:.2f} -> {t_shut:.2f} s")
    return {"layers": layers, "css": css, "graphics": graphics, "changes": changes, "events": events, "tracks": k - track}


# ---------------------------------------------------------------------------------------------------------------------------------------------
def verdict_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 8 : LOST derrière la tête dès l'image 0 (carte) ; SNAPCHAT et TIKTOK barrés puis grisés ; la fenêtre où une barre de 6 se scinde en 3 et 3 (la moitié des
    preuves passe au rouge) ; le point rouge arrive à « punish »."""
    cfg = card.get("reglages", {})
    home = tuple(cfg.get("maison", [972, 330]))
    css, layers, graphics, events, changes, k = STORIES2_CSS, [], [], [], [], track

    # --- A. SNAPCHAT / TIKTOK barrés, puis grisés ------------------------------------------------------------------------------------------------
    r2 = row_with(rows, "snapchat")
    begin, end = rows[r2]["t0"], rows[r2]["t1"] + .06
    off = end - begin
    t_sn, t_tk = W(rows, "snapchat")["start"] - LEAD_S, W(rows, "tick")["start"] - LEAD_S
    t_set, t_grey = W(rows, "settled")["start"], W(rows, "disclosed")["start"] - .05
    fs, x0 = 92.0, 130.0
    cap = CAP_EM * fs
    cells = ""
    for text, base, appear, strike_at in (("SNAPCHAT", 250.0, t_sn, t_set), ("TIKTOK", 350.0, t_tk, t_set + .12)):
        width = bahn_width(text, fs)
        cells += word_cell(text, x0, base, fs, PAPER, appear - begin, off, extra=f"tx-grey .3s linear {t_grey - begin:.3f}s forwards")
        cells += rule_cell(x0 - 10, x0 + width + 10, base - cap / 2, strike_at - begin, off, colour=SIGNAL, thick=8.0, grey_at=t_grey - begin)
    layers.append(X.layer("st0", begin, end + OUT_S + .05, k, Z_UI, cells))
    k += 1
    events += [("tic", t_sn + LEAD_S), ("tic", t_tk + LEAD_S), ("tic_vide", t_set)]
    graphics += [t_sn, t_tk, t_set, t_set + .12, t_grey]
    changes += [t_sn, t_set, t_grey]
    r_lost = row_with(rows, "then")
    graphics.append(W(rows, "lost", 1, r_lost, r_lost)["start"])

    # --- B. la fenêtre : 6 millions, scindés en 3 et 3, la seconde moitié (les preuves) en rouge ---------------------------------------------------
    rw = row_with(rows, "pay")
    t_panel, t_shut = rows[rw]["t0"], window_end(rows, rw, blocks)
    t_six, t3a = W(rows, "six", 1, rw, rw)["start"] - LEAD_S, W(rows, "three", 1, rw, rw)["start"] - LEAD_S
    t_actual = W(rows, "actual", 1, rw, rw)["start"] - LEAD_S
    t3b, t_evidence = W(rows, "three", 2, rw, rw)["start"] - LEAD_S, W(rows, "evidence", 1, rw, rw)["start"] - LEAD_S
    rel = lambda t: t - t_panel
    y_bar, thick = 1345.0, 64.0
    fs_t, fs_s = 84.0, 44.0
    cells = panel_cell(0.0)
    cells += rule_cell(72, 1008, y_bar, rel(t_six), None, thick=thick)
    cells += f'<div class="gp" style="left:528px;top:{y_bar - thick / 2 - 1:.1f}px;width:24px;height:{thick + 2:.1f}px;--a:{rel(t3a):.3f}s"></div>'
    cells += rule_cell(552, 1008, y_bar, rel(t_evidence), None, colour=SIGNAL, thick=thick)
    cells += word_cell("6 MILLION", 72, 1290.0, fs_t, PAPER, rel(t_six), None, up=rel(t3a) - .06)
    cells += word_cell("3 MILLION", 72, 1290.0, fs_t, PAPER, rel(t3a))
    cells += word_cell("3 MILLION", 552, 1290.0, fs_t, PAPER, rel(t3b))
    cells += word_cell("ACTUAL DAMAGES", 72, 1425.0, fs_s, GREY, rel(t_actual))
    cells += word_cell("THE EVIDENCE WAS SO BAD", 552, 1425.0, fs_s, GREY, rel(t_evidence))
    layers.append(X.layer("win1", t_panel, t_shut, k, Z_PANEL, cells))
    k += 1
    events += [("scene", t_panel), ("tic", t_six + LEAD_S), ("tic", t3a + LEAD_S), ("tic_vide", t_evidence + LEAD_S)]
    graphics += [t_panel, t_six, t3a, t_actual, t3b, t_evidence]
    changes += [t_panel, t3a, t_evidence, t_shut]

    # --- C. « another » : le point rouge arrive (après le PUNISH rouge des sous-titres, jamais avec) et reste --------------------------------------------------------------------------------------------
    t_punish = W(rows, "another")["start"] - LEAD_S
    tl = Timeline(pop_state(home))
    pop(tl, t_punish)
    layer, extra = dot_layer("rd_pu", tl, t_punish - .02, duration, k, uid="pu")
    layers.append(layer)
    css += extra
    k += 1
    events += [("tic", t_punish + LEAD_S)]
    graphics += [t_punish]
    changes += [t_punish]
    print(f"verdict : {len(layers)} calques, fenêtre {t_panel:.2f} -> {t_shut:.2f} s")
    return {"layers": layers, "css": css, "graphics": graphics, "changes": changes, "events": events, "tracks": k - track}


# ---------------------------------------------------------------------------------------------------------------------------------------------
def enfants_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 9 : le point seul à l'image 0 ; il va se poser à côté de KIDS, puis d'ADULTS (qui le remplace en plus grand) ; MUSICALLY se réécrit en TIKTOK ; la chaîne
    GAMIFICATION, VIDEO GAMES, GAMBLING : le point descend de l'une à l'autre et se pose à la fin."""
    cfg = card.get("reglages", {})
    home = tuple(cfg.get("maison", [972, 330]))
    css, layers, graphics, events, changes, k = STORIES2_CSS, [], [], [], [], track

    # --- A. le point seul, KIDS puis ADULTS -------------------------------------------------------------------------------------------------------
    end_a = rows[0]["t1"] + .06
    t_kids, t_adults = W(rows, "kids", 1, 0, 0)["start"] - LEAD_S, W(rows, "adults", 1, 0, 0)["start"] - LEAD_S
    fs_k, fs_a, base_k, base_a = 150.0, 190.0, 330.0, 346.0
    begin = 0.0
    off = end_a - begin
    cells = word_cell("KIDS", centred("KIDS", fs_k), base_k, fs_k, PAPER, t_kids - begin, None, up=t_adults - begin - .06)
    cells += word_cell("ADULTS", centred("ADULTS", fs_a), base_a, fs_a, PAPER, t_adults - begin, off)
    layers.append(X.layer("ka0", begin, end_a + OUT_S + .05, k, Z_UI, cells))
    k += 1
    x_kids = 540 + bahn_width("KIDS", fs_k) / 2 + 52
    x_adults = 540 + bahn_width("ADULTS", fs_a) / 2 + 56
    tl = Timeline(pop_state(home))
    pop(tl, .04)
    tl.tween(t_kids, t_kids + BACK_S, EASE_TRAVEL, x=x_kids, y=base_k - CAP_EM * fs_k / 2)
    tl.tween(t_adults + .02, t_adults + .02 + TRAVEL_S, EASE_TRAVEL, x=x_adults, y=base_a - CAP_EM * fs_a / 2, d=DOT_SMALL + 8)
    tl.tween(end_a, end_a + OUT_S, EASE_IN, op=0.0)
    layer, extra = dot_layer("rd_ka", tl, 0.0, end_a + OUT_S + .05, k, uid="ka")
    layers.append(layer)
    css += extra
    k += 1
    events += [("tic", .04), ("tic", t_kids + LEAD_S), ("tic", t_adults + LEAD_S)]
    graphics += [.04, t_kids, t_adults]
    changes += [.04, t_kids, t_adults]

    # --- A2. la phrase revient : le point revient avec elle (D11), puis grossit à « adults » -----------------------------------------------------
    again = [i for i, row in enumerate(rows) if any(C.token(w["text"]) == "adults" for w in row["_words"])][1]
    t_k2 = W(rows, "kids", 1, again, again)["start"] - LEAD_S
    t_a2 = W(rows, "adults", 1, again, again)["start"]
    end_r = rows[again]["t1"] + .06
    tl = Timeline(pop_state(home))
    pop(tl, t_k2)
    tl.tween(t_a2, t_a2 + .22, EASE_POP, d=DOT_SMALL + 16)
    tl.tween(end_r, end_r + OUT_S, EASE_IN, op=0.0)
    layer, extra = dot_layer("rd_k2", tl, t_k2 - .02, end_r + OUT_S + .05, k, uid="k2")
    layers.append(layer)
    css += extra
    k += 1
    events += [("tic", t_k2 + LEAD_S), ("tic", t_a2)]
    graphics += [t_k2, t_a2]
    changes += [t_k2, t_a2]

    # --- B. MUSICALLY se réécrit en TIKTOK -------------------------------------------------------------------------------------------------------
    rm = row_with(rows, "musically")
    begin_b, end_b = rows[rm]["t0"], rows[rm]["t1"] + .06
    t_music = W(rows, "musically", 1, rm, rm)["start"] - LEAD_S
    t_tt = W(rows, "tiktok", 1, rm, rm)["start"] - LEAD_S
    fs, base = 120.0, 330.0
    old, new = "MUSICALLY", "TIKTOK"
    left_old, left_new = centred(old, fs), centred(new, fs)
    swap = t_tt - .32
    cells = letter_cells(old, left_old, base, fs, PAPER, [t_music - begin_b] * len(old), [swap - begin_b + .03 * n for n in range(len(old))])
    cells += letter_cells(new, left_new, base, fs, PAPER, [t_tt - begin_b + .03 * n - .1 for n in range(len(new))])
    layers.append(X.layer("mt0", begin_b, end_b + OUT_S + .05, k, Z_UI, cells))
    k += 1
    events += [("tic", t_music + LEAD_S), ("tic", t_tt + LEAD_S)]
    graphics += [t_music, swap, t_tt]
    changes += [t_music, swap]

    # --- C. la chaîne : GAMIFICATION <- VIDEO GAMES <- GAMBLING ; le point descend, puis se pose ---------------------------------------------------
    rc = row_with(rows, "gamification")
    begin_c = rows[rc]["t0"]
    t_g, t_v = W(rows, "gamification")["start"] - LEAD_S, W(rows, "video", 1, rc, rc)["start"] - LEAD_S
    t_b, t_same = W(rows, "gambling")["start"] - LEAD_S, W(rows, "same")["start"]
    t_psy = W(rows, "psychology")["start"]
    fs, x0 = 84.0, 150.0
    bases = [215.0, 305.0, 395.0]
    cap = CAP_EM * fs
    cells = ""
    for text, base, appear, dim in (("GAMIFICATION", bases[0], t_g, True), ("VIDEO GAMES", bases[1], t_v, True), ("GAMBLING", bases[2], t_b, False)):
        extra_anim = f"tx-dim .3s linear {t_same - begin_c:.3f}s forwards" if dim else ""
        cells += word_cell(text, x0, base, fs, PAPER, appear - begin_c, None, extra=extra_anim)
    layers.append(X.layer("ch0", begin_c, duration, k, Z_UI, cells))
    k += 1
    x_dot = x0 - 44
    ys = [b - cap / 2 for b in bases]
    tl = Timeline(pop_state((x_dot, ys[0])))
    pop(tl, t_g)
    tl.tween(t_v - TRAVEL_S + .1, t_v + .06, EASE_TRAVEL, y=ys[1])
    tl.tween(t_b - TRAVEL_S + .1, t_b + .06, EASE_TRAVEL, y=ys[2])
    x_end = x0 + bahn_width("GAMBLING", fs) + 50
    tl.tween(t_psy - .3, t_psy + .15, EASE_TRAVEL, x=x_end)
    layer, extra = dot_layer("rd_ch", tl, t_g - .02, duration, k, uid="ch")
    layers.append(layer)
    css += extra
    k += 1
    events += [("tic", t_g + LEAD_S), ("tic", t_v + LEAD_S), ("tic", t_b + LEAD_S), ("tic", t_psy)]
    graphics += [t_g, t_v, t_b, t_same, t_psy]
    changes += [t_g, t_v, t_b, t_same]
    print(f"enfants : {len(layers)} calques")
    return {"layers": layers, "css": css, "graphics": graphics, "changes": changes, "events": events, "tracks": k - track}


# ---------------------------------------------------------------------------------------------------------------------------------------------
def pub_v7(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 10 : AGAINST META sur un filet, puis META ADS ; AGAINST ITSELF dont ITSELF se retourne ; IT fixe et KNOW, PLAY, BEAT, CHANGE qui défilent ; META, PLATFORMS, THE
    BEST, THE MOST ADDICTIVE / SHAREABLE ; THE MOST ADDICTIVE reste seul, et le point se pose."""
    cfg = card.get("reglages", {})
    css, layers, graphics, events, changes, k = STORIES2_CSS, [], [], [], [], track

    # --- A. AGAINST META -> META ADS -> AGAINST ITSELF (le filet est là dès le début) ---------------------------------------------------------------
    end_a = rows[3]["t1"] + .06
    off = end_a
    fs, x0, base = 110.0, 130.0, 250.0
    t_against, t_meta = W(rows, "against", 1, 0, 0)["start"] - LEAD_S, W(rows, "meta", 1, 1, 1)["start"] - LEAD_S
    t_ag2, t_itself = W(rows, "against", 1, 3, 3)["start"] - LEAD_S, W(rows, "itself", 1, 3, 3)["start"] - LEAD_S
    cells = rule_cell(72, 1008, base + 22, .12, off)
    cells += word_cell("AGAINST META", x0, base, fs, PAPER, t_against, None, up=t_meta - .06)
    cells += word_cell("META ADS", x0, base, fs, PAPER, t_meta, None, up=t_ag2 - .06)
    cells += word_cell("AGAINST", x0, base, fs, PAPER, t_ag2, off)
    w_ag = bahn_width("AGAINST", fs)
    w_it = bahn_width("ITSELF", fs)
    top = base - BAHN_BASE_EM * fs
    cells += (f'<div class="tn" style="left:{x0 + w_ag + .3 * fs:.1f}px;top:{top:.1f}px;width:{w_it:.1f}px;height:{BAHN_BOX_EM * fs:.1f}px;--a:{t_itself + .35:.3f}s">'
              + word_cell("ITSELF", 0.0, BAHN_BASE_EM * fs, fs, PAPER, t_itself, off) + "</div>")
    layers.append(X.layer("ag1", 0.0, end_a + OUT_S + .05, k, Z_UI, cells))
    k += 1
    events += [("tic", t_against + LEAD_S), ("tic", t_meta + LEAD_S), ("tic", t_ag2 + LEAD_S), ("tic_vide", t_itself + .35)]
    graphics += [.12, t_against, t_meta, t_ag2, t_itself, t_itself + .35]
    changes += [.12, t_against, t_meta, t_ag2, t_itself + .35]

    # --- B. IT fixe ; KNOW, PLAY, BEAT, CHANGE qui défilent ----------------------------------------------------------------------------------------
    r4 = row_with(rows, "play")
    begin_b, end_b = rows[r4]["t0"], rows[r4]["t1"] + .06
    off = end_b - begin_b
    t_know = W(rows, "know", 1, r4, r4)["start"] - LEAD_S
    t_play, t_beat = W(rows, "play", 1, r4, r4)["start"] - LEAD_S, W(rows, "beat", 1, r4, r4)["start"] - LEAD_S
    t_change = W(rows, "change", 2, r4, r4)["start"] - LEAD_S
    fs_c = 120.0
    verbs = ["KNOW", "PLAY", "BEAT", "CHANGE"]
    widest = max(bahn_width(v, fs_c) for v in verbs)
    left_v = 540 - (widest + .3 * fs_c + bahn_width("IT", fs_c)) / 2
    left_it = left_v + widest + .3 * fs_c
    times = [t_know, t_play, t_beat, t_change]
    cells = word_cell("IT", left_it, 300.0, fs_c, PAPER, t_know - begin_b, off)
    for n, (verb, at) in enumerate(zip(verbs, times)):
        up = times[n + 1] - begin_b - .06 if n < 3 else None
        cells += word_cell(verb, left_it - .3 * fs_c - bahn_width(verb, fs_c), 300.0, fs_c, SIGNAL if verb == "CHANGE" else PAPER, at - begin_b, off if n == 3 else None, up=up)
    layers.append(X.layer("cy0", begin_b, end_b + OUT_S + .05, k, Z_UI, cells))
    k += 1
    events += [("tic", t_know + LEAD_S), ("tic", t_play + LEAD_S), ("tic", t_beat + LEAD_S), ("tic", t_change + LEAD_S)]
    graphics += times
    changes += times

    # --- C. META, PLATFORMS, THE BEST, THE MOST ADDICTIVE / SHAREABLE, puis THE MOST ADDICTIVE seul et le point -------------------------------------
    r6, r7 = row_with(rows, "advertise"), len(rows) - 1
    begin_c = rows[r6]["t0"]
    t_m, t_pl = W(rows, "meta", 1, r6, r6)["start"] - LEAD_S, W(rows, "platforms", 1, r6, r6)["start"] - LEAD_S
    t_best, t_most1 = W(rows, "best", 1, r6, r6)["start"] - LEAD_S, W(rows, "most", 1, r6, r6)["start"] - LEAD_S
    t_add, t_share = W(rows, "addictive", 1, r6, r6)["start"] - LEAD_S, W(rows, "shareable", 1, r6, r6)["start"] - LEAD_S
    t_final = rows[r7]["t0"] + .02
    t_end = rows[r7]["_words"][-1]["end"] + .15
    fs_m, g = 96.0, .28 * 96.0
    w_the, w_most = bahn_width("THE", fs_m), bahn_width("MOST", fs_m)
    wide = max(bahn_width("ADDICTIVE", fs_m), bahn_width("SHAREABLE", fs_m))
    left_the = 540 - (w_the + g + w_most + g + wide) / 2
    slot1, slot2 = left_the + w_the + g, left_the + w_the + g + w_most + g
    rel = lambda t: t - begin_c
    cells = word_cell("META", centred("META", fs_m), 330.0, fs_m, PAPER, rel(t_m), None, up=rel(t_pl) - .06)
    cells += word_cell("PLATFORMS", centred("PLATFORMS", fs_m), 330.0, fs_m, PAPER, rel(t_pl), None, up=rel(t_best) - .06)
    cells += word_cell("THE", left_the, 330.0, fs_m, PAPER, rel(t_best))
    cells += word_cell("BEST", slot1, 330.0, fs_m, PAPER, rel(t_best), None, up=rel(t_most1) - .06)
    cells += word_cell("MOST", slot1, 330.0, fs_m, PAPER, rel(t_most1))
    cells += word_cell("ADDICTIVE", slot2, 330.0, fs_m, SIGNAL, rel(t_add), None, up=rel(t_share) - .06)
    cells += word_cell("SHAREABLE", slot2, 330.0, fs_m, PAPER, rel(t_share), None, up=rel(t_final) - .06)
    cells += word_cell("ADDICTIVE", slot2, 330.0, fs_m, SIGNAL, rel(t_final))
    d_final = float(cfg.get("point_final_d", 30))
    cells += pop_cell(slot2 + bahn_width("ADDICTIVE", fs_m) + .12 * fs_m + d_final / 2, 330.0 - d_final / 2, d_final, rel(t_end))
    layers.append(X.layer("mo0", begin_c, duration, k, Z_UI, cells))
    k += 1
    moments = [t_m, t_pl, t_best, t_most1, t_add, t_share, t_final, t_end]
    events += [("tic", t_m + LEAD_S), ("tic", t_best + LEAD_S), ("tic", t_add + LEAD_S), ("tic", t_share + LEAD_S)]
    graphics += moments
    changes += moments[:-1]
    print(f"pub : {len(layers)} calques")
    return {"layers": layers, "css": css, "graphics": graphics, "changes": changes, "events": events, "tracks": k - track}


STORIES.update({"filles_v7": filles_v7, "produit_v7": produit_v7, "verdict_v7": verdict_v7, "enfants_v7": enfants_v7, "pub_v7": pub_v7})
