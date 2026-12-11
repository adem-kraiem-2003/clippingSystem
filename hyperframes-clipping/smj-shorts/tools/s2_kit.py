"""Kit Style 2 « Le Dossier » : la table sombre, les pages de papier crème, le surligneur, le badge d'employée, et AJ détouré qui se range à côté du dossier.

Tout est en HTML (le moteur de rejeu ne traite pas le SVG), les `@keyframes` sont propres à chaque instance et écrits avec leurs valeurs (pas de `var()`).
S'appuie sur le kit v7 et sur `v8_fx` sans les modifier. Voir style2_premium_storytelling/CREATIVE_DIRECTION_STYLE_2.md.
"""
from v7_kit import CSS_POP, GREY, INK, PAPER, SIGNAL, bahn_width
from v8_fx import Stage

TABLE = "#15181B"
PAGE_BAR = "#C9C3B6"
HIGHLIGHT = "#FFE45C"
Z_TABLE, Z_PAGE = 12, 13           # au-dessus du fond et du détourage « derrière », sous AJ détouré (20)
AJ_SCALE = .55
SLIDE_S = .38

S2_CSS = f"""
.pgx2 {{ position: absolute; background: {PAPER}; border-radius: 4px; box-shadow: 0 12px 30px rgba(0,0,0,.35); }}
.pbar {{ position: absolute; height: 14px; background: {PAGE_BAR}; border-radius: 2px; }}
.tab2 {{ position: absolute; width: 270px; height: 50px; background: #D9D4C8; border-radius: 6px 6px 0 0; }}
.hlx {{ position: absolute; background: {HIGHLIGHT}; opacity: .85; transform-origin: 0 50%; transform: scaleX(0); }}
@keyframes hlx-in {{ from {{ transform: scaleX(0); }} to {{ transform: scaleX(1); }} }}
@keyframes bar-off {{ to {{ opacity: 0; }} }}
"""


def table_cell(stage: Stage, begin: float, end: float, cid: str, colour: str = TABLE) -> None:
    """La table : un aplat qui masque la vidéo de base pendant une scène « Dossier » (au-dessus d'elle, sous AJ détouré)."""
    stage.layer(cid, begin, end, f'<div style="position:absolute;left:0;top:0;width:1080px;height:1920px;background:{colour}"></div>', z=Z_TABLE)


def page_box(stage: Stage, x: float, y: float, w: float, h: float, inner: str, appear: float, gone: float, rot_to: float = 0.0, rot_from: float = -2.5,
             side: str = "bottom", exit_side: str = None) -> str:
    """Une page de papier qui glisse du bas (380 ms) et ressort par le bas ; `inner` est positionné relativement à la page ; `appear` < 0 : déjà posée."""
    n = stage.uid()
    exit_s = .3
    enter_y = 1500 if side == "bottom" else -1700
    exit_y = 1500 if (exit_side or side) == "bottom" else -1700
    stage.css += (f"@keyframes pi{n}{{from{{transform:translateY({enter_y}px) rotate({rot_from:.1f}deg)}}to{{transform:translateY(0) rotate({rot_to:.1f}deg)}}}}\n"
                  f"@keyframes po{n}{{from{{transform:translateY(0) rotate({rot_to:.1f}deg)}}to{{transform:translateY({exit_y}px) rotate({rot_to + 2:.1f}deg)}}}}\n")
    first = (f"pi{n} {SLIDE_S}s cubic-bezier(.23,1,.32,1) {appear:.3f}s both" if appear >= 0 else "")
    anims = ",".join(a for a in (first, f"po{n} {exit_s}s cubic-bezier(.55,0,1,.45) {gone:.3f}s forwards") if a)
    start_state = f"transform:rotate({rot_to:.1f}deg);" if appear < 0 else ""
    return (f'<div class="pgx2" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;{start_state}animation:{anims}">{inner}</div>')


def bars_block(count: int, left: float, top: float, widths: list, gap: float = 30.0, fade_at: list = None) -> str:
    """Barres grises de texte factice (aucun mot, aucun en-tête) ; `fade_at` : instant où chacune s'efface (relatif au calque)."""
    out = ""
    for i in range(count):
        extra = f"animation:bar-off .12s linear {fade_at[i]:.3f}s forwards;" if fade_at else ""
        out += f'<div class="pbar" style="left:{left:.1f}px;top:{top + i * gap:.1f}px;width:{widths[i % len(widths)]:.1f}px;{extra}"></div>'
    return out


def highlight(x: float, y: float, w: float, h: float, appear: float) -> str:
    """Surligneur : un aplat jaune tracé de gauche à droite en 4 marches (cadence de 12 images par seconde)."""
    return f'<div class="hlx" style="left:{x:.1f}px;top:{y:.1f}px;width:{w:.1f}px;height:{h:.1f}px;animation:hlx-in .28s steps(4,end) {appear:.3f}s forwards"></div>'


def tab_cell(label_html: str, x: float, y: float, appear: float) -> str:
    """Un onglet qui dépasse de la page (le texte vient d'un `typed`, posé dans la page)."""
    return f'<div class="tab2" style="left:{x:.1f}px;top:{y:.1f}px;opacity:0;animation:tk-in .2s ease {appear:.3f}s forwards"></div>{label_html}'


def aj_window(stage: Stage, window_id: int, start: float, end: float, shrink_at: float, back_at: float, scale: float = AJ_SCALE, origin: str = "100% 100%") -> None:
    """AJ détouré : plein cadre (identique à la vidéo de base), il se range en bas à droite (échelle 0,55) à `shrink_at`, et revient à `back_at`.
    Les temps sont absolus ; la fenêtre est celle du moteur (`windows.json`)."""
    span = end - start
    p_in = max((shrink_at - start) / span * 100, 0)
    p_in2 = max(p_in + SLIDE_S / span * 100, 0.001)
    p_out = min(max((back_at - start) / span * 100, p_in2 + .01), 99.0)
    start_scale = scale if shrink_at <= start else 1.0
    stage.css += (f"#person{window_id}{{transform-origin:{origin};animation:aj{window_id} {span:.3f}s linear both}}\n"
                  f"@keyframes aj{window_id}{{0%{{transform:scale({start_scale});animation-timing-function:cubic-bezier(.23,1,.32,1)}}"
                  f"{p_in:.3f}%{{transform:scale({start_scale});animation-timing-function:cubic-bezier(.23,1,.32,1)}}"
                  f"{p_in2:.3f}%{{transform:scale({scale});animation-timing-function:cubic-bezier(.55,0,1,.45)}}"
                  f"{p_out:.3f}%{{transform:scale({scale});animation-timing-function:cubic-bezier(.55,0,1,.45)}}"
                  f"{min(p_out + .3 / span * 100, 100):.3f}%{{transform:scale(1)}}100%{{transform:scale(1)}}}}\n")


def badge_cell(stage: Stage, x: float, top: float, appear: float, gone: float, extra: str = "") -> str:
    """Badge d'employée dessiné (repli de l'archive A1) : cordon, carte crème, photo grise (tête et épaules au trait), mot EMPLOYEE ajouté à part.
    Il descend en se balançant (−8° → 0°, 600 ms) et sort par la droite à `gone`. Aucun nom, aucun logo."""
    n = stage.uid()
    stage.css += (f"@keyframes bi{n}{{0%{{transform:translateY(-900px) rotate(-8deg)}}55%{{transform:translateY(0) rotate(-8deg)}}"
                  f"80%{{transform:translateY(0) rotate(3deg)}}100%{{transform:translateY(0) rotate(0deg)}}}}\n"
                  f"@keyframes bo{n}{{from{{transform:translate(0,0) rotate(0deg)}}to{{transform:translate(1300px,60px) rotate(14deg)}}}}\n")
    w, h = 420.0, 600.0
    photo = (f'<div style="position:absolute;left:60px;top:90px;width:300px;height:300px;background:#D3CDBF;border-radius:6px;overflow:hidden">'
             f'<div style="position:absolute;left:105px;top:50px;width:90px;height:100px;border-radius:50%;background:#A59F92"></div>'
             f'<div style="position:absolute;left:50px;top:170px;width:200px;height:200px;border-radius:50%;background:#A59F92"></div></div>')
    bars = ''.join(f'<div class="pbar" style="left:60px;top:{430 + i * 34}px;width:{[260, 200, 300][i]}px"></div>' for i in range(3))
    cord = f'<div style="position:absolute;left:{w / 2 - 4:.0f}px;top:-900px;width:8px;height:900px;background:#2A2E33"></div><div style="position:absolute;left:{w / 2 - 40:.0f}px;top:-14px;width:80px;height:18px;background:#2A2E33;border-radius:6px"></div>'
    return (f'<div class="pgx2" style="left:{x:.1f}px;top:{top:.1f}px;width:{w}px;height:{h}px;border-radius:24px;transform-origin:50% 0;'
            f'animation:bi{n} .6s cubic-bezier(.23,1,.32,1) {appear:.3f}s both,bo{n} .35s cubic-bezier(.55,0,1,.45) {gone:.3f}s forwards">{cord}{photo}{bars}{extra}</div>')


def width_of(text: str, fs: float) -> float:
    return bahn_width(text, fs)
