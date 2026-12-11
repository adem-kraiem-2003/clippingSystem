"""Histoires Style 2 « Le Dossier » : pour l'instant le clip 3 (pilote), d'après style2_premium_storytelling/PRODUCTION_SHEETS/S03_DOCUMENTS_STYLE2.md.

Même forme que les histoires v7 et v8 (calques, CSS, événements graphiques, changements, sons). Les instants viennent des mots dits ; les scènes « Dossier » suivent les
fenêtres de détourage du moteur (`windows.json`), car AJ détouré passe devant la table. Images d'archive non téléchargées : solutions de repli de la fiche.
"""
import style_rl as S0
from v7_kit import (EASE_TRAVEL, GREY, INK, LEAD_S, OUT_S, PAPER, SIGNAL, TRAVEL_S, Timeline, dot_layer, pop, pop_cell, pop_state, rule_cell, serif_cell,
                    serif_width, tick_cells, word_cell)
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, flashes, shake, stamp, typed
from s2_kit import S2_CSS, Z_PAGE, aj_window, badge_cell, bars_block, highlight, page_box, tab_cell, table_cell, width_of

TAIL_S = OUT_S + .05            # marge de sortie ajoutée par `Stage.layer` : les calques de la table s'arrêtent avant la fin de leur fenêtre


def windows_of(card: dict, rows: list, blocks: list, duration: float) -> dict:
    """Les fenêtres de détourage du moteur, par numéro de ligne (les mêmes que celles écrites par l'étape base)."""
    return {w["id"]: w for w in S0.tail_windows(S0.fx_windows(rows, blocks, card["clip"]), blocks, duration)}


def dossier_s03(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += S2_CSS
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    wins = windows_of(card, rows, blocks, duration)
    last_window = duration - 0.01

    def scene(wid: int, cid: str):
        """Début, fin, fonction de temps relatif de la scène « Dossier » ; la table et AJ détouré sont posés ici."""
        w = wins[wid]
        b, e = w["start"], w["end"]
        final = e >= last_window
        table_cell(st, b, e if final else e - TAIL_S, f"tb{cid}")
        gone = 999.0 if final else (e - .3) - b
        return b, e, (lambda t: t - b), gone, final

    # ===== S1 · 0,05 -> 2,75 s · accroche : la page est déjà posée à l'image 0 =========================================================================
    b, e, rel, gone, final = scene(0, "0")
    t_their, t_mat = R("their", 1, 0, 0)["start"] - LEAD_S, R("material", 1, 0, 0)["start"]
    t_to, t_court = R("to", 1, 0, 0)["start"] - LEAD_S, R("court", 1, 0, 0)["start"]
    fs, px = 72.0, 60.0
    l2 = "THEIR OWN MATERIAL"
    inner = bars_block(3, px, 60.0, [520.0, 700.0, 440.0])
    inner += highlight(px - 12, 420.0 - .70 * fs - 8, width_of(l2, fs) + 24, .70 * fs + 22, rel(t_mat))
    inner += typed("YOU'RE LITERALLY READING", px, 330.0, fs, INK, .05)
    inner += typed(l2, px, 420.0, fs, INK, rel(t_their))
    inner += typed("TO THEM IN COURT", px, 510.0, fs, INK, rel(t_to))
    inner += bars_block(4, px, 600.0, [640.0, 700.0, 560.0, 420.0])
    inner += stamp(st, "IN COURT", 600.0, 800.0, 56.0, SIGNAL, rel(t_court), None, rot=-3.0, border=6.0)
    page = page_box(st, 110.0, 170.0, 860.0, 1000.0, inner, -1.0, gone, rot_to=-1.0)
    st.layer("pg0", b, e - TAIL_S, shake(page, [rel(t_court) + .12]), z=Z_PAGE)
    flashes(st, "fl0", [(t_court + .12, 2, PAPER, .25)])
    aj_window(st, 0, b, e, b, e - .3)
    for t, snd, ch in ((b + .05, None, True), (b + .1, "tic", False), (t_their, "tic", False), (t_mat, "detail", True), (t_to, "tic", False), (t_court + .1, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S2 · 2,87 -> 5,69 s · studio : la lumière, la frise et le curseur sur 2021 =========================================================================
    t_light, t_bec, t_2021 = R("light", 1, 1, 1)["start"], R("because", 1, 1, 1)["start"] - LEAD_S, R("2021", 1, 1, 1)["start"]
    begin, end = rows[1]["t0"], wins[2]["start"] - .03
    off = end - begin
    rel1 = lambda t: t - begin
    cells = rule_cell(120, 960, 300.0, rel1(t_bec), off, colour=PAPER, thick=3.0)
    cells += tick_cells([120 + i * 105 for i in range(9)], 300.0, rel1(t_bec) + .1, off, height=16.0)
    st.layer("fr1", begin, end, cells)
    tl = Timeline(pop_state((120.0, 300.0)))
    pop(tl, t_bec + .05)
    tl.tween(t_2021 - TRAVEL_S, t_2021, EASE_TRAVEL, x=120.0 + 6 * 105)
    layer, extra = dot_layer("rd_fr", tl, t_bec, end, st.k, uid="fr")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    flashes(st, "fl1", [(t_light, 2, "#FFF4DC", .35)])
    for t, snd, ch in ((t_light, "detail", True), (t_bec, "tic", True), (t_2021, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S3 a S5 · 5,69 -> 12,95 s · le badge (repli de l'archive A1), la pile de pages, l'envol ====================================================
    b, e, rel, gone, final = scene(2, "2")
    t_emp, t_left = R("employee", 1, 2, 2)["start"] - LEAD_S, R("left", 1, 3, 3)["start"]
    t_took, t_int1 = R("took", 1, 3, 3)["start"], R("internal", 1, 3, 3)["start"] - LEAD_S
    t_int2, t_launch = R("internal", 2, 3, 3)["start"] - LEAD_S, R("launched", 1, 4, 4)["start"]
    t_to2, t_world = R("to", 1, 4, 4)["start"], R("world", 1, 4, 4)["start"]
    badge_text = typed("EMPLOYEE", 70.0, 560.0, 56.0, INK, rel(t_emp))
    cells = badge_cell(st, 330.0, 230.0, rel(b) + .05, rel(t_left) - .1, badge_text)
    st.layer("bd2", b, e - TAIL_S, cells, z=Z_PAGE)
    pages = ""
    specs = [(150.0, -3.0, max(R("took", 1, 3, 3)["start"] - .4, t_left + .35), None, 0), (168.0, 1.0, t_took, "INTERNAL DOCUMENTS", t_int1), (186.0, 4.0, t_int2 - .15, "INTERNAL RESEARCH", t_int2)]
    for i, (x, rot, appear, tab, tab_at) in enumerate(specs):
        inner = bars_block(5, 50.0, 80.0, [620.0, 660.0, 540.0, 600.0, 400.0], 70.0)
        if tab:
            label = typed(tab, 24.0, -14.0, 30.0, INK, rel(tab_at))
            inner = tab_cell(label, 10.0, -50.0, rel(tab_at)) + inner
        fly = rel(t_launch) + i * .08
        pages += page_box(st, x, 190.0 + i * 12, 760.0, 940.0, inner, rel(appear), fly, rot_to=rot, rot_from=rot - 2.0, side="bottom", exit_side="top")
    pages += typed("TO THE WORLD", 540 - 330.0, 790.0, 110.0, PAPER, rel(t_to2 - LEAD_S))
    pages += pop_cell(540 + 330.0 + 40, 790.0 - 38.0, 36.0, rel(t_world) + .15)
    st.layer("pl2", b, e - TAIL_S, pages, z=Z_PAGE)
    aj_window(st, 2, b, e, b, e - .3)
    for t, snd, ch in ((b, "scene", True), (t_emp, "tic", False), (t_left, "detail", True), (specs[0][2], "scene", True), (t_took, "tic", True), (t_int1, "tic", False),
                       (specs[2][2], "scene", True), (t_int2, "tic", False), (t_launch, "detail", True), (t_to2, "tic", False), (t_world, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S6 · 13,07 -> 15,49 s · studio : « in court » en étiquette (repli de la salle d'audience A2) =====================================================
    t_c5 = R("court", 1, 5, 5)["start"] - LEAD_S
    begin, end = rows[5]["t0"], rows[5]["t1"] + .06
    cells = typed("IN COURT", 96.0, 288.0, 64.0, GREY, t_c5 - begin, gone=end - begin) + rule_cell(72, 560, 306.0, t_c5 - begin, end - begin, colour=GREY, thick=2.0)
    st.layer("ct5", begin, end, cells)
    st.beat(t_c5, "tic", True)
    st.beat(R("saying", 1, 5, 5)["start"], "detail")

    # ===== S7 · 15,49 -> 17,17 s · la phrase qu'on retient : fond assombri, voix rapportée en italique, trait de feutre rouge sous « on purpose » ==========
    begin, end = rows[6]["t0"], rows[6]["t1"] + .08
    off, rel6 = end - begin, (lambda t: t - begin)
    w6 = rows[6]["_words"]
    quote = [("“we didn't know", 84.0, 230.0, w6[0]["start"]), ("we're not doing this", 72.0, 310.0, w6[3]["start"]), ("on purpose”", 72.0, 390.0, w6[7]["start"])]
    cells = "".join(serif_cell(text, 540 - serif_width(text, size) / 2, y, size, PAPER, rel6(at - LEAD_S), off) for text, size, y, at in quote)
    t_pur = R("purpose", 1, 6, 6)["start"]
    x_p = 540 - serif_width("on purpose”", 72.0) / 2
    cells += (f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;transform:rotate(-1.2deg);transform-origin:{x_p:.0f}px 410px">'
              + rule_cell(x_p - 6, x_p + serif_width("on purpose", 72.0) + 6, 412.0, rel6(t_pur), off, colour=SIGNAL, thick=6.0) + "</div>")
    st.layer("vq6", begin, end, cells)
    dark = f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;background:#000;opacity:.3"></div>'
    st.layer("dk6", begin, end, dark, z=11)
    for t, snd, ch in ((begin + .02, None, True), (w6[3]["start"], "tic", False), (t_pur, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S8 et S9 · 17,23 -> 23,43 s · la page « INTERNAL RESEARCH » revient : les deux lignes, le surligneur, « we didn't know » barré ====================
    b, e, rel, gone, final = scene(7, "7")
    t_res, t_stu = R("research", 1, 7, 7)["start"] - LEAD_S, R("studies", 1, 7, 7)["start"] - LEAD_S
    t_chi, t_add = R("children", 1, 8, 8)["start"] - LEAD_S, R("addicted", 1, 8, 8)["start"]
    t_body, t_dys = R("body", 1, 8, 8)["start"] - LEAD_S, R("dysmorphia", 1, 8, 8)["start"]
    t_end8 = R("women", 1, 8, 8)["end"]
    f2 = 54.0
    inner = tab_cell(typed("INTERNAL RESEARCH", 24.0, -14.0, 30.0, INK, rel(t_res)), 10.0, -50.0, rel(t_res))
    inner += typed("RESEARCH STUDIES", 60.0, 150.0, 64.0, INK, rel(t_stu))
    inner += bars_block(3, 60.0, 190.0, [620.0, 700.0, 520.0], 30.0)
    inner += highlight(60.0 + width_of("CHILDREN WERE ", f2) - 10, 330.0 - .70 * f2 - 8, width_of("BEING ADDICTED", f2) + 20, .70 * f2 + 22, rel(t_add))
    inner += typed("CHILDREN WERE BEING ADDICTED", 60.0, 330.0, f2, INK, rel(t_chi))
    inner += highlight(48.0, 430.0 - .70 * f2 - 8, width_of("BODY DYSMORPHIA", f2) + 24, .70 * f2 + 22, rel(t_dys))
    inner += typed("BODY DYSMORPHIA IN YOUNG WOMEN", 60.0, 430.0, f2, INK, rel(t_body))
    inner += bars_block(4, 60.0, 520.0, [640.0, 700.0, 560.0, 420.0], 36.0)
    inner += serif_cell("we didn't know", 60.0, 760.0, 44.0, INK, rel(t_end8 - .1))
    inner += rule_cell(52.0, 60.0 + serif_width("we didn't know", 44.0) + 8, 744.0, rel(t_end8), None, colour=SIGNAL, thick=4.0)
    page = page_box(st, 110.0, 170.0, 860.0, 1000.0, inner, rel(b), gone, rot_to=1.0)
    st.layer("pg7", b, e - TAIL_S, page, z=Z_PAGE)
    aj_window(st, 7, b, e, b, e - .3)
    for t, snd, ch in ((b, "scene", True), (t_res, "tic", False), (t_stu, "tic", False), (t_chi, "tic", True), (t_add, "detail", True), (t_body, "tic", True),
                       (t_dys, "detail", True), (t_end8, "tic_vide", True)):
        st.beat(t, snd, ch)

    # ===== S10 · 23,55 -> 27,87 s · studio : la bande de papier « THEIR OWN MATERIAL » (PROOF derrière la tête vient de la carte) ==============================
    t_th9, t_ma9 = R("their", 1, 9, 9)["start"] - LEAD_S, R("material", 1, 9, 9)["start"]
    begin, end = rows[9]["t0"], rows[9]["t1"] + .02
    rel9 = lambda t: t - begin
    strip_in = typed("THEIR OWN MATERIAL", 40.0, 90.0, 60.0, INK, rel9(t_th9) + .1)
    strip_in = highlight(28.0, 28.0, width_of("THEIR OWN MATERIAL", 60.0) + 24, 78.0, rel9(t_ma9)) + strip_in
    strip = page_box(st, 190.0, 140.0, 700.0, 130.0, strip_in, rel9(t_th9), rel9(end) - .3, rot_to=-1.0, side="top", exit_side="top")
    st.layer("st9", begin, end, strip)
    st.beat(t_th9, "scene", True)
    st.beat(t_ma9, "detail")

    # ===== S11 · 31,09 -> 32,73 s · la page de l'ouverture revient, se vide barre par barre ; le point final se pose ===============================================
    b, e, rel, gone, final = scene(13, "13")
    fade = [rel(31.20) + i * .045 for i in range(9)]
    inner = bars_block(9, 60.0, 120.0, [640.0, 740.0, 560.0, 700.0, 460.0, 680.0, 520.0, 720.0, 400.0], 90.0, fade_at=fade)
    page = page_box(st, 110.0, 170.0, 860.0, 1000.0, inner, rel(b), 999.0, rot_to=-1.0)
    st.layer("pg13", b, e, page, z=Z_PAGE)
    t_dot = 31.68
    st.layer("dt13", t_dot - .02, duration - TAIL_S, pop_cell(540.0, 670.0, 30.0, .02))
    aj_window(st, 13, b, e, b, e + 5)
    for t, snd, ch in ((b, "scene", True), (31.20, "tic", False), (t_dot, "tic_vide", True)):
        st.beat(t, snd, ch)
    print(f"dossier s03 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {sorted(wins)}")
    return st.result()


STORIES.update({"dossier_s03": dossier_s03})
