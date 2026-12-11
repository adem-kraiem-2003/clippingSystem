"""Motions ajoutées le 30 oct. 2026 d'après les répertoires d'idées prompt-motion.com et promptslove.com (noms de techniques
seulement, rien de copié), écrites en CSS déterministe pour HyperFrames 0.8.141 :
  - multicam : zoom alterné à chaque coupe de silence, gros plan sur Juvon quand c'est lui qui parle (plan fixe à deux) ;
  - impact : flash blanc de 3 images + séparation rouge / cyan qui se referme, sur l'arrivée d'un mot ou d'un chiffre ;
  - scramble : des caractères au hasard se résolvent dans le mot, de gauche à droite ;
  - spark : courbe qui se dessine point par point, chaque point étiqueté par le chiffre dit (11 → 10K → 50K → 500K) ;
  - card : petite carte blanche avec une image qui explique ce qui est dit (logo, lieu), qui apparaît sur le mot ;
  - sons : montée (riser_build) avant l'impact et coup grave (impact_boom) dessus, sons déjà dans la bibliothèque.
Ajouter MOTION_CSS au CSS du clip (moti.build(..., extra_css=...))."""
import math
import random
import shutil
from pathlib import Path

import house_style
import shorts as S

EXPLAIN_IMG = Path(__file__).resolve().parents[1] / "assets" / "explain_img"
GLYPHS = "ABCDEFGHJKMNPRSTUVWXYZ0123456789$#%&"
SCRAMBLE_FRAMES, SCRAMBLE_STEP, SCRAMBLE_STAGGER = 6, .045, .05
RISER_LEAD = 1.05          # riser_build dure environ 1,1 s : il finit sur l'impact
FLASH_S = .1
LAST_LABEL_SCALE = 1.5   # le dernier chiffre de la courbe est le plus gros

MOTION_CSS = r"""
.card { position: absolute; padding: 18px; border-radius: 26px; background: #fff; box-shadow: 0 14px 40px rgba(0,0,0,.45);
  opacity: 0; animation: card-in .34s cubic-bezier(.34,1.56,.64,1) var(--d) both, kt-out .22s ease-in var(--o) forwards; }
.card img { display: block; width: 100%; height: 100%; object-fit: contain; border-radius: 12px; }
.card.photo { padding: 8px; }
@keyframes card-in { from { opacity: 0; transform: translateY(40px) scale(.7) rotate(var(--rot)); }
  to { opacity: 1; transform: rotate(var(--rot)); } }
.flash { position: absolute; inset: 0; background: #fff; opacity: 0; animation: flash-hit .1s linear both; }
@keyframes flash-hit { 0% { opacity: 0; } 30% { opacity: .7; } 100% { opacity: 0; } }
/* séparation tenue un tiers du temps puis refermée : avec une sortie expo elle disparaissait avant d'être vue */
.rgb { position: absolute; inset: 0; animation: rgb-hit .45s ease-out var(--h) both; }
@keyframes rgb-hit { 0%, 35% { filter: drop-shadow(-18px 0 0 rgba(255,40,90,.9)) drop-shadow(18px 0 0 rgba(0,230,255,.9)); }
  100% { filter: drop-shadow(0 0 0 rgba(255,40,90,0)) drop-shadow(0 0 0 rgba(0,230,255,0)); } }
.sc { position: relative; display: inline-block; }
.sc b { font: inherit; opacity: 0; animation: sc-on 1ms linear var(--a) forwards; }
.sc i { position: absolute; left: 50%; top: 0; transform: translateX(-50%); font-style: inherit; opacity: 0;
  animation: sc-on 1ms linear var(--a) forwards, sc-off 1ms linear var(--b) forwards; }
@keyframes sc-on { to { opacity: 1; } }
@keyframes sc-off { to { opacity: 0; } }
/* courbe en blocs HTML : les animations dans un SVG ne suivent pas l'horloge du rendu (essai free_004, 30 oct.) */
.spark { position: absolute; }
.spark .seg { position: absolute; height: 10px; margin-top: -5px; border-radius: 5px; background: #2BFF6B; transform-origin: 0 50%;
  box-shadow: 0 0 0 3px #000; animation: spark-draw .3s cubic-bezier(.65,0,.35,1) var(--d) both; }
.spark .dot { position: absolute; width: 32px; height: 32px; margin: -16px 0 0 -16px; border-radius: 50%; background: #F5C451;
  box-shadow: 0 0 0 6px #000; animation: pop .3s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
@keyframes spark-draw { from { transform: rotate(var(--r)) scaleX(0); } to { transform: rotate(var(--r)) scaleX(1); } }
"""


def scramble_html(text: str, d: float, seed: int = 7) -> str:
    """Le mot apparaît lettre par lettre ; chaque lettre passe par SCRAMBLE_FRAMES caractères au hasard (d = instant local)."""
    rng = random.Random(f"{text}-{seed}")
    parts = []
    for i, ch in enumerate(text):
        if ch == " ":
            parts.append(" ")
            continue
        t0 = d + i * SCRAMBLE_STAGGER
        frames = "".join(f'<i style="--a:{t0 + k * SCRAMBLE_STEP:.3f}s;--b:{t0 + (k + 1) * SCRAMBLE_STEP:.3f}s">'
                         f'{rng.choice(GLYPHS)}</i>' for k in range(SCRAMBLE_FRAMES))
        parts.append(f'<span class="sc"><b style="--a:{t0 + SCRAMBLE_FRAMES * SCRAMBLE_STEP:.3f}s">{ch}</b>{frames}</span>')
    return "".join(parts)


def kt(cid: str, a: float, b: float, items: list, scramble: tuple = (), hits: tuple = ()) -> str:
    """house_style.kt avec, pour les mots dont l'indice est dans `scramble`, le décodage, et dans `hits`, la séparation rouge /
    cyan à leur arrivée. items : (texte, style, x, y, corps, instant monté absolu)."""
    parts = []
    for i, (text, kind, x, y, fs, d) in enumerate(house_style.fit_above_bar(items)):
        local, out = d - a, b - a - .22
        inner = scramble_html(text, local) if i in scramble else text
        span = (f'<span class="kt {kind}" style="left:{x}px;top:{y}px;--fs:{fs}px;--d:{local:.3f}s;--o:{out:.3f}s">'
                f'{inner}</span>')
        parts.append(f'<div class="rgb" style="--h:{local:.3f}s">{span}</div>' if i in hits else span)
    return house_style.canvas_layer(cid, a, b, "".join(parts))


def flash(cid: str, t: float) -> str:
    return S.layer(cid, t, t + FLASH_S, '<div class="flash"></div>')


def impact_sfx(t: float, riser: bool = True) -> list:
    """Sons d'un impact à l'instant monté t : montée qui finit dessus, puis coup grave."""
    return ([("riser_build", max(t - RISER_LEAD, 0.0), -32)] if riser and t > RISER_LEAD else []) + [("impact_boom", t, -27)]


def spark(cid: str, a: float, b: float, points: list, x: int, y: int, w: int, h: int, label_fs: int = 64) -> str:
    """Courbe qui monte point par point ; points = [(étiquette dite, hauteur 0..1, instant monté absolu)].
    Le segment vers chaque point se dessine dans les 0,3 s qui précèdent le mot ; l'étiquette se décode quand il est dit."""
    n = len(points)
    xs = [round(w * k / (n - 1)) for k in range(n)]
    ys = [round(h * (1 - v)) for _l, v, _t in points]
    segs, dots, labels = [], [], []
    for k, ((label, _v, t), px, py) in enumerate(zip(points, xs, ys)):
        local = t - a
        dots.append(f'<div class="dot" style="left:{px}px;top:{py}px;--d:{local:.3f}s"></div>')
        if k:
            qx, qy = xs[k - 1], ys[k - 1]
            length = math.hypot(px - qx, py - qy)
            angle = math.degrees(math.atan2(py - qy, px - qx))
            segs.append(f'<div class="seg" style="left:{qx}px;top:{qy}px;width:{length:.0f}px;--r:{angle:.2f}deg;'
                        f'--d:{max(local - .3, 0):.3f}s"></div>')
        last = k == n - 1
        fs = round(label_fs * (LAST_LABEL_SCALE if last else 1))
        lx = x + px - (round(fs * .55 * len(label)) - 60 if last else 20)
        ly = y + py - round(fs * .9) - (40 if last else 18)
        span = (f'<span class="kt R" style="left:{lx}px;top:{ly}px;--fs:{fs}px;--d:{local:.3f}s;--o:{b - a - .22:.3f}s">'
                f'{scramble_html(label, local)}</span>')
        labels.append(f'<div class="rgb" style="--h:{local:.3f}s">{span}</div>' if last else span)
    curve = f'<div class="spark" style="left:{x}px;top:{y}px">' + "".join(segs + dots) + "</div>"
    return house_style.canvas_layer(cid, a, b, curve + "".join(labels))


def add_punches(scale: list, times: list, amount: float = 1.08, back: float = .35) -> list:
    """Punch-in sur chaque instant de `times` : l'échelle saute de `amount` puis revient à la courbe en `back` secondes."""
    def at(t: float) -> float:
        return S._interp(scale, t, 1.0)
    extra = []
    for t in times:
        extra += [(round(t - .001, 3), at(t - .001)), (round(t, 3), round(at(t) * amount, 4)), (round(t + back, 3), at(t + back))]
    keep = [(t, v) for t, v in scale if not any(p - .001 <= t <= p + back for p in times)]
    return sorted(keep + extra)


def multicam(starts: list, dur: float, wide: tuple, close: tuple, focus: list, face_x: float, factor: float = 1.1,
             min_seg: float = .8, close_ty: float = 0.0) -> tuple:
    """Échelles et suivi de la caméra d'un plan fixe à deux : à chaque coupe de silence l'échelle alterne entre 1 et `factor`
    fois la base (les coupes se voient moins) ; pendant `focus` (instants montés où Juvon parle) la base passe au gros plan
    `close` centré sur face_x et remonté de close_ty px, sinon `wide` (début, fin) qui dérive lentement.
    Renvoie (scale, follow, ty) pour S.Camera."""
    def base(t: float) -> tuple:
        for f0, f1 in focus:
            if f0 <= t < f1:
                return close[0] + (close[1] - close[0]) * (t - f0) / max(f1 - f0, .1), face_x
        return wide[0] + (wide[1] - wide[0]) * t / dur, None
    cuts = sorted({0.0, *[s for s in starts if 0 < s < dur], *[t for span in focus for t in span if 0 < t < dur]})
    scale, follow, ty, zoomed, last = [], [], [], False, None
    for k, t in enumerate(cuts):
        nxt = cuts[k + 1] if k + 1 < len(cuts) else dur
        s, fx = base(t)
        in_focus = fx is not None
        if last is not None and in_focus != last:
            zoomed = False
        elif nxt - t >= min_seg and k:
            zoomed = not zoomed
        last = in_focus
        mult = factor if zoomed else 1.0
        end_s, _ = base(max(nxt - .002, t))
        if k:
            scale.append((round(t - .001, 3), scale[-1][1] if scale else s))
            follow.append((round(t - .001, 3), follow[-1][1] if follow else 540))
            ty.append((round(t - .001, 3), ty[-1][1] if ty else 0.0))
        scale += [(round(t, 3), round(s * mult, 4)), (round(max(nxt - .002, t), 3), round(end_s * mult, 4))]
        fxv = fx if in_focus else 540
        follow += [(round(t, 3), fxv), (round(max(nxt - .002, t), 3), fxv)]
        tyv = close_ty if in_focus else 0.0
        ty += [(round(t, 3), tyv), (round(max(nxt - .002, t), 3), tyv)]
    return scale, follow, ty


def card(cid: str, a: float, b: float, image: str, x: int, y: int, w: int, h: int, t: float, rot: float = -4.0,
         photo: bool = False) -> str:
    """Carte image posée à (x, y) taille w x h qui apparaît à l'instant monté t (mot dit) et sort 0,22 s avant la fin.
    image = nom d'un fichier de assets/explain_img (Wikimedia Commons, voir SOURCES.md) ; photo=True : cadre fin pour une photo."""
    target = S.OUT / "assets" / "img"
    target.mkdir(parents=True, exist_ok=True)
    shutil.copy2(EXPLAIN_IMG / image, target / image)
    html = (f'<div class="card{" photo" if photo else ""}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;'
            f'--d:{t - a:.3f}s;--o:{b - a - .22:.3f}s;--rot:{rot}deg"><img src="assets/img/{image}" alt=""></div>')
    return house_style.canvas_layer(cid, a, b, html)
