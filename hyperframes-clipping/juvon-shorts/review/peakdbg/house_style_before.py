"""Style maison de la page Juvon : le style « Pop » du premier projet clipper, regroupé en un seul endroit.

Tout montage (motivation, Cancún pro, nouveaux clips) importe ce module au lieu de recopier du CSS :
  - sous-titres : ceux de shorts.py (Segoe UI Black en capitales, contour noir, mot dit en vert, boîtes vert / rouge / doré) ;
  - barre de titre + barre de progression verte au-dessus de l'image (la bande vidéo commence à y = 520) ;
  - textes à l'écran en capitales à contour (blanc, vert = gain, rouge = perte) et chiffres en serif doré ;
  - accroche en deux lignes les premières secondes, noir et blanc + grain pour le passé ou la négativité.
Couleurs : vert #2BFF6B = gain, rouge #FF3B3B = perte, or #F5C451 = chiffres. Polices : Black, UI, Impact, Serif (assets/fonts)."""
import shorts as S

GREEN, RED, GOLD, CREAM = "#2BFF6B", "#FF3B3B", "#F5C451", "#F3ECD9"

HOUSE_CSS = r"""
.cam video { filter: contrast(1.08) saturate(1.06); }
/* sous-titres : ceux de shorts.py (BASE_CSS), la barre de titre et la progression sont visibles au-dessus de la bande */
#topbar { display: flex; top: 452px; }
#progress { display: block; top: 514px; }
.cap { line-height: 1.12; }
.cap .w { margin: 0 20px; }
.cap .w b { font: 900 86px "Black"; letter-spacing: 0; -webkit-text-stroke: 11px #000; paint-order: stroke fill;
  text-shadow: 0 7px 0 rgba(0,0,0,.55); }
.cap .w.red i { background: #FF3B3B; }
@keyframes word-on { 0% { color: #2BFF6B; transform: scale(1.12); } 25%, 99.9% { color: #2BFF6B; transform: scale(1); }
  100% { color: #fff; transform: scale(1); } }
/* mots à l'écran (S.ktype) : w = blanc, r = vert (gain), L = rouge (perte), R = chiffre ou mot fort en serif doré */
.kt.w, .kt.r, .kt.L { font: 900 calc(var(--fs) * .72)/1 "Black"; letter-spacing: 0; text-transform: uppercase;
  -webkit-text-stroke: 9px #000; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(0,0,0,.5); }
.kt.r { color: #2BFF6B; }
.kt.L { color: #FF3B3B; }
.kt.R { font: 700 italic var(--fs)/.9 "Serif"; letter-spacing: -.02em; text-transform: none; color: #F5C451;
  -webkit-text-stroke: 6px rgba(0,0,0,.55); paint-order: stroke fill; text-shadow: 0 10px 30px rgba(0,0,0,.6); }
/* les composants des 16 styles (pro.py) : capitales Black sans interlettrage serré */
.hw .txt, .ck .lb, .ck .hd, .cg .ct, .cg .val, .ob .core, .ui .main, .cv .cl span, .pc .ch { letter-spacing: 0; }
.arcwrap text { font: 900 var(--fs, 170px) "Black"; fill: #2BFF6B; stroke: #000; stroke-width: 9px; paint-order: stroke fill; letter-spacing: 0; }
.bw { position: absolute; inset: 0; -webkit-backdrop-filter: grayscale(1) contrast(1.15) brightness(.92);
  backdrop-filter: grayscale(1) contrast(1.15) brightness(.92); animation: fade-in .25s ease-out both; }
.grain { position: absolute; inset: 0; width: 100%; height: 100%; opacity: .14; animation: grain .24s steps(3) 0s 200; }
@keyframes grain { 0% { transform: translate(0,0); } 33% { transform: translate(-6px,4px); } 66% { transform: translate(5px,-3px); } }
.kb .zoom.out { animation-name: kb-out; }
@keyframes kb-out { from { transform: scale(1.14); } to { transform: scale(1.03); } }
.hook { position: absolute; left: 50px; right: 40px; }
.hook span { display: block; animation: pop .22s cubic-bezier(.34,1.56,.64,1) var(--d) both, kt-out .25s ease-in var(--o) forwards; }
.hook .a { font: 900 58px/1.05 "Black"; text-transform: uppercase; color: #fff; -webkit-text-stroke: 8px #000; paint-order: stroke fill; }
.hook .b { font: 900 74px/1.05 "Black"; text-transform: uppercase; color: #2BFF6B; -webkit-text-stroke: 9px #000;
  paint-order: stroke fill; margin-top: 6px; }
"""


def canvas_layer(cid: str, start: float, end: float, inner: str, track: int = 6) -> str:
    """Calque plein cadre (au-dessus de la bande vidéo, sous-titres compris dans le repère)."""
    return S.clip_tag("div", cid, start, end, track, inner, "layer")


def hook(a: str, b: str, start: float, end: float, y: int = 170, fa: int = 58, fb: int = 74) -> str:
    """Accroche en deux lignes (blanc puis vert) les premières secondes ; la seconde passe à la ligne si elle est longue."""
    o = end - start - .25
    return canvas_layer("hook", start, end,
                        f'<div class="hook" style="top:{y}px"><span class="a" style="--d:.05s;--o:{o:.2f}s;font-size:{fa}px">{a}</span>'
                        f'<span class="b" style="--d:.2s;--o:{o:.2f}s;font-size:{fb}px">{b}</span></div>')


def kt(cid: str, a: float, b: float, items: list) -> str:
    """Mots à l'écran plein cadre ; items : (texte, style, x, y, corps, instant monté absolu), sortie 0,22 s avant la fin."""
    rel = [(t, k, x, y, fs, d - a, b - a - .22) for t, k, x, y, fs, d in items]
    return canvas_layer(cid, a, b, S.ktype(rel))


def bw(cid: str, start: float, end: float) -> str:
    """Noir et blanc + grain sur tout ce qui est dessous (talking head ou B-roll) : passé, négativité, souvenir."""
    return S.layer(cid, start, end, '<div class="bw"></div><img class="grain" src="assets/img/grain.png" alt="">')


def tag(duration: float, handle: str = "@dwnengine") -> str:
    """Petite étiquette de coin avec le compte de Juvon, pendant tout le clip."""
    return canvas_layer("tag", 0, duration, S.micro([handle], 56, 110, 0.0))
