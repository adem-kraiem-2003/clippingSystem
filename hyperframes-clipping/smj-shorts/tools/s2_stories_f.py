"""Histoire Style 2 du clip 10, version 2 « Leur propre plateforme » (clip 10 v1 noté 8,5/10 : `s2_stories_e.py`, laissé tel quel).

Ce qui change par rapport à la v1 (demande du 13 nov. : améliorer l'ensemble : message d'addiction, image, son) :
- Message d'addiction : le téléphone est d'abord au repos (sans pub), reçoit la pub à « advertise », puis son fil défile en boucle sans fin à « most addictive » ; il défile encore
  dans le coin pendant le dernier plan (« use them »). L'étiquette ADDICTIVE pulse trois fois, en rouge (le seul rouge de la scène).
- Image : ouverture plus rapide (ASKED YOU dès 0,2 s), douze billets au lieu de huit (MONEY plus grand, FAST à sa place), manette plus grande, le téléphone revient aussi à
  « digital marketing » (plan serré) : il traverse le clip au lieu de six apparitions isolées.
- Son : voir signal_smj_v7_son2026_s10b.py (ticks variés au lieu d'un seul ping).
Les pièces (anneau, billet, manette, centrage) viennent de `s2_stories_e.py`, importé sans le modifier.
"""
from v7_kit import GREY, LEAD_S, PAPER, SIGNAL, word_cell
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, flashes, pulse_anim, typed
from s2_ecran import BAR, CARD, PHONE_H, PHONE_W, S2E_CSS, phone_layer, ring_spin
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of
from s2_stories_b import whip
from s2_stories_e import DARK, PHONE_SCALE_STUDIO, PHONE_X, PHONE_Y_STUDIO, TABLE, bill_cell, centred, controller_cell, ring_cell

ITEM_STEP = 408.0            # une carte ordinaire puis une carte publicitaire = 816 px : la boucle de défilement est sans raccord
SCROLL_PERIOD_S = .9


def phone_body2(st: Stage, ad_at: float = None, scroll_at: float = None) -> str:
    """Le téléphone générique v2 : une pile de cartes (ordinaire, publicité, ordinaire, …). `ad_at` : instant (relatif au calque) où les cartes publicitaires apparaissent
    (None : aucune, ce sont des cartes ordinaires) ; `scroll_at` : instant où la pile se met à défiler en boucle, sans fin (816 px par 0,9 s)."""
    outer = f'<div class="ec" style="left:0;top:0;width:{PHONE_W}px;height:{PHONE_H}px;background:#323940;border-radius:64px"></div>'
    items = ""
    for k in range(6):
        top = 50.0 + ITEM_STEP * k
        if k % 2 == 0 or ad_at is None:
            items += (f'<div class="ec" style="left:30px;top:{top:.0f}px;width:408px;height:300px;background:{CARD};border-radius:18px"></div>'
                      f'<div class="ec" style="left:30px;top:{top + 322:.0f}px;width:280px;height:14px;background:{BAR};border-radius:3px"></div>'
                      f'<div class="ec" style="left:30px;top:{top + 354:.0f}px;width:200px;height:14px;background:{BAR};border-radius:3px"></div>')
        else:
            items += (f'<div class="ec" style="left:30px;top:{top:.0f}px;width:408px;height:356px;background:{CARD};border-radius:18px;border:3px solid {GREY};box-sizing:border-box;'
                      f'opacity:0;animation:tk-in .22s ease {ad_at:.3f}s forwards">'
                      f'<div class="ec" style="left:16px;top:16px;width:92px;height:26px;background:{GREY};border-radius:13px"></div>'
                      f'<div class="ec" style="left:16px;top:292px;width:372px;height:42px;background:{PAPER};border-radius:21px;opacity:.88"></div></div>')
    if scroll_at is not None:
        n = st.uid()
        st.css += f"@keyframes sc{n}{{from{{transform:translateY(0)}}to{{transform:translateY({-2 * ITEM_STEP:.0f}px)}}}}\n"
        anim = f"animation:sc{n} {SCROLL_PERIOD_S}s linear {scroll_at:.3f}s infinite;"
    else:
        anim = ""
    inner = (f'<div class="ec" style="left:14px;top:14px;width:{PHONE_W - 28}px;height:{PHONE_H - 28}px;background:#171A1E;border-radius:52px;overflow:hidden">'
             f'<div class="ec" style="left:0;top:0;width:100%;height:{ITEM_STEP * 6:.0f}px;{anim}">{items}</div></div>')
    return outer + inner


def meter_cell2(st: Stage, left: float, base_y: float, w: float, label: str, fs: float, colour: str, appear: float, fill_at: float, pulses: int = 0) -> str:
    """Une jauge : le mot (qui peut pulser `pulses` fois), puis une barre qui se remplit de gauche à droite (550 ms)."""
    n = st.uid()
    st.css += f"@keyframes mt{n}{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}\n"
    top = base_y + 26
    extra = pulse_anim(st, fill_at + .25, pulses, 1.07, .45) if pulses else ""
    return (word_cell(label, left, base_y, fs, PAPER, appear, extra=extra)
            + f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:30px;background:{DARK};border-radius:15px;opacity:0;animation:tk-in .2s ease {appear:.3f}s forwards"></div>'
            + f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:30px;background:{colour};border-radius:15px;transform-origin:0 50%;transform:scaleX(0);'
              f'animation:mt{n} .55s cubic-bezier(.23,1,.32,1) {fill_at:.3f}s forwards"></div>')


def dossier_s10_v2(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
    st = Stage(track)
    st.css += S2_CSS + S2E_CSS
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

    def studio_phone(cid: str, begin: float, end: float, ad_at: float = None, scroll_at: float = None) -> None:
        """Le téléphone dans le coin haut gauche (jamais sur un visage) ; `ad_at` et `scroll_at` sont absolus."""
        rel_ad = ad_at - begin if ad_at is not None else None
        rel_sc = scroll_at - begin if scroll_at is not None else None
        phone_layer(st, cid, begin, end, [(begin, PHONE_X, -500.0, PHONE_SCALE_STUDIO), (begin + .45, PHONE_X, PHONE_Y_STUDIO, PHONE_SCALE_STUDIO),
                                          (end, PHONE_X, PHONE_Y_STUDIO, PHONE_SCALE_STUDIO)], phone_body2(st, rel_ad, rel_sc))

    # ===== S1 · 0,05 -> 2,19 s · studio (hôte) : le téléphone au repos descend dans le coin, ASKED YOU dès le premier mot, puis MARKETING ==============================
    b1 = wins[1]["start"]
    end0 = b1 - .19
    t_ask, t_mk = R("asked", 1, 0, 0)["start"] - LEAD_S, R("marketing", 1, 0, 0)["start"] - LEAD_S
    studio_phone("ph0", .1, end0)
    cells = centred("ASKED YOU", 112.0, 300.0, t_ask, gone=t_mk - .03)
    cells += centred("MARKETING", 112.0, 300.0, t_mk)
    st.layer("h0", 0.0, end0, cells)
    whip(st, "wh1", b1)
    for t, snd, ch in ((.12, "tic", True), (t_ask, "tic", True), (t_mk, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S2 · 2,19 -> 6,3 s · AJ (l'hôte) en haut à droite ; LAWSUIT, META cerclé, ADS en rouge, la pub arrive sur le téléphone, douze billets volent vers lui ===========
    b, e, rel = scene(1, .6, "100% 0%")
    t_lw, t_mt0 = R("lawsuit", 1, 0, 0)["start"] - LEAD_S, R("meta", 1, 0, 0)["start"] - LEAD_S
    t_m1, t_m2 = R("meta", 1, 1, 1)["start"] - LEAD_S, R("meta", 2, 1, 1)["start"] - LEAD_S
    t_ads, t_thr, t_money = R("ads", 1, 1, 1)["start"] - LEAD_S, R("throwing", 1, 2, 2)["start"] - LEAD_S, R("money", 1, 2, 2)["start"] - LEAD_S
    t_fast = R("fast", 1, 2, 2)["start"] - LEAD_S
    pulses = f"{pulse_anim(st, rel(t_m1), 1, 1.12, .35)},{pulse_anim(st, rel(t_m2), 1, 1.12, .35)}"
    cells = typed("LAWSUIT", 60.0, 250.0, 130.0, PAPER, rel(t_lw))
    cells += word_cell("META", 60.0, 410.0, 150.0, PAPER, rel(t_mt0), extra=pulses)
    cells += ring_cell(st, 60.0 + width_of("META", 150.0) / 2, 410.0 - .35 * 150.0, width_of("META", 150.0) + 70.0, 220.0, rel(t_mt0) + .12, gone=rel(t_m1) - .08)
    cells += typed("ADS", 60.0, 600.0, 170.0, SIGNAL, rel(t_ads))
    cells += typed("MONEY", 430.0, 1320.0, 160.0, PAPER, rel(t_money))
    cells += typed("FAST", 430.0, 1490.0, 160.0, PAPER, rel(t_fast))
    gaps = (.14, .12, .11, .10, .09, .08, .07, .07, .06, .06, .05, .05)
    ys = (1380.0, 1600.0, 1700.0, 1470.0, 1650.0, 1520.0, 1730.0, 1430.0, 1560.0, 1760.0, 1400.0, 1660.0)
    t_b = t_thr
    for i, gap in enumerate(gaps):
        cells += bill_cell(st, 1100.0, ys[i], 150.0, 1500.0 + (i % 3) * 25, -14.0 + 7 * (i % 4), 8.0 - 5 * (i % 3), rel(t_b))
        t_b += gap
    st.layer("ch1", b, e - TAIL_S, cells, z=Z_PAGE)
    end_l = e - TAIL_S
    phone_layer(st, "ph1", b, end_l, [(b, 60.0, 1950.0, .55), (b + .45, 60.0, 1260.0, .55), (end_l, 60.0, 1260.0, .55)], phone_body2(st, t_ads - b))
    for t, snd, ch in ((b, "scene", True), (t_lw, "tic", True), (t_mt0, "mot", True), (t_m1, "tic", True), (t_ads, "mot", True), (t_thr, "detail", True), (t_money, "mot", True),
                       (t_fast, "detail", True), (t_thr + .6, "detail", False)):
        st.beat(t, snd, ch)

    # ===== S3 · 6,35 -> 8,26 s · studio : SYSTEMS, le téléphone dans son anneau qui tourne (il a déjà sa pub), AGAINST ITSELF =========================================
    begin, end = rows[3]["t0"], wins[4]["start"] - .19
    t_sy, t_ag, t_it = R("systems", 1, 3, 3)["start"] - LEAD_S, R("against", 1, 3, 3)["start"] - LEAD_S, R("itself", 1, 3, 3)["start"] - LEAD_S
    studio_phone("ph3", begin, end, ad_at=begin)
    cells = centred("SYSTEMS", 120.0, 300.0, t_sy - begin, gone=t_ag - begin - .03)
    cells += centred("AGAINST ITSELF", 90.0, 300.0, t_ag - begin, cx=560.0)
    cells += ring_spin(st, PHONE_X + PHONE_SCALE_STUDIO * PHONE_W / 2, PHONE_Y_STUDIO + PHONE_SCALE_STUDIO * PHONE_H / 2, 230.0, t_sy - begin + .35, 1.1, 1.3, end - begin)
    st.layer("s3", begin, end, cells)
    for t, snd, ch in ((t_sy, "tic", True), (t_ag, "mot", True), (t_it, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S4 · 8,26 -> 13,5 s · AJ en bas à droite ; CHANGE THE GAME, la manette (plus grande) dont chaque bouton s'allume sur un verbe ==============================
    b, e, rel = scene(4, .6, "100% 100%")
    t_ch, t_gm = R("change", 1, 4, 4)["start"] - LEAD_S, R("game", 1, 4, 4)["start"] - LEAD_S
    t_kn, t_pl, t_bt = R("know", 1, 4, 4)["start"] - LEAD_S, R("play", 1, 4, 4)["start"] - LEAD_S, R("beat", 1, 4, 4)["start"] - LEAD_S
    t_c2 = R("change", 2, 4, 4)["start"] - LEAD_S
    cells = typed("CHANGE THE GAME", 60.0, 230.0, 100.0, PAPER, rel(t_ch))
    cells += controller_cell(st, 150.0, 320.0, 780.0, rel(t_gm), [("dpad", rel(t_kn), rel(t_pl)), ("a", rel(t_pl), rel(t_bt)), ("b", rel(t_bt), rel(t_c2)), ("x", rel(t_c2), None)])
    for text, base, at in (("KNOW IT", 960.0, t_kn), ("PLAY IT", 1100.0, t_pl), ("BEAT IT", 1240.0, t_bt), ("CHANGE IT", 1380.0, t_c2)):
        cells += typed(text, 60.0, base, 84.0, PAPER, rel(at))
    st.layer("ch4", b, e - TAIL_S, cells, z=Z_PAGE)
    flashes(st, "fl4", [(b + .02, 2, PAPER, .22)])
    for t, snd, ch in ((b, "scene", True), (t_ch, "tic", True), (t_gm, "mot", True), (t_kn, "tic", True), (t_pl, "tic", True), (t_bt, "mot", True), (t_c2, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S5 · 13,5 -> 15,3 s · studio, plan punch : les sous-titres portent la phrase ; le téléphone (avec sa pub) revient dans le coin à « digital » =======================
    begin5, end5 = wins[4]["end"] + .05, wins[6]["start"] - .19
    t_dg = R("digital", 1, 5, 5)["start"] - LEAD_S
    studio_phone("ph5", t_dg, end5, ad_at=t_dg)
    st.beat(rows[5]["t0"], None, True)
    st.beat(t_dg, "mot", True)

    # ===== S6 · 15,3 -> 21,8 s · AJ en bas à gauche ; OF COURSE, META cerclé, THEIR OWN PLATFORMS, TO ADVERTISE, trois jauges ; à « addictive » le fil du téléphone défile sans fin =====
    b, e, rel = scene(6, .6, "0% 100%")
    t_use = R("meta", 1, 6, 6)["start"] - LEAD_S
    t_own, t_adv = R("their", 1, 6, 6)["start"] - LEAD_S, R("advertise", 1, 6, 6)["start"] - LEAD_S
    t_best, t_add, t_shr = R("best", 1, 6, 6)["start"] - LEAD_S, R("most", 1, 6, 6)["start"] - LEAD_S, R("most", 2, 6, 6)["start"] - LEAD_S
    t_ring_off = t_own - .04
    t_oc = R("of", 1, 6, 6)["start"] - LEAD_S
    cells = centred("OF COURSE", 130.0, 380.0, rel(t_oc), gone=rel(t_use) - .03)
    cells += centred("META", 200.0, 380.0, rel(t_use), gone=rel(t_own) - .03)
    cells += ring_cell(st, 540.0, 380.0 - .35 * 200.0, width_of("META", 200.0) + 130.0, 260.0, rel(t_use) + .22, gone=rel(t_ring_off))
    cells += centred("THEIR OWN", 120.0, 300.0, rel(t_own), gone=rel(t_adv) - .03)
    cells += centred("PLATFORMS", 120.0, 440.0, rel(R("platforms", 1, 6, 6)["start"] - LEAD_S), gone=rel(t_adv) - .03)
    cells += centred("TO ADVERTISE", 120.0, 380.0, rel(t_adv), gone=rel(t_best) - .06)
    cells += meter_cell2(st, 80.0, 250.0, 920.0, "BEST", 80.0, PAPER, rel(t_best), rel(t_best) + .1)
    cells += meter_cell2(st, 80.0, 470.0, 920.0, "MOST ADDICTIVE", 96.0, SIGNAL, rel(t_add), rel(t_add) + .1, pulses=3)
    cells += meter_cell2(st, 80.0, 690.0, 920.0, "MOST SHAREABLE", 80.0, PAPER, rel(t_shr), rel(t_shr) + .1)
    st.layer("ch6", b, e - TAIL_S, cells, z=Z_PAGE)
    end_l = e - TAIL_S
    phone_layer(st, "ph6", b, end_l, [(b, 1100.0, 880.0, .78), (b + .45, 654.0, 880.0, .78), (end_l, 654.0, 880.0, .78)], phone_body2(st, t_adv - b, t_add - b))
    for t, snd, ch in ((b, "scene", True), (t_use, "mot", True), (t_own, "tic", True), (t_adv, "mot", True), (t_best, "tic", True), (t_add, "mot", True), (t_shr, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S7 · 21,85 -> 24,35 s · studio : le téléphone dans le coin défile toujours en boucle, USE THEM, THEM cerclé de rouge ==========================================
    begin, end = rows[7]["t0"], duration - .02
    t_us, t_th = R("use", 1, 7, 7)["start"] - LEAD_S, R("them", 1, 7, 7)["start"] - LEAD_S
    studio_phone("ph7", begin, end, ad_at=begin, scroll_at=begin + .3)
    fs7, gap7 = 150.0, 56.0
    total7 = width_of("USE", fs7) + gap7 + width_of("THEM", fs7)
    left7 = 560.0 - total7 / 2
    left_them = left7 + width_of("USE", fs7) + gap7
    cells = typed("USE", left7, 300.0, fs7, PAPER, t_us - begin)
    cells += typed("THEM", left_them, 300.0, fs7, PAPER, t_th - begin)
    cells += ring_cell(st, left_them + width_of("THEM", fs7) / 2, 300.0 - .35 * fs7, width_of("THEM", fs7) + 90.0, 230.0, t_th - begin + .12)
    st.layer("h7", begin, end, cells)
    for t, snd, ch in ((begin + .06, "tic", True), (t_us, "mot", True), (t_th, "mot", True)):
        st.beat(t, snd, ch)
    print(f"dossier s10 v2 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s10_v2": dossier_s10_v2})
