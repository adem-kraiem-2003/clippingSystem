"""Histoire Style 2 du clip 8, « Le premier verdict » : d'après style2_premium_storytelling/PRODUCTION_SHEETS/S08_VERDICT_STYLE2.md.

Images non téléchargées : repli dessiné en code (contour de la Californie, façade remplacée par l'étiquette TRIALS). Les scènes Dossier suivent les fenêtres de détourage du moteur.
"""
import fx_rl as X
from v7_kit import CAP_EM, GREY, INK, LEAD_S, PAPER, SIGNAL, bahn_width, pop_cell, rule_cell, serif_cell, serif_width, word_cell
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, Z_FLASH, arrow, counter, drop, fall_anim, flashes, num_width, shake, slide_move, stamp, typed
from s2_kit import S2_CSS, Z_PAGE, aj_window, bars_block, page_box, table_cell, width_of
from s2_stories import TAIL_S, windows_of

CA_POINTS = [(-124.2, 42.0), (-120.0, 42.0), (-120.0, 39.0), (-114.6, 35.0), (-114.7, 34.2), (-114.5, 33.0), (-114.7, 32.7), (-117.1, 32.5), (-117.3, 33.1),
             (-117.9, 33.6), (-118.4, 33.75), (-118.5, 34.0), (-119.2, 34.1), (-119.7, 34.4), (-120.5, 34.45), (-120.65, 35.1), (-121.3, 35.7), (-121.9, 36.6),
             (-122.4, 37.2), (-122.5, 37.8), (-123.0, 38.0), (-123.7, 38.95), (-124.1, 39.8), (-124.4, 40.4), (-124.1, 41.0)]
LA = (-118.24, 34.05)
CA_K = 80.0                 # px par degré de latitude ; la longitude est réduite par cos(37°)
CA_COS = .7986


def ca_xy(lon: float, lat: float) -> tuple:
    return (lon + 124.4) * CA_COS * CA_K, (42.0 - lat) * CA_K


S2B_CSS = f"""
@keyframes gp-in {{ to {{ transform: scaleX(1); }} }}
.gp2 {{ position: absolute; background: {PAPER}; transform: scaleX(0); transform-origin: 50% 50%; animation: gp-in .3s cubic-bezier(.23,1,.32,1) var(--a) forwards; }}
"""


def california_cell(left: float, top: float, appear: float, push_at: float, push_end: float, gone: float) -> str:
    """Contour simplifié de la Californie (polygone, 25 points de côte et de frontière) et épingle rouge qui tombe sur Los Angeles ; poussée lente de 8 %."""
    width, height = 10.3 * CA_COS * CA_K, 9.5 * CA_K
    poly = ",".join(f"{x:.1f}px {y:.1f}px" for x, y in (ca_xy(lon, lat) for lon, lat in CA_POINTS))
    px, py = ca_xy(*LA)
    return (f'<div style="position:absolute;left:{left:.1f}px;top:{top:.1f}px;width:{width:.1f}px;height:{height:.1f}px;filter:drop-shadow(0 0 3px {PAPER});'
            f'opacity:0;transform-origin:{px:.0f}px {py:.0f}px;animation:tk-in .3s ease {appear:.3f}s forwards,ca-push {push_end - push_at:.3f}s cubic-bezier(.77,0,.175,1) {push_at:.3f}s forwards,'
            f'vl-gone .14s ease-in {gone:.3f}s forwards">'
            f'<div style="position:absolute;inset:0;background:#24282D;clip-path:polygon({poly})"></div></div>')


def pin_cell(cx: float, cy: float, appear: float, gone: float) -> str:
    """Épingle rouge (carré aux coins arrondis tourné de 45°, pointe vers le bas) qui tombe de 60 px."""
    return (f'<div style="position:absolute;left:{cx - 17:.1f}px;top:{cy - 34:.1f}px;width:34px;height:34px;background:{SIGNAL};border-radius:50% 50% 50% 0;'
            f'transform:rotate(-45deg);opacity:0;animation:pin-in .24s cubic-bezier(.55,0,1,.45) {appear:.3f}s forwards,vl-gone .14s ease-in {gone:.3f}s forwards"></div>')


def whip(stage: Stage, cid: str, t: float) -> None:
    """Coup de fouet : une traînée claire traverse l'écran en 220 ms, avec un éclair de 2 images."""
    n = stage.uid()
    stage.css += f"@keyframes wh{n}{{from{{transform:translateX(-1300px)}}to{{transform:translateX(1300px)}}}}\n"
    body = (f'<div style="position:absolute;left:0;top:0;width:1100px;height:1920px;background:linear-gradient(90deg,rgba(244,241,234,0),rgba(244,241,234,.55),rgba(244,241,234,0));'
            f'transform:translateX(-1300px);animation:wh{n} .22s cubic-bezier(.55,0,1,.45) 0s forwards"></div>')
    stage.layers.append(X.layer(cid, t - .02, t + .3, stage.k, Z_FLASH, body))
    stage.k += 1


def dossier_s08(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += S2_CSS + S2B_CSS + ("@keyframes ca-push{from{transform:scale(1)}to{transform:scale(1.08)}}\n"
                                  "@keyframes pin-in{from{opacity:0;transform:translateY(-60px) rotate(-45deg)}to{opacity:1;transform:translateY(0) rotate(-45deg)}}\n")
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    wins = windows_of(card, rows, blocks, duration)
    home = tuple(card.get("reglages", {}).get("maison", [972, 330]))
    fs, base = 96.0, 288.0
    cap = CAP_EM * fs

    # ===== S1 · 0,05 -> 2,29 s · YOUTUBE et META glissent l'un vers l'autre, COURT les écrase, ils s'effondrent juste avant LOST (le mot géant vient de la carte) ======
    t_y, t_m = R("youtube", 1, 0, 0)["start"] - LEAD_S, R("meta", 1, 0, 0)["start"] - LEAD_S
    t_went, t_court, t_lost = R("went", 1, 0, 0)["start"], R("court", 1, 0, 0)["start"], R("lost", 1, 0, 0)["start"]
    t_fall = t_lost - .20
    w_y, w_m = bahn_width("YOUTUBE", fs), bahn_width("META", fs)
    x_y0, x_m0 = 80.0, 1000.0 - w_m
    x_y1, x_m1 = 540 - 30 - w_y, 540 + 30.0
    cells = rule_cell(72, 1008, base + 18, .10, t_fall + .1)
    cells += word_cell("YOUTUBE", x_y0, base, fs, PAPER, t_y, None, extra=fall_anim(st, t_fall, 6.0, .16), move=slide_move(st, x_y1 - x_y0, t_went - .05))
    cells += word_cell("META", x_m0, base, fs, PAPER, t_m, None, extra=fall_anim(st, t_fall + .03, -6.0, .16), move=slide_move(st, x_m1 - x_m0, t_went - .05))
    cells += stamp(st, "COURT", 540, 176.0, 70.0, PAPER, t_court, t_fall)
    st.layer("ct0", 0.0, t_lost + .4, shake(cells, [t_court, t_fall]))
    flashes(st, "fl_a", [(t_court, 3, PAPER, .30), (t_fall, 2, SIGNAL, .35)])
    whip(st, "wh1", rows[1]["t0"] - .1)
    for t, snd, ch in ((.10, None, True), (t_y, "tic", False), (t_m, "tic", False), (t_went, None, False), (t_court, "mot", True), (t_lost, None, True), (rows[1]["t0"] - .1, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S2 · 2,41 -> 3,69 s · studio : TRIALS tapé sur un filet (repli de la façade B1) =============================================================
    begin, end = rows[1]["t0"], rows[1]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_tr = R("trials", 1, 1, 1)["start"] - LEAD_S
    cells = rule_cell(72, 1008, base + 18, .05, off) + typed("TRIALS", 80.0, base, fs, PAPER, rel(t_tr), gone=off)
    st.layer("tr1", begin, end, cells)
    st.beat(begin + .05)
    st.beat(t_tr, "tic", True)

    # ===== S3 · 3,69 -> 5,95 s · la carte : « 1 » qui roule, le contour de la Californie, l'épingle tombe sur LA ==============================================
    b = rows[2]["t0"]
    e = rows[3]["t0"] - .02
    rel = lambda t: t - b
    t_one, t_hap = R("one", 1, 2, 2)["start"] - LEAD_S, R("happened", 1, 2, 2)["start"] - LEAD_S
    t_few, t_la = R("few", 1, 2, 2)["start"] - LEAD_S, R("la", 1, 2, 2)["start"] - LEAD_S
    table_cell(st, b, e - TAIL_S, "tb2", colour="#232830")
    left, top = 270.0, 430.0
    px, py = ca_xy(*LA)
    cells = california_cell(left, top, rel(t_one) + .1, rel(t_hap + .3), rel(t_la + .15), e - b)
    cells += counter(st, 1, 72.0, 290.0, 150.0, PAPER, rel(t_one), None, dur=.45)
    cells += typed("JUST HAPPENED", 72.0 + num_width(1, 150.0) + 22, 290.0, 44.0, GREY, rel(t_hap))
    cells += typed("A FEW MONTHS AGO", 72.0, 360.0, 44.0, GREY, rel(t_few))
    cells += pin_cell(left + px, top + py, rel(t_la), e - b)
    cells += word_cell("LA", left + px + 40, top + py + 12, 72.0, PAPER, rel(t_la) + .1, e - b)
    st.layer("mp2", b, e - TAIL_S, cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_one, "tic", False), (t_hap, "detail", False), (t_few, "tic", False), (t_la, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S4 · 5,95 -> 8,51 s · studio : SNAPCHAT et TIKTOK barrés, tampon SETTLED, « before court » ===================================================
    begin, end = rows[3]["t0"], rows[3]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_sn, t_tk = R("snapchat", 1, 3, 3)["start"] - LEAD_S, R("tick", 1, 3, 3)["start"] - LEAD_S
    t_set, t_bef = R("settled", 1, 3, 3)["start"], R("before", 1, 3, 3)["start"] - LEAD_S
    fs2 = 84.0
    cap2 = CAP_EM * fs2
    bases = {"SNAPCHAT": 252.0, "TIKTOK": 344.0}
    cells = word_cell("SNAPCHAT", 80, bases["SNAPCHAT"], fs2, PAPER, rel(t_sn), off) + word_cell("TIKTOK", 80, bases["TIKTOK"], fs2, PAPER, rel(t_tk), off)
    for text, at in (("SNAPCHAT", t_set), ("TIKTOK", t_set + .12)):
        cells += rule_cell(70, 90 + bahn_width(text, fs2), bases[text] - cap2 / 2, rel(at), off, colour=SIGNAL, thick=8.0)
    cells += shake(stamp(st, "SETTLED", 700, 232, 66.0, PAPER, rel(t_set) + .08, off, rot=3.0), [rel(t_set) + .22])
    cells += typed("BEFORE COURT", 560.0, 330.0, 40.0, GREY, rel(t_bef))
    st.layer("sc3", begin, end, cells)
    flashes(st, "fl_c", [(t_set + .08, 2, PAPER, .28)])
    for t, snd, ch in ((t_sn, "tic", False), (t_tk, "tic", False), (t_set + .08, "mot", True), (t_bef, "detail", False)):
        st.beat(t, snd, ch)

    # ===== S5 · 8,65 -> 9,61 s · Dossier : la page de l'accord, une barre de censure recouvre le montant ====================================================
    w4 = wins[4]
    b, e = w4["start"], w4["end"]
    rel = lambda t: t - b
    table_cell(st, b, e - TAIL_S, "tb4")
    t_th, t_dis = R("those", 1, 4, 4)["start"] - LEAD_S, R("disclosed", 1, 4, 4)["start"]
    inner = bars_block(4, 60.0, 70.0, [560.0, 640.0, 480.0, 600.0], 30.0)
    inner += f'<div class="pbar" style="left:60px;top:300px;width:520px;height:30px;background:#9C968A"></div>'
    inner += bars_block(5, 60.0, 400.0, [640.0, 560.0, 620.0, 500.0, 360.0], 40.0)
    inner += rule_cell(50.0, 600.0, 315.0, rel(t_dis), None, colour=INK, thick=44.0, duration=.22)
    inner += typed("AREN'T DISCLOSED", 60.0, 640.0, 44.0, INK, rel(t_th))
    page = page_box(st, 140.0, 260.0, 800.0, 960.0, inner, rel(b), (e - .3) - b, rot_to=-1.0)
    st.layer("pg4", b, e - TAIL_S, page, z=Z_PAGE)
    aj_window(st, 4, b, e, b, e - .3)
    for t, snd, ch in ((b, "scene", True), (t_th, "tic", False), (t_dis, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S6 · 9,73 -> 12,45 s · les deux noms tombent avec du poids, COURT, ils s'effondrent à « lost » ============================================
    begin, end = rows[5]["t0"], rows[6]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_y2, t_m2 = R("youtube", 1, 5, 5)["start"] - LEAD_S, R("meta", 1, 5, 5)["start"] - LEAD_S
    t_c2, t_l2 = R("court", 1, 5, 5)["start"], R("lost", 1, 6, 6)["start"]
    cells = rule_cell(72, 1008, base + 18, .05, off)
    cells += drop(st, "YOUTUBE", x_y1, base, fs, PAPER, rel(t_y2), rel(t_l2))
    cells += drop(st, "META", x_m1, base, fs, PAPER, rel(t_m2), rel(t_l2) + .05, rot=-6.0)
    cells += stamp(st, "COURT", 540, 168.0, 60.0, PAPER, rel(t_c2), rel(t_l2), rot=4.0)
    st.layer("rp5", begin, end, shake(cells, [rel(t_c2) + .1, rel(t_l2)]))
    flashes(st, "fl_d", [(t_c2, 2, PAPER, .25), (t_l2, 2, SIGNAL, .35)])
    for t, snd, ch in ((begin + .05, None, False), (t_y2, "tic", False), (t_m2, "tic", False), (t_c2, "mot", True), (t_l2, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S7 · 12,45 -> 17,59 s · Dossier : une grande page crème sur la table sombre ; compteur de 6 millions, la barre se scinde en 3 et 3, DAMAGES tamponné, preuves en rouge ===
    w7 = wins[7]
    b, e = w7["start"], w7["end"]
    rel = lambda t: t - b
    table_cell(st, b, e, "tb7")
    t_pay, t_six = R("pay", 1, 7, 7)["start"] - LEAD_S, R("six", 1, 7, 7)["start"] - LEAD_S
    t_mil1, t3a = R("million", 1, 7, 7)["start"], R("three", 1, 7, 7)["start"] - LEAD_S
    t_act, t_dam = R("actual", 1, 7, 7)["start"] - LEAD_S, R("damages", 1, 7, 7)["start"]
    t3b, t_mil3 = R("three", 2, 7, 7)["start"] - LEAD_S, R("million", 3, 7, 7)["start"]
    t_bec, t_ev, t_bad = R("because", 1, 7, 7)["start"], R("evidence", 1, 7, 7)["start"] - LEAD_S, R("bad", 1, 7, 7)["start"] - LEAD_S
    bx0, bx1, gap_x, y_bar, thick = 60.0, 800.0, 418.0, 560.0, 76.0
    cf, base_n = 260.0, 440.0
    w6 = num_width(6, cf)
    inner = bars_block(3, bx0, 70.0, [520.0, 640.0, 440.0], 34.0)
    inner += typed("THEY HAD TO PAY", bx0, 215.0, 46.0, GREY, rel(t_pay))
    inner += rule_cell(bx0, bx1, y_bar, rel(t_six), None, colour=INK, thick=thick)
    inner += counter(st, 6, bx0, base_n, cf, INK, rel(t_six), rel(t3a) - .05)
    inner += word_cell("MILLION", bx0 + w6 + 20, base_n, 84.0, GREY, rel(t_mil1))
    inner += f'<div class="gp2" style="left:{gap_x}px;top:{y_bar - thick / 2 - 1:.1f}px;width:24px;height:{thick + 2:.1f}px;--a:{rel(t3a):.3f}s"></div>'
    inner += counter(st, 3, bx0, base_n, cf, INK, rel(t3a))
    inner += typed("ACTUAL", bx0, 690.0, 56.0, INK, rel(t_act)) + typed("DAMAGES", bx0, 760.0, 56.0, INK, rel(t_act) + .25)
    inner += shake(stamp(st, "DAMAGES", (bx0 + gap_x) / 2, y_bar, 50.0, PAPER, rel(t_dam), None, rot=-3.0, border=5.0), [rel(t_dam) + .14])
    inner += counter(st, 3, gap_x + 24, base_n, cf, INK, rel(t3b))
    inner += word_cell("MILLION", gap_x + 24 + num_width(3, cf) + 20, base_n, 84.0, GREY, rel(t_mil3))
    inner += arrow(gap_x + 24, gap_x + 100, 725.0, rel(t_bec), None, INK, thick=5.0, head=16.0)
    inner += rule_cell(gap_x + 24, bx1, y_bar, rel(t_ev), None, colour=SIGNAL, thick=thick)
    inner += typed("THE EVIDENCE", gap_x + 112, 690.0, 56.0, INK, rel(t_ev)) + typed("WAS SO BAD", gap_x + 112, 760.0, 56.0, INK, rel(t_ev) + .3)
    inner += shake(stamp(st, "BAD", (gap_x + 24 + bx1) / 2, y_bar, 50.0, PAPER, rel(t_bad), None, rot=-3.0, border=5.0), [rel(t_bad) + .14])
    inner += bars_block(4, bx0, 860.0, [380.0, 340.0, 400.0, 300.0], 36.0)
    page = page_box(st, 110.0, 170.0, 860.0, 1000.0, inner, rel(b), 999.0, rot_to=-1.0)           # coupe sèche sur le studio : le tampon BAD reste visible jusqu'au bout
    st.layer("pg7", b, e, page, z=Z_PAGE)
    aj_window(st, 7, b, e, b, e + 5)
    for t, snd, ch in ((b, "scene", True), (t_pay, "detail", False), (t_six, "tic", False), (t_mil1, None, False), (t3a, "tic", True), (t_act, "detail", False),
                       (t_dam + .14, "mot", True), (t3b, "tic", True), (t_bec, "detail", False), (t_ev, "tic", True), (t_bad + .14, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S8 · 17,57 -> 19,25 s · studio : la parole des jurés en italique, FACEBOOK, trait de feutre sous « punish » ===================================
    begin, end = rows[8]["t0"], rows[8]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_want, t_pun, t_fb = R("want", 1, 8, 8)["start"] - LEAD_S, R("punish", 1, 8, 8)["start"], R("facebook", 1, 8, 8)["start"] - LEAD_S
    sent = "we want to punish"
    x_s = 540 - serif_width(sent, 80.0) / 2
    cells = serif_cell(sent, x_s, 250.0, 80.0, PAPER, rel(t_want), off)
    cells += (f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;transform:rotate(-1.2deg);transform-origin:{x_s:.0f}px 272px">'
              + rule_cell(x_s - 6, x_s + serif_width(sent, 80.0) + 6, 274.0, rel(t_pun), off, colour=SIGNAL, thick=6.0) + "</div>")
    cells += word_cell("FACEBOOK", 540 - bahn_width("FACEBOOK", 72.0) / 2, 350.0, 72.0, PAPER, rel(t_fb), off)
    st.layer("pu8", begin, end, cells)
    for t, snd, ch in ((t_want, "tic", True), (t_pun, "detail", True), (t_fb, "tic", False)):
        st.beat(t, snd, ch)

    # ===== S9 · 19,37 -> 20,57 s · studio : la barre en miniature, « + » puis $3 MILLION sur la moitié rouge ===================================================
    begin, end = rows[9]["t0"], rows[9]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_add, t3c = R("added", 1, 9, 9)["start"] - LEAD_S, R("3", 1, 9, 9)["start"] - LEAD_S
    cells = rule_cell(280, 540, 300.0, .04, off, colour=GREY, thick=30.0) + rule_cell(560, 820, 300.0, .04, off, colour=SIGNAL, thick=30.0)
    cells += word_cell("+", 460.0, 252.0, 80.0, PAPER, rel(t_add), off)
    cells += word_cell("$3 MILLION", 560.0, 252.0, 64.0, PAPER, rel(t3c), off)
    st.layer("mn9", begin, end, cells)
    for t, snd, ch in ((begin + .04, None, True), (t_add, "tic", False), (t3c, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S10 · 20,69 -> 22,33 s · studio : la flèche bute deux fois contre le mur (deter, more) ======================================================
    begin, end = rows[10]["t0"], rows[10]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_det, t_more = R("deter", 1, 10, 10)["start"] - LEAD_S, R("more", 1, 10, 10)["start"] - LEAD_S
    wall = f'<div class="tk" style="left:764px;top:168px;width:12px;height:150px;--c:{PAPER};--a:{rel(t_det) - .1:.3f}s;--o:{off:.3f}s"></div>'
    cells = wall + arrow(96, 750, 214.0, rel(t_det), off, PAPER, thick=7.0) + arrow(96, 750, 268.0, rel(t_more), off, PAPER, thick=7.0)
    st.layer("dt10", begin, end, shake(cells, [rel(t_det) + .3, rel(t_more) + .3]))
    flashes(st, "fl_g", [(t_det + .3, 2, PAPER, .22), (t_more + .3, 2, PAPER, .22)])
    for t, snd, ch in ((t_det, "tic", True), (t_det + .3, "mot", False), (t_more, "tic", False), (t_more + .3, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S11 · 22,49 -> 23,65 s · « wow » : LOST en petit revient dans le bandeau, le point rouge se pose =============================================
    t_wow = rows[11]["t0"]
    st.layer("lw11", t_wow, duration - TAIL_S, word_cell("LOST", 760.0, 210.0, 64.0, PAPER, 0.0) + pop_cell(home[0], home[1], 40.0, .25))
    st.beat(t_wow, "tic", True)
    st.beat(t_wow + .25, "tic_vide", True)
    print(f"dossier s08 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {sorted(wins)}")
    return st.result()


STORIES.update({"dossier_s08": dossier_s08})
