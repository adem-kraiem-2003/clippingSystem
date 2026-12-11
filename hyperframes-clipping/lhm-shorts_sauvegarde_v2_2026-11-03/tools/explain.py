"""Inserts explicatifs : la bande vidéo passe au noir, une petite animation illustre ce que Juvon dit, puis on revient sur
son visage. Sa voix continue dessous ; le calque porte data-juvon="no" pour le contrôle des 75 % (check_rules.py).

Les textes affichés sont des mots qu'il prononce. Les instants `d` sont locaux au calque (secondes après son début).
Ajouter EXPLAIN_CSS au CSS du clip (moti.build(..., extra_css=...))."""
import shorts as S

EXPLAIN_CSS = r"""
.xp { position: absolute; left: 0; top: 520px; width: 1080px; height: 800px; overflow: hidden;
  background: radial-gradient(ellipse at 50% 45%, #0f1a12 0%, #050806 55%, #000 100%);
  animation: xp-in .18s ease-out both, xp-out .2s ease-in var(--o) forwards; }
.xp::after { content: ""; position: absolute; inset: 0; background-image: linear-gradient(rgba(43,255,107,.05) 1px, transparent 1px),
  linear-gradient(90deg, rgba(43,255,107,.05) 1px, transparent 1px); background-size: 60px 60px; }
.xp .it { position: absolute; opacity: 0; animation: pop .38s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.xp .lb { position: absolute; opacity: 0; font: 900 52px/1 "Black"; text-transform: uppercase; color: #fff; white-space: nowrap;
  -webkit-text-stroke: 8px #000; paint-order: stroke fill; animation: xp-rise .3s cubic-bezier(.16,1,.3,1) var(--d) both; }
.xp .lb.g { color: #2BFF6B; } .xp .lb.o { color: #F5C451; } .xp .lb.r { color: #FF3B3B; }
.xp .ar { position: absolute; height: 44px; clip-path: inset(0 100% 0 0); animation: xp-draw .35s ease-out var(--d) forwards; }
.xp .ar::before { content: ""; position: absolute; left: 0; right: 30px; top: 16px; height: 12px; border-radius: 6px; background: #2BFF6B; }
.xp .ar::after { content: ""; position: absolute; right: 0; top: 0; border: 22px solid transparent; border-left: 32px solid #2BFF6B; border-right: 0; }
.xp .fig { position: absolute; width: var(--s); height: calc(var(--s) * 1.5); opacity: 0;
  animation: pop .32s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.xp .fig i { position: absolute; left: 28%; top: 0; width: 44%; height: 29%; border-radius: 50%; background: var(--c); }
.xp .fig b { position: absolute; left: 6%; top: 34%; width: 88%; height: 62%; border-radius: 45% 45% 12% 12%; background: var(--c); }
.xp .fig.hero { filter: drop-shadow(0 0 28px rgba(43,255,107,.65)); }
.xp .line { position: absolute; height: 8px; border-radius: 4px; background: rgba(255,255,255,.25); }
.xp .line.on { background: #2BFF6B; clip-path: inset(0 100% 0 0); animation: xp-draw var(--t) linear var(--d) forwards; }
.xp .tick { position: absolute; width: 34px; height: 34px; margin: -13px 0 0 -17px; border-radius: 50%; background: #1b241e;
  border: 5px solid rgba(255,255,255,.35); animation: xp-tick .25s ease-out var(--d) forwards; }
.xp .speed { position: absolute; width: 200px; height: 180px; }
.xp .speed span { position: absolute; right: 0; height: 22px; border-radius: 11px; background: #2BFF6B; clip-path: inset(0 0 0 100%);
  animation: xp-draw-l .3s ease-out var(--d) forwards; }
@keyframes xp-in { from { opacity: 0; } to { opacity: 1; } }
@keyframes xp-out { to { opacity: 0; } }
@keyframes xp-rise { from { opacity: 0; transform: translateY(24px); } to { opacity: 1; transform: none; } }
@keyframes xp-draw { to { clip-path: inset(0 0 0 0); } }
@keyframes xp-draw-l { to { clip-path: inset(0 0 0 0); } }
@keyframes xp-tick { to { background: #2BFF6B; border-color: #fff; transform: scale(1.25); } }
"""


def panel(cid: str, start: float, end: float, inner: str, track: int = 6) -> str:
    """Calque noir sur la bande vidéo (y 520 à 1320) ; barre de titre et sous-titres restent visibles."""
    o = max(end - start - .2, .1)
    return S.clip_tag("div", cid, start, end, track, f'<div class="xp" style="--o:{o:.3f}s">{inner}</div>', "layer",
                      ' data-juvon="no"')


def _it(html: str, x: int, y: int, w: int, d: float) -> str:
    return f'<div class="it" style="left:{x}px;top:{y}px;width:{w}px;--d:{d:.2f}s">{html}</div>'


def _lb(text: str, x: int, y: int, d: float, tone: str = "", size: int = 52, center: bool = True) -> str:
    shift = "transform:translateX(-50%);" if center else ""
    return (f'<div class="lb {tone}" style="left:{x}px;top:{y}px;font-size:{size}px;--d:{d:.2f}s">'
            f'<span style="display:inline-block;{shift}">{text}</span></div>')


def _arrow(x: int, y: int, w: int, d: float) -> str:
    return f'<div class="ar" style="left:{x}px;top:{y}px;width:{w}px;--d:{d:.2f}s"></div>'


def _speed(x: int, y: int, d: float) -> str:
    bars = "".join(f'<span style="top:{k * 62}px;width:{w}px;height:28px;--d:{d + k * .08:.2f}s"></span>' for k, w in enumerate((130, 200, 160)))
    return f'<div class="speed" style="left:{x}px;top:{y}px">{bars}</div>'


def flow(cid: str, start: float, end: float, steps: list) -> str:
    """Trois étapes reliées par des flèches : steps = [(icône 'bill' | 'cap' | 'speed', mot dit, ton, instant local)]."""
    xs, parts = (70, 415, 760), []
    for k, ((icon, word, tone, d), x) in enumerate(zip(steps, xs)):
        art = _speed(x + 25, 300, d) if icon == "speed" else _it(S.ICONS[icon], x, 300 if icon == "bill" else 270, 250, d)
        parts.append(art + _lb(word, x + 125, 540, d + .1, tone, 60 if len(word) < 9 else 46))
        if k < len(xs) - 1:
            parts.append(_arrow(x + 262, 352, 80, steps[k + 1][3] - .25))
    return panel(cid, start, end, "".join(parts))


def crowd(cid: str, start: float, end: float, top: tuple, hero: tuple, first: float, step: float = .1) -> str:
    """Neuf silhouettes dorées qui apparaissent une à une, puis la dixième en vert, plus grande.
    top = (texte au-dessus, instant), hero = (texte sous la dixième, instant)."""
    parts = [_lb(top[0], 540, 70, top[1], "o", 54)]
    for k in range(9):
        r, c = divmod(k, 3)
        parts.append(f'<div class="fig" style="left:{90 + c * 150}px;top:{190 + r * 175}px;--s:110px;--c:#F5C451;'
                     f'--d:{first + k * step:.2f}s"><i></i><b></b></div>')
    parts.append(f'<div class="fig hero" style="left:690px;top:260px;--s:220px;--c:#2BFF6B;--d:{hero[1]:.2f}s"><i></i><b></b></div>')
    parts.append(_lb(hero[0], 800, 610, hero[1] + .15, "g", 54))
    return panel(cid, start, end, "".join(parts))


def timeline(cid: str, start: float, end: float, top: tuple, bottom: tuple, run: tuple, ticks: int = 4) -> str:
    """Ligne du temps qui se remplit avec des jalons : top / bottom = (mot dit, instant), run = (début, durée) du remplissage."""
    x0, x1, y = 110, 970, 420
    parts = [_lb(top[0], 540, 220, top[1], "", 72), f'<div class="line" style="left:{x0}px;top:{y}px;width:{x1 - x0}px"></div>',
             f'<div class="line on" style="left:{x0}px;top:{y}px;width:{x1 - x0}px;--d:{run[0]:.2f}s;--t:{run[1]:.2f}s"></div>']
    for k in range(ticks):
        x = x0 + (x1 - x0) * (k + 1) / ticks
        parts.append(f'<div class="tick" style="left:{x:.0f}px;top:{y}px;--d:{run[0] + run[1] * (k + 1) / ticks - .05:.2f}s"></div>')
    parts.append(_lb(bottom[0], 540, 520, bottom[1], "g", 84))
    return panel(cid, start, end, "".join(parts))
