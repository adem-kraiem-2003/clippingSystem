"""Histoire Style 2 du clip 10, « Leur propre plateforme » (pub contre Meta, avec Meta).

Fil rouge : le téléphone générique (sans marque) et sa carte publicitaire : il entre dans l'accroche, revient au « against itself », porte la publicité à « advertise »
et réapparaît à la fin avec l'anneau rouge autour de THEM, qui répond à l'anneau autour de META de l'ouverture. Une seule table pour tout le clip ; AJ change de place
(haut droite, bas droite, bas gauche). Objets reconnaissables : téléphone, billets, manette, jauges. Aucun logo (le nom Meta n'est écrit qu'en texte simple), rien de téléchargé.
Le texte affiché est toujours un mot dit. Écrit à côté de s2_stories_d.py (clip 9) sans le modifier.
"""
from v7_kit import GREY, LEAD_S, PAPER, SIGNAL, bahn_width, word_cell
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, flashes, pulse_anim, typed
from s2_ecran import BAR, CARD, PHONE_H, PHONE_W, S2E_CSS, phone_layer, ring_spin
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of
from s2_stories_b import whip

TABLE = "#14171B"   # plus sombre que celle du clip 9 : la découpe de l'hôte (vêtements noirs devant un micro noir) laisse des trous qui se voient moins sur ce ton
DARK = "#2C333A"
BILL_EDGE = "#CFC9BB"
BILL_INK = "#B9B3A4"
PHONE_X, PHONE_Y_STUDIO, PHONE_SCALE_STUDIO = 40.0, 110.0, .30          # le téléphone dans le coin haut gauche, au-dessus du chapeau : jamais sur un visage (plan serré)


def ring_cell(st: Stage, cx: float, cy: float, w: float, h: float, appear: float, gone: float = None) -> str:
    """Anneau rouge tracé au feutre autour d'un mot : il se pose (échelle 1,5 -> 1, 240 ms)."""
    n = st.uid()
    st.css += f"@keyframes rg{n}{{from{{opacity:0;transform:scale(1.5)}}to{{opacity:1;transform:scale(1)}}}}\n"
    out = f",vl-gone .14s ease-in {gone:.3f}s forwards" if gone is not None else ""
    return (f'<div class="ec" style="left:{cx - w / 2:.1f}px;top:{cy - h / 2:.1f}px;width:{w:.1f}px;height:{h:.1f}px;box-sizing:border-box;border:9px solid {SIGNAL};'
            f'border-radius:50%;opacity:0;animation:rg{n} .24s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards{out}"></div>')


def phone_body(ad_at: float = None) -> str:
    """Le téléphone générique : deux cartes ordinaires (blocs gris, barres) et une carte publicitaire (étiquette grise, bouton crème) qui arrive à `ad_at`."""
    outer = f'<div class="ec" style="left:0;top:0;width:{PHONE_W}px;height:{PHONE_H}px;background:#323940;border-radius:64px"></div>'
    inner = f'<div class="ec" style="left:14px;top:14px;width:{PHONE_W - 28}px;height:{PHONE_H - 28}px;background:#171A1E;border-radius:52px;overflow:hidden">'
    inner += (f'<div class="ec" style="left:30px;top:50px;width:408px;height:300px;background:{CARD};border-radius:18px"></div>'
              f'<div class="ec" style="left:30px;top:372px;width:280px;height:14px;background:{BAR};border-radius:3px"></div>'
              f'<div class="ec" style="left:30px;top:404px;width:200px;height:14px;background:{BAR};border-radius:3px"></div>')
    ad_anim = f"animation:tk-in .22s ease {ad_at:.3f}s forwards;" if ad_at is not None else ""
    ad_opacity = "opacity:0;" if ad_at is not None else ""
    inner += (f'<div class="ec" style="left:30px;top:470px;width:408px;height:380px;background:{CARD};border-radius:18px;border:3px solid {GREY};box-sizing:border-box;{ad_opacity}{ad_anim}">'
              f'<div class="ec" style="left:16px;top:16px;width:92px;height:26px;background:{GREY};border-radius:13px"></div>'
              f'<div class="ec" style="left:16px;top:300px;width:372px;height:46px;background:{PAPER};border-radius:23px;opacity:.88"></div></div>')
    inner += f'<div class="ec" style="left:30px;top:880px;width:408px;height:300px;background:{CARD};border-radius:18px"></div></div>'
    return outer + inner


def bill_cell(st: Stage, x0: float, y0: float, x1: float, y1: float, r0: float, r1: float, appear: float, dur: float = .55) -> str:
    """Un billet (rectangle crème, rond et coins, sans chiffre) qui vole de (x0, y0) vers (x1, y1) en rétrécissant et disparaît."""
    n = st.uid()
    st.css += (f"@keyframes bl{n}{{0%{{opacity:0;transform:translate({x0:.0f}px,{y0:.0f}px) rotate({r0:.0f}deg) scale(1)}}12%{{opacity:1}}82%{{opacity:1}}"
               f"100%{{opacity:0;transform:translate({x1:.0f}px,{y1:.0f}px) rotate({r1:.0f}deg) scale(.45)}}}}\n")
    return (f'<div class="ec" style="left:0;top:0;width:230px;height:116px;background:{PAPER};border-radius:10px;box-shadow:inset 0 0 0 6px {BILL_EDGE};opacity:0;'
            f'animation:bl{n} {dur:.2f}s cubic-bezier(.45,0,.9,.6) {appear:.3f}s forwards">'
            f'<div class="ec" style="left:84px;top:24px;width:62px;height:62px;border-radius:50%;border:6px solid {BILL_INK};box-sizing:border-box"></div>'
            f'<div class="ec" style="left:18px;top:18px;width:28px;height:16px;background:{BILL_INK};border-radius:4px"></div>'
            f'<div class="ec" style="left:184px;top:82px;width:28px;height:16px;background:{BILL_INK};border-radius:4px"></div></div>')


def controller_cell(st: Stage, left: float, top: float, w: float, appear: float, presses: list) -> str:
    """Une manette de jeu (corps arrondi, croix, quatre boutons, deux sticks). `presses` : [(pièce, instant, fin ou None)] ; la pièce passe au rouge entre les deux
    instants (jamais plus d'une pièce rouge à la fois), pièces : 'dpad', 'a', 'b', 'x'."""
    h = w * .5
    n = st.uid()
    st.css += f"@keyframes cp{n}{{from{{opacity:0;transform:scale(.86)}}to{{opacity:1;transform:scale(1)}}}}\n"
    light = {}
    for part, at, until in presses:
        k = st.uid()
        if until is None:
            st.css += f"@keyframes pr{k}{{from{{background:{GREY}}}to{{background:{SIGNAL}}}}}\n"
            light[part] = f"animation:pr{k} .12s linear {at:.3f}s forwards;"
        else:
            st.css += f"@keyframes pr{k}{{0%{{background:{GREY}}}10%{{background:{SIGNAL}}}90%{{background:{SIGNAL}}}100%{{background:{GREY}}}}}\n"
            light[part] = f"animation:pr{k} {until - at:.3f}s linear {at:.3f}s forwards;"
    out = (f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;opacity:0;animation:cp{n} .3s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards">'
           f'<div class="ec" style="left:0;top:0;width:{w:.1f}px;height:{h:.1f}px;background:{CARD};border-radius:{h * .5:.0f}px {h * .5:.0f}px {h * .62:.0f}px {h * .62:.0f}px"></div>')
    arm, thick = w * .17, w * .055
    cx, cy = w * .24, h * .42
    out += (f'<div class="ec" style="left:{cx - arm / 2:.1f}px;top:{cy - thick / 2:.1f}px;width:{arm:.1f}px;height:{thick:.1f}px;background:{GREY};border-radius:6px;{light.get("dpad", "")}"></div>'
            f'<div class="ec" style="left:{cx - thick / 2:.1f}px;top:{cy - arm / 2:.1f}px;width:{thick:.1f}px;height:{arm:.1f}px;background:{GREY};border-radius:6px;{light.get("dpad", "")}"></div>')
    d = w * .09
    bx, by, r = w * .76, h * .42, w * .075
    for part, (px, py) in {"a": (bx, by + r), "b": (bx + r, by), "x": (bx - r, by), "y": (bx, by - r)}.items():
        out += f'<div class="ec" style="left:{px - d / 2:.1f}px;top:{py - d / 2:.1f}px;width:{d:.1f}px;height:{d:.1f}px;border-radius:50%;background:{GREY if part != "y" else BAR};{light.get(part, "")}"></div>'
    for sx in (w * .38, w * .62):
        out += (f'<div class="ec" style="left:{sx - w * .06:.1f}px;top:{h * .7 - w * .06:.1f}px;width:{w * .12:.1f}px;height:{w * .12:.1f}px;border-radius:50%;background:{DARK}"></div>'
                f'<div class="ec" style="left:{sx - w * .035:.1f}px;top:{h * .7 - w * .035:.1f}px;width:{w * .07:.1f}px;height:{w * .07:.1f}px;border-radius:50%;background:{BAR}"></div>')
    return out + "</div>"


def meter_cell(st: Stage, left: float, base_y: float, w: float, label: str, fs: float, colour: str, appear: float, fill_at: float) -> str:
    """Une jauge : le mot, puis une barre qui se remplit de gauche à droite (550 ms)."""
    n = st.uid()
    st.css += f"@keyframes mt{n}{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}\n"
    top = base_y + 26
    return (word_cell(label, left, base_y, fs, PAPER, appear)
            + f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:30px;background:{DARK};border-radius:15px;opacity:0;animation:tk-in .2s ease {appear:.3f}s forwards"></div>'
            + f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:30px;background:{colour};border-radius:15px;transform-origin:0 50%;transform:scaleX(0);'
              f'animation:mt{n} .55s cubic-bezier(.23,1,.32,1) {fill_at:.3f}s forwards"></div>')


def centred(text: str, fs: float, base: float, appear: float, colour: str = PAPER, gone: float = None, cx: float = 540.0) -> str:
    return typed(text, cx - width_of(text, fs) / 2, base, fs, colour, appear, gone=gone)


def dossier_s10(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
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

    def studio_phone(cid: str, begin: float, end: float, scale: float, y: float, ad_at: float = None) -> None:
        phone_layer(st, cid, begin, end, [(begin, PHONE_X, -500.0, scale), (begin + .45, PHONE_X, y, scale), (end, PHONE_X, y, scale)],
                    phone_body(ad_at - begin if ad_at is not None else None))

    # ===== S1 · 0,05 -> 3,0 s · studio : le téléphone descend dans le coin, MARKETING puis LAWSUIT (META est dit au moment de la coupe : il est écrit dans la scène suivante) ===
    b1 = wins[1]["start"]                          # la première scène « table » commence à la coupe de caméra (2,19 s), avant « lawsuit »
    end0 = b1 - .19                                # `Stage.layer` ajoute .19 s de marge de sortie : le calque s'éteint à la coupe
    t_mk = R("marketing", 1, 0, 0)["start"] - LEAD_S
    studio_phone("ph0", .1, end0, PHONE_SCALE_STUDIO, PHONE_Y_STUDIO)
    cells = centred("MARKETING", 112.0, 300.0, t_mk)
    st.layer("h0", 0.0, end0, cells)
    whip(st, "wh1", b1)
    for t, snd, ch in ((.12, "tic", True), (t_mk, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S2 · 3,0 -> 6,2 s · AJ en haut à droite ; META cerclé de rouge dès la coupe, il pulse sur « oh Meta » et « Meta », ADS en rouge, le téléphone reçoit la publicité,
    # ===== les billets volent vers lui (« throwing money as fast as we can ») =====================================================================================
    b, e, rel = scene(1, .6, "100% 0%")
    t_m1, t_m2 = R("meta", 1, 1, 1)["start"] - LEAD_S, R("meta", 2, 1, 1)["start"] - LEAD_S
    t_ads, t_thr, t_money = R("ads", 1, 1, 1)["start"] - LEAD_S, R("throwing", 1, 2, 2)["start"] - LEAD_S, R("money", 1, 2, 2)["start"] - LEAD_S
    t_lw, t_mt0 = R("lawsuit", 1, 0, 0)["start"] - LEAD_S, R("meta", 1, 0, 0)["start"] - LEAD_S
    pulses = f"{pulse_anim(st, rel(t_m1), 1, 1.12, .35)},{pulse_anim(st, rel(t_m2), 1, 1.12, .35)}"
    cells = typed("LAWSUIT", 60.0, 250.0, 130.0, PAPER, rel(t_lw))
    cells += word_cell("META", 60.0, 410.0, 150.0, PAPER, rel(t_mt0), extra=pulses)
    cells += ring_cell(st, 60.0 + width_of("META", 150.0) / 2, 410.0 - .35 * 150.0, width_of("META", 150.0) + 70.0, 220.0, rel(t_mt0) + .12, gone=rel(t_m1) - .08)
    cells += typed("ADS", 60.0, 600.0, 170.0, SIGNAL, rel(t_ads))
    cells += typed("MONEY", 430.0, 1330.0, 130.0, PAPER, rel(t_money))
    gaps, t_b = (.16, .14, .12, .10, .09, .08, .07, .06), t_thr
    ys = (1380.0, 1600.0, 1700.0, 1470.0, 1650.0, 1520.0, 1730.0, 1430.0)
    for i, gap in enumerate(gaps):
        cells += bill_cell(st, 1100.0, ys[i], 160.0, 1500.0 + (i % 3) * 20, -14.0 + 7 * (i % 4), 8.0 - 5 * (i % 3), rel(t_b))
        t_b += gap
    st.layer("ch1", b, e - TAIL_S, cells, z=Z_PAGE)
    end_l = e - TAIL_S
    phone_layer(st, "ph1", b, end_l, [(b, 60.0, 1950.0, .55), (b + .45, 60.0, 1260.0, .55), (end_l, 60.0, 1260.0, .55)], phone_body(t_ads - b))
    for t, snd, ch in ((b, "scene", True), (t_lw, "tic", True), (t_mt0, "mot", True), (t_m1, "tic", True), (t_ads, "mot", True), (t_thr, "detail", True), (t_money, "mot", True),
                       (t_thr + .55, "detail", False)):
        st.beat(t, snd, ch)

    # ===== S3 · 6,35 -> 8,2 s · studio : SYSTEMS, le téléphone dans son anneau qui tourne, AGAINST ITSELF ==============================================
    begin, end = rows[3]["t0"], wins[4]["start"] - .19
    t_sy, t_ag, t_it = R("systems", 1, 3, 3)["start"] - LEAD_S, R("against", 1, 3, 3)["start"] - LEAD_S, R("itself", 1, 3, 3)["start"] - LEAD_S
    studio_phone("ph3", begin, end, PHONE_SCALE_STUDIO, PHONE_Y_STUDIO)
    cells = centred("SYSTEMS", 120.0, 300.0, t_sy - begin, gone=t_ag - begin - .03)
    cells += centred("AGAINST ITSELF", 90.0, 300.0, t_ag - begin, cx=560.0)
    cells += ring_spin(st, PHONE_X + PHONE_SCALE_STUDIO * PHONE_W / 2, PHONE_Y_STUDIO + PHONE_SCALE_STUDIO * PHONE_H / 2, 230.0, t_sy - begin + .35, 1.1, 1.3, end - begin)
    st.layer("s3", begin, end, cells)
    for t, snd, ch in ((t_sy, "tic", True), (t_ag, "mot", True), (t_it, "detail", True)):
        st.beat(t, snd, ch)

    # ===== S4 · 8,3 -> 13,5 s · AJ en bas à droite ; CHANGE THE GAME, la manette dont chaque bouton s'allume sur un verbe (KNOW IT, PLAY IT, BEAT IT, CHANGE IT) ===
    b, e, rel = scene(4, .6, "100% 100%")
    t_ch, t_gm = R("change", 1, 4, 4)["start"] - LEAD_S, R("game", 1, 4, 4)["start"] - LEAD_S
    t_kn, t_pl, t_bt = R("know", 1, 4, 4)["start"] - LEAD_S, R("play", 1, 4, 4)["start"] - LEAD_S, R("beat", 1, 4, 4)["start"] - LEAD_S
    t_c2 = R("change", 2, 4, 4)["start"] - LEAD_S
    cells = typed("CHANGE THE GAME", 60.0, 230.0, 100.0, PAPER, rel(t_ch))
    cells += controller_cell(st, 200.0, 330.0, 680.0, rel(t_gm), [("dpad", rel(t_kn), rel(t_pl)), ("a", rel(t_pl), rel(t_bt)), ("b", rel(t_bt), rel(t_c2)), ("x", rel(t_c2), None)])
    for text, base, at in (("KNOW IT", 900.0, t_kn), ("PLAY IT", 1040.0, t_pl), ("BEAT IT", 1180.0, t_bt), ("CHANGE IT", 1320.0, t_c2)):
        cells += typed(text, 60.0, base, 84.0, PAPER, rel(at))
    st.layer("ch4", b, e - TAIL_S, cells, z=Z_PAGE)
    flashes(st, "fl4", [(b + .02, 2, PAPER, .22)])
    for t, snd, ch in ((b, "scene", True), (t_ch, "tic", True), (t_gm, "mot", True), (t_kn, "tic", True), (t_pl, "tic", True), (t_bt, "mot", True), (t_c2, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S5 · 13,6 -> 15,2 s · studio, plan punch : les sous-titres de la carte (DIGITAL MARKETING en gros) portent la phrase ======================================
    t_dg = R("digital", 1, 5, 5)["start"] - LEAD_S
    st.beat(rows[5]["t0"], None, True)
    st.beat(t_dg, "mot", True)

    # ===== S6 · 15,4 -> 21,8 s · AJ en bas à gauche ; META cerclé, THEIR OWN PLATFORMS, TO ADVERTISE, puis trois jauges (BEST, MOST ADDICTIVE en rouge, MOST SHAREABLE) =====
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
    cells += meter_cell(st, 80.0, 250.0, 920.0, "BEST", 80.0, PAPER, rel(t_best), rel(t_best) + .1)
    cells += meter_cell(st, 80.0, 450.0, 920.0, "MOST ADDICTIVE", 80.0, SIGNAL, rel(t_add), rel(t_add) + .1)
    cells += meter_cell(st, 80.0, 650.0, 920.0, "MOST SHAREABLE", 80.0, PAPER, rel(t_shr), rel(t_shr) + .1)
    st.layer("ch6", b, e - TAIL_S, cells, z=Z_PAGE)
    end_l = e - TAIL_S
    phone_layer(st, "ph6", b, end_l, [(b, 1100.0, 880.0, .78), (b + .45, 654.0, 880.0, .78), (end_l, 654.0, 880.0, .78)], phone_body(t_adv - b))
    for t, snd, ch in ((b, "scene", True), (t_use, "mot", True), (t_own, "tic", True), (t_adv, "mot", True), (t_best, "tic", True), (t_add, "mot", True), (t_shr, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S7 · 21,85 -> 24,35 s · studio : le téléphone revient, USE THEM, et THEM est cerclé de rouge comme META à l'ouverture ==================================
    begin, end = rows[7]["t0"], duration - .02
    t_us, t_th = R("use", 1, 7, 7)["start"] - LEAD_S, R("them", 1, 7, 7)["start"] - LEAD_S
    studio_phone("ph7", begin, end, PHONE_SCALE_STUDIO, PHONE_Y_STUDIO, ad_at=None)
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
    print(f"dossier s10 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s10": dossier_s10})
