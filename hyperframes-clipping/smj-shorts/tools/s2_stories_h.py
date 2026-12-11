"""Histoire Style 2 du clip 12 (id s12), « Conçu pour rendre accro » : le passage où AJ explique la récompense variable (likes, notifications, flux, dopamine) et l'âge de 15 ans.

Fil rouge : le point rouge de notification (la signature du Style 1, ici un objet de l'histoire). Il tombe au premier mot fort, devient le cœur qui se remplit au hasard sur les cartes
(« intermittent variable reward »), la pastille du flux qui défile à « dopamine hit », il pulse à « maximizes addiction », tourne autour de l'enfant à « forever » et revient à la fin.
Objets reconnaissables : cartes de flux, cœurs, bannière de notification, chat dessiné, silhouette d'enfant, frise d'âge, cadenas. Aucun logo ni image téléchargée, rien de généré par IA.
Le texte affiché est toujours un mot dit. Pièces importées de `s2_ecran.py`, `s2_formes.py`, `s2_stories_e.py` et `s2_stories_g.py` sans les modifier.
"""
from v7_kit import GREY, LEAD_S, PAPER, SIGNAL, pop_cell, word_cell
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, flashes, pulse_anim, typed
from s2_ecran import BAR, CARD, S2E_CSS, heart_cell, ring_spin
from s2_formes import FORMES_CSS, figure_cell
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of
from s2_stories_b import whip
from s2_stories_e import DARK, centred
from s2_stories_g import bar_cell

TABLE = "#221F36"
CAT = "#B8BEC6"
CORNER_X, CORNER_Y = 110.0, 215.0                  # le point rouge dans le coin haut gauche des plans serrés
FEED_STEP = 330.0


def dot_pulse(st: Stage, cx: float, cy: float, d: float, appear: float, pulses_at: list = ()) -> str:
    """Le point rouge de notification ; il pulse (x1,35, 350 ms) à chaque instant de `pulses_at`, relatifs au calque."""
    inner = pop_cell(cx, cy, d, appear)
    if not pulses_at:
        return inner
    anim = ",".join(pulse_anim(st, at, 1, 1.35, .35) for at in pulses_at)
    return f'<div class="ec" style="left:0;top:0;width:1080px;height:1920px;transform-origin:{cx:.1f}px {cy:.1f}px;animation:{anim}">{inner}</div>'


def cat_cell(cx: float, cy: float, d: float) -> str:
    """Une tête de chat dessinée en formes simples (tête ronde, deux oreilles, yeux, nez, moustaches) : la « cat picture » du flux."""
    ear = d * .26
    parts = (f'<div class="ec" style="left:{cx - d / 2:.1f}px;top:{cy - d / 2:.1f}px;width:{d:.1f}px;height:{d:.1f}px;border-radius:50%;background:{CAT}"></div>'
             f'<div class="ec" style="left:{cx - d * .46:.1f}px;top:{cy - d * .62:.1f}px;width:0;height:0;border-left:{ear * .6:.1f}px solid transparent;border-right:{ear * .6:.1f}px solid transparent;'
             f'border-bottom:{ear:.1f}px solid {CAT};transform:rotate(-14deg)"></div>'
             f'<div class="ec" style="left:{cx + d * .46 - ear * 1.2:.1f}px;top:{cy - d * .62:.1f}px;width:0;height:0;border-left:{ear * .6:.1f}px solid transparent;border-right:{ear * .6:.1f}px solid transparent;'
             f'border-bottom:{ear:.1f}px solid {CAT};transform:rotate(14deg)"></div>')
    for sx in (-1, 1):
        parts += (f'<div class="ec" style="left:{cx + sx * d * .2 - d * .05:.1f}px;top:{cy - d * .1:.1f}px;width:{d * .1:.1f}px;height:{d * .14:.1f}px;border-radius:50%;background:#222C34"></div>'
                  f'<div class="ec" style="left:{cx + sx * d * .55 - d * .2 if sx > 0 else cx - d * .55 - d * .2:.1f}px;top:{cy + d * .1:.1f}px;width:{d * .4:.1f}px;height:3px;background:#6B7480"></div>')
    parts += f'<div class="ec" style="left:{cx - d * .05:.1f}px;top:{cy + d * .08:.1f}px;width:{d * .1:.1f}px;height:{d * .07:.1f}px;border-radius:50%;background:#8A6E73"></div>'
    return parts


def feed_cell(st: Stage, left: float, top: float, w: float, h: float, appear: float, scroll_at: float, cat_at: float) -> str:
    """Un flux de cartes (sans cadre de téléphone) qui défile en boucle sans fin ; les cartes impaires portent un chat dessiné à partir de `cat_at`."""
    n = st.uid()
    st.css += f"@keyframes fd{n}{{from{{transform:translateY(0)}}to{{transform:translateY({-2 * FEED_STEP:.0f}px)}}}}\n"
    items = ""
    for k in range(7):
        y = 20.0 + FEED_STEP * k
        items += f'<div class="ec" style="left:0;top:{y:.0f}px;width:{w:.0f}px;height:300px;background:{CARD};border-radius:20px"></div>'
        if k % 2 == 1:
            items += f'<div style="opacity:0;animation:tk-in .25s ease {cat_at:.3f}s forwards">{cat_cell(w / 2, y + 150, 160)}</div>'
        else:
            items += (f'<div class="ec" style="left:24px;top:{y + 250:.0f}px;width:{w * .55:.0f}px;height:14px;background:{BAR};border-radius:3px"></div>')
    return (f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.0f}px;height:{h:.0f}px;overflow:hidden;opacity:0;animation:tk-in .25s ease {appear:.3f}s forwards">'
            f'<div class="ec" style="left:0;top:0;width:100%;height:{FEED_STEP * 7:.0f}px;animation:fd{n} .9s linear {scroll_at:.3f}s infinite">{items}</div></div>')


def banner_cell(st: Stage, left: float, top: float, w: float, appear: float, gone: float = None) -> str:
    """Une bannière de notification qui descend d'en haut (320 ms) : pastille rouge et le mot NOTIFICATIONS tapé."""
    n = st.uid()
    st.css += f"@keyframes bn{n}{{from{{opacity:0;transform:translateY(-220px)}}to{{opacity:1;transform:translateY(0)}}}}\n"
    out = f",vl-gone .14s ease-in {gone:.3f}s forwards" if gone is not None else ""
    return (f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.0f}px;height:130px;background:{DARK};border-radius:28px;box-shadow:0 12px 30px rgba(0,0,0,.35);opacity:0;'
            f'animation:bn{n} .32s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards{out}">'
            f'<div class="ec" style="left:30px;top:45px;width:40px;height:40px;border-radius:50%;background:{SIGNAL}"></div></div>'
            + typed("NOTIFICATIONS", left + 100.0, top + 90.0, 64.0, PAPER, appear + .3, gone=gone))


def padlock_cell(cx: float, cy: float, d: float, appear: float) -> str:
    """Un cadenas : corps arrondi, anse en arc, trou de serrure ; il se pose en grossissant (« a lot harder »)."""
    return (f'<div class="ec" style="left:{cx - d / 2:.1f}px;top:{cy - d / 2:.1f}px;width:{d:.1f}px;height:{d:.1f}px;opacity:0;animation:hf-in .26s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards">'
            f'<div class="ec" style="left:{d * .2:.1f}px;top:0;width:{d * .6:.1f}px;height:{d * .6:.1f}px;box-sizing:border-box;border:{d * .1:.1f}px solid {PAPER};border-radius:{d * .3:.1f}px {d * .3:.1f}px 0 0"></div>'
            f'<div class="ec" style="left:0;top:{d * .4:.1f}px;width:{d:.1f}px;height:{d * .6:.1f}px;background:{PAPER};border-radius:{d * .08:.1f}px"></div>'
            f'<div class="ec" style="left:{d * .44:.1f}px;top:{d * .56:.1f}px;width:{d * .12:.1f}px;height:{d * .24:.1f}px;border-radius:{d * .06:.1f}px;background:{TABLE}"></div></div>')


def dossier_s12(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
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

    # ===== S0 · studio : le point rouge tombe dans le coin, IN THE DESIGN, ADDICTIVE, FOR CHILDREN, INTENTIONALLY DESIGNED ==================================
    b1 = wins[1]["start"]
    end0 = b1 - .19
    t_dsg, t_add, t_chi, t_int, t_des = T("design", 1, 0), T("addictive", 1, 0), T("children", 1, 0), T("intentionally", 1, 0), T("designed", 1, 0)
    cells = dot_pulse(st, CORNER_X, CORNER_Y, 70.0, .12)
    cells += centred("IN THE DESIGN", 100.0, 300.0, t_dsg, gone=t_add - .03, cx=560.0)
    cells += centred("ADDICTIVE", 150.0, 300.0, t_add, gone=t_chi - .03, cx=560.0)
    cells += centred("FOR CHILDREN", 100.0, 300.0, t_chi, gone=t_int - .03, cx=560.0)
    cells += centred("INTENTIONALLY", 100.0, 300.0, t_int, gone=t_des - .03, cx=560.0)
    cells += centred("DESIGNED", 150.0, 300.0, t_des, cx=560.0)
    st.layer("h0", 0.0, end0, cells)
    whip(st, "wh1", b1)
    for t, snd, ch in ((.12, "tic", True), (t_dsg, "tic", True), (t_add, "mot", True), (t_chi, "tic", True), (t_int, "tic", True), (t_des, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S1 · AJ en haut à droite ; INTERMITTENT VARIABLE REWARD SYSTEMS, quatre cartes dont un cœur se remplit au hasard, la bannière à « notifications » =============
    b, e, rel, joined = scene(1, .6, "100% 0%")
    t_itm, t_var, t_rew, t_sys = T("intermittent", 1, 1), T("variable", 1, 1), T("reward", 1, 1), T("systems", 1, 1)
    t_lik, t_not, t_rgt = T("likes", 1, 1), T("notifications", 1, 1), T("right", 1, 1)
    cells = typed("INTERMITTENT", 60.0, 210.0, 64.0, GREY, rel(t_itm))
    cells += typed("VARIABLE", 60.0, 340.0, 112.0, PAPER, rel(t_var))
    cells += typed("REWARD", 60.0, 470.0, 112.0, PAPER, rel(t_rew))
    cells += typed("SYSTEMS", 60.0, 600.0, 112.0, PAPER, rel(t_sys))
    xs = (50.0, 310.0, 570.0, 830.0)
    for i, x in enumerate(xs):
        cells += f'<div class="ec" style="left:{x:.0f}px;top:1400px;width:220px;height:330px;background:{CARD};border-radius:20px"></div>'
    fills = ((2, t_itm + .35), (0, t_rew + .1), (3, t_sys + .2), (1, t_lik), (2, t_rgt))      # un cœur se remplit à la fois, jamais deux : irrégulier = « variable »
    for card_i, at in fills:
        cells += heart_cell(xs[card_i] + 50.0 - 8, 1440.0, 120.0, rel(at), rel(at) + .42)
    cells += banner_cell(st, 60.0, 1150.0, 960.0, rel(t_not), gone=rel(t_rgt) + .45)
    st.layer("ch1", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_itm, "tic", True), (t_var, "tic", True), (t_rew, "mot", True), (t_sys, "tic", True), (t_lik, "tic", True), (t_not, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S2 · AJ en bas à gauche ; ALGORITHMIC FEED, le flux défile, le chat, DOPAMINE HIT : la pastille rouge tombe sur le flux ==================================
    b, e, rel, joined = scene(2, .6, "0% 100%")
    t_alg, t_feed, t_cat, t_pic = T("algorithmic", 1, 2), T("feed", 1, 2), T("cat", 1, 2), T("pictures", 1, 2)
    t_dop, t_hit = T("dopamine", 1, 2), T("hit", 1, 2)
    cells = typed("ALGORITHMIC", 60.0, 190.0, 64.0, GREY, rel(t_alg))
    cells += typed("FEED", 60.0, 340.0, 150.0, PAPER, rel(t_feed))
    cells += typed("CAT", 60.0, 470.0, 100.0, PAPER, rel(t_cat))
    cells += typed("PICTURES", 60.0, 580.0, 100.0, PAPER, rel(t_pic))
    cells += typed("DOPAMINE HIT", 60.0, 710.0, 76.0, PAPER, rel(t_dop))
    cells += feed_cell(st, 650.0, 120.0, 400.0, 1500.0, rel(t_feed), rel(t_feed) + .3, rel(t_cat))
    cells += pop_cell(1010.0, 190.0, 80.0, rel(t_hit))
    st.layer("ch2", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    flashes(st, "fl2", [(t_hit, 2, SIGNAL, .3)])
    for t, snd, ch in ((b, "scene", True), (t_alg, "tic", True), (t_feed, "mot", True), (t_cat, "tic", True), (t_dop, "tic", True), (t_hit, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S3 · studio : LIKES, NOTIFICATIONS, MAXIMIZES, ADDICTION ; le point rouge pulse à chaque mot =============================================================
    begin, end = rows[3]["t0"], wins[4]["start"] - .19
    t_l3, t_n3, t_mx, t_ad3 = T("likes", 1, 3), T("notifications", 1, 3), T("maximizes", 1, 3), T("addiction", 1, 3)
    cells = dot_pulse(st, CORNER_X, CORNER_Y, 70.0, .02, [t_l3 - begin, t_n3 - begin, t_mx - begin, t_ad3 - begin])
    cells += centred("LIKES", 130.0, 300.0, t_l3 - begin, gone=t_n3 - begin - .03, cx=560.0)
    cells += centred("NOTIFICATIONS", 92.0, 300.0, t_n3 - begin, gone=t_mx - begin - .03, cx=560.0)
    cells += centred("MAXIMIZES", 110.0, 300.0, t_mx - begin, gone=t_ad3 - begin - .03, cx=560.0)
    cells += centred("ADDICTION", 150.0, 300.0, t_ad3 - begin, cx=560.0)
    st.layer("s3", begin, end, cells)
    for t, snd, ch in ((begin + .04, "tic", True), (t_l3, "tic", True), (t_n3, "tic", True), (t_mx, "tic", True), (t_ad3, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S4 · AJ en bas à droite ; THE YOUNGER, MORE LIKELY, ON THIS PLATFORM, FOREVER ; l'enfant dans son anneau qui tourne sans fin ==============================
    b, e, rel, joined = scene(4, .6, "100% 100%")
    t_yg, t_mo, t_pl, t_fo = T("younger", 1, 4), T("more", 1, 4), T("platform", 1, 4), T("forever", 1, 4)
    cells = typed("YOUNGER", 60.0, 270.0, 170.0, PAPER, rel(t_yg))
    cells += typed("MORE LIKELY", 60.0, 410.0, 96.0, PAPER, rel(t_mo))
    cells += typed("ON THIS PLATFORM", 60.0, 520.0, 76.0, GREY, rel(t_pl))
    cells += typed("FOREVER", 60.0, 740.0, 190.0, PAPER, rel(t_fo))
    cells += figure_cell(st, "kid", 260.0, 1750.0, 330.0, rel(t_yg) + .1)
    cells += ring_spin(st, 260.0, 1560.0, 520.0, rel(t_pl), 4.0, e - b - rel(t_pl), e - b)
    st.layer("ch4", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_yg, "mot", True), (t_mo, "tic", True), (t_pl, "tic", True), (t_fo, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S5 · AJ en bas à gauche ; NEUROSCIENCE, BEFORE 15 (barre rouge de 0 à 15), AFTER 15 grisé, HARDER et le cadenas ================================================
    b, e, rel, joined = scene(5, .6, "0% 100%")
    t_ab, t_ne, t_get = T("addictive", 1, 5), T("neuroscience", 1, 5), T("get", 1, 5)
    t_bf, t_15 = T("before", 1, 5), T("15", 1, 5)
    t_af, t_hd = T("after", 1, 6), T("harder", 1, 6)
    cells = typed("ADDICTIVE BEHAVIOR", 60.0, 150.0, 76.0, GREY, rel(t_ab))
    cells += typed("NEUROSCIENCE", 60.0, 270.0, 100.0, PAPER, rel(t_ne))
    cells += typed("YOU GET", 60.0, 380.0, 84.0, GREY, rel(t_get))
    cells += typed("BEFORE", 60.0, 540.0, 112.0, PAPER, rel(t_bf))
    cells += typed("15", 60.0, 800.0, 280.0, PAPER, rel(t_15))
    cells += bar_cell(st, 60.0, 850.0, 960.0, 20.0, GREY, rel(t_bf))                              # la piste entière : les âges au-delà de 15 ans restent gris
    cells += bar_cell(st, 60.0, 850.0, 576.0, 20.0, SIGNAL, rel(t_bf), fill_at=rel(t_15), fill_dur=.6)   # le rouge s'arrête à 15 ans (60 % de la piste)
    cells += typed("AFTER 15", 560.0, 1000.0, 96.0, GREY, rel(t_af))
    cells += typed("HARDER", 660.0, 1150.0, 120.0, PAPER, rel(t_hd))
    cells += padlock_cell(850.0, 1430.0, 220.0, rel(t_hd) + .1)
    st.layer("ch5", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    flashes(st, "fl5", [(b + .02, 2, PAPER, .2)])
    for t, snd, ch in ((b, "scene", True), (t_ab, "tic", True), (t_ne, "mot", True), (t_get, "tic", True), (t_bf, "tic", True), (t_15, "mot", True), (t_af, "tic", True), (t_hd, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S6 · studio : OPTIMIZING, TO ADDICT, YOUNGER, AND YOUNGER (plus petit) ; le point rouge revient et grossit à la fin ====================================
    begin, end = rows[7]["t0"], duration - .02
    t_op, t_ad7, t_y1, t_y2 = T("optimizing", 1, 7), T("addict", 1, 7), T("younger", 1, 7), T("younger", 2, 7)
    cells = dot_pulse(st, CORNER_X, CORNER_Y, 70.0, .02, [t_y1 - begin, t_y2 - begin])
    cells += centred("OPTIMIZING", 100.0, 300.0, t_op - begin, gone=t_ad7 - begin - .03, cx=560.0)
    cells += centred("TO ADDICT", 130.0, 300.0, t_ad7 - begin, gone=t_y1 - begin - .03, cx=560.0)
    cells += centred("YOUNGER", 160.0, 300.0, t_y1 - begin, cx=560.0)
    cells += centred("AND YOUNGER", 92.0, 410.0, t_y2 - begin, cx=560.0)
    st.layer("h7", begin, end, cells)
    for t, snd, ch in ((begin + .06, "tic", True), (t_op, "tic", True), (t_ad7, "mot", True), (t_y1, "mot", True), (t_y2, "mot", True)):
        st.beat(t, snd, ch)
    print(f"dossier s12 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s12": dossier_s12})
