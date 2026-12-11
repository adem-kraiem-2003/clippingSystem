"""Histoire Style 2 du clip N1 (id s11), « Combien d'heures » : le passage où AJ dit qui peut être concerné (une plateforme, un enfant, plus de trois heures par jour) et
l'hôte répond « which is everyone ».

Fil rouge : l'horloge. Elle est au repos dans le coin à l'ouverture, au repos dans la colonne gauche pendant la liste des plateformes, reçoit son quart rouge à « three hours »,
tourne à toute vitesse dans le coin à « baffled » et revient en arrière à « then » (« between the ages of 5 and 17 »). Objets reconnaissables : horloge, silhouettes d'enfant,
frise d'âges. Les noms de plateformes sont écrits en texte simple (aucun logo, aucune tuile imitant une icône). Le texte affiché est toujours un mot dit.
Aucune image téléchargée, rien de généré par IA. Pièces de `s2_formes.py`, `s2_ecran.py` et `s2_stories_e.py` importées sans être modifiées.
"""
from v7_kit import GREY, LEAD_S, PAPER, SIGNAL, word_cell
from v7_stories import STORIES
from v7_stories2 import W
from v8_fx import Stage, flashes, typed
from s2_ecran import S2E_CSS
from s2_formes import FORMES_CSS, figure_cell
from s2_kit import S2_CSS, Z_PAGE, aj_window, table_cell, width_of
from s2_stories import TAIL_S, windows_of
from s2_stories_b import whip
from s2_stories_e import centred

TABLE = "#1B2830"
FACE = "#222C34"
CORNER_X, CORNER_Y, CORNER_D = 140.0, 215.0, 200.0                 # l'horloge dans le coin haut gauche (comme le téléphone du clip 10)


def clock_cell(st: Stage, cx: float, cy: float, d: float, appear: float, gone: float = None, sweeps: list = None, arc: tuple = None, start_angle: float = 0.0) -> str:
    """Une horloge : cadran, douze graduations, une aiguille. `sweeps` : [(début, fin, angle de départ, angle d'arrivée)] en degrés dans le sens des aiguilles depuis midi
    (des angles cumulés : 0 -> 1080 fait trois tours) ; `arc` : (instant, disparition ou None) d'un quart rouge de midi à trois heures posé sur le bord ; `start_angle` : position avant."""
    n = st.uid()
    out_anim = f",vl-gone .14s ease-in {gone:.3f}s forwards" if gone is not None else ""
    ticks = ""
    for k in range(12):
        big = k % 3 == 0
        ticks += (f'<div class="ec" style="left:{d / 2 - 3:.1f}px;top:{d * .075:.1f}px;width:6px;height:{d * (.1 if big else .055):.1f}px;background:{PAPER};border-radius:3px;'
                  f'transform-origin:3px {d / 2 - d * .075:.1f}px;transform:rotate({30 * k}deg)"></div>')
    hand_h = d * .36
    hand_anim = ""
    if sweeps:
        first, last = sweeps[0][0], sweeps[-1][1]
        span = last - first
        stops = [(first, start_angle)]
        for t0, t1, a0, a1 in sweeps:
            stops += [(t0, a0), (t1, a1)]
        body = ""
        for t, a in stops:
            body += f"{max((t - first) / span * 100, 0):.3f}%{{transform:rotate({a:.1f}deg);animation-timing-function:cubic-bezier(.45,0,.2,1)}}"
        st.css += f"@keyframes ck{n}{{{body}}}\n"
        hand_anim = f"animation:ck{n} {span:.3f}s linear {first:.3f}s both;"
    hand = (f'<div class="ec" style="left:{d / 2 - 5:.1f}px;top:{d / 2 - hand_h:.1f}px;width:10px;height:{hand_h:.1f}px;background:{PAPER};border-radius:5px;'
            f'transform-origin:5px {hand_h:.1f}px;transform:rotate({start_angle:.1f}deg);{hand_anim}"></div>'
            f'<div class="ec" style="left:{d / 2 - 12:.1f}px;top:{d / 2 - 12:.1f}px;width:24px;height:24px;border-radius:50%;background:{PAPER}"></div>')
    wedge = ""
    if arc is not None:
        a_out = f",vl-gone .14s ease-in {arc[1]:.3f}s forwards" if arc[1] is not None else ""
        wedge = (f'<div class="ec" style="left:-12px;top:-12px;width:{d + 24:.1f}px;height:{d + 24:.1f}px;box-sizing:border-box;border:16px solid transparent;border-right-color:{SIGNAL};'
                 f'border-radius:50%;transform:rotate(-45deg);opacity:0;animation:tk-in .25s ease {arc[0]:.3f}s forwards{a_out}"></div>')
    return (f'<div class="ec" style="left:{cx - d / 2:.1f}px;top:{cy - d / 2:.1f}px;width:{d:.1f}px;height:{d:.1f}px;opacity:0;'
            f'animation:hf-in .26s cubic-bezier(.23,1,.32,1) {appear:.3f}s forwards{out_anim}">'
            f'<div class="ec" style="left:0;top:0;width:{d:.1f}px;height:{d:.1f}px;box-sizing:border-box;border:10px solid {PAPER};border-radius:50%;background:{FACE}"></div>'
            f'{ticks}{hand}{wedge}</div>')


def bar_cell(st: Stage, left: float, top: float, w: float, h: float, colour: str, appear: float, fill_at: float = None, fill_dur: float = .5) -> str:
    """Une barre (piste grise visible dès `appear`) dont le remplissage `colour` grandit de gauche à droite à `fill_at`."""
    n = st.uid()
    st.css += f"@keyframes bf{n}{{from{{transform:scaleX(0)}}to{{transform:scaleX(1)}}}}\n"
    out = f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;background:{GREY};opacity:0;animation:tk-in .2s ease {appear:.3f}s forwards;border-radius:{h / 2:.0f}px"></div>'
    if fill_at is not None:
        out += (f'<div class="ec" style="left:{left:.1f}px;top:{top:.1f}px;width:{w:.1f}px;height:{h:.1f}px;background:{colour};border-radius:{h / 2:.0f}px;transform-origin:0 50%;'
                f'transform:scaleX(0);animation:bf{n} {fill_dur:.2f}s cubic-bezier(.23,1,.32,1) {fill_at:.3f}s forwards"></div>')
    return out


def dossier_s11(card: dict, rows: list, duration: float, track: int, blocks: list) -> dict:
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
        return b, e, (lambda t: t - b), (final or joined)

    # ===== S1 · ouverture, studio : l'horloge au repos dans le coin, RIGHT NOW, ANYONE, SOCIAL PLATFORMS ==================================================
    b1 = wins[1]["start"]
    end0 = b1 - .19
    t_rn, t_any, t_soc = R("right", 1, 0, 0)["start"] - LEAD_S, R("anyone", 1, 0, 0)["start"] - LEAD_S, R("social", 1, 0, 0)["start"] - LEAD_S
    cells = clock_cell(st, CORNER_X, CORNER_Y, CORNER_D, .1)
    cells += centred("RIGHT NOW", 112.0, 300.0, t_rn, gone=t_any - .03)
    cells += centred("ANYONE", 150.0, 300.0, t_any, gone=t_soc - .03)
    cells += centred("SOCIAL PLATFORMS", 92.0, 300.0, t_soc)
    st.layer("h0", 0.0, end0, cells)
    whip(st, "wh1", b1)
    for t, snd, ch in ((.12, "tic", True), (t_rn, "tic", True), (t_any, "mot", True), (t_soc, "tic", True)):
        st.beat(t, snd, ch)

    # ===== S2 · la liste des cinq plateformes (AJ en bas à droite), l'horloge au repos dans la colonne gauche ===========================================
    b, e, rel, joined = scene(1, .6, "100% 100%")
    names = [("INSTAGRAM", "instagram"), ("FACEBOOK", "facebook"), ("TIKTOK", "tiktok"), ("SNAPCHAT", "snapchat"), ("YOUTUBE", "youtube")]
    cells = typed("PLATFORMS", 60.0, 170.0, 64.0, GREY, .05)
    marks = []
    for i, (label, token) in enumerate(names):
        t = R(token, 1, 1, 1)["start"] - LEAD_S
        marks.append(t)
        cells += typed(label, 60.0, 310.0 + i * 140.0, 124.0, PAPER, rel(t))
    cells += clock_cell(st, 215.0, 1480.0, 340.0, .25)
    st.layer("ch1", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (marks[0], "tic", True), (marks[1], "tic", True), (marks[2], "mot", True), (marks[3], "tic", True), (marks[4], "mot", True)):
        st.beat(t, snd, ch)

    # ===== S3 · un enfant, plus de trois heures par jour (quart rouge, 3 HOURS A DAY), puis EVERYONE et la foule (AJ en haut à droite) ======================
    b, e, rel, joined = scene(2, .6, "100% 0%")
    t_ch, t_th, t_hr, t_day = [R(w, 1, 2, 2)["start"] - LEAD_S for w in ("child", "three", "hours", "day")]
    t_ev = R("everyone", 1, 3, 3)["start"] - LEAD_S
    cells = figure_cell(st, "kid", 200.0, 1880.0, 560.0, rel(t_ch))
    cells += clock_cell(st, 700.0, 1500.0, 400.0, rel(t_ch) + .1, gone=rel(t_ev) - .02, sweeps=[(rel(t_th), rel(t_th) + .9, 0.0, 90.0)], arc=(rel(t_th) + .75, rel(t_ev) - .06))
    cells += typed("3", 60.0, 560.0, 300.0, PAPER, rel(t_th), gone=rel(t_ev) - .04)
    cells += typed("HOURS", 60.0, 720.0, 130.0, PAPER, rel(t_hr), gone=rel(t_ev) - .04)
    cells += typed("A DAY", 60.0, 870.0, 130.0, PAPER, rel(t_day), gone=rel(t_ev) - .04)
    cells += typed("EVERYONE", 60.0, 560.0, 120.0, SIGNAL, rel(t_ev) + .02)
    for i, (cx, bottom) in enumerate(((520.0, 1560.0), (760.0, 1560.0), (1000.0, 1560.0), (640.0, 1880.0), (880.0, 1880.0), (400.0, 1560.0 - 0.0))):
        if i == 5:
            continue
        cells += figure_cell(st, "kid", cx, bottom, 320.0, rel(t_ev) + .05 + i * .06)
    st.layer("ch2", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    for t, snd, ch in ((b, "scene", True), (t_ch, "tic", True), (t_th, "mot", True), (t_hr, "tic", True), (t_day, "tic", True), (t_ev, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S4 · studio : l'horloge tourne à toute vitesse dans le coin, BAFFLED, HOW MANY HOURS, INTAKES ================================================
    begin, end = rows[4]["t0"], wins[5]["start"] - .19
    t_bf, t_how, t_int = R("baffled", 1, 4, 4)["start"] - LEAD_S, R("how", 1, 4, 4)["start"] - LEAD_S, R("intakes", 1, 4, 4)["start"] - LEAD_S
    cells = clock_cell(st, CORNER_X, CORNER_Y, CORNER_D, .02, sweeps=[(t_bf - begin, t_bf - begin + 1.6, 90.0, 90.0 + 1080.0)], start_angle=90.0)
    cells += centred("BAFFLED", 140.0, 300.0, t_bf - begin, gone=t_how - begin - .03)
    cells += centred("HOW MANY HOURS", 92.0, 300.0, t_how - begin, gone=t_int - begin - .03)
    cells += centred("INTAKES", 140.0, 300.0, t_int - begin)
    st.layer("s4", begin, end, cells)
    for t, snd, ch in ((begin + .04, "tic", True), (t_bf, "mot", True), (t_how, "tic", True), (t_int, "mot", True)):
        st.beat(t, snd, ch)

    # ===== S5 · la frise des âges (AJ en bas à gauche) : 5 et 17, une barre rouge entre les deux, puis l'horloge revient en arrière à « then » ======================
    b, e, rel, joined = scene(5, .6, "0% 100%")
    t_ag, t_5, t_17 = R("ages", 1, 5, 5)["start"] - LEAD_S, R("5", 1, 5, 5)["start"] - LEAD_S, R("17", 1, 5, 5)["start"] - LEAD_S
    t_then = R("then", 1, 5, 5)["start"] - LEAD_S
    cells = typed("AGES", 60.0, 200.0, 100.0, GREY, rel(t_ag))
    cells += typed("5", 80.0, 560.0, 340.0, PAPER, rel(t_5))
    cells += typed("17", 560.0, 560.0, 340.0, PAPER, rel(t_17))
    cells += bar_cell(st, 90.0, 650.0, 900.0, 18.0, SIGNAL, rel(t_5), fill_at=rel(t_17), fill_dur=.6)
    cells += figure_cell(st, "kid", 380.0, 640.0, 200.0, rel(t_5) + .08)
    cells += figure_cell(st, "adult", 985.0, 640.0, 300.0, rel(t_17) + .1)
    cells += typed("THEN", 700.0, 980.0, 150.0, PAPER, rel(t_then))
    cells += clock_cell(st, 860.0, 1400.0, 340.0, rel(t_ag), sweeps=[(rel(t_then), rel(t_then) + 1.0, 90.0, 0.0)], start_angle=90.0)
    st.layer("ch5", b, (e if joined else e - TAIL_S), cells, z=Z_PAGE)
    flashes(st, "fl5", [(b + .02, 2, PAPER, .22)])
    for t, snd, ch in ((b, "scene", True), (t_ag, "tic", True), (t_5, "mot", True), (t_17, "mot", True), (t_then, "mot", True)):
        st.beat(t, snd, ch)
    print(f"dossier s11 : {len(st.layers)} calques, {len(st.graphics)} impulsions, fenêtres {[(k, round(wins[k]['start'], 2), round(wins[k]['end'], 2)) for k in keys]}")
    return st.result()


STORIES.update({"dossier_s11": dossier_s11})
