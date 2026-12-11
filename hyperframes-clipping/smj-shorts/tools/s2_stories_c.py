"""Histoire Style 2 du clip 2, « Le bouton like » : d'après style2_premium_storytelling/PRODUCTION_SHEETS/S02_LIKE_STYLE2.md.

Monde « Écran » : téléphone générique sans marque, balance, pouce, fil de cartes, grille de pubs. Aucune image téléchargée (repli : cœurs qui montent à la place de l'image C1).
"""
from v7_kit import GREY, LEAD_S, OUT_S, PAPER, SIGNAL, bahn_width, pop_cell, rule_cell, serif_cell, serif_width
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, flashes, shake, typed
from s2_ecran import (S2E_CSS, balance_cell, crack_cell, feed_cells, grid_cells, heart_cell, phone_inner, phone_layer, reticle, ring_spin, ripple, thumb_cell)
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of

TABLE2 = "#1E2227"


def dossier_s02(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += S2_CSS + S2E_CSS
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    wins = windows_of(card, rows, blocks, duration)
    keys = sorted(wins)
    last_window = duration - 0.01

    def contiguous(i: int) -> bool:
        """La fenêtre `i` est suivie, sans trou, d'une autre fenêtre de détourage."""
        later = [wins[k] for k in keys if wins[k]["start"] > wins[i]["start"] and wins[k].get("matte")]
        return bool(later) and min(w["start"] for w in later) - wins[i]["end"] <= .06

    def scene(wid: int, shrink_at: float = None, scale: float = .55, origin: str = "100% 100%", tone: str = TABLE2):
        w = wins[wid]
        b, e = w["start"], w["end"]
        final, joined = e >= last_window, contiguous(wid)
        table_cell(st, b, e if (final or joined) else e - TAIL_S, f"tb{wid}", colour=tone)
        aj_window(st, wid, b, e, b if shrink_at is None else shrink_at, e + 5 if (final or joined) else e - .3, scale, origin)
        return b, e, (lambda t: t - b)

    # ===== S1 + S2 + S3 · le téléphone : il entre à 0,9 s, le cœur se remplit à « like », il passe au premier plan à « realized », le cœur se vide à « lack » ====
    t_like, t_lack = R("like", 1, 0, 0)["start"], R("lack", 1, 2, 2)["start"]
    t_real = R("realized", 1, 2, 2)["start"]
    p0 = .9
    ph_end = rows[3]["t0"] + .4
    rel_p = lambda t: t - p0
    stops = [(p0, 700, 1950, .62), (p0 + .42, 700, 830, .62), (t_real - .2, 700, 830, .62), (t_real + .3, 500, 130, 1.0), (rows[3]["t0"] - .05, 500, 130, 1.0), (ph_end, 1200, 130, 1.0)]
    phone_layer(st, "ph", p0, ph_end, stops, phone_inner(rel_p(t_like), rel_p(t_lack), rel_p(t_lack) + .05))
    heart_xy = (700 + 30 * .62 + 22, 830 + 586 * .62 + 22)
    st.layer("tc1", t_like - .05, t_like + .5, ripple(heart_xy[0], heart_xy[1], .05, 90.0), z=34)
    st.beat(p0, "tic", True)
    st.beat(t_like, "tic", True)

    begin, end = rows[1]["t0"], rows[1]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_we, t_joy, t_hap = rows[1]["_words"][4]["start"] - LEAD_S, R("joy", 1, 1, 1)["start"] - LEAD_S, R("happiness", 1, 1, 1)["start"]
    sent = "we meant for this to be"
    cells = serif_cell(sent, 540 - serif_width(sent, 60.0) / 2, 190.0, 60.0, PAPER, rel(t_we), off)
    cells += serif_cell("JOY", 540 - serif_width("JOY", 130.0) / 2, 330.0, 130.0, PAPER, rel(t_joy), off)
    for k, (fs, dx) in enumerate(((34, 0), (46, 60), (30, 118), (52, 170), (38, 224), (46, 270))):
        n = st.uid()
        st.css += f"@keyframes hu{n}{{0%{{opacity:0;transform:translateY(0)}}20%{{opacity:.9}}100%{{opacity:0;transform:translateY(-380px)}}}}\n"
        cells += (f'<span class="hrt" style="left:{720 + dx}px;top:1090px;font-size:{fs}px;color:{PAPER};opacity:0;animation:hu{n} 1.1s ease-out {rel(t_hap) + k * .11:.3f}s forwards">♥</span>')
    st.layer("jy1", begin, end, cells)
    for t, snd, ch in ((t_we, "tic", True), (t_joy, "tic", True), (t_hap, "detail", True)):
        st.beat(t, snd, ch)

    b, e, rel = scene(2, shrink_at=t_real + .2, scale=.55, origin="0% 100%", tone="#222A34")
    t_lk = t_lack - LEAD_S
    st.layer("lk2", b, e - TAIL_S if not contiguous(2) else e, typed("LACK OF LIKES", 600.0, 1340.0, 56.0, PAPER, rel(t_lk)), z=Z_PAGE)
    for t, snd, ch in ((t_real, "detail", True), (t_lack, "tic_vide", True)):
        st.beat(t, snd, ch)

    # ===== S4 · 7,07 -> 10,19 s · la balance : le cœur vide l'emporte sur le cœur plein ===============================================================
    b, e, rel = scene(3, scale=.6, origin="50% 100%", tone="#2A2420")
    t_str, t_hav = R("stronger", 1, 3, 3)["start"], R("having", 1, 3, 3)["start"] - LEAD_S
    cells = balance_cell(st, 540.0, 560.0, rel(t_str) - .1, rel(b) + .05)
    cells += typed("STRONGER", 860.0 - width_of("STRONGER", 72.0) / 2, 440.0, 72.0, PAPER, rel(t_str))
    cells += typed("HAVING THE LIKES", 60.0, 900.0, 40.0, GREY, rel(t_hav))
    st.layer("bl3", b, e - TAIL_S, cells, z=Z_PAGE)
    for t, snd, ch in ((b + .05, "scene", True), (t_str, "mot", True), (t_hav, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S5 · 10,31 -> 14,19 s · studio : un pouce levé qui se retourne et devient rouge, le pouce fantôme barré ==========================================
    begin, end = rows[4]["t0"], rows[4]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_thu, t_down = R("thumbs", 1, 4, 4)["start"] - LEAD_S, R("down", 1, 4, 4)["start"]
    t_not, t_up = R("not", 1, 4, 4)["start"] - LEAD_S, R("up", 1, 4, 4)["start"]
    cells = thumb_cell(st, 540.0, 250.0, rel(t_thu), rel(t_down) - .1, SIGNAL)
    cells += thumb_cell(st, 330.0, 270.0, rel(t_not), None, SIGNAL, rel(t_up) - .1, GREY, .8)
    st.layer("tm4", begin, end, cells)
    for t, snd, ch in ((t_thu, "tic", True), (t_down, "tic", True), (t_not, "detail", True), (t_up, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S6 · 14,31 -> 17,45 s · la grille de pubs : zoom arrière depuis la carte, le réticule se pose, le toucher ====================================
    b, e, rel = scene(5, scale=.5, origin="0% 100%", tone="#1A2026")
    t_adv, t_cer, t_beh = R("advertising", 1, 5, 5)["start"], R("certainty", 1, 5, 5)["start"] - LEAD_S, R("behavior", 1, 5, 5)["start"]
    grid, info = grid_cells(st, rel(b), rel(t_adv) - .15)
    cells = grid + typed("ADVERTISING MODEL", 100.0, 130.0, 60.0, PAPER, rel(t_adv))
    cx, cy = 100 + 300 + 140, 190 + 600 + 140
    cells += reticle(cx, cy, rel(t_cer)) + ripple(cx, cy, rel(t_beh))
    st.layer("gr5", b, e - TAIL_S if not contiguous(5) else e, cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_adv - .15, "detail", True), (t_cer, "tic", True), (t_beh, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S7 + S8 · 17,57 -> 22,11 s · le fil : « negative » marque deux cartes, la carte touchée remonte en tête et grandit à « works better » ===========
    b, e, rel = scene(6, scale=.48, origin="100% 100%", tone="#22262B")
    t_n1, t_n2 = R("negative", 1, 6, 6)["start"] - LEAD_S, R("negative", 2, 6, 6)["start"] - LEAD_S
    t_clk, t_head = R("click", 1, 6, 6)["start"], R("headlines", 1, 6, 6)["start"] - LEAD_S
    t_cb, t_wb = R("clickbait", 1, 7, 7)["start"], R("works", 1, 7, 7)["start"]
    feed = feed_cells(st, rel(b), rel(b) + .9, [(1, rel(t_n1), rel(t_n2)), (2, rel(t_n2), None)], (2, rel(t_clk)), (2, rel(t_cb)), rel(t_wb))
    cells = feed + typed("HEADLINES", 110.0, 118.0, 60.0, PAPER, rel(t_head), gone=rel(t_cb) - .02) + typed("CLICKBAIT", 110.0, 118.0, 60.0, PAPER, rel(t_cb))
    st.layer("fd6", b, e - TAIL_S, cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_n1, "tic", True), (t_n2, "tic", True), (t_clk, "tic", True), (t_head, "detail", True), (t_cb, "mot", True), (t_wb, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S9 · 22,23 -> 23,59 s · studio : un anneau tourne deux fois (le mot PSYCHOLOGY vient de la carte, derrière la tête) =========================
    t_opt, t_psy = R("optimizes", 1, 8, 8)["start"] - LEAD_S, R("psychology", 1, 8, 8)["start"]
    begin, end = rows[8]["t0"], rows[8]["t1"] + .06
    st.layer("rg8", begin, end, ring_spin(st, 900.0, 220.0, 200.0, t_opt - begin, 2.0, 1.2, end - begin))
    for t, snd, ch in ((t_opt, "tic", True), (t_psy, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S10 · 23,71 -> 26,74 s · la grille revient, la case centrale se fissure à « broken », le cœur vide, le point final =============================
    b, e, rel = scene(9, scale=.55, origin="50% 100%", tone="#26201F")
    t_adv2, t_brk = R("advertising", 1, 9, 9)["start"], R("broken", 1, 9, 9)["start"]
    t_part = R("part", 1, 9, 9)["start"]
    grid, info = grid_cells(st, rel(b) + .05, None, hearts=False)
    fx, fy = info[0], info[1]
    inner = grid + typed("ADVERTISING MODEL", 100.0, 130.0, 60.0, PAPER, rel(t_adv2)) + crack_cell(st, fx, fy, rel(t_brk))
    hearts = f'<div style="opacity:0;animation:tk-in .2s ease {rel(t_part):.3f}s forwards">{heart_cell(fx - 116.0, fy + 10.0, 70.0)}</div>'
    st.layer("gk9", b, e, shake(inner, [rel(t_brk)]) + hearts, z=Z_PAGE)
    flashes(st, "fl9", [(t_brk, 2, PAPER, .22)])
    t_dot = 25.90
    st.layer("dt9", t_dot - .02, duration - TAIL_S, pop_cell(fx + 130.0, fy - 100.0, 30.0, .02), z=34)
    for t, snd, ch in ((b, "scene", True), (t_adv2, "tic", False), (t_brk, "mot", True), (t_part, "tic_vide", True), (t_dot, "tic", True)):
        st.beat(t, snd, ch)
    print(f"dossier s02 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s02": dossier_s02})
