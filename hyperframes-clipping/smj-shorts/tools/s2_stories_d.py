"""Histoire Style 2 du clip 9, « Les enfants d'abord », version 2 (après l'audit à 7/10 : AUDIT_S09_STYLE2.md).

Fil rouge : la silhouette d'enfant (accroche, rangée de victimes, bocal « guinea pigs », rappel, cartes d'âge du téléphone, retour final avec le point rouge). Une seule table pour tout le clip ;
AJ change de place (haut droite, bas droite, bas gauche) et reste grand (0,6). Objets reconnaissables : silhouettes, bocal, téléphone, machine à sous avec manette. Aucune image téléchargée.
"""
from v7_kit import CAP_EM, EASE_TRAVEL, GREY, INK, LEAD_S, OUT_S, PAPER, SIGNAL, TRAVEL_S, Timeline, bahn_width, dot_layer, letter_cells, pop, pop_cell, pop_state, rule_cell, word_cell
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, arrow, counter, flashes, typed
from s2_ecran import PHONE_H, PHONE_W, S2E_CSS, CARD, phone_layer
from s2_formes import FORMES_CSS, figure_cell, jar_cell, slot_machine, tag_cell
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of
from s2_stories_b import whip

TABLE = "#1D2229"


def dossier_s09(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += S2_CSS + S2E_CSS + FORMES_CSS
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    wins = windows_of(card, rows, blocks, duration)
    keys = sorted(wins)
    last_window = duration - .01

    def contiguous(i: int) -> bool:
        later = [wins[k] for k in keys if wins[k]["start"] > wins[i]["start"] and wins[k].get("matte")]
        return bool(later) and min(w["start"] for w in later) - wins[i]["end"] <= .13

    def scene(wid: int, scale: float, origin: str):
        w = wins[wid]
        b, e = w["start"], w["end"]
        final, joined = e >= last_window, contiguous(wid)
        table_cell(st, b, e if (final or joined) else e - TAIL_S, f"tb{wid}", colour=TABLE)
        aj_window(st, wid, b, e, b, e + 5 if (final or joined) else e - .3, scale, origin)
        return b, e, (lambda t: t - b)

    # ===== S1 · 0,05 -> 1,79 s · studio : l'enfant (à gauche) puis l'adulte (qui arrive en glissant, à droite), reliés par une flèche au-dessus de la tête =============
    t_k, t_ad = R("kids", 1, 0, 0)["start"] - LEAD_S, R("adults", 1, 0, 0)["start"] - LEAD_S
    t_get = R("get", 2, 0, 0)["start"]
    end = rows[0]["t1"] + .06
    cells = figure_cell(st, "kid", 150.0, 700.0, 330.0, t_k, end)
    cells += typed("KIDS", 150.0 - width_of("KIDS", 64.0) / 2, 345.0, 64.0, PAPER, t_k + .05, gone=end)
    cells += figure_cell(st, "adult", 930.0, 760.0, 500.0, t_ad, end, slide_from=380.0)
    cells += typed("ADULTS", 930.0 - width_of("ADULTS", 64.0) / 2, 240.0, 64.0, PAPER, t_ad + .08, gone=end)
    cells += arrow(240.0, 840.0, 150.0, t_get, end, PAPER, thick=6.0, head=22.0)
    st.layer("h0", 0.0, end, cells)
    whip(st, "wh1", rows[1]["t0"] - .1)
    for t, snd, ch in ((t_k, "tic", True), (t_get, "detail", True), (t_ad, "mot", True), (rows[1]["t0"] - .1, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S2 + S3 · 1,91 -> 7,09 s · AJ en haut à droite ; trois enfants passent au gris (« victims » en rouge), puis un seul est mis sous bocal (« guinea pigs ») =========
    b, e, rel = scene(1, .6, "100% 0%")
    t_ch, t_bec = R("children", 1, 1, 1)["start"] - LEAD_S, R("becoming", 1, 1, 1)["start"]
    t_vic = R("victims", 1, 1, 1)["start"] - LEAD_S
    t_gui, t_pig, t_ess = R("guinea", 1, 2, 2)["start"] - LEAD_S, R("pigs", 1, 2, 2)["start"], R("essentially", 1, 2, 2)["start"]
    cells = typed("CHILDREN", 60.0, 300.0, 100.0, PAPER, rel(t_ch))
    cells += typed("VICTIMS", 60.0, 450.0, 130.0, SIGNAL, rel(t_vic))
    for i, cx in enumerate((190.0, 540.0, 890.0)):
        dim = rel(t_gui) if i != 1 else None
        cells += figure_cell(st, "kid", cx, 1880.0, 540.0, rel(t_ch) + i * .12, None, PAPER, rel(t_bec) + i * .32, dim)
    cells += jar_cell(st, 540.0, 1900.0, 420.0, 640.0, rel(t_gui))
    cells += tag_cell(st, 40.0, 1090.0, 350.0, 104.0, "GUINEA PIGS", 60.0, rel(t_gui) + .05)
    cells += pop_cell(540.0, 1246.0, 40.0, rel(t_pig))
    st.layer("ch1", b, e - TAIL_S, cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_ch, "tic", True), (t_bec, "detail", True), (t_vic, "mot", True), (t_gui, "tic", True), (t_pig, "tic_vide", True), (t_ess, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S4 · 7,21 -> 8,95 s · studio : l'enfant et l'adulte en petit sur un filet, le point rouge glisse de l'un à l'autre ==================================
    begin, end = rows[3]["t0"], rows[3]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_k2, t_a2, t_y2 = R("kids", 1, 3, 3)["start"] - LEAD_S, R("adults", 1, 3, 3)["start"], R("get", 2, 3, 3)["start"]
    cells = rule_cell(40, 1040, 340.0, rel(begin) + .04, off, thick=3.0)
    cells += figure_cell(st, "kid", 110.0, 336.0, 170.0, rel(t_k2), off) + figure_cell(st, "adult", 970.0, 336.0, 250.0, rel(t_a2) - .1, off)
    st.layer("rp3", begin, end, cells)
    tl = Timeline(pop_state((190.0, 340.0)))
    pop(tl, t_k2 + .05)
    tl.tween(t_y2 - .1, t_a2 + .05, EASE_TRAVEL, x=880.0)
    tl.tween(end, end + OUT_S, EASE_TRAVEL, op=0.0)
    layer, extra = dot_layer("rd_r", tl, t_k2, end + OUT_S + .05, st.k, uid="r")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    for t, snd, ch in ((begin + .04, None, True), (t_k2, "tic", True), (t_a2, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S5 + S6 · 9,07 -> 14,33 s · AJ en bas à droite ; le téléphone : TIKTOK se réécrit en MUSICALLY, deux cartes avec l'enfant de 8 ans et celui de 10 ans ==========
    b, e, rel = scene(4, .6, "100% 100%")
    t_tt1, t_mus = R("tiktok", 1, 4, 4)["start"] - LEAD_S, R("musically", 1, 5, 5)["start"] - LEAD_S
    t_8, t_10 = R("eightyearolds", 1, 5, 5)["start"] - LEAD_S, R("tenyearolds", 1, 5, 5)["start"] - LEAD_S
    t_tt2 = R("tiktok", 1, 5, 5)["start"] - LEAD_S
    swap_a, swap_b = t_mus - .3, t_tt2 - .32
    fs_t, base_t = 84.0, 130.0
    tik, mus = "TIKTOK", "MUSICALLY"
    left_tik, left_mus = PHONE_W / 2 - bahn_width(tik, fs_t) / 2, PHONE_W / 2 - bahn_width(mus, fs_t) / 2
    inner = (f'<div style="position:absolute;left:0;top:0;width:{PHONE_W}px;height:{PHONE_H}px;background:#323940;border-radius:64px"></div>'
             f'<div style="position:absolute;left:14px;top:14px;width:{PHONE_W - 28}px;height:{PHONE_H - 28}px;background:#171A1E;border-radius:52px"></div>')
    inner += letter_cells(tik, left_tik, base_t, fs_t, PAPER, [rel(t_tt1) + .03 * i for i in range(len(tik))], [rel(swap_a) + .03 * i for i in range(len(tik))])
    inner += letter_cells(mus, left_mus, base_t, fs_t, PAPER, [rel(t_mus) + .03 * i for i in range(len(mus))], [rel(swap_b) + .03 * i for i in range(len(mus))])
    inner += letter_cells(tik, left_tik, base_t, fs_t, PAPER, [rel(t_tt2) + .03 * i for i in range(len(tik))])
    for top, hgt, kid_h, value, at in ((170.0, 330.0, 200.0, 8, t_8), (540.0, 380.0, 250.0, 10, t_10)):
        inner += (f'<div style="position:absolute;left:30px;top:{top}px;width:{PHONE_W - 60}px;height:{hgt}px;background:{CARD};border-radius:18px;opacity:0;animation:tk-in .25s ease {rel(at):.3f}s forwards"></div>')
        inner += figure_cell(st, "kid", 120.0, top + hgt - 30, kid_h, rel(at) + .05)
        inner += counter(st, value, 215.0, top + 160.0, 170.0, PAPER, rel(at) + .1, None, dur=.7)
        inner += typed("YEAR-OLDS", 215.0, top + 230.0, 52.0, GREY, rel(at) + .4)
    stops = [(b, 40, 1950, 1.2), (b + .45, 40, 110, 1.2), (e, 40, 110, 1.2)]
    phone_layer(st, "ph4", b, e, stops, inner)
    flashes(st, "fl4", [(b + .02, 2, PAPER, .22)])
    for t, snd, ch in ((b, "scene", True), (t_tt1, "mot", True), (t_mus, "tic", True), (t_8, "tic", True), (t_10, "tic", True), (t_tt2, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S7 + S8 · 14,45 -> 20,55 s · AJ en bas à gauche ; la chaîne et sa machine à sous (manette, trois rouleaux sur trois cercles), les mots fusionnent en PSYCHOLOGY ===
    b, e, rel = scene(6, .6, "0% 100%")
    t_gam, t_vid, t_gb = R("gamification", 1, 6, 6)["start"] - LEAD_S, R("video", 1, 6, 6)["start"] - LEAD_S, R("gambling", 1, 6, 6)["start"] - LEAD_S
    t_same, t_psy = R("same", 1, 7, 7)["start"], R("psychology", 1, 7, 7)["start"] - LEAD_S
    fs_c = 100.0
    ys = [330.0, 480.0, 630.0]
    cap = CAP_EM * fs_c
    collapse_to = 480.0
    cells = ""
    for text, base, at in (("GAMIFICATION", ys[0], t_gam), ("VIDEO GAMES", ys[1], t_vid), ("GAMBLING", ys[2], t_gb)):
        n = st.uid()
        st.css += f"@keyframes cl{n}{{from{{transform:translateY(0)}}to{{transform:translateY({collapse_to - base:.0f}px)}}}}\n"
        cells += word_cell(text, 110.0, base, fs_c, PAPER, rel(at), rel(t_same) + .16, move=f"cl{n} .3s cubic-bezier(.77,0,.175,1) {rel(t_same):.3f}s both")
        cells += (f'<div style="position:absolute;left:47px;top:{base - cap / 2 - 13:.1f}px;width:26px;height:26px;border-radius:50%;background:{PAPER};opacity:0;'
                  f'animation:tk-in .2s ease {rel(at):.3f}s forwards,vl-gone .14s ease-in {rel(t_same):.3f}s forwards"></div>')
    cells += (f'<div style="position:absolute;left:59px;top:{ys[0] - cap / 2:.1f}px;width:2px;height:{ys[2] - ys[0]:.1f}px;background:#59616A;opacity:0;'
              f'animation:tk-in .3s ease {rel(t_vid):.3f}s forwards,vl-gone .14s ease-in {rel(t_same):.3f}s forwards"></div>')
    spin = rel(t_gb) + .45
    cells += slot_machine(st, 580.0, 150.0, 460.0, 660.0, rel(t_gb), rel(t_same), rel(t_gb) + .1, rel(t_gb) + .25, spin, [rel(t_gb) + 1.0, rel(t_gb) + 1.2, rel(t_gb) + 1.4])
    fs_p = 170.0
    while width_of("PSYCHOLOGY", fs_p) > 700:
        fs_p -= 10
    cells += typed("PSYCHOLOGY", 60.0, 570.0, fs_p, PAPER, rel(t_psy))
    kid_x = 60.0 + width_of("PSYCHOLOGY", fs_p) + 150.0
    cells += figure_cell(st, "kid", kid_x, 570.0, 300.0, rel(t_psy) + .15)
    st.layer("ch6", b, e, cells, z=Z_PAGE)
    tl = Timeline(pop_state((60.0, ys[0] - cap / 2)))
    pop(tl, t_gam)
    tl.tween(t_vid - TRAVEL_S + .12, t_vid + .06, EASE_TRAVEL, y=ys[1] - cap / 2)
    tl.tween(t_gb - TRAVEL_S + .12, t_gb + .06, EASE_TRAVEL, y=ys[2] - cap / 2)
    tl.tween(t_gb + .1, t_gb + .1 + OUT_S, EASE_TRAVEL, op=0.0)
    layer, extra = dot_layer("rd_c", tl, t_gam - .02, e, st.k, uid="c")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    t_dot = rows[7]["_words"][-1]["end"] + .15
    st.layer("dt7", t_dot - .02, duration - TAIL_S, pop_cell(kid_x, 570.0 - 300.0 - 40.0, 42.0, .02), z=34)
    for t, snd, ch in ((b, "scene", True), (t_gam, "tic", True), (t_vid, "tic", True), (t_gb, "mot", True), (t_gb + .25, "detail", True), (t_gb + 1.0, "detail", False),
                       (t_gb + 1.4, "mot", False), (t_same, "tic", True), (t_psy, "mot", True), (t_dot, "tic_vide", True)):
        st.beat(t, snd, ch)
    print(f"dossier s09 v2 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s09": dossier_s09})
