"""Histoire v8 du clip 7 (rythme A amélioré) : même montage que la v7, mais chaque mot-clé a son effet, une impulsion toutes les 0,7 s environ.

Voir plans_v7_redesign/15_PROPOSITION_V8_UN_EFFET_PAR_MOT.md. Les instants viennent tous des mots dits : un effet tombe sur son mot, jamais avant.
"""
from v7_kit import (CAP_EM, EASE_POP, EASE_TRAVEL, GAP_DEG, GREY, LEAD_S, OUT_S, PAPER, SIGNAL, TRAVEL_S, Timeline, bahn_width, dot_layer, fade_box, line_box,
                    panel_cell, pop, pop_cell, pop_state, rule_cell, serif_cell, word_cell)
from v7_stories import STORIES, window_end
from v7_stories2 import STORIES2_CSS, W, age_rule_cells, ring_cell, row_with
from v8_fx import (Stage, arrow, bars, counter, drop, flashes, num_width, pulse_anim, ring_pulse, shake, shrink_anim, spread_word, stamp, typed)


def produit_v8(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += STORIES2_CSS
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    x_age = lambda age: 140.0 + (age - 10) * 80.0
    rt = lambda token: row_with(rows, token)

    # --- A. « this isn't about first amendment rights or the content, it's about the product » ------------------------------------------------------
    end = rows[0]["t1"] + .06
    t_first, t_or = R("first", 1, 0, 0)["start"] - LEAD_S, R("or", 1, 0, 0)["start"]
    t_content, t_about2 = R("content", 1, 0, 0)["start"] - LEAD_S, R("about", 2, 0, 0)["start"]
    t_product = R("product", 1, 0, 0)["start"] - LEAD_S
    fs, x0, base1, base2 = 96.0, 130.0, 262.0, 362.0
    cap = CAP_EM * fs
    w1, w2 = bahn_width("THE CONTENT", fs), bahn_width("THE PRODUCT", fs)
    w_label = bahn_width("FIRST AMENDMENT RIGHTS", 46.0)
    cells = rule_cell(72, 1008, base1 + 14, .12, end)
    cells += typed("FIRST AMENDMENT RIGHTS", x0, 176.0, 46.0, GREY, t_first, gone=end)
    cells += rule_cell(x0 - 8, x0 + w_label + 8, 176.0 - 16, t_or, end, colour=PAPER, thick=4.0)
    cells += word_cell("THE CONTENT", x0, base1, fs, PAPER, t_content, end, extra=f"tx-grey .25s linear {t_about2 + .3:.3f}s forwards")
    cells += rule_cell(x0 - 12, x0 + w1 + 12, base1 - cap / 2, t_about2, end, colour=SIGNAL, thick=8.0, grey_at=t_product)
    cells += rule_cell(72, 1008, base2 + 14, t_product - .05, end)
    cells += word_cell("THE PRODUCT", x0, base2, fs, PAPER, t_product, end)
    cells += pop_cell(x0 + w2 + 50, base2 - cap / 2, 40.0, t_product + .3)
    st.layer("p0", 0.0, end, cells)
    for t, snd, ch in ((.12, None, True), (t_first, "tic", False), (t_or, "detail", False), (t_content, "tic", True), (t_about2, "detail", True), (t_product, "tic", True)):
        st.beat(t, snd, ch)

    # --- B. « they're saying the product was designed in a way that's defective » -----------------------------------------------------------------------
    begin, end = rows[1]["t0"], rows[1]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_say, t_des, t_def = R("saying", 1, 1, 1)["start"] - LEAD_S, R("designed", 1, 1, 1)["start"] - LEAD_S, R("defective", 1, 1, 1)["start"]
    cells = serif_cell("they're saying", 96.0, 196.0, 56.0, PAPER, rel(t_say), rel(t_def))
    cells += typed("DESIGNED", 96.0, 288.0, 96.0, PAPER, rel(t_des), gone=off)
    cells += shake(stamp(st, "DEFECTIVE", 700.0, 252.0, 80.0, SIGNAL, rel(t_def), off, rot=-4.0), [rel(t_def) + .12])
    st.layer("p1", begin, end, cells)
    flashes(st, "fl_p1", [(t_def + .12, 3, PAPER, .26)])
    st.beat(t_say, "tic", True)
    st.beat(t_des, "tic")
    st.beat(t_def + .1, "mot", True)

    # --- C. « things in the design that make it very addictive for children » : DESIGN -> ADDICTIVE (qui pulse) -> CHILDREN (qui tombe) ----------------
    begin, end = rows[2]["t0"], rows[2]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_dg, t_mk = R("design", 1, 2, 2)["start"] - LEAD_S, R("make", 1, 2, 2)["start"]
    t_ad, t_ch = R("addictive", 1, 2, 2)["start"] - LEAD_S, R("children", 1, 2, 2)["start"] - LEAD_S
    f3 = 80.0
    x_d = 80.0
    x_a = x_d + bahn_width("DESIGN", f3) + 44
    x_c = x_a + bahn_width("ADDICTIVE", f3) + 44
    cells = rule_cell(72, 1008, 306.0, .05, off)
    cells += word_cell("DESIGN", x_d, 288.0, f3, PAPER, rel(t_dg), off)
    cells += arrow(x_d + bahn_width("DESIGN", f3) + 6, x_a - 6, 262.0, rel(t_mk), off, PAPER, thick=5.0, head=14.0)
    cells += word_cell("ADDICTIVE", x_a, 288.0, f3, SIGNAL, rel(t_ad), off, extra=pulse_anim(st, rel(t_ad) + .3, 3))
    cells += drop(st, "CHILDREN", x_c, 288.0, f3, PAPER, rel(t_ch))
    st.layer("p2", begin, end, cells)
    st.beat(begin + .05)
    st.beat(t_dg, "tic", True)
    st.beat(t_mk, "detail")
    st.beat(t_ad, "tic", True)
    st.beat(t_ch, "mot", True)

    # --- D. « and it's intentionally designed that way » : la cible, la flèche qui s'y plante -----------------------------------------------------------
    begin, end = rows[3]["t0"], rows[3]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_int, t_des2 = R("intentionally", 1, 3, 3)["start"] - LEAD_S, R("designed", 1, 3, 3)["start"] - LEAD_S
    cx, cy = 860.0, 258.0
    cells = ""
    for k, d in enumerate((170.0, 112.0, 54.0)):
        cells += ring_cell(cx, cy, d, rel(t_int) + k * .08, off)
    cells += pop_cell(cx, cy, 22.0, rel(t_int) + .3)
    cells += arrow(96, cx - 6, cy, rel(t_des2), off, PAPER, thick=7.0, head=22.0)
    st.layer("p3", begin, end, shake(cells, [rel(t_des2) + .34]))
    flashes(st, "fl_p3", [(t_des2 + .34, 2, PAPER, .22)])
    st.beat(t_int, "tic", True)
    st.beat(t_des2, "tic")
    st.beat(t_des2 + .34, "mot", True)

    # --- E. la fenêtre : mots tapés, rangée d'anneaux où le point tombe au hasard, chaque anneau réagit -------------------------------------------------
    rp = rt("intermittent")
    t_panel, t_shut = rows[rp]["t0"], window_end(rows, rp, blocks)
    rel = lambda t: t - t_panel
    hops = [("intermittent", 1), ("variable", 4), ("reward", 2), ("systems", 5), ("likes", 0), ("notifications", 3)]
    when = [R(token, 1, rp, rp)["start"] for token, _ in hops]
    fs_w, y_ring, ring_d = 104.0, 1470.0, 88.0
    base_a, pitch_w = 1215.0, .9 * 104.0
    ring_x = [150.0 + 156.0 * i for i in range(6)]
    t_b2 = when[4] - LEAD_S
    cells = panel_cell(0.0)
    cells += typed("INTERMITTENT", 72, base_a, fs_w, PAPER, rel(when[0] - LEAD_S), .03, rel(t_b2))
    cells += typed("VARIABLE REWARD", 72, base_a + pitch_w, fs_w, PAPER, rel(when[1] - LEAD_S), .03, rel(t_b2))
    cells += typed("LIKES AND", 72, base_a, fs_w, PAPER, rel(t_b2), .03)
    cells += typed("NOTIFICATIONS", 72, base_a + pitch_w, fs_w, PAPER, rel(when[5] - LEAD_S), .03)
    cells += fade_box(line_box(72, 1008, base_a + pitch_w + 26), rel(when[0] - LEAD_S))
    rings = "".join(f'<div class="rgs" style="left:{x - ring_d / 2:.1f}px;top:{y_ring - ring_d / 2:.1f}px;width:{ring_d}px;height:{ring_d}px"></div>' for x in ring_x)
    cells += fade_box(rings, rel(when[0] - LEAD_S))
    for (_token, index), t in zip(hops, when):
        cells += ring_pulse(st, ring_x[index], y_ring, ring_d, rel(t))
    st.layer("win3", t_panel, t_shut, cells, z=33)
    tl = Timeline(pop_state((ring_x[hops[0][1]], y_ring)))
    pop(tl, when[0] - LEAD_S)
    previous = when[0]
    for t, (_token, index) in zip(when[1:], hops[1:]):
        hop = min(TRAVEL_S, t - previous - .06)
        tl.tween(t - hop, t, EASE_TRAVEL, x=ring_x[index])
        previous = t
    layer, extra = dot_layer("rd_win3", tl, when[0] - LEAD_S - .02, t_shut, st.k, uid="win3")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    st.beat(t_panel, "scene", True)
    for i, t in enumerate(when):
        st.beat(t, "tic" if i in (0, 2, 5) else None, i in (1, 4))
    st.changes.append(t_shut)

    # --- F. « the younger you are, the more likely you're going to be on this platform forever » : YOUNGER rétrécit, les barres montent, FOREVER s'étire --
    r5 = rt("platform")
    begin, end = rows[r5]["t0"], rows[r5]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_yg, t_more = R("younger", 1, r5, r5)["start"] - LEAD_S, R("more", 1, r5, r5)["start"] - LEAD_S
    t_pf, t_fv = R("platform", 1, r5, r5)["start"] - LEAD_S, R("forever", 1, r5, r5)["start"] - LEAD_S
    cells = rule_cell(72, 1008, 306.0, .05, off)
    cells += word_cell("YOUNGER", 80.0, 288.0, 96.0, PAPER, rel(t_yg), rel(t_fv) - .05, extra=shrink_anim(st, rel(t_yg) + .3))
    cells += bars(st, 440.0, [38.0, 70.0, 104.0], 288.0, 34.0, PAPER, rel(t_more), .12, rel(t_fv) - .05)
    cells += word_cell("PLATFORM", 600.0, 288.0, 96.0, PAPER, rel(t_pf), rel(t_fv) - .05)
    cells += spread_word(st, "FOREVER", 540.0, 288.0, 120.0, PAPER, rel(t_fv), rel(t_fv) + .15, 46.0, 1.1, off)
    st.layer("p5", begin, end, cells)
    st.beat(begin + .05)
    st.beat(t_yg, "tic", True)
    st.beat(t_more, "detail")
    st.beat(t_pf, "tic")
    st.beat(t_fv, "mot", True)

    # --- G. la règle d'âge : neuroscience, 15 qui roule, avant / après 15, le point glisse, se vide à « harder », recule à « younger and younger » -------
    r6, r7 = rt("neuroscience"), rt("optimizing")
    begin_d = rows[r6]["t0"]
    t_neuro, t_before = R("neuroscience", 1, r6, r6)["start"] - LEAD_S, R("before", 1, r6, r6)["start"]
    t15, t_after = R("15", 1, r6, r6)["start"] - LEAD_S, R("after", 1, r6, r6)["start"]
    t_harder, t_opt = R("harder", 1, r6, r6)["start"], R("optimizing", 1, r7, r7)["start"] - LEAD_S
    t_addict = R("addict", 1, r7, r7)["start"] - LEAD_S
    y1, y2 = R("younger", 1, r7, r7)["start"], R("younger", 2, r7, r7)["start"]
    rel = lambda t: t - begin_d
    off = duration - begin_d + 1.0
    t_mid = rows[r7]["t0"] - .02
    cells = age_rule_cells(x_age, begin_d, begin_d + .05, off)
    cells += typed("NEUROSCIENCE", 80.0, 250.0, 56.0, GREY, rel(t_neuro), gone=rel(t_mid))
    cells += rule_cell(x_age(10), x_age(15), 300.0, rel(t_before), None, colour=PAPER, thick=8.0)
    cells += counter(st, 15, x_age(15) - num_width(15, 64.0) / 2, 390.0, 64.0, PAPER, rel(t15), None, dur=.8)
    cells += rule_cell(x_age(15), x_age(20), 300.0, rel(t_after), None, colour=GREY, thick=8.0)
    cells += typed("OPTIMIZING", 80.0, 250.0, 56.0, GREY, rel(t_opt))
    cells += word_cell("ADDICT", 80.0 + bahn_width("OPTIMIZING", 56.0) + 26, 250.0, 56.0, PAPER, rel(t_addict))
    cells += arrow(x_age(15) - 10, x_age(13) + 12, 270.0, rel(y1) - .34, None, PAPER, thick=5.0, head=14.0)
    cells += arrow(x_age(13) - 10, x_age(11) + 12, 270.0, rel(y2) - .34, None, PAPER, thick=5.0, head=14.0)
    st.layer("ag3", begin_d, duration - OUT_S - .05, cells)
    tl = Timeline(pop_state((x_age(19), 300.0)))
    pop(tl, t_neuro)
    tl.tween(t15 - TRAVEL_S + .2, t15 + .2, EASE_TRAVEL, x=x_age(15))
    tl.tween(t_harder, t_harder + .22, EASE_POP, fill=0.0, mix=1.0)
    tl.tween(t_harder + .08, t_harder + .3, EASE_TRAVEL, gap=GAP_DEG)
    tl.tween(t_opt - .3, t_opt - .06, EASE_TRAVEL, gap=0.0)
    tl.tween(t_opt - .26, t_opt - .04, EASE_POP, fill=1.0, mix=0.0)
    tl.tween(y1 - TRAVEL_S, y1, EASE_TRAVEL, x=x_age(13))
    tl.tween(y2 - min(TRAVEL_S, y2 - y1 - .06), y2, EASE_TRAVEL, x=x_age(11))
    layer, extra = dot_layer("rd_age3", tl, t_neuro - .02, duration, st.k, uid="age3")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    for t, snd, ch in ((begin_d + .05, None, True), (t_neuro, "tic", True), (t_before, "detail", False), (t15, "tic", True), (t_after, "detail", False),
                       (t_harder, "tic_vide", True), (t_opt, "tic", True), (t_addict, "detail", False), (y1 - .3, "tic", True), (y2 - .3, "tic", False)):
        st.beat(t, snd, ch)
    print(f"produit v8 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtre {t_panel:.2f} -> {t_shut:.2f} s")
    return st.result()


STORIES.update({"produit_v8": produit_v8})
