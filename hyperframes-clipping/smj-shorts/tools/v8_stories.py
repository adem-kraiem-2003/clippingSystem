"""Histoires v8 « un effet par mot » : prototypes du clip 8 (rythme B, rafale) et du clip 7 (rythme A amélioré).

Même forme que les histoires v7 : chaque fonction renvoie ses calques, son CSS, ses événements graphiques (rythme), ses grands changements et ses sons. Les instants
viennent tous des mots dits (alignement forcé) : un effet tombe sur son mot, jamais avant. Voir plans_v7_redesign/15_PROPOSITION_V8_UN_EFFET_PAR_MOT.md.
"""
from v7_kit import CAP_EM, GREY, LEAD_S, OUT_S, PAPER, SIGNAL, bahn_width, panel_cell, pop_cell, rule_cell, word_cell
from v7_stories import STORIES, window_end
from v7_stories2 import STORIES2_CSS, W
from v8_fx import (Stage, arrow, counter, drop, fall_anim, flashes, num_width, redact, shake, slam, slide_move, stamp, typed)


def verdict_v8(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    """Clip 8 en rythme B : chaque mot-clé a son effet, une impulsion toutes les 0,4 à 0,6 s, des éclairs sur les impacts, un coup sourd par tampon."""
    cfg = card.get("reglages", {})
    home = tuple(cfg.get("maison", [972, 330]))
    st = Stage(track)
    st.css += STORIES2_CSS
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    fs, base = 96.0, 288.0
    cap = CAP_EM * fs

    # --- A. YOUTUBE et META glissent l'un vers l'autre, COURT les écrase, LOST les fait s'effondrer (le mot géant rouge arrive avec la carte) ---------------
    t_y, t_m = R("youtube", 1, 0, 0)["start"] - LEAD_S, R("meta", 1, 0, 0)["start"] - LEAD_S
    t_went, t_court, t_lost = R("went", 1, 0, 0)["start"], R("court", 1, 0, 0)["start"], R("lost", 1, 0, 0)["start"]
    t_fall = t_lost - .20                                    # les noms s'effondrent juste avant le mot géant : jamais les deux ensemble à l'écran
    w_y, w_m = bahn_width("YOUTUBE", fs), bahn_width("META", fs)
    x_y0, x_m0 = 80.0, 1000.0 - w_m
    x_y1, x_m1 = 540 - 30 - w_y, 540 + 30.0
    cells = rule_cell(72, 1008, base + 18, .10, t_fall + .1)
    cells += word_cell("YOUTUBE", x_y0, base, fs, PAPER, t_y, None, extra=fall_anim(st, t_fall, 6.0, .16), move=slide_move(st, x_y1 - x_y0, t_went - .05))
    cells += word_cell("META", x_m0, base, fs, PAPER, t_m, None, extra=fall_anim(st, t_fall + .03, -6.0, .16), move=slide_move(st, x_m1 - x_m0, t_went - .05))
    cells += stamp(st, "COURT", 540, 176.0, 70.0, PAPER, t_court, t_fall)
    st.layer("ct0", 0.0, t_lost + .4, shake(cells, [t_court, t_fall]))
    flashes(st, "fl_a", [(t_court, 3, PAPER, .30), (t_fall, 2, SIGNAL, .35)])
    st.beat(.10, change=True)
    st.beat(t_y, "tic")
    st.beat(t_m, "tic")
    st.beat(t_went)
    st.beat(t_court, "mot", True)
    st.beat(t_lost, change=True)

    # --- B. « some trials / one just happened / a few months ago » : TRIALS tapé, le 1 qui roule, MONTHS AGO avec sa flèche vers le passé ------------------
    begin, end = rows[1]["t0"], rows[2]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_trials = R("trials", 1, 1, 1)["start"] - LEAD_S
    t_one, t_hap = R("one", 1, 2, 2)["start"] - LEAD_S, R("happened", 1, 2, 2)["start"] - LEAD_S
    t_months, t_ago = R("months", 1, 2, 2)["start"] - LEAD_S, R("ago", 1, 2, 2)["start"] - LEAD_S
    x_one = 80 + bahn_width("TRIALS", fs) + 56
    x_hap = x_one + num_width(1, 150.0) + 22
    x_months = 1000 - bahn_width("MONTHS AGO", 64.0)
    cells = rule_cell(72, 1008, base + 18, rel(begin) + .05, off)
    cells += typed("TRIALS", 80, base, fs, PAPER, rel(t_trials), gone=off)
    cells += counter(st, 1, x_one, base, 150.0, PAPER, rel(t_one), off, dur=.45)
    cells += word_cell("JUST HAPPENED", x_hap, base, 44.0, GREY, rel(t_hap), off)
    cells += word_cell("MONTHS AGO", x_months, base, 64.0, PAPER, rel(t_months), off)
    cells += arrow(1000, x_months - 34, base + 38, rel(t_ago), off, PAPER, thick=5.0, head=16.0)
    st.layer("tr0", begin, end, cells)
    st.beat(begin + .05)
    st.beat(t_trials, "tic")
    st.beat(t_one, "tic", True)
    st.beat(t_hap, "detail")
    st.beat(t_months, "tic")
    st.beat(t_ago, "detail", True)

    # --- C. SNAPCHAT et TIKTOK barrés (SETTLED tamponné), puis DISCLOSED que la barre de censure recouvre ----------------------------------------------
    begin, end = rows[3]["t0"], rows[4]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_sn, t_tk = R("snapchat", 1, 3, 3)["start"] - LEAD_S, R("tick", 1, 3, 3)["start"] - LEAD_S
    t_set, t_those, t_disc = R("settled", 1, 3, 3)["start"], R("those", 1, 4, 4)["start"] - LEAD_S, R("disclosed", 1, 4, 4)["start"]
    fs2 = 84.0
    cap2 = CAP_EM * fs2
    bases = {"SNAPCHAT": 252.0, "TIKTOK": 344.0}
    grey = f"tx-grey .3s linear {rel(t_disc):.3f}s forwards"
    cells = word_cell("SNAPCHAT", 80, bases["SNAPCHAT"], fs2, PAPER, rel(t_sn), off, extra=grey)
    cells += word_cell("TIKTOK", 80, bases["TIKTOK"], fs2, PAPER, rel(t_tk), off, extra=grey)
    for text, at in (("SNAPCHAT", t_set), ("TIKTOK", t_set + .12)):
        cells += rule_cell(70, 90 + bahn_width(text, fs2), bases[text] - cap2 / 2, rel(at), off, colour=SIGNAL, thick=8.0, grey_at=rel(t_disc))
    cells += shake(stamp(st, "SETTLED", 700, 232, 66.0, PAPER, rel(t_set) + .08, rows[4]["t0"] - begin - .02, rot=3.0), [rel(t_set) + .22])
    cells += redact("DISCLOSED", 1000 - bahn_width("DISCLOSED", fs2), 252.0, fs2, rel(t_those), rel(t_disc), off)
    st.layer("sc0", begin, end, cells)
    flashes(st, "fl_c", [(t_set + .08, 2, PAPER, .28)])
    st.beat(t_sn, "tic")
    st.beat(t_tk, "tic")
    st.beat(t_set + .08, "mot", True)
    st.beat(t_those)
    st.beat(t_disc, "detail", True)

    # --- D. « and then youtube and meta went to court / and lost » : les deux noms tombent avec du poids, puis s'effondrent à « lost » ---------------------
    begin, end = rows[5]["t0"], rows[6]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_y2, t_m2 = R("youtube", 1, 5, 5)["start"] - LEAD_S, R("meta", 1, 5, 5)["start"] - LEAD_S
    t_c2, t_l2 = R("court", 1, 5, 5)["start"], R("lost", 1, 6, 6)["start"]
    cells = rule_cell(72, 1008, base + 18, .05, off)
    cells += drop(st, "YOUTUBE", x_y1, base, fs, PAPER, rel(t_y2), rel(t_l2))
    cells += drop(st, "META", x_m1, base, fs, PAPER, rel(t_m2), rel(t_l2) + .05, rot=-6.0)
    cells += stamp(st, "COURT", 540, 168.0, 60.0, PAPER, rel(t_c2), rel(t_l2), rot=4.0)
    st.layer("rp0", begin, end, shake(cells, [rel(t_c2) + .1, rel(t_l2)]))
    flashes(st, "fl_d", [(t_c2, 2, PAPER, .25), (t_l2, 2, SIGNAL, .35)])
    st.beat(begin + .05)
    st.beat(t_y2, "tic")
    st.beat(t_m2, "tic")
    st.beat(t_c2, "mot", True)
    st.beat(t_l2, "mot", True)

    # --- E. la fenêtre : compteur de 6 millions, la barre se scinde en 3 et 3, la moitié des preuves passe au rouge et se tamponne BAD ---------------------
    rw = 7
    t_panel, t_shut = rows[rw]["t0"], window_end(rows, rw, blocks)
    rel = lambda t: t - t_panel
    t_pay, t_six = R("pay", 1, rw, rw)["start"] - LEAD_S, R("six", 1, rw, rw)["start"] - LEAD_S
    t_mil1, t3a, t_act = R("million", 1, rw, rw)["start"], R("three", 1, rw, rw)["start"] - LEAD_S, R("actual", 1, rw, rw)["start"] - LEAD_S
    t3b, t_mil2 = R("three", 2, rw, rw)["start"] - LEAD_S, R("million", 2, rw, rw)["start"]
    t_bec, t_ev, t_bad = R("because", 1, rw, rw)["start"], R("evidence", 1, rw, rw)["start"] - LEAD_S, R("bad", 1, rw, rw)["start"] - LEAD_S
    y_bar, thick, cf, base_n = 1395.0, 56.0, 150.0, 1330.0
    w6 = num_width(6, cf)
    cells = panel_cell(0.0)
    cells += rule_cell(72, 1008, 1233, rel(t_pay), None, colour=GREY, thick=3.0)
    cells += rule_cell(72, 1008, y_bar, rel(t_six), None, thick=thick)
    cells += counter(st, 6, 72, base_n, cf, PAPER, rel(t_six), rel(t3a) - .05)
    cells += word_cell("MILLION", 72 + w6 + 16, base_n, 56.0, GREY, rel(t_mil1))
    cells += f'<div class="gp" style="left:528px;top:{y_bar - thick / 2 - 1:.1f}px;width:24px;height:{thick + 2:.1f}px;--a:{rel(t3a):.3f}s"></div>'
    cells += counter(st, 3, 72, base_n, cf, PAPER, rel(t3a))
    cells += typed("ACTUAL DAMAGES", 72, 1480.0, 46.0, GREY, rel(t_act))
    cells += counter(st, 3, 552, base_n, cf, PAPER, rel(t3b))
    cells += word_cell("MILLION", 552 + num_width(3, cf) + 16, base_n, 56.0, GREY, rel(t_mil2))
    cells += arrow(552, 628, 1464.0, rel(t_bec), None, PAPER, thick=5.0, head=16.0)
    cells += rule_cell(552, 1008, y_bar, rel(t_ev), None, colour=SIGNAL, thick=thick)
    cells += typed("THE EVIDENCE", 640, 1480.0, 46.0, GREY, rel(t_ev))
    cells += shake(stamp(st, "BAD", 780, y_bar, 64.0, PAPER, rel(t_bad), None, rot=-3.0, border=6.0), [rel(t_bad) + .14])
    st.layer("win2", t_panel, t_shut, cells, z=33)
    flashes(st, "fl_e", [(t_bad + .14, 2, PAPER, .30)])
    st.beat(t_panel, "scene", True)
    st.beat(t_pay)
    st.beat(t_six, "tic")
    st.beat(t_mil1)
    st.beat(t3a, "tic", True)
    st.beat(t_act, "detail")
    st.beat(t3b, "tic")
    st.beat(t_bec, "detail")
    st.beat(t_ev, "tic", True)
    st.beat(t_bad + .14, "mot", True)
    st.changes.append(t_shut)

    # --- F. PUNISH : la barre rouge s'écrase ; « + 3 MILLION » posé dessus ; DETER : la flèche bute deux fois contre le mur ---------------------------------
    begin, end = rows[8]["t0"], rows[10]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_p, t_fb = R("punish", 1, 8, 8)["start"] - LEAD_S, R("facebook", 1, 8, 8)["start"] - LEAD_S
    cells = slam(st, 72, 1008, 322.0, 16.0, SIGNAL, rel(t_p), off)
    cells += word_cell("FACEBOOK", 96, 262.0, 84.0, PAPER, rel(t_fb), rows[9]["t0"] - begin - .02)
    st.layer("pn0", begin, end, shake(cells, [rel(t_p) + .15]))
    flashes(st, "fl_f", [(t_p + .15, 2, PAPER, .35)])
    st.beat(t_p, "mot", True)
    st.beat(t_fb, "tic")
    begin9, end9 = rows[9]["t0"], rows[9]["t1"] + .06
    off9, rel9 = end9 - begin9, (lambda t: t - begin9)
    t_add, t3c = R("added", 1, 9, 9)["start"] - LEAD_S, R("3", 1, 9, 9)["start"] - LEAD_S
    t_mil3 = R("million", 1, 9, 9)["start"]
    x_plus = 96.0
    x_cnt = x_plus + bahn_width("+", 150.0) + 28
    cells = word_cell("+", x_plus, 288.0, 150.0, PAPER, rel9(t_add), off9)
    cells += counter(st, 3, x_cnt, 288.0, 150.0, SIGNAL, rel9(t3c), off9)
    cells += word_cell("MILLION", x_cnt + num_width(3, 150.0) + 18, 288.0, 56.0, PAPER, rel9(t_mil3), off9)
    st.layer("pl0", begin9, end9, cells)
    st.beat(t_add, "tic", True)
    st.beat(t3c, "tic")
    st.beat(t_mil3, "detail")
    begin10 = rows[10]["t0"]
    off10, rel10 = end - begin10, (lambda t: t - begin10)
    t_det, t_more = R("deter", 1, 10, 10)["start"] - LEAD_S, R("more", 1, 10, 10)["start"] - LEAD_S
    wall = (f'<div class="tk" style="left:764px;top:168px;width:12px;height:150px;--c:{PAPER};--a:{rel10(t_det) - .1:.3f}s;--o:{off10:.3f}s"></div>')
    cells = wall + arrow(96, 750, 214.0, rel10(t_det), off10, PAPER, thick=7.0) + arrow(96, 750, 268.0, rel10(t_more), off10, PAPER, thick=7.0)
    st.layer("dt1", begin10, end, shake(cells, [rel10(t_det) + .3, rel10(t_more) + .3]))
    flashes(st, "fl_g", [(t_det + .3, 2, PAPER, .22), (t_more + .3, 2, PAPER, .22)])
    st.beat(t_det, "tic", True)
    st.beat(t_det + .3, "mot")
    st.beat(t_more, "tic")
    st.beat(t_more + .3, "mot", True)

    # --- G. « wow » : le point rouge se pose, seul ---------------------------------------------------------------------------------------------------------
    t_wow = R("wow", 1, 11, 11)["start"] - LEAD_S
    st.layer("dt2", t_wow - .02, duration - OUT_S - .05, pop_cell(home[0], home[1], 40.0, .02))
    st.beat(t_wow, "tic", True)
    print(f"verdict v8 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtre {t_panel:.2f} -> {t_shut:.2f} s")
    return st.result()


STORIES.update({"verdict_v8": verdict_v8})
