"""Histoire Style 2 du clip 12, version 2 (clip 12 v1 noté 7/10 : voir style2_premium_storytelling/AUDIT_S12_STYLE2.md ; `s2_stories_h.py` reste tel quel).

Corrections de l'audit : un seul univers pour les deux premières séquences de table (le **téléphone** glisse du bas à gauche vers le haut à droite et son flux défile), des objets
beaucoup plus grands (un cœur de 380 px qui s'allume au hasard, un enfant de 700 px, un « 15 » de 480 px, un cadenas de 360 px, une règle graduée sur toute la largeur), presque plus de piles de petits mots
(deux mots grands par scène au plus), un point rouge de 110 px, l'accroche en plus grand. Montage, fenêtres de détourage, son et positions d'AJ inchangés.
Aucun logo, rien de téléchargé, rien de généré par IA ; le texte affiché est toujours un mot dit.
"""
from v7_kit import GREY, LEAD_S, PAPER, SIGNAL, pop_cell
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, flashes, typed
from s2_ecran import BAR, CARD, PHONE_H, PHONE_W, S2E_CSS, heart_cell, phone_layer, ring_spin
from s2_formes import FORMES_CSS, figure_cell
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of
from s2_stories_b import whip
from s2_stories_e import DARK, centred
from s2_stories_g import bar_cell
from s2_stories_h import CAT, cat_cell, dot_pulse, padlock_cell

TABLE = "#221F36"
CORNER_X, CORNER_Y, DOT_D = 120.0, 225.0, 110.0
STEP = 330.0


def phone_feed(st: Stage, scroll_at: float, cat_at: float, banner_at: float, banner_gone: float) -> str:
    """Le téléphone générique avec une pile de cartes ; la pile défile en boucle sans fin à partir de `scroll_at` ; un chat dessiné sur les cartes impaires à `cat_at` ;
    une bannière de notification (pastille rouge, deux barres) qui descend à `banner_at` et repart à `banner_gone`. Temps relatifs au calque du téléphone."""
    outer = f'<div class="ec" style="left:0;top:0;width:{PHONE_W}px;height:{PHONE_H}px;background:#323940;border-radius:64px"></div>'
    items = ""
    for k in range(8):
        top = 50.0 + STEP * k
        items += f'<div class="ec" style="left:30px;top:{top:.0f}px;width:408px;height:300px;background:{CARD};border-radius:18px"></div>'
        if k % 2 == 1:
            items += f'<div style="opacity:0;animation:tk-in .25s ease {cat_at:.3f}s forwards">{cat_cell(234.0, top + 150.0, 200.0)}</div>'
        else:
            items += (f'<div class="ec" style="left:30px;top:{top + 322:.0f}px;width:280px;height:14px;background:{BAR};border-radius:3px"></div>'
                      f'<div class="ec" style="left:30px;top:{top + 354:.0f}px;width:200px;height:14px;background:{BAR};border-radius:3px"></div>')
    n, b = st.uid(), st.uid()
    st.css += (f"@keyframes pf{n}{{from{{transform:translateY(0)}}to{{transform:translateY({-2 * STEP:.0f}px)}}}}\n"
               f"@keyframes pb{b}{{from{{opacity:0;transform:translateY(-200px)}}to{{opacity:1;transform:translateY(0)}}}}\n")
    banner = (f'<div class="ec" style="left:24px;top:24px;width:420px;height:120px;background:{DARK};border-radius:28px;box-shadow:0 10px 26px rgba(0,0,0,.4);opacity:0;'
              f'animation:pb{b} .32s cubic-bezier(.23,1,.32,1) {banner_at:.3f}s forwards,vl-gone .14s ease-in {banner_gone:.3f}s forwards">'
              f'<div class="ec" style="left:28px;top:40px;width:40px;height:40px;border-radius:50%;background:{SIGNAL}"></div>'
              f'<div class="ec" style="left:100px;top:38px;width:240px;height:14px;background:{BAR};border-radius:3px"></div>'
              f'<div class="ec" style="left:100px;top:68px;width:170px;height:14px;background:{BAR};border-radius:3px"></div></div>')
    anim = f"animation:pf{n} {.9}s linear {scroll_at:.3f}s infinite;" if scroll_at is not None else ""
    inner = (f'<div class="ec" style="left:14px;top:14px;width:{PHONE_W - 28}px;height:{PHONE_H - 28}px;background:#171A1E;border-radius:52px;overflow:hidden">'
             f'<div class="ec" style="left:0;top:0;width:100%;height:{STEP * 8:.0f}px;{anim}">{items}</div>{banner}</div>')
    return outer + inner


def ruler_cell(left: float, top: float, w: float, appear: float) -> str:
    """Une règle graduée (21 graduations, une plus longue toutes les cinq) : l'échelle des âges, sans nombre écrit."""
    out = ""
    for k in range(21):
        h = 38.0 if k % 5 == 0 else 20.0
        out += (f'<div class="ec" style="left:{left + k * w / 20 - 2:.1f}px;top:{top - h:.1f}px;width:4px;height:{h:.1f}px;background:{PAPER};border-radius:2px;opacity:0;'
                f'animation:tk-in .2s ease {appear:.3f}s forwards"></div>')
    return out


def dossier_s12_v2(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += S2_CSS + S2E_CSS + FORMES_CSS
    R = lambda token, nth=1, first=0, last=None: W(rows, token, nth, first, last)
    T = lambda token, nth, row: R(token, nth, row, row)["start"] - LEAD_S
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
        return b, e, (lambda t: t - b), (final or joined)

    # ===== S0 · studio : le point rouge (110 px) tombe dans le coin, mots plus grands =============================================================================
    b1 = wins[1]["start"]
    end0 = b1 - .19
    t_dsg, t_add, t_chi, t_int, t_des = T("design", 1, 0), T("addictive", 1, 0), T("children", 1, 0), T("intentionally", 1, 0), T("designed", 1, 0)
    cells = dot_pulse(st, CORNER_X, CORNER_Y, DOT_D, .1)
    cells += centred("IN THE DESIGN", 130.0, 320.0, t_dsg, gone=t_add - .03, cx=580.0)
    cells += centred("ADDICTIVE", 210.0, 340.0, t_add, gone=t_chi - .03, cx=580.0)
    cells += centred("FOR CHILDREN", 130.0, 320.0, t_chi, gone=t_int - .03, cx=580.0)
    cells += centred("INTENTIONALLY", 120.0, 320.0, t_int, gone=t_des - .03, cx=580.0)
    cells += centred("DESIGNED", 200.0, 340.0, t_des, cx=580.0)
    st.layer("h0", 0.0, end0, cells)
    whip(st, "wh1", b1)
    for t, snd, ch in ((.1, "tic", True), (t_dsg, "tic", True), (t_add, "mot", True), (t_chi, "tic", True), (t_int, "tic", True), (t_des, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S1 · AJ en haut à droite : un grand cœur qui s'allume au hasard (intermittent variable reward), le téléphone en bas à gauche, la bannière à « notifications » ======
    bs1, es1, rel1, joined1 = scene(1, .6, "100% 0%")
    t_itm, t_var, t_rew, t_sys = T("intermittent", 1, 1), T("variable", 1, 1), T("reward", 1, 1), T("systems", 1, 1)
    t_lik, t_not, t_rgt = T("likes", 1, 1), T("notifications", 1, 1), T("right", 1, 1)
    cells = ""
    for at in (t_itm + .3, t_rew + .35, t_sys + .1, t_lik, t_not + .6):                  # un seul cœur : il s'allume 5 fois à des instants irréguliers, 380 ms chaque fois
        cells += heart_cell(30.0, 90.0, 430.0, rel1(at), rel1(at) + .38)
    cells += typed("INTERMITTENT", 520.0, 1290.0, 64.0, GREY, rel1(t_itm))
    cells += typed("VARIABLE", 520.0, 1420.0, 110.0, PAPER, rel1(t_var))
    cells += typed("REWARD", 520.0, 1545.0, 110.0, PAPER, rel1(t_rew))
    cells += typed("SYSTEMS", 520.0, 1670.0, 110.0, PAPER, rel1(t_sys))
    cells += typed("NOTIFICATIONS", 520.0, 1810.0, 76.0, PAPER, rel1(t_not))
    st.layer("ch1", bs1, (es1 if joined1 else es1 - TAIL_S), cells, z=Z_PAGE)
    for t, snd, ch in ((bs1, "scene", True), (t_itm, "tic", True), (t_var, "tic", True), (t_rew, "mot", True), (t_sys, "tic", True), (t_lik, "tic", True), (t_not, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S2 · AJ en bas à gauche : le même téléphone glisse en haut à droite, son flux défile, le chat (grand), DOPAMINE puis HIT, la pastille rouge de 110 px ==========
    bs2, es2, rel2, joined2 = scene(2, .6, "0% 100%")
    t_feed, t_cat, t_dop, t_hit = T("feed", 1, 2), T("cat", 1, 2), T("dopamine", 1, 2), T("hit", 1, 2)
    cells = typed("FEED", 60.0, 280.0, 190.0, PAPER, rel2(t_feed))
    cells += typed("DOPAMINE", 60.0, 520.0, 110.0, PAPER, rel2(t_dop))
    cells += typed("HIT", 60.0, 700.0, 200.0, PAPER, rel2(t_hit))
    cells += pop_cell(500.0, 130.0, DOT_D, rel2(t_hit))                                 # à gauche du téléphone (il passait au-dessus du point en haut à droite)
    st.layer("ch2", bs2, (es2 if joined2 else es2 - TAIL_S), cells, z=Z_PAGE)
    flashes(st, "fl2", [(t_hit, 2, SIGNAL, .3)])
    end_l = es2 if joined2 else es2 - TAIL_S
    rp = lambda t: t - bs1                                                              # temps relatif au calque du téléphone (il commence avec la scène 1)
    phone_layer(st, "ph12", bs1, end_l, [(bs1, 30.0, 2000.0, .85), (bs1 + .45, 30.0, 1000.0, .85), (bs2 - .05, 30.0, 1000.0, .85), (bs2 + .5, 590.0, 60.0, .85), (end_l, 590.0, 60.0, .85)],
                phone_feed(st, rp(t_feed), rp(t_cat), rp(t_not), rp(bs2)))
    for t, snd, ch in ((bs2, "scene", True), (t_feed, "mot", True), (t_cat, "tic", True), (t_dop, "tic", True), (t_hit, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S3 · studio : LIKES, NOTIFICATIONS, MAXIMIZES, ADDICTION plus grands ; le point rouge pulse à chaque mot ===================================================
    begin, end = rows[3]["t0"], wins[4]["start"] - .19
    t_l3, t_n3, t_mx, t_ad3 = T("likes", 1, 3), T("notifications", 1, 3), T("maximizes", 1, 3), T("addiction", 1, 3)
    cells = dot_pulse(st, CORNER_X, CORNER_Y, DOT_D, .02, [t_l3 - begin, t_n3 - begin, t_mx - begin, t_ad3 - begin])
    cells += centred("LIKES", 170.0, 330.0, t_l3 - begin, gone=t_n3 - begin - .03, cx=580.0)
    cells += centred("NOTIFICATIONS", 120.0, 320.0, t_n3 - begin, gone=t_mx - begin - .03, cx=580.0)
    cells += centred("MAXIMIZES", 150.0, 330.0, t_mx - begin, gone=t_ad3 - begin - .03, cx=580.0)
    cells += centred("ADDICTION", 200.0, 340.0, t_ad3 - begin, cx=580.0)
    st.layer("s3", begin, end, cells)
    for t, snd, ch in ((begin + .04, "tic", True), (t_l3, "tic", True), (t_n3, "tic", True), (t_mx, "tic", True), (t_ad3, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S4 · AJ en bas à droite : un enfant de 700 px dans son anneau qui tourne sans fin ; deux mots seulement, YOUNGER et FOREVER (200 px) ==============================
    b, e, rel, joined = scene(4, .6, "100% 100%")
    t_yg, t_mo, t_pl, t_fo = T("younger", 1, 4), T("more", 1, 4), T("platform", 1, 4), T("forever", 1, 4)
    cells = typed("YOUNGER", 60.0, 330.0, 200.0, PAPER, rel(t_yg))
    cells += typed("MORE LIKELY", 60.0, 470.0, 96.0, GREY, rel(t_mo))
    cells += typed("FOREVER", 60.0, 690.0, 200.0, PAPER, rel(t_fo))
    cells += figure_cell(st, "kid", 300.0, 1860.0, 700.0, rel(t_yg) + .1)
    cells += ring_spin(st, 300.0, 1510.0, 680.0, rel(t_pl), 4.0, e - b - rel(t_pl), e - b)
    st.layer("ch4", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_yg, "mot", True), (t_mo, "tic", True), (t_pl, "tic", True), (t_fo, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S5 · AJ en bas à gauche : BEFORE, un « 15 » de 480 px, une règle graduée dont le rouge s'arrête à 15 ; AFTER 15 grisé, HARDER, cadenas de 360 px ==========================
    b, e, rel, joined = scene(5, .6, "0% 100%")
    t_ab, t_ne = T("addictive", 1, 5), T("neuroscience", 1, 5)
    t_bf, t_15 = T("before", 1, 5), T("15", 1, 5)
    t_af, t_hd = T("after", 1, 6), T("harder", 1, 6)
    gone_early = rel(t_bf) - .04                                                          # les trois grands mots du début s'effacent quand BEFORE et 15 arrivent
    cells = typed("ADDICTIVE", 60.0, 190.0, 130.0, GREY, rel(t_ab), gone=gone_early)
    cells += typed("BEHAVIOR", 60.0, 330.0, 130.0, GREY, rel(t_ab) + .3, gone=gone_early)
    cells += typed("NEUROSCIENCE", 60.0, 480.0, 130.0, PAPER, rel(t_ne), gone=gone_early)
    cells += typed("BEFORE", 60.0, 370.0, 120.0, PAPER, rel(t_bf))
    cells += typed("15", 420.0, 745.0, 480.0, PAPER, rel(t_15))
    cells += bar_cell(st, 60.0, 790.0, 960.0, 20.0, GREY, rel(t_bf))
    cells += bar_cell(st, 60.0, 790.0, 576.0, 20.0, SIGNAL, rel(t_bf), fill_at=rel(t_15), fill_dur=.6)
    cells += ruler_cell(60.0, 790.0, 960.0, rel(t_bf))
    cells += figure_cell(st, "kid", 140.0, 780.0, 230.0, rel(t_bf) + .1)
    cells += figure_cell(st, "adult", 840.0, 780.0, 340.0, rel(t_af) + .1)
    cells += typed("AFTER 15", 640.0, 960.0, 96.0, GREY, rel(t_af))
    cells += typed("HARDER", 620.0, 1120.0, 130.0, PAPER, rel(t_hd))
    cells += padlock_cell(840.0, 1440.0, 360.0, rel(t_hd) + .1)
    st.layer("ch5", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    flashes(st, "fl5", [(b + .02, 2, PAPER, .2)])
    for t, snd, ch in ((b, "scene", True), (t_ab, "tic", True), (t_ne, "mot", True), (t_bf, "tic", True), (t_15, "mot", True), (t_af, "tic", True), (t_hd, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S6 · studio : OPTIMIZING, TO ADDICT, YOUNGER (210 px), AND YOUNGER (130 px) ; le point rouge pulse =======================================================
    begin, end = rows[7]["t0"], duration - .02
    t_op, t_ad7, t_y1, t_y2 = T("optimizing", 1, 7), T("addict", 1, 7), T("younger", 1, 7), T("younger", 2, 7)
    cells = dot_pulse(st, CORNER_X, CORNER_Y, DOT_D, .02, [t_y1 - begin, t_y2 - begin])
    cells += centred("OPTIMIZING", 130.0, 320.0, t_op - begin, gone=t_ad7 - begin - .03, cx=580.0)
    cells += centred("TO ADDICT", 170.0, 330.0, t_ad7 - begin, gone=t_y1 - begin - .03, cx=580.0)
    cells += centred("YOUNGER", 210.0, 340.0, t_y1 - begin, cx=580.0)
    cells += centred("AND YOUNGER", 130.0, 490.0, t_y2 - begin, cx=580.0)
    st.layer("h7", begin, end, cells)
    for t, snd, ch in ((begin + .06, "tic", True), (t_op, "tic", True), (t_ad7, "mot", True), (t_y1, "mot", True), (t_y2, "mot", True)):
        st.beat(t, snd, ch)
    print(f"dossier s12 v2 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s12_v2": dossier_s12_v2})
