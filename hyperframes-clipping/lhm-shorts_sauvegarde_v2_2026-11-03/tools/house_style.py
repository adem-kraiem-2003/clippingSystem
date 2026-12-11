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
#topbar { display: flex; top: 446px; height: 66px; font: 900 50px "Black"; color: #fff; letter-spacing: 0;
  -webkit-text-stroke: 7px #000; paint-order: stroke fill; text-shadow: 0 4px 0 rgba(0,0,0,.5); }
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


BAR_ZONE_TOP, BAR_ZONE_BOTTOM = 446, 522   # la barre de titre est à y = 452 et la progression à y = 514 : l'encre ne doit pas y toucher
BAR_GAP = 10
INK_MIN_TOP = 140    # sous l'étiquette @dwnengine
INK_STROKE = 5       # moitié du contour noir qui dépasse des lettres
MIN_FIT_SCALE = .8


def ink_ratios(text: str, kind: str) -> tuple:
    """(haut, bas) de l'encre en fraction du corps `fs` de S.ktype, mesurés sur des rendus : capitales Black (corps 0,72 fs,
    interligne 1) ; serif italique (corps fs, interligne 0,9), plus bas quand un chiffre ou une lettre descend (5, 7, 9, g, y...)."""
    if kind == "R":
        return .10, (.97 if any(c in "gjpqy,;579" for c in text.lower()) else .82)
    return .154, .658


def ink_span(text: str, kind: str, top: float, fs: float) -> tuple:
    """Hauteur occupée par les lettres, contour compris, d'un mot placé à `top` avec le corps `fs`."""
    a, b = ink_ratios(text, kind)
    return top + a * fs - INK_STROKE, top + b * fs + INK_STROKE


def fit_above_bar(items: list) -> list:
    """Laisse libre la barre de titre : les mots dont l'encre commence avant la fin de sa zone remontent en bloc quand ils la toucheraient,
    puis rétrécissent si l'étiquette en haut les arrête ; en dessous de MIN_FIT_SCALE le bloc est à refaire à la main (ValueError).
    Les mots posés sur la bande vidéo (encre sous la zone de la barre) ne bougent pas."""
    group = [i for i, (t, k, _x, y, fs, *_r) in enumerate(items) if ink_span(t, k, y, fs)[0] < BAR_ZONE_BOTTOM]
    spans = [ink_span(items[i][0], items[i][1], items[i][3], items[i][4]) for i in group]
    limit = BAR_ZONE_TOP - BAR_GAP
    if not group or max(s[1] for s in spans) <= limit:
        return items
    top, bottom = min(s[0] for s in spans), max(s[1] for s in spans)
    shift = min(bottom - limit, max(top - INK_MIN_TOP, 0))
    top, bottom = top - shift, bottom - shift
    scale = 1.0 if bottom <= limit else (limit - top) / (bottom - top)
    if scale < MIN_FIT_SCALE:
        raise ValueError(f"mots trop hauts pour tenir au-dessus de la barre de titre (réduction à {scale:.2f}) : "
                         + ", ".join(items[i][0] for i in group))
    fitted = list(items)
    for i in group:
        text, kind, x, y, fs, *rest = items[i]
        a, _b = ink_ratios(text, kind)
        ink_top = (y - shift) + a * fs - INK_STROKE
        new_fs = fs * scale
        new_top = top + (ink_top - top) * scale - a * new_fs + INK_STROKE
        fitted[i] = (text, kind, x, round(new_top), round(new_fs), *rest)
    return fitted


def kt(cid: str, a: float, b: float, items: list) -> str:
    """Mots à l'écran plein cadre ; items : (texte, style, x, y, corps, instant monté absolu), sortie 0,22 s avant la fin.
    Les mots du haut sont placés par fit_above_bar pour ne pas toucher la barre de titre."""
    rel = [(t, k, x, y, fs, d - a, b - a - .22) for t, k, x, y, fs, d in fit_above_bar(items)]
    return canvas_layer(cid, a, b, S.ktype(rel))


def bw(cid: str, start: float, end: float) -> str:
    """Noir et blanc + grain sur tout ce qui est dessous (talking head ou B-roll) : passé, négativité, souvenir."""
    return S.layer(cid, start, end, '<div class="bw"></div><img class="grain" src="assets/img/grain.png" alt="">')


def tag(duration: float, handle: str = "@dwnengine") -> str:
    """Petite étiquette de coin avec le compte de Juvon, pendant tout le clip."""
    return canvas_layer("tag", 0, duration, S.micro([handle], 56, 110, 0.0))


# barre de titre lisible (demande de l'utilisateur, 30 oct.) : corps ajusté à la longueur du texte pour tenir sur une ligne
BAR_MAX_PX, BAR_WIDTH_PX, BAR_BOX_PX, BAR_BOTTOM = 66, 1000, 74, 512
BAR_CHAR_EM = .53    # largeur moyenne d'un caractère en Black, en em


def topbar_css(text: str) -> str:
    """Corps de la barre de titre : jusqu'à BAR_MAX_PX, réduit pour que le texte tienne dans BAR_WIDTH_PX."""
    if not text:
        return ""
    px = int(min(BAR_MAX_PX, BAR_WIDTH_PX / (BAR_CHAR_EM * len(text))))
    return f"\n#topbar {{ font-size: {px}px; top: {BAR_BOTTOM - BAR_BOX_PX}px; height: {BAR_BOX_PX}px; }}\n"
