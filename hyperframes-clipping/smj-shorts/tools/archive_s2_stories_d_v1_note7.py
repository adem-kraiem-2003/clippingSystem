"""Histoire Style 2 du clip 9, « Les enfants d'abord » : compositions neuves, différentes de celles des clips 3, 8 et 2 (consigne : être varié et flexible).

Hook : un petit cercle (KIDS) mène un grand (ADULTS). Rangée d'enfants qui se remplissent, grille d'expérience où un point saute, AJ en haut à droite. TIKTOK / MUSICALLY en gros
caractères avec les âges qui roulent, AJ en bas à gauche. Chaîne GAMIFICATION / VIDEO GAMES / GAMBLING avec une machine à sous qui s'arrête sur trois cercles, AJ en bas au centre.
Aucune image téléchargée.
"""
from v7_kit import (BAHN_BASE_EM, CAP_EM, EASE_TRAVEL, GREY, LEAD_S, OUT_S, PAPER, SIGNAL, TRAVEL_S, Timeline, bahn_width, dot_layer, letter_cells, pop, pop_cell, pop_state, rule_cell,
                    word_cell)
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, arrow, counter, flashes, num_width, typed
from s2_ecran import S2E_CSS
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of
from s2_stories_b import whip


def circle(cx: float, cy: float, d: float, appear: float, gone: float = None, colour: str = PAPER, outline: bool = True, border: float = 6.0) -> str:
    """Un cercle (contour ou plein) qui entre en grossissant de 0,6 à 1."""
    style = f"border:{border:.0f}px solid {colour};box-sizing:border-box;" if outline else f"background:{colour};"
    out = f",vl-gone .14s ease-in {gone:.3f}s forwards" if gone is not None else ""
    return (f'<div style="position:absolute;left:{cx - d / 2:.1f}px;top:{cy - d / 2:.1f}px;width:{d:.1f}px;height:{d:.1f}px;border-radius:50%;{style}opacity:0;'
            f'animation:hf-in .22s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards{out}"></div>')


def reel_cell(stage: Stage, x: float, y: float, w: float, h: float, spin_at: float, stop_at: float) -> str:
    """Un rouleau de machine à sous : une fenêtre (w x h) où défile une colonne de formes (carré, triangle, étoile = losange, cercle) qui s'arrête sur le cercle."""
    n = stage.uid()
    cell = h
    shapes = []
    for k in range(9):
        kind = k % 4
        cx, base = w / 2, k * cell
        if kind == 0:
            shapes.append(f'<div style="position:absolute;left:{cx - 34:.1f}px;top:{base + cell / 2 - 34:.1f}px;width:68px;height:68px;border:6px solid {PAPER};box-sizing:border-box"></div>')
        elif kind == 1:
            shapes.append(f'<div style="position:absolute;left:{cx - 36:.1f}px;top:{base + cell / 2 - 32:.1f}px;width:0;height:0;border-left:36px solid transparent;border-right:36px solid transparent;border-bottom:64px solid {PAPER}"></div>')
        elif kind == 2:
            shapes.append(f'<div style="position:absolute;left:{cx - 30:.1f}px;top:{base + cell / 2 - 30:.1f}px;width:60px;height:60px;background:{PAPER};transform:rotate(45deg)"></div>')
        else:
            shapes.append(f'<div style="position:absolute;left:{cx - 36:.1f}px;top:{base + cell / 2 - 36:.1f}px;width:72px;height:72px;border-radius:50%;border:6px solid {PAPER};box-sizing:border-box"></div>')
    end_y = -7 * cell
    stage.css += f"@keyframes rl{n}{{from{{transform:translateY(0)}}to{{transform:translateY({end_y:.1f}px)}}}}\n"
    dur = max(stop_at - spin_at, .3)
    return (f'<div style="position:absolute;left:{x:.1f}px;top:{y:.1f}px;width:{w}px;height:{h}px;overflow:hidden;border:4px solid {GREY};border-radius:14px;box-sizing:content-box;opacity:0;'
            f'animation:tk-in .2s ease {spin_at - .1:.3f}s forwards">'
            f'<div style="position:absolute;left:0;top:0;width:{w}px;height:{cell * 9}px;animation:rl{n} {dur:.2f}s cubic-bezier(.3,.1,.1,1) {spin_at:.3f}s both">{"".join(shapes)}</div></div>')


def dossier_s09(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += S2_CSS + S2E_CSS
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    wins = windows_of(card, rows, blocks, duration)
    keys = sorted(wins)
    last_window = duration - .01

    def contiguous(i: int) -> bool:
        later = [wins[k] for k in keys if wins[k]["start"] > wins[i]["start"] and wins[k].get("matte")]
        return bool(later) and min(w["start"] for w in later) - wins[i]["end"] <= .13

    def scene(wid: int, scale: float, origin: str, tone: str):
        w = wins[wid]
        b, e = w["start"], w["end"]
        final, joined = e >= last_window, contiguous(wid)
        table_cell(st, b, e if (final or joined) else e - TAIL_S, f"tb{wid}", colour=tone)
        aj_window(st, wid, b, e, b, e + 5 if (final or joined) else e - .3, scale, origin)
        return b, e, (lambda t: t - b)

    # ===== S1 · 0,05 -> 1,79 s · studio : un petit cercle (KIDS) mène un grand (ADULTS) ==============================================================
    t_k, t_get, t_ad = R("kids", 1, 0, 0)["start"] - LEAD_S, R("get", 2, 0, 0)["start"], R("adults", 1, 0, 0)["start"] - LEAD_S
    end = rows[0]["t1"] + .06
    cells = rule_cell(72, 1008, 392.0, .12, end)
    cells += circle(210.0, 290.0, 76.0, t_k, end, outline=False)
    cells += typed("KIDS", 210.0 - width_of("KIDS", 56.0) / 2, 200.0, 56.0, PAPER, t_k + .05, gone=end)
    cells += arrow(300.0, 640.0, 290.0, t_get, end, PAPER, thick=6.0, head=22.0)
    cells += circle(800.0, 290.0, 220.0, t_ad, end, border=8.0)
    cells += circle(800.0, 290.0, 220.0, t_ad + .25, end, outline=False)
    cells += typed("ADULTS", 800.0 - width_of("ADULTS", 64.0) / 2, 130.0, 64.0, PAPER, t_ad + .05, gone=end)
    st.layer("h0", 0.0, end, cells)
    whip(st, "wh1", rows[1]["t0"] - .1)
    for t, snd, ch in ((.12, None, True), (t_k, "tic", True), (t_get, "detail", True), (t_ad, "mot", True), (rows[1]["t0"] - .1, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S2 + S3 · 1,91 -> 7,09 s · AJ en haut à droite ; la rangée d'enfants se remplit, « victims », la grille d'expérience où un point saute ============
    b, e, rel = scene(1, .5, "100% 0%", "#26211D")
    t_ch, t_bec = R("children", 1, 1, 1)["start"] - LEAD_S, R("becoming", 1, 1, 1)["start"]
    t_vic = R("victims", 1, 1, 1)["start"] - LEAD_S
    t_gui, t_pig, t_ess = R("guinea", 1, 2, 2)["start"] - LEAD_S, R("pigs", 1, 2, 2)["start"], R("essentially", 1, 2, 2)["start"]
    cells = typed("CHILDREN", 90.0, 1380.0, 64.0, PAPER, rel(t_ch))
    for i in range(10):
        cx = 126.0 + i * 94.0
        cells += circle(cx, 1500.0, 72.0, rel(t_ch) + i * .06)
        cells += circle(cx, 1500.0, 72.0, rel(t_bec) + i * .09, outline=False)
    cells += typed("VICTIMS", 90.0 + width_of("CHILDREN ", 64.0) + 40, 1380.0, 64.0, SIGNAL, rel(t_vic))
    gx, gy, sq, gap = 80.0, 210.0, 120.0, 16.0
    cell_xy = lambda c, r: (gx + c * (sq + gap) + sq / 2, gy + r * (sq + gap) + sq / 2)
    for r in range(3):
        for c in range(3):
            x0, y0 = gx + c * (sq + gap), gy + r * (sq + gap)
            cells += (f'<div style="position:absolute;left:{x0:.1f}px;top:{y0:.1f}px;width:{sq}px;height:{sq}px;border:4px solid #59616A;border-radius:12px;box-sizing:border-box;opacity:0;'
                      f'animation:tk-in .25s ease {rel(t_gui) + (r * 3 + c) * .03:.3f}s forwards"></div>')
    cells += typed("GUINEA PIGS", 80.0, 700.0, 72.0, PAPER, rel(t_gui) + .05)
    st.layer("ch1", b, e - TAIL_S, cells, z=Z_PAGE)
    hops = [(t_gui, cell_xy(1, 1)), (t_pig, cell_xy(0, 2)), (t_ess, cell_xy(2, 0))]
    tl = Timeline(pop_state(hops[0][1]))
    pop(tl, hops[0][0])
    prev = hops[0][0]
    for t, (hx, hy) in hops[1:]:
        hop = min(TRAVEL_S, t - prev - .05)
        tl.tween(t - hop, t, EASE_TRAVEL, x=hx, y=hy)
        prev = t
    layer, extra = dot_layer("rd_g", tl, t_gui - .02, e - TAIL_S, st.k, uid="g")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    for t, snd, ch in ((b, "scene", True), (t_ch, "tic", True), (t_bec, "detail", True), (t_vic, "mot", True), (t_gui, "tic", True), (t_pig, "tic", False), (t_ess, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S4 · 7,21 -> 8,95 s · studio : le point glisse de KIDS à ADULTS sur un filet (rappel de l'ouverture, autrement) =====================================
    begin, end = rows[3]["t0"], rows[3]["t1"] + .06
    off, rel = end - begin, (lambda t: t - begin)
    t_k2, t_a2, t_y2 = R("kids", 1, 3, 3)["start"] - LEAD_S, R("adults", 1, 3, 3)["start"], R("get", 2, 3, 3)["start"]
    cells = rule_cell(120, 960, 330.0, rel(begin) + .04, off, thick=3.0)
    cells += typed("KIDS", 120.0, 280.0, 72.0, PAPER, rel(t_k2), gone=off) + typed("ADULTS", 960.0 - width_of("ADULTS", 72.0), 280.0, 72.0, PAPER, rel(t_a2 - .1), gone=off)
    st.layer("rp3", begin, end, cells)
    tl = Timeline(pop_state((120.0, 330.0)))
    pop(tl, t_k2 + .05)
    tl.tween(t_y2 - .1, t_a2 + .05, EASE_TRAVEL, x=960.0)
    tl.tween(end, end + OUT_S, EASE_TRAVEL, op=0.0)
    layer, extra = dot_layer("rd_r", tl, t_k2, end + OUT_S + .05, st.k, uid="r")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    for t, snd, ch in ((begin + .04, None, True), (t_k2, "tic", True), (t_a2, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S5 + S6 · 9,07 -> 14,33 s · AJ en bas à gauche ; TIKTOK en gros, il se réécrit en MUSICALLY, les âges roulent, retour à TIKTOK ======================
    b, e, rel = scene(4, .5, "0% 100%", "#14202A")
    t_tt1, t_mus = R("tiktok", 1, 4, 4)["start"] - LEAD_S, R("musically", 1, 5, 5)["start"] - LEAD_S
    t_8, t_10 = R("eightyearolds", 1, 5, 5)["start"] - LEAD_S, R("tenyearolds", 1, 5, 5)["start"] - LEAD_S
    t_tt2 = R("tiktok", 1, 5, 5)["start"] - LEAD_S
    swap_a, swap_b = t_mus - .3, t_tt2 - .32
    fs_t, base_t = 190.0, 560.0
    tik, mus = "TIKTOK", "MUSICALLY"
    left_tik, left_mus = 540 - bahn_width(tik, fs_t) / 2, 540 - bahn_width(mus, 150.0) / 2
    cells = letter_cells(tik, left_tik, base_t, fs_t, PAPER, [rel(t_tt1) + .03 * i for i in range(len(tik))], [rel(swap_a) + .03 * i for i in range(len(tik))])
    cells += letter_cells(mus, left_mus, base_t, 150.0, PAPER, [rel(t_mus) + .03 * i for i in range(len(mus))], [rel(swap_b) + .03 * i for i in range(len(mus))])
    cells += letter_cells(tik, left_tik, base_t, fs_t, PAPER, [rel(t_tt2) + .03 * i for i in range(len(tik))])
    cf = 270.0
    cells += counter(st, 8, 120.0, 930.0, cf, PAPER, rel(t_8), rel(swap_b) + .1, dur=.6)
    cells += typed("YEAR-OLDS", 120.0, 1000.0, 44.0, GREY, rel(t_8) + .3, gone=rel(swap_b) + .1)
    cells += counter(st, 10, 560.0, 930.0, cf, PAPER, rel(t_10), rel(swap_b) + .1, dur=.8)
    cells += typed("YEAR-OLDS", 560.0, 1000.0, 44.0, GREY, rel(t_10) + .3, gone=rel(swap_b) + .1)
    st.layer("tk4", b, e - TAIL_S if not contiguous(4) else e, cells, z=Z_PAGE)
    flashes(st, "fl4", [(b + .02, 2, PAPER, .22)])
    for t, snd, ch in ((b, "scene", True), (t_tt1, "mot", True), (t_mus, "tic", True), (t_8, "tic", True), (t_10, "tic", True), (t_tt2, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S7 + S8 · 14,45 -> 20,55 s · AJ en bas au centre ; la chaîne, le point descend, la machine à sous s'arrête sur trois cercles, « the same psychology » =======
    b, e, rel = scene(6, .5, "50% 100%", "#1C211C")
    t_gam, t_vid, t_gb = R("gamification", 1, 6, 6)["start"] - LEAD_S, R("video", 1, 6, 6)["start"] - LEAD_S, R("gambling", 1, 6, 6)["start"] - LEAD_S
    t_same, t_psy = R("same", 1, 7, 7)["start"], R("psychology", 1, 7, 7)["start"] - LEAD_S
    ys = [380.0, 560.0, 740.0]
    x_l = 130.0
    cap = CAP_EM * 96.0
    cells = ""
    for text, base, at in (("GAMIFICATION", ys[0], t_gam), ("VIDEO GAMES", ys[1], t_vid), ("GAMBLING", ys[2], t_gb)):
        cells += word_cell(text, x_l, base, 96.0, PAPER, rel(at), None)
        cells += circle(80.0, base - cap / 2, 24.0, rel(at), None, outline=False)
    cells += (f'<div style="position:absolute;left:79px;top:{ys[0] - cap / 2:.1f}px;width:2px;height:{ys[2] - ys[0]:.1f}px;background:#59616A;opacity:0;animation:tk-in .3s ease {rel(t_vid):.3f}s forwards"></div>')
    reels = ""
    for i in range(3):
        reels += reel_cell(st, 720.0 + i * 114.0, 650.0, 100.0, 130.0, rel(t_gb) + .05, rel(t_gb) + .65 + i * .22)
    cells += reels
    br = f"opacity:0;animation:tk-in .3s ease {rel(t_same):.3f}s forwards;background:{PAPER};position:absolute;"
    cells += f'<div style="{br}left:688px;top:{ys[0] - cap:.1f}px;width:8px;height:{ys[2] - ys[0] + cap:.1f}px"></div>'
    cells += f'<div style="{br}left:668px;top:{ys[0] - cap:.1f}px;width:28px;height:8px"></div><div style="{br}left:668px;top:{ys[2]:.1f}px;width:28px;height:8px"></div>'
    cells += typed("PSYCHOLOGY", 80.0, 1010.0, 150.0, PAPER, rel(t_psy))
    st.layer("ch6", b, e, cells, z=Z_PAGE)
    tl = Timeline(pop_state((80.0, ys[0] - cap / 2)))
    pop(tl, t_gam)
    tl.tween(t_vid - TRAVEL_S + .12, t_vid + .06, EASE_TRAVEL, y=ys[1] - cap / 2)
    tl.tween(t_gb - TRAVEL_S + .12, t_gb + .06, EASE_TRAVEL, y=ys[2] - cap / 2)
    tl.tween(t_same - .1, t_same + OUT_S - .1, EASE_TRAVEL, op=0.0)
    layer, extra = dot_layer("rd_c", tl, t_gam - .02, e, st.k, uid="c")
    st.layers.append(layer)
    st.k += 1
    st.css += extra
    t_dot = rows[7]["_words"][-1]["end"] + .15
    st.layer("dt7", t_dot - .02, duration - TAIL_S, pop_cell(80.0 + width_of("PSYCHOLOGY", 150.0) + 54.0, 1010.0 - 36.0, 38.0, .02), z=34)
    for t, snd, ch in ((b, "scene", True), (t_gam, "tic", True), (t_vid, "tic", True), (t_gb, "mot", True), (t_gb + .65, "detail", True), (t_gb + 1.09, "detail", False),
                       (t_same, "tic", True), (t_psy, "mot", True), (t_dot, "tic_vide", True)):
        st.beat(t, snd, ch)
    print(f"dossier s09 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s09": dossier_s09})
