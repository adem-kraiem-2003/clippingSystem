"""Schémas explicatifs animés pour les clips de podcast : pendant une explication, la vidéo se réduit en carte (build_opb.py)
et ces schémas s'animent au-dessus, au rythme des mots dits. Tout est en éléments HTML animés en CSS (les animations de SVG
sont ignorées au rendu) ; les instants `d` sont locaux au calque. Les textes affichés sont des mots prononcés.
Zone utile : x 40-1040, y 280-680 (sous la barre de titre, au-dessus de la carte vidéo). CSS : GX_CSS."""
import house_style
import shorts as S
import motion_kit as K

TOP, HEIGHT = 280, 400

GX_CSS = r"""
.gx { position: absolute; left: 40px; right: 40px; top: 280px; height: 400px;
  animation: gx-in .3s ease-out both, gx-out .25s ease-in var(--o) forwards; }
@keyframes gx-in { from { opacity: 0; transform: translateY(24px); } to { opacity: 1; transform: none; } }
@keyframes gx-out { to { opacity: 0; } }
@keyframes gx-rise { from { opacity: 0; transform: translateY(26px); } to { opacity: 1; transform: none; } }
@keyframes gx-draw-x { to { transform: scaleX(1); } }
@keyframes gx-draw-y { to { transform: scaleY(1); } }
.gx .col { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 18px; }
.gx .row { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 16px; }
.gx .t { font: 900 var(--fs, 58px)/1.05 "Black"; text-transform: uppercase; text-align: center; color: #fff;
  -webkit-text-stroke: 8px #000; paint-order: stroke fill; opacity: 0; animation: gx-rise .35s cubic-bezier(.16,1,.3,1) var(--d) both; }
.gx .t.g { color: #2BFF6B; } .gx .t.r { color: #FF3B3B; } .gx .t.o { color: #F5C451; }
.gx .t.n { font: 700 italic var(--fs, 90px)/.95 "Serif"; color: #F5C451; -webkit-text-stroke: 5px rgba(0,0,0,.6); text-transform: none; }
.gx .chip { padding: 14px 24px; border-radius: 999px; font: 900 var(--fs, 42px)/1 "Black"; text-transform: uppercase; color: #fff;
  background: #121714; border: 5px solid var(--c, #FF3B3B); box-shadow: 0 10px 26px rgba(0,0,0,.55); opacity: 0;
  animation: pop .32s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.gx .op { font: 900 54px/1 "Black"; color: #fff; -webkit-text-stroke: 7px #000; paint-order: stroke fill; opacity: 0;
  animation: pop .25s ease-out var(--d) both; }
/* grille de 100 points : tous dorés, puis seuls les k premiers restent (verts) */
.gx .dots { display: grid; grid-template-columns: repeat(10, 26px); gap: 10px; }
.gx .dot { width: 26px; height: 26px; border-radius: 50%; background: #F5C451; opacity: 0;
  animation: pop .2s ease-out var(--d) both, gx-dim .35s ease-out var(--h) forwards; }
.gx .dot.k { animation: pop .2s ease-out var(--d) both, gx-keep .35s cubic-bezier(.34,1.56,.64,1) var(--h) forwards; }
@keyframes gx-dim { to { background: rgba(255,255,255,.14); } }
@keyframes gx-keep { to { background: #2BFF6B; transform: scale(1.4); box-shadow: 0 0 20px #2BFF6B; } }
/* étapes verticales reliées par des flèches qui se dessinent */
.gx .node { padding: 14px 30px; border-radius: 20px; background: #121714; border: 5px solid var(--c, #2BFF6B);
  font: 900 46px/1 "Black"; text-transform: uppercase; color: #fff; opacity: 0;
  animation: pop .3s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.gx .node.off { animation: pop .3s cubic-bezier(.34,1.56,.64,1) var(--d) both, gx-off .35s ease-out var(--k) forwards; }
@keyframes gx-off { to { opacity: .35; border-color: #FF3B3B; color: #9a9a9a; } }
.gx .down { width: 12px; height: 34px; border-radius: 6px; background: #2BFF6B; transform-origin: 50% 0; transform: scaleY(0);
  animation: gx-draw-y .25s ease-out var(--d) forwards; }
/* étiquettes de prix */
.gx .gx-tag { padding: 20px 30px 16px; border-radius: 26px; background: linear-gradient(160deg, #f8f4ec, #e9dfcc); text-align: center;
  box-shadow: 0 14px 34px rgba(0,0,0,.5); opacity: 0; animation: pop .32s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.gx .gx-tag b { display: block; font: 900 34px/1 "Black"; letter-spacing: .06em; text-transform: uppercase; color: #131313; }
.gx .gx-tag i { display: block; margin-top: 8px; font: 700 italic 74px/1 "Serif"; color: #1d6b3a; font-style: italic; }
/* barres dépense / gain */
.gx .bars { display: flex; flex-direction: column; gap: 14px; width: 940px; }
.gx .lab { font: 900 34px/1 "Black"; text-transform: uppercase; color: #fff; -webkit-text-stroke: 6px #000; paint-order: stroke fill;
  opacity: 0; animation: gx-rise .3s ease-out var(--d) both; }
.gx .bar { height: 30px; width: var(--w); border-radius: 15px; background: var(--c); transform-origin: 0 50%; transform: scaleX(0);
  box-shadow: 0 0 18px var(--c); animation: gx-draw-x .55s cubic-bezier(.16,1,.3,1) var(--d) forwards; }
/* grille de téléphones (ferme de bots) */
.gx .phones { display: grid; grid-template-columns: repeat(8, 70px); gap: 16px; }
.gx .phone { width: 70px; height: 124px; border-radius: 14px; background: #0d0f0e; border: 4px solid #3a3f3c; position: relative;
  opacity: 0; animation: pop .22s ease-out var(--d) both; }
.gx .phone::after { content: ""; position: absolute; inset: 8px 6px 14px; border-radius: 6px; background: linear-gradient(180deg, #2BFF6B, #128a3c);
  box-shadow: 0 0 14px rgba(43,255,107,.6); }
/* tampon */
.gx .gx-stamp { padding: 10px 34px; border: 9px solid #FF3B3B; border-radius: 18px; font: 900 110px/1 "Black"; color: #FF3B3B;
  text-transform: uppercase; transform: rotate(-6deg); opacity: 0; animation: gx-slam .35s cubic-bezier(.2,1.4,.4,1) var(--d) both;
  background: rgba(0,0,0,.35); }
@keyframes gx-slam { from { opacity: 0; transform: rotate(-6deg) scale(2.2); } to { opacity: 1; transform: rotate(-6deg) scale(1); } }
/* liste barrée : chaque ligne apparaît, puis une croix rouge et un trait */
.gx .cross { display: flex; align-items: center; gap: 22px; font: 900 56px/1 "Black"; text-transform: uppercase; color: #fff;
  -webkit-text-stroke: 7px #000; paint-order: stroke fill; opacity: 0; animation: gx-rise .3s ease-out var(--d) both; }
.gx .cross .x { position: relative; width: 58px; height: 58px; border-radius: 14px; border: 6px solid #fff; flex: none; }
.gx .cross .x::before, .gx .cross .x::after { content: ""; position: absolute; left: 4px; right: 4px; top: 20px; height: 8px;
  border-radius: 4px; background: #FF3B3B; transform: rotate(45deg) scaleX(0); animation: gx-x .2s ease-out var(--m) forwards; }
.gx .cross .x::after { transform: rotate(-45deg) scaleX(0); animation-name: gx-x2; }
@keyframes gx-x { to { transform: rotate(45deg) scaleX(1); } }
@keyframes gx-x2 { to { transform: rotate(-45deg) scaleX(1); } }
.gx .cross s { position: relative; text-decoration: none; }
.gx .cross s::after { content: ""; position: absolute; left: -6px; right: -6px; top: 46%; height: 8px; border-radius: 4px;
  background: #FF3B3B; transform-origin: 0 50%; transform: scaleX(0); animation: gx-draw-x .25s ease-out var(--m) forwards; }
"""


def panel(cid: str, start: float, end: float, inner: str, lead: float = .25) -> str:
    """Calque du schéma ; il commence à disparaître `lead` s avant la fin (le temps que la carte vidéo revienne)."""
    return house_style.canvas_layer(cid, start, end, f'<div class="gx" style="--o:{max(end - start - lead, .1):.3f}s">{inner}</div>')


def title(text: str, d: float, tone: str = "", fs: int = 58) -> str:
    return f'<div class="t {tone}" style="--d:{d:.3f}s;--fs:{fs}px">{text}</div>'


def big(text: str, d: float, fs: int = 120, scramble: bool = True) -> str:
    inner = K.scramble_html(text, d) if scramble else text
    return f'<div class="t n" style="--d:{d:.3f}s;--fs:{fs}px">{inner}</div>'


def chips(items: list, fs: int = 50) -> str:
    """items : (texte, instant, couleur de bord) ou (\"+\", instant) pour un opérateur."""
    parts = []
    for item in items:
        if len(item) == 2:
            parts.append(f'<span class="op" style="--d:{item[1]:.3f}s">{item[0]}</span>')
        else:
            text, d, color = item
            parts.append(f'<span class="chip" style="--d:{d:.3f}s;--c:{color};--fs:{fs}px">{text}</span>')
    return f'<div class="row">{"".join(parts)}</div>'


def dots(keep: int, d: float, h: float, step: float = .006) -> str:
    """100 points apparus en vague à partir de d ; à h, seuls les `keep` premiers restent, en vert."""
    cells = "".join(f'<i class="dot{" k" if i < keep else ""}" style="--d:{d + i * step:.3f}s;--h:{h:.3f}s"></i>' for i in range(100))
    return f'<div class="dots">{cells}</div>'


def steps(nodes: list, after: str = "", inline: bool = False) -> str:
    """Étapes verticales : (texte, instant, couleur, instant où elle s'éteint ou None) ; flèche dessinée avant chaque étape ;
    `after` = un élément de plus sous les étapes (ex. un titre) ; inline = dans le flux (à côté d'une illustration)."""
    parts = []
    for i, (text, d, color, off) in enumerate(nodes):
        if i:
            parts.append(f'<i class="down" style="--d:{max(d - .2, 0):.3f}s"></i>')
        cls = "node off" if off is not None else "node"
        k = f";--k:{off:.3f}s" if off is not None else ""
        parts.append(f'<div class="{cls}" style="--d:{d:.3f}s;--c:{color}{k}">{text}</div>')
    return f'<div class="{"stack" if inline else "col"}" style="gap:8px">{"".join(parts)}{after}</div>'


def tags(items: list) -> str:
    """Étiquettes de prix : (libellé, prix, instant) ou (\"+\", instant)."""
    parts = []
    for item in items:
        if len(item) == 2:
            parts.append(f'<span class="op" style="--d:{item[1]:.3f}s">{item[0]}</span>')
        else:
            label, price, d = item
            parts.append(f'<div class="gx-tag" style="--d:{d:.3f}s"><b>{label}</b><i>{price}</i></div>')
    return f'<div class="row" style="gap:26px">{"".join(parts)}</div>'


def bars(rows: list) -> str:
    """Barres : (libellé, largeur en px, couleur, instant)."""
    parts = "".join(f'<div class="lab" style="--d:{d:.3f}s">{label}</div>'
                    f'<i class="bar" style="--w:{w}px;--c:{c};--d:{d + .1:.3f}s"></i>' for label, w, c, d in rows)
    return f'<div class="bars">{parts}</div>'


def phones(n: int, d: float, step: float = .05) -> str:
    return '<div class="phones">' + "".join(f'<i class="phone" style="--d:{d + i * step:.3f}s"></i>' for i in range(n)) + "</div>"


def stamp(text: str, d: float) -> str:
    return f'<div class="gx-stamp" style="--d:{d:.3f}s">{text}</div>'


def crosses(items: list) -> str:
    """Lignes barrées : (texte, instant d'apparition, instant de la croix)."""
    return "".join(f'<div class="cross" style="--d:{d:.3f}s;--m:{m:.3f}s"><i class="x"></i><s>{text}</s></div>' for text, d, m in items)


def column(*parts: str, gap: int = 18) -> str:
    return f'<div class="col" style="gap:{gap}px">{"".join(parts)}</div>'


def side(left: str, right: str, gap: int = 70) -> str:
    """Deux colonnes côte à côte (ex. grille de points à gauche, chiffres à droite)."""
    return (f'<div class="col" style="flex-direction:row;gap:{gap}px">{left}'
            f'<div style="display:flex;flex-direction:column;align-items:center;gap:6px">{right}</div></div>')


# ---------------------------------------------------------------------------------------------- version premium (MasterClass)
# Une seule couleur d'accent (rouge), blancs et gris, cartes sombres en verre ; animations plus douces.
ACCENT = "#FF4655"
GX_PREMIUM_CSS = r"""
/* le schéma n'apparaît qu'une fois la carte vidéo presque en place (0,5 s) et s'efface avant qu'elle ne se rouvre */
.gx { animation: gx-in .45s cubic-bezier(.22,1,.36,1) .5s both, gx-out .35s cubic-bezier(.4,0,1,1) var(--o) forwards; }
@keyframes gx-in { from { opacity: 0; transform: translateY(18px) scale(.98); } to { opacity: 1; transform: none; } }
.gx .t { font: 800 var(--fs, 54px)/1.08 "UI"; letter-spacing: .01em; -webkit-text-stroke: 0;
  text-shadow: 0 3px 0 rgba(0,0,0,.4), 0 10px 28px rgba(0,0,0,.6); animation-duration: .5s; }
.gx .t.g, .gx .t.o { color: #fff; } .gx .t.r { color: #FF4655; }
.gx .t.n { font: 700 italic var(--fs, 90px)/.95 "Serif"; color: #fff; -webkit-text-stroke: 0; text-shadow: 0 10px 30px rgba(0,0,0,.6); }
.gx .chip { font: 800 var(--fs, 46px)/1 "UI"; padding: 16px 26px 16px 22px; border-radius: 16px; background: rgba(22,22,26,.78);
  border: 2px solid rgba(255,255,255,.16); border-left: 7px solid var(--c, #FF4655); box-shadow: 0 14px 34px rgba(0,0,0,.5); }
.gx .op { font: 800 52px/1 "UI"; -webkit-text-stroke: 0; color: rgba(255,255,255,.8); }
.gx .dot { background: #f2f2f2; }
@keyframes gx-dim { to { background: rgba(255,255,255,.12); } }
@keyframes gx-keep { to { background: #FF4655; transform: scale(1.4); box-shadow: 0 0 22px rgba(255,70,85,.9); } }
.gx .node { font: 800 46px/1 "UI"; border-radius: 16px; background: rgba(22,22,26,.8); border: 2px solid rgba(255,255,255,.16);
  border-left: 7px solid var(--c, #fff); }
@keyframes gx-off { to { opacity: .4; border-left-color: #FF4655; color: #8a8a8a; } }
.gx .down { background: rgba(255,255,255,.75); }
.gx .gx-tag i { color: #b3122b; }
.gx .gx-stamp { margin: 18px 0 12px; }
.gx .lab { font: 800 38px/1 "UI"; -webkit-text-stroke: 0; text-shadow: 0 3px 14px rgba(0,0,0,.7); }
.gx .cross { font: 800 54px/1 "UI"; -webkit-text-stroke: 0; text-shadow: 0 3px 14px rgba(0,0,0,.7); }
.gx .stack { display: flex; flex-direction: column; align-items: center; gap: 8px; }
.gx .ico { width: var(--s); height: var(--s); opacity: 0; filter: drop-shadow(0 12px 26px rgba(0,0,0,.55));
  animation: gx-ico .6s cubic-bezier(.22,1,.36,1) var(--d) both; }
.gx .ico svg { width: 100%; height: 100%; }
@keyframes gx-ico { from { opacity: 0; transform: translateY(22px) rotate(-6deg) scale(.85); } to { opacity: 1; transform: none; } }
/* cartouche de nom et carte de fin */
.nt { position: absolute; left: 56px; top: 1110px; padding: 12px 24px 12px 22px; background: rgba(12,12,14,.8);
  border-left: 7px solid #FF4655; border-radius: 6px 16px 16px 6px; box-shadow: 0 12px 30px rgba(0,0,0,.45); opacity: 0;
  animation: nt-in .55s cubic-bezier(.22,1,.36,1) var(--d) both, nt-out .4s ease-in var(--o) forwards; }
.nt b { display: block; font: 800 40px/1.1 "UI"; color: #fff; letter-spacing: .02em; }
.nt i { display: block; margin-top: 4px; font: 700 23px/1.2 "UI"; font-style: normal; color: #FF4655; letter-spacing: .14em;
  text-transform: uppercase; }
@keyframes nt-in { from { opacity: 0; transform: translateX(-46px); } to { opacity: 1; transform: none; } }
@keyframes nt-out { to { opacity: 0; transform: translateX(-24px); } }
.endc { position: absolute; left: 0; right: 0; top: 1470px; text-align: center; opacity: 0;
  animation: gx-in .55s cubic-bezier(.22,1,.36,1) var(--d) both; }
.endc span { display: inline-block; padding: 16px 30px; border-radius: 999px; background: rgba(12,12,14,.82);
  border: 2px solid rgba(255,255,255,.16); font: 800 32px/1 "UI"; color: #fff; letter-spacing: .06em; text-transform: uppercase; }
.endc em { font-style: normal; color: #FF4655; }
"""

# Illustrations dessinées ici (pas d'image d'une autre source : le brief n'accepte que le contenu officiel).
ICONS = {
    "bill": ('<svg viewBox="0 0 200 110"><rect x="4" y="4" width="192" height="102" rx="12" fill="#f2efe6" stroke="#1a1a1a" '
             'stroke-width="6"/><rect x="18" y="18" width="164" height="74" rx="8" fill="none" stroke="#b9b39f" stroke-width="4"/>'
             '<circle cx="100" cy="55" r="30" fill="#FF4655"/><text x="100" y="68" text-anchor="middle" font-family="Georgia" '
             'font-weight="700" font-size="38" fill="#fff">$</text><text x="30" y="42" font-family="Georgia" font-weight="700" '
             'font-size="20" fill="#1a1a1a">100</text><text x="146" y="92" font-family="Georgia" font-weight="700" font-size="20" '
             'fill="#1a1a1a">100</text></svg>'),
    "contract": ('<svg viewBox="0 0 160 200"><path d="M10 6h104l36 36v152H10z" fill="#f2efe6" stroke="#1a1a1a" stroke-width="6" '
                 'stroke-linejoin="round"/><path d="M114 6v36h36" fill="#ddd6c4" stroke="#1a1a1a" stroke-width="6" stroke-linejoin="round"/>'
                 '<rect x="28" y="30" width="70" height="10" rx="5" fill="#1a1a1a"/><rect x="28" y="62" width="104" height="7" rx="3.5" '
                 'fill="#9a937f"/><rect x="28" y="80" width="104" height="7" rx="3.5" fill="#9a937f"/><rect x="28" y="98" width="84" '
                 'height="7" rx="3.5" fill="#9a937f"/><rect x="28" y="116" width="104" height="7" rx="3.5" fill="#9a937f"/>'
                 '<path d="M30 168c14-18 22 10 34-6s16-4 26 2" fill="none" stroke="#FF4655" stroke-width="6" stroke-linecap="round"/>'
                 '<rect x="28" y="176" width="104" height="4" rx="2" fill="#1a1a1a"/></svg>'),
    "disc": ('<svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="94" fill="#1c1c20" stroke="#e8e8e8" stroke-width="5"/>'
             '<circle cx="100" cy="100" r="78" fill="none" stroke="#3a3a42" stroke-width="3"/><circle cx="100" cy="100" r="62" '
             'fill="none" stroke="#3a3a42" stroke-width="3"/><path d="M40 70a70 70 0 0 1 50-44" fill="none" stroke="rgba(255,255,255,.35)" '
             'stroke-width="6" stroke-linecap="round"/><circle cx="100" cy="100" r="38" fill="#FF4655"/><circle cx="100" cy="100" '
             'r="11" fill="#0d0d0f"/><text x="100" y="86" text-anchor="middle" font-family="Segoe UI" font-weight="900" font-size="13" '
             'fill="#fff" letter-spacing="2">MIXTAPE</text></svg>'),
    "mic": ('<svg viewBox="0 0 160 220"><rect x="48" y="8" width="64" height="112" rx="32" fill="#2a2a30" stroke="#e8e8e8" '
            'stroke-width="5"/><path d="M58 40h44M58 60h44M58 80h44" stroke="#55555f" stroke-width="5" stroke-linecap="round"/>'
            '<path d="M24 90a56 56 0 0 0 112 0" fill="none" stroke="#e8e8e8" stroke-width="8" stroke-linecap="round"/>'
            '<path d="M80 146v40M44 200h72" stroke="#e8e8e8" stroke-width="8" stroke-linecap="round"/>'
            '<circle cx="80" cy="64" r="10" fill="#FF4655"/></svg>'),
}


def icon(kind: str, d: float, size: int = 140) -> str:
    return f'<div class="ico" style="--d:{d:.3f}s;--s:{size}px">{ICONS[kind]}</div>'


def stack(*parts: str, gap: int = 8) -> str:
    """Colonne dans le flux (à placer dans side ou column), contrairement à column qui remplit la zone."""
    return f'<div class="stack" style="gap:{gap}px">{"".join(parts)}</div>'


def name_tag(cid: str, start: float, end: float, name: str, role: str) -> str:
    inner = f'<div class="nt" style="--d:0s;--o:{max(end - start - .4, .1):.3f}s"><b>{name}</b><i>{role}</i></div>'
    return house_style.canvas_layer(cid, start, end, inner)


def end_card(cid: str, start: float, end: float, html: str) -> str:
    return house_style.canvas_layer(cid, start, end, f'<div class="endc" style="--d:0s"><span>{html}</span></div>')


# ---------------------------------------------------------------------------------------------- ajouts du 31 oct. (opb_02, opb_04)
GX_PREMIUM_CSS += r"""
.gx .chk { display: flex; align-items: center; gap: 22px; font: 800 54px/1 "UI"; color: #fff; opacity: 0;
  text-shadow: 0 3px 14px rgba(0,0,0,.7); animation: gx-rise .3s ease-out var(--d) both; }
.gx .chk .bx { position: relative; display: block; width: 58px; height: 58px; border-radius: 14px; flex: none;
  border: 4px solid rgba(255,255,255,.7); animation: gx-box .25s ease-out var(--m) forwards; }
.gx .chk .tk { position: absolute; display: block; left: 17px; top: 3px; width: 15px; height: 32px; border: solid #fff;
  border-width: 0 7px 7px 0; transform: rotate(45deg) scale(0); transform-origin: 50% 80%;
  animation: gx-tick .28s cubic-bezier(.34,1.56,.64,1) var(--m) forwards; }
@keyframes gx-box { to { background: #FF4655; border-color: #FF4655; } }
@keyframes gx-tick { to { transform: rotate(45deg) scale(1); } }
"""

ICONS["arcade"] = ('<svg viewBox="0 0 140 200"><path d="M30 8h80l18 40v142H12V48z" fill="#1c1c20" stroke="#e8e8e8" stroke-width="5" '
                   'stroke-linejoin="round"/><rect x="30" y="52" width="80" height="58" rx="6" fill="#0b0b0d" stroke="#55555f" '
                   'stroke-width="3"/><path d="M52 70h6v6h-6zM82 70h6v6h-6zM58 76h24v6H58zM52 82h36v12H52zM46 88h6v12h-6zM88 88h6v12h-6z'
                   'M58 94h6v6h-6zM76 94h6v6h-6z" fill="#FF4655"/><rect x="22" y="118" width="96" height="14" rx="4" fill="#2a2a30"/>'
                   '<circle cx="50" cy="125" r="6" fill="#FF4655"/><circle cx="84" cy="125" r="5" fill="#e8e8e8"/>'
                   '<circle cx="100" cy="125" r="5" fill="#e8e8e8"/><rect x="40" y="150" width="60" height="22" rx="4" fill="#0b0b0d" '
                   'stroke="#55555f" stroke-width="3"/></svg>')
ICONS["headphones"] = ('<svg viewBox="0 0 160 150"><path d="M26 92a54 54 0 0 1 108 0" fill="none" stroke="#e8e8e8" stroke-width="10" '
                       'stroke-linecap="round"/><rect x="10" y="84" width="38" height="58" rx="16" fill="#2a2a30" stroke="#e8e8e8" '
                       'stroke-width="5"/><rect x="112" y="84" width="38" height="58" rx="16" fill="#2a2a30" stroke="#e8e8e8" '
                       'stroke-width="5"/><rect x="20" y="96" width="18" height="34" rx="8" fill="#FF4655"/>'
                       '<rect x="122" y="96" width="18" height="34" rx="8" fill="#FF4655"/></svg>')


def checks(items: list) -> str:
    """Liste à cocher : (texte, instant d'apparition, instant de la coche) ; la case se remplit en rouge et le crochet se dessine."""
    return "".join(f'<div class="chk" style="--d:{d:.3f}s;--m:{m:.3f}s"><i class="bx"><i class="tk"></i></i><span>{text}</span></div>'
                   for text, d, m in items)


GX_PREMIUM_CSS += r"""
/* scènes successives dans une même carte : la première s'efface (--h) quand la suivante apparaît (--d) */
.gx .scene { position: absolute; inset: 0; display: flex; flex-direction: column; align-items: center; justify-content: center;
  opacity: 0; animation: gx-scene-in .4s ease-out var(--d) both, gx-scene-out .3s ease-in var(--h, 999s) forwards; }
@keyframes gx-scene-in { from { opacity: 0; transform: translateY(14px); } to { opacity: 1; transform: none; } }
@keyframes gx-scene-out { to { opacity: 0; transform: translateY(-10px); } }
"""


def scene(inner: str, d: float, h: float = None, gap: int = 18) -> str:
    """Une scène de la carte : visible de d à h (jusqu'à la fin si h est None)."""
    hide = f";--h:{h:.3f}s" if h is not None else ""
    return f'<div class="scene" style="gap:{gap}px;--d:{d:.3f}s{hide}">{inner}</div>'


# ---------------------------------------------------------------------------------------------- signe de la page (31 oct.)
GX_PREMIUM_CSS += r"""
/* signe : le nom de l'émission sur trois lignes dans NOTRE typographie (capitales noires + italique à empattements), trait rouge
   tracé à la main, et « CLIPS » pour qu'on ne le prenne pas pour le logo officiel ; posé au-dessus de la barre de titre */
.sign { position: absolute; left: 46px; top: 56px; padding: 11px 17px 11px 15px; border-radius: 14px; background: rgba(12,12,14,.84);
  border: 2px solid rgba(255,255,255,.2); box-shadow: 0 12px 30px rgba(0,0,0,.5); transform: rotate(-3deg); transform-origin: 0 100%;
  opacity: 0; animation: sg-in .7s cubic-bezier(.22,1,.36,1) var(--d) both; }
.sign b { display: block; font: 900 25px/.98 "Black"; letter-spacing: .03em; text-transform: uppercase; color: #fff; }
.sign em { display: block; margin: 1px 0 1px 12px; font: 700 italic 33px/.95 "Serif"; text-transform: uppercase; color: #fff; }
.sign svg { display: block; width: 154px; height: 12px; margin-top: 3px; overflow: visible;
  clip-path: inset(-10px 100% -10px -10px); animation: sg-draw .55s ease-out calc(var(--d) + .5s) forwards; }
.sign svg path { fill: none; stroke: #FF4655; stroke-width: 5; stroke-linecap: round; }
.sign small { display: block; margin-top: 5px; font: 800 12px/1 "UI"; letter-spacing: .44em; color: #FF4655; }
@keyframes sg-in { from { opacity: 0; transform: rotate(-9deg) translateY(-14px) scale(.9); } to { opacity: 1; transform: rotate(-3deg); } }
@keyframes sg-draw { to { clip-path: inset(-10px -10px -10px -10px); } }
"""


def sign(cid: str, start: float, end: float, d: float = .35) -> str:
    """Calque du signe sur toute la durée du clip ; piste 8 (aucun autre calque dessus), il n'en déplace aucun."""
    inner = (f'<div class="sign" style="--d:{d:.2f}s"><b>Other</b><em>People\'s</em><b>Business</b>'
             '<svg viewBox="0 0 154 12"><path d="M3 8C30 2 60 11 92 6S142 4 151 7"/></svg><small>CLIPS</small></div>')
    return S.clip_tag("div", cid, start, end, 8, inner, "layer")


# ---------------------------------------------------------------------------------------------- classement (31 oct.)
GX_PREMIUM_CSS += r"""
/* classement : une ligne numérotée par choix, qui entre au moment où il est dit */
.gx .rk { display: flex; align-items: center; gap: 24px; width: 840px; padding: 14px 28px 14px 18px; border-radius: 18px;
  background: rgba(22,22,26,.82); border: 2px solid rgba(255,255,255,.16); border-left: 8px solid var(--c, #fff);
  box-shadow: 0 14px 34px rgba(0,0,0,.5); opacity: 0; animation: pop .35s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.gx .rk b { flex: none; min-width: 96px; text-align: center; font: 900 62px/1 "Black"; color: var(--c, #fff); }
.gx .rk span { display: block; font: 800 46px/1.05 "UI"; color: #fff; }
.gx .rk em { display: block; margin-top: 5px; font: 700 22px/1.1 "UI"; font-style: normal; letter-spacing: .14em;
  text-transform: uppercase; color: rgba(255,255,255,.62); }
"""


def ranking(rows: list) -> str:
    """Classement : (rang, titre, légende, instant, couleur) ; une ligne par choix."""
    return "".join(f'<div class="rk" style="--d:{d:.3f}s;--c:{c}"><b>{rank}</b><div><span>{text}</span><em>{caption}</em></div></div>'
                   for rank, text, caption, d, c in rows) + '<i data-hold="1.4" hidden></i>'
