"""Scènes qui jouent des animations open source telles quelles (émojis animés Noto de Google, CC BY 4.0) à la place de mes dessins.
Même forme que `drawings_rl.SCENES` : (cid, début, fin, piste, at, every) -> (calques, images clés). Ce module s'enregistre à l'import."""
import drawings_rl as D
import lottie_rl as LT
from hybrid_rl import Z_FRONT

SLOTH_AT, SLOTH_SIZE = (540, 700), 900
LION_AT, LION_SIZE = (540, 800), 860
CROWN_AT, CROWN_SIZE = (540, 360), 380
POLE_AT, POLE_SIZE = (540, 800), 1000
BOLT_AT, BOLT_SIZE = (590, 860), 800
CARD_ART, CARD_SIZE = (160, 235), 320
HEART_ROW, HEART_SIZE = 930, 150
ANT_SIZE = 250
CLOUDS = ((400, 470, 190, 96), (610, 440, 220, 118), (780, 490, 150, 84))


def sloth(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le paresseux suspendu à sa branche, tel quel."""
    return [LT.scene_layer(cid, start, end, track, LT.box("sloth", start, *SLOTH_AT, SLOTH_SIZE))], ""


def lion(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le lion qui rugit, et la couronne qui tombe sur lui au mot « king » : la couronne joue son animation depuis ce mot."""
    king = at("king")
    crown = LT.box("crown", king, *CROWN_AT, CROWN_SIZE, loop=False)
    body = LT.box("lion", start, *LION_AT, LION_SIZE) + f'<div class="crown" style="--a:{max(king - start, 0):.3f}s">{crown}</div>'
    return [LT.scene_layer(cid, start, end, track, body)], ""


def sloth_card(cid: str, start: float, end: float, track: int) -> tuple:
    """Vignette en haut à gauche : le même paresseux, dans son cadre, pendant que John continue de parler."""
    body = f'<div class="vcard">{LT.box("sloth", start, *CARD_ART, CARD_SIZE)}</div>'
    return LT.scene_layer(cid, start, end, track, body, Z_FRONT), ""


def pole(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """La canne à pêche et le poisson qu'elle attrape, tels quels."""
    return [LT.scene_layer(cid, start, end, track, LT.box("fishing-pole", start, *POLE_AT, POLE_SIZE))], ""


def family(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un grand-parent en silhouette claire et trois petits qui arrivent un à un sur « grandchildren » ; chacun reçoit un cœur animé."""
    when = max(at("grandchildren") - start, .1)
    base = f'{D.SVG}<rect x="120" y="1156" width="840" height="8" rx="4" fill="#8E979E"/>{D.person(290, 1150 - 242 * 1.7, 1.7)}</svg>'
    kids = ""
    for k, x in enumerate((560, 720, 880)):
        arrive = when + k * .22
        kids += (f'<div class="stamp" style="--a:{arrive:.3f}s;transform-origin:{x}px 1150px">{D.SVG}{D.person(x, 1150 - 242 * .8, .8)}</svg></div>'
                 f'<div class="appear" style="--a:{arrive + .18:.3f}s">{LT.box("red-heart", start + arrive + .18, x, HEART_ROW, HEART_SIZE)}</div>')
    return [LT.scene_layer(cid, start, end, track, f'<div class="fadein">{base}</div>{kids}')], ""


def ants(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le cube de sucre dessiné, et deux vraies fourmis animées dessus, qui avancent doucement."""
    keyframes = (f"@keyframes {cid}-walk {{ from {{ transform: translateX(-70px); }} to {{ transform: translateX(70px); }} }}" + chr(10)
                 + f"@keyframes {cid}-walk2 {{ from {{ transform: translateX(60px); }} to {{ transform: translateX(-60px); }} }}" + chr(10))
    span = end - start
    first = f'<div style="position:absolute;inset:0;animation:{cid}-walk {span:.3f}s linear both">{LT.box("ant", start, 470, 560, ANT_SIZE)}</div>'
    second = f'<div style="position:absolute;inset:0;animation:{cid}-walk2 {span:.3f}s linear both">{LT.box("ant", start + .7, 650, 650, ANT_SIZE, flip=True)}</div>'
    art = f'{D.SVG}{D.cube(540, 620, 340)}</svg>'
    return [LT.scene_layer(cid, start, end, track, f'<div class="fadein">{art}</div>{first}{second}')], keyframes


def lightning(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Nuage et silhouette dessinés, et le vrai éclair animé qui tombe sur le mot « lightning », avec le flash blanc."""
    strike = at("lightning")
    cloud = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="#6B7A88"/>' for x, y, rx, ry in CLOUDS)
    person = f'{D.SVG}{cloud}<circle cx="452" cy="1198" r="15" fill="#E8EDF1"/><rect x="438" y="1216" width="28" height="50" rx="12" fill="#E8EDF1"/></svg>'
    bolt = LT.box("high-voltage", strike, *BOLT_AT, BOLT_SIZE, loop=False)
    flash = f'<i class="flash" style="--a:{max(strike - start, 0):.3f}s"></i>'
    appear = f'<div class="appear" style="--a:{max(strike - start - .02, 0):.3f}s">{bolt}</div>'
    return [LT.scene_layer(cid, start, end, track, f'<div class="fadein">{person}</div>{appear}{flash}')], ""


COIN_SIZE, MARK_SIZE = 110, 78


def coin(x: float, y: float, delay: float, start: float) -> str:
    """La pièce animée Noto, posée après `delay` secondes de scène (elle tourne en boucle)."""
    return f'<div class="appear" style="--a:{delay:.3f}s">{LT.box("coin", start + delay, x, y, COIN_SIZE)}</div>'


def mark(kind: str, row: int, when: float, start: float) -> str:
    """Coche ou croix animée Noto dans le rond de la ligne `row` de la liste."""
    name = "check-mark-button" if kind == "yes" else "cross-mark"
    return f'<div class="appear" style="--a:{max(when - start, 0):.3f}s">{LT.box(name, when, 760, D.row_y(row) + 40, MARK_SIZE, loop=False)}</div>'


def list_marks(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un oui sur la première ligne au mot « yes », un non sur la deuxième au mot « no » : coche et croix animées."""
    body = f'<div class="fadein">{D.clip_art()}{D.names_static()}</div>{mark("yes", 0, at("yes"), start)}{mark("no", 1, at("no"), start)}'
    return [LT.scene_layer(cid, start, end, track, body)], ""


def list_result(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Beaucoup de non et peu de oui, puis la liste passe en noir et blanc au mot « black » ; marques animées."""
    nos, yeses, black = at("no's"), at("yes's"), at("black")
    marks = "".join(mark("no", k, nos + i * .14, start) for i, k in enumerate(D.NO_ROWS)) + "".join(mark("yes", k, yeses + i * .18, start) for i, k in enumerate(D.YES_ROWS))
    keyframes = f"@keyframes {cid}-gray {{ from {{ filter: grayscale(0); }} to {{ filter: grayscale(1) contrast(1.15); }} }}" + chr(10)
    wrapper = f'<div style="position:absolute;inset:0;animation:{cid}-gray {D.GRAY_S}s ease-in-out {max(black - start, 0):.3f}s both">'
    return [LT.scene_layer(cid, start, end, track, f'{wrapper}<div class="fadein">{D.clip_art()}{D.names_static()}</div>{marks}</div>')], keyframes


D.coin_html = coin

D.SCENES.update({"paresseux_noto": sloth, "lion_noto": lion, "poisson_noto": pole, "famille_noto": family, "fourmis_noto": ants, "foudre_noto": lightning, "liste_marques_noto": list_marks, "liste_bilan_noto": list_result})
D.SOUND_WORDS.update({"paresseux_noto": (("detail", "sloth"),), "lion_noto": (("couronne", "king"),), "poisson_noto": (("detail", "eye"), ("mot", "water")),
                      "famille_noto": (("noeud", "grandchildren"),), "fourmis_noto": (("detail", "only"),), "foudre_noto": (("mot", "lightning"),),
                      "liste_marques_noto": (("noeud", "yes"), ("noeud", "no")), "liste_bilan_noto": (("mot", "no's"), ("noeud", "yes's"), ("detail", "black"))})
D.BIG_WORDS.update({"liste_bilan_noto": "black"})
