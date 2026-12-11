"""Caméra de la version 2 du montage LHM : le cadre suit le sens de la conversation au lieu d'alterner à chaque coupe.

Grammaire (audit du 2 nov., AUDIT_QUALITE_LHM.md) :
  - morceaux : un plan de la caméra source, redécoupé seulement par une coupe à l'intérieur du même plan ;
  - cadre de base par morceau : plan moyen (MS) ou plan rapproché (MCU), en alternance pour chaque personne (une coupe dans
    un même plan change donc de cadre et passe inaperçue) ; le plan rapproché sert aussi pour l'ouverture à froid et pour
    un morceau qui porte un moment d'intensité 3 ; plan large : poussée très lente ; réaction : micro-zoom ;
  - moments (beats_lhm) : affirmation et émotion = poussée lente jusqu'au mot, tenue jusqu'à la fin de la phrase, puis
    respiration (retour lent) ; chute = petit punch sur le mot ; humour = punch court ;
  - visage : le cadre suit la tête (suivi à 2 images/s, lissé, zone morte) et un garde-fou réduit l'échelle si le front ou
    les joues risquaient de sortir du cadre ; léger glissement latéral sur les plans longs, seulement quand l'image est zoomée.
Les instants sont en temps monté ; build_lhm.py fournit les plans, les coupes, les moments et la position de la tête."""
import numpy as np

import shorts as S

ORIGIN = (540, 240)             # au-dessus des yeux : le zoom grandit le visage sans remonter le front vers le bord
MS, MCU = 1.00, 1.13
WIDE_PUSH, REACT_PUSH = 1.03, 1.035
PUSH_PER_LEVEL, PUNCH_PER_LEVEL, HUMOR_PUNCH = .015, .025, .04
PUSH_TAIL, BREATH_S, PUNCH_IN, PUNCH_HOLD, PUNCH_OUT = .3, 1.0, .22, .55, .8
MAX_SCALE = 1.24
DRIFT_MIN_S, DRIFT_PX = 7.0, 14
FOLLOW_DEADBAND, FOLLOW_SMOOTH_S = 35, 1.0
SAFE_TOP, SAFE_SIDE = 60, 24    # marges du visage dans le cadre (px)
SAME_SHOT_TOL = .2


def ease(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def ease_out(x: float) -> float:
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def pieces(shots: list, jumps: list, dur: float) -> list:
    """(début, fin, qui) : plans de la source, redécoupés aux coupes qui tombent à l'intérieur d'un même plan."""
    cams = [a for a, _b, _p in shots]
    same = [c for c in jumps if all(abs(c - x) > SAME_SHOT_TOL for x in cams)]
    bounds = sorted({0.0, *[a for a in cams if a > 0], *same, dur})
    out = []
    for a, b in zip(bounds, bounds[1:]):
        mid = (a + b) / 2
        who = next((p for s0, s1, p in shots if s0 <= mid < s1), "wide")
        out.append((a, b, who))
    return out


def framing(parts: list, cold_dur: float, beats: list, reacts: list) -> list:
    """(début, fin, échelle de départ, échelle d'arrivée) de chaque morceau."""
    out, tight = [], {}
    for a, b, who in parts:
        if who == "wide":
            out.append((a, b, MS, WIDE_PUSH))
        elif any(abs(a - r0) < .05 and abs(b - r1) < .05 for r0, r1, _p in reacts):
            out.append((a, b, MS, REACT_PUSH))
        elif b <= cold_dur + .01:
            out.append((a, b, MCU, MCU))
        else:
            strong = any(a <= bt.tw < b and bt.intensity >= 3 for bt in beats)
            base = MCU if strong or tight.get(who, False) else MS
            tight[who] = base == MS
            out.append((a, b, base, base))
    return out


def beat_factor(t: float, beats: list) -> float:
    f = 1.0
    for bt in beats:
        if bt.kind in ("statement", "emotion"):
            top = 1 + PUSH_PER_LEVEL * bt.intensity
            peak = bt.tw + PUSH_TAIL
            if bt.t0 <= t <= peak:
                f *= 1 + (top - 1) * ease((t - bt.t0) / max(peak - bt.t0, .3))
            elif peak < t <= bt.t1:
                f *= top
            elif bt.t1 < t <= bt.t1 + BREATH_S:
                f *= top - (top - 1) * ease((t - bt.t1) / BREATH_S)
        else:
            amount = HUMOR_PUNCH if bt.kind == "humor" else PUNCH_PER_LEVEL * bt.intensity
            snap, hold, back = (.12, .35, .45) if bt.kind == "humor" else (PUNCH_IN, PUNCH_HOLD, PUNCH_OUT)
            start, end_hold = bt.tw - snap, max(bt.tw + hold, min(bt.t1, bt.tw + 1.2))
            if start <= t <= bt.tw:
                f *= 1 + amount * ease_out((t - start) / snap)
            elif bt.tw < t <= end_hold:
                f *= 1 + amount
            elif end_hold < t <= end_hold + back:
                f *= 1 + amount * (1 - ease((t - end_hold) / back))
    return f


def head_follow(times: list, head_at, wide_at) -> list:
    """(t, x de la tête) lissé avec zone morte : le cadre ne bouge que si la tête s'écarte vraiment du centre."""
    out = []
    for t in times:
        if wide_at(t):
            out.append((t, ORIGIN[0]))
            continue
        xs = [x for x in (head_at(t + d) for d in np.linspace(-FOLLOW_SMOOTH_S, FOLLOW_SMOOTH_S, 5)) if x is not None]
        x = float(np.median(xs)) if xs else ORIGIN[0]
        out.append((t, x if abs(x - ORIGIN[0]) > FOLLOW_DEADBAND else ORIGIN[0]))
    return out


def safe_scale(s: float, head) -> float:
    """Réduit l'échelle tant que le haut du crâne ou un côté du visage sortirait des marges."""
    if head is None:
        return s
    x, top, w = head
    while s > 1.0:
        top2 = ORIGIN[1] + s * (top - ORIGIN[1])
        half = s * w / 2
        cx = ORIGIN[0] + s * (x - ORIGIN[0])
        if top2 >= SAFE_TOP and cx - half >= SAFE_SIDE and cx + half <= S.W - SAFE_SIDE:
            break
        s = max(1.0, s - .01)
    return s


def camera(dur: float, cold_dur: float, shots: list, jumps: list, beats: list, reacts: list, head_box, blur_at_cut: bool = True):
    """S.Camera du clip et journal des choix (morceaux, cadres, moments) pour la revue.
    head_box(t) → (x, haut, largeur) de la tête en temps monté, ou None (plan large, personne non détourée)."""
    parts = pieces(shots, jumps, dur)
    frames = framing(parts, cold_dur, beats, reacts)
    times = {0.0, dur}
    for a, b, *_rest in frames:
        times |= {max(a - .001, 0.0), a, b - .001} | {a + (b - a) * k / 8 for k in range(9)}
    for bt in beats:
        span = (bt.t0, bt.tw + PUSH_TAIL, bt.t1, bt.t1 + BREATH_S, bt.tw - PUNCH_IN, bt.tw + PUNCH_HOLD + PUNCH_OUT + 1.2)
        lo, hi = max(min(span), 0.0), min(max(span), dur)
        times |= {lo + (hi - lo) * k / 24 for k in range(25)}
    if cold_dur:
        times |= {cold_dur - .001} | {cold_dur + .3 * k / 8 for k in range(9)}
    times = sorted(t for t in times if 0 <= t <= dur)

    def base_at(t: float) -> float:
        for a, b, s0, s1 in frames:
            if a <= t < b or (t == dur and b == dur):
                return s0 + (s1 - s0) * ease((t - a) / max(b - a, .01))
        return MS

    def wide_at(t: float) -> bool:
        return any(a <= t < b and who == "wide" for a, b, who in parts)

    scale = []
    for t in times:
        bump = 1 + .06 * (1 - ease((t - cold_dur) / .3)) if cold_dur and cold_dur <= t <= cold_dur + .3 else 1.0
        s = min(base_at(t) * beat_factor(t, beats) * bump, MAX_SCALE)
        scale.append((round(t, 3), round(safe_scale(s, None if wide_at(t) else head_box(t)), 4)))
    tx, drifts = [], 0
    for a, b, who in parts:
        if b - a >= DRIFT_MIN_S and who != "wide":       # glissement d'un bord à l'autre du plan, remis à zéro à la coupe
            sign = 1 if drifts % 2 == 0 else -1
            drifts += 1
            tx += [(round(max(a - .002, 0), 3), 0), (round(a, 3), -sign * DRIFT_PX), (round(b - .002, 3), sign * DRIFT_PX),
                   (round(b, 3), 0)]
    follow = head_follow([t for t in np.arange(0, dur, .5)], lambda t: (head_box(t) or (None,))[0], wide_at)
    blur = [(round(cold_dur - .1, 3), 0), (round(cold_dur, 3), 10), (round(cold_dur + .3, 3), 0)] if cold_dur and blur_at_cut else []
    cam = S.Camera(origin=ORIGIN, left=0, width=1080, scale=scale, tx=tx, follow=follow, blur=blur)
    log = [f"  morceaux : {len(parts)} ; " + ", ".join(f"{a:.1f}-{b:.1f} {who} {s0:.2f}→{s1:.2f}"
                                                        for (a, b, who), (_a, _b, s0, s1) in zip(parts, frames))]
    log.append("  moments : " + ", ".join(f"{bt.kind}({bt.intensity}) « {bt.phrase} » {bt.t0:.1f}/{bt.tw:.1f}/{bt.t1:.1f}"
                                          for bt in beats))
    log.append(f"  échelle : min {min(s for _t, s in scale):.2f}, max {max(s for _t, s in scale):.2f}")
    return cam, log
