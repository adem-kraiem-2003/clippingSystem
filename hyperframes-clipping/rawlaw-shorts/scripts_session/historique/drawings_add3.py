DRAW_CSS += """
.runner { position: absolute; width: 34px; height: 64px; }
.runner::before { content: ""; position: absolute; left: 6px; top: 0; width: 22px; height: 22px; border-radius: 50%; background: #111; }
.runner::after { content: ""; position: absolute; left: 0; top: 24px; width: 34px; height: 40px; border-radius: 14px 14px 6px 6px; background: #111; }
.under { position: absolute; width: 420px; text-align: center; font: italic 700 54px/1.1 "Serif"; color: #fff; text-shadow: 0 4px 16px rgba(0,0,0,.7);
  animation: rise-in .25s ease-out var(--a) both; }
.block { position: absolute; border-radius: 18px; box-shadow: 0 8px 22px rgba(0,0,0,.45); animation: weight-in .3s cubic-bezier(.3,1.5,.5,1) var(--a) both; }
"""
FISH_X = 746
WATER_TOP = 1040
RUNNERS, RUNNER_S, RUNNER_STEP_S = 8, 1.3, .08
ROW_PEAK = (540, 560)
INGOT = "M 250 880 L 350 600 L 730 600 L 830 880 Z"
YOUTH_STEPS = (5, 4, 4, -3)
# ---- PART B ----


def pct(start: float, span: float, moment: float) -> str:
    return f"{min(max((moment - start) / span * 100, 0), 100):.2f}%"


def scale_frames(cid: str, start: float, span: float, steps: list) -> str:
    """Images clés de la balance. `steps` : [(instant, angle)] ; un angle négatif fait descendre la gauche."""
    reach = BEAM_HALF * math.pi / 180

    def frames(name: str, transform) -> str:
        body = " ".join(f"{pct(start, span, moment)} {{ transform: {transform(angle)}; }}" for moment, angle in steps)
        return (f"@keyframes {cid}-{name} {{ 0% {{ transform: {transform(0)}; }} {body} 100% {{ transform: {transform(steps[-1][1])}; }} }}" + chr(10))

    return (frames("beam", lambda a: f"rotate({a}deg)") + frames("left", lambda a: f"translateY({round(-a * reach)}px)")
            + frames("right", lambda a: f"translateY({round(a * reach)}px)"))


def scale_frame(cid: str, span: float) -> str:
    """Socle, pivot et fléau de la balance ; le fléau suit les images clés `<cid>-beam`."""
    px, py = BEAM_PIVOT
    base = (f'{SVG}<rect x="{px - 17}" y="{py}" width="34" height="560" rx="12" fill="#D9CFBC"/>'
            f'<path d="M {px - 150} 1200 L {px + 150} 1200 L {px + 110} 1160 L {px - 110} 1160 Z" fill="#D9CFBC"/></svg>')
    beam = (f'<div style="position:absolute;inset:0;transform-origin:{px}px {py}px;animation:{cid}-beam {span:.3f}s ease-in-out both">{SVG}'
            f'<rect x="{px - BEAM_HALF - 20}" y="{py - 13}" width="{BEAM_HALF * 2 + 40}" height="26" rx="13" fill="#EFE8DA"/></svg></div>'
            f'{SVG}<circle cx="{px}" cy="{py}" r="28" fill="{GOLD}" stroke="#111" stroke-width="7"/></svg>')
    return f'<div class="fadein">{base}</div>{beam}'


def scale_pan(cid: str, side: str, cx: float, span: float, inner: str) -> str:
    """Un plateau suspendu à son bout de fléau, avec ce qu'il porte."""
    top = BEAM_PIVOT[1]
    cord = f'<path d="M {cx} {top} L {cx - 110} {top + PAN_DROP} M {cx} {top} L {cx + 110} {top + PAN_DROP}" stroke="#D9CFBC" stroke-width="6"/>'
    dish = f'<path d="M {cx - 130} {top + PAN_DROP} h 260 a 130 60 0 0 1 -260 0 z" fill="#EFE8DA" stroke="#111" stroke-width="6"/>'
    return f'<div class="pan" style="animation:{cid}-{side} {span:.3f}s ease-in-out both">{SVG}{cord}{dish}</svg>{inner}</div>'


def balance(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Le risque pèse à gauche et la balance penche, puis la chance arrive à droite et la remet à niveau."""
    span, px = end - start, BEAM_PIVOT[0]
    risk, luck = max(at("risks"), start + .05), max(at("luck"), start + .1)
    keyframes = scale_frames(cid, start, span, [(risk, 0), (risk + .4, -BEAM_TILT), (luck, -BEAM_TILT), (luck + .4, 0)])
    top = BEAM_PIVOT[1] + PAN_DROP - 118
    left = f'<div class="weight" style="left:{px - BEAM_HALF:.0f}px;top:{top}px;background:#E5392F;color:#fff;--a:{risk - start:.3f}s">risk</div>'
    right = f'<div class="weight" style="left:{px + BEAM_HALF:.0f}px;top:{top}px;background:{GOLD};color:#111;--a:{luck - start:.3f}s">luck</div>'
    body = scale_frame(cid, span) + scale_pan(cid, "left", px - BEAM_HALF, span, left) + scale_pan(cid, "right", px + BEAM_HALF, span, right)
    return [layer(cid, start, end, track, Z_DRAWING, body)], keyframes


def scale_youth(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """La jeunesse, l'innovation et l'énergie s'empilent à droite : la balance penche de leur côté, l'ancienneté à gauche ne la rattrape pas."""
    span, px = end - start, BEAM_PIVOT[0]
    right_words = [(word, label, color) for word, label, color in (("youth", "youth", GOLD), ("innovation", "innovation", "#EFE8DA"), ("energy", "energy", CYAN))]
    old = max(at("seniority"), start + .2)
    angle, steps, moments = 0, [], []
    for (word, _label, _color), gain in zip(right_words, YOUTH_STEPS):
        moment = max(at(word), start + .05)
        steps += [(moment, angle), (moment + .35, angle + gain)]
        angle += gain
        moments.append(moment)
    steps += [(old, angle), (old + .35, angle + YOUTH_STEPS[3])]
    keyframes = scale_frames(cid, start, span, steps)
    cx_right, cx_left = px + BEAM_HALF, px - BEAM_HALF
    top = BEAM_PIVOT[1] + PAN_DROP
    right = "".join(f'<div class="block" style="left:{cx_right - 98 + k * 98}px;top:{top - 82}px;width:86px;height:80px;background:{color};--a:{moment - start:.3f}s"></div>'
                    f'<div class="under" style="left:{cx_right - 210}px;top:{top + 110 + k * 62}px;--a:{moment - start:.3f}s">{label}</div>'
                    for k, ((_word, label, color), moment) in enumerate(zip(right_words, moments)))
    left = (f'<div class="block" style="left:{cx_left - 43}px;top:{top - 82}px;width:86px;height:80px;background:#E5392F;--a:{old - start:.3f}s"></div>'
            f'<div class="under" style="left:{cx_left - 210}px;top:{top + 110}px;--a:{old - start:.3f}s">seniority</div>')
    body = scale_frame(cid, span) + scale_pan(cid, "left", cx_left, span, left) + scale_pan(cid, "right", cx_right, span, right)
    return [layer(cid, start, end, track, Z_DRAWING, body)], keyframes


def fish_scene(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un poisson vexé au bout d'une ligne : l'œil grossit sur « eye », il plonge dans l'eau sur « back »."""
    span = end - start
    eye, back, water = at("eye"), at("back"), at("water")
    keyframes = (f"@keyframes {cid}-dip {{ 0% {{ transform: translateY(0); }} {pct(start, span, back)} {{ transform: translateY(0); }} "
                 f"{pct(start, span, back + .7)} {{ transform: translateY(430px); }} 100% {{ transform: translateY(430px); }} }}" + chr(10)
                 + f"@keyframes {cid}-eye {{ 0% {{ transform: scale(1); }} {pct(start, span, eye)} {{ transform: scale(1); }} "
                 f"{pct(start, span, eye + .25)} {{ transform: scale(1.6); }} 100% {{ transform: scale(1.6); }} }}" + chr(10))
    line = (f'<path d="M {FISH_X} -200 L {FISH_X} 800 v 36 a 22 22 0 0 1 -44 0" fill="none" stroke="#D9CFBC" stroke-width="6" stroke-linecap="round"/>')
    body = ('<path d="M 340 760 L 190 630 Q 230 760 190 890 Z" fill="#2F6FB5" stroke="#111" stroke-width="7" stroke-linejoin="round"/>'
            '<ellipse cx="530" cy="760" rx="220" ry="135" fill="#2F6FB5" stroke="#111" stroke-width="7"/><ellipse cx="540" cy="830" rx="170" ry="52" fill="#8FC1E8"/>'
            '<path d="M 470 640 Q 540 560 620 636 Z" fill="#245A94" stroke="#111" stroke-width="7" stroke-linejoin="round"/>'
            '<path d="M 738 768 Q 782 790 740 814" fill="none" stroke="#111" stroke-width="8" stroke-linecap="round"/>')
    eye_svg = '<circle cx="650" cy="722" r="46" fill="#fff" stroke="#111" stroke-width="6"/><circle cx="662" cy="726" r="20" fill="#111"/>'
    fish = (f'<div style="position:absolute;inset:0;animation:{cid}-dip {span:.3f}s ease-in both">{SVG}{line}{body}</svg>'
            f'<div style="position:absolute;inset:0;transform-origin:650px 722px;animation:{cid}-eye {span:.3f}s ease-out both">{SVG}{eye_svg}</svg></div></div>')
    sea = (f'<div class="appear" style="--a:{max(back - start - .1, 0):.3f}s">{SVG}<path d="M 0 {WATER_TOP} Q 90 {WATER_TOP - 40} 180 {WATER_TOP} T 360 {WATER_TOP} T 540 {WATER_TOP} '
           f'T 720 {WATER_TOP} T 900 {WATER_TOP} T 1080 {WATER_TOP} V 1400 H 0 Z" fill="#2F6FB5" opacity=".6"/></svg></div>')
    ripples = "".join(f'<i class="ripple" style="left:540px;top:{WATER_TOP}px;--a:{max(water - start + k * .16, 0):.3f}s"></i>' for k in range(3))
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{fish}</div>{sea}{ripples}')], keyframes


def person(x: float, y: float, s: float) -> str:
    """Silhouette sans visage : une tête et un buste arrondi, `y` est le centre de la tête."""
    return (f'<circle cx="{x}" cy="{y}" r="{40 * s:.0f}" fill="#111"/>'
            f'<rect x="{x - 56 * s:.0f}" y="{y + 52 * s:.0f}" width="{112 * s:.0f}" height="{190 * s:.0f}" rx="{44 * s:.0f}" fill="#111"/>')


def family(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un grand-parent en silhouette et trois petits qui arrivent un à un sur « grandchildren », chacun avec son cœur doré."""
    when = max(at("grandchildren") - start, .1)
    heart = ('M 0 28 C -46 -4 -34 -40 -12 -40 C -4 -40 0 -34 0 -30 C 0 -34 4 -40 12 -40 C 34 -40 46 -4 0 28 Z')
    base = f'{SVG}<rect x="120" y="1156" width="840" height="8" rx="4" fill="#D9CFBC"/>{person(290, 1150 - 242 * 1.7, 1.7)}</svg>'
    kids = ""
    for k, x in enumerate((560, 720, 880)):
        at_s = when + k * .22
        kids += (f'<div class="stamp" style="--a:{at_s:.3f}s;transform-origin:{x}px 1150px">{SVG}{person(x, 1150 - 242 * .8, .8)}</svg></div>'
                 f'<div class="stamp" style="--a:{at_s + .18:.3f}s;transform-origin:{x}px 930px">{SVG}<g transform="translate({x} 930)"><path d="{heart}" fill="{GOLD}" stroke="#111" stroke-width="5"/></g></svg></div>')
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{base}</div>{kids}')], ""


def gold_rush(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Une montagne au sommet doré et des silhouettes qui y courent toutes à la fois, au mot « also »."""
    begin = max(at("also") - start, .05)
    peak_x, peak_y = ROW_PEAK
    mountain = (f'{SVG}<path d="M 60 1190 L {peak_x} 520 L 1020 1190 Z" fill="{NAVY}" stroke="#111" stroke-width="8" stroke-linejoin="round"/>'
                f'<path d="M 420 690 L {peak_x} 520 L 660 690 L 600 650 L {peak_x} 700 L 480 650 Z" fill="{GOLD}"/></svg>')
    glow = f'<div class="stamp" style="--a:{max(at("gold") - start, 0):.3f}s;transform-origin:{peak_x}px {peak_y}px">{SVG}<circle cx="{peak_x}" cy="{peak_y}" r="170" fill="{GOLD}" opacity=".32"/></svg></div>'
    runners, keyframes = "", ""
    for k in range(RUNNERS):
        x0, y0 = 150 + k * 112, 1190
        dx, dy = peak_x + (k - RUNNERS / 2) * 18 - x0, 650 + (k % 3) * 24 - y0
        name = f"{cid}-r{k}"
        keyframes += f"@keyframes {name} {{ from {{ transform: translate(0, 0); }} to {{ transform: translate({dx:.0f}px, {dy:.0f}px); }} }}" + chr(10)
        runners += f'<i class="runner" style="left:{x0}px;top:{y0}px;animation:{name} {RUNNER_S}s cubic-bezier(.4,.1,.3,1) {begin + k * RUNNER_STEP_S:.3f}s both"></i>'
    return [layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{mountain}</div>{glow}{runners}')], keyframes


def wood_ingot(cid: str, start: float, end: float, track: int, at, every) -> tuple:
    """Un lingot en bois : la peinture jaune le recouvre au mot « painted », et les éclats laissent voir le bois dessous."""
    paint = max(at("painted") - start, .05)
    grain = "".join(f'<path d="M {262 + k * 8} {640 + k * 36} Q 540 {600 + k * 40} {820 - k * 8} {650 + k * 34}" fill="none" stroke="#8A5F32" stroke-width="5" opacity=".7"/>' for k in range(6))
    wood = f'{SVG}<path d="{INGOT}" fill="#B98A52" stroke="#111" stroke-width="8" stroke-linejoin="round"/>{grain}</svg>'
    yellow = f'{SVG}<path d="{INGOT}" fill="{GOLD}" stroke="#111" stroke-width="8" stroke-linejoin="round"/></svg>'
    chips = f'{SVG}<path d="M 258 868 l 40 -16 l 14 28 z M 760 612 l 52 8 l -20 30 z M 520 880 l 36 -14 l 22 14 z" fill="#B98A52"/></svg>'
    keyframes = f"@keyframes {cid}-brush {{ from {{ transform: translateX(180px); }} to {{ transform: translateX(760px); }} }}" + chr(10)
    brush = ('<svg width="140" height="260" viewBox="0 0 140 260"><rect x="55" y="0" width="30" height="150" rx="12" fill="#4A3526"/><rect x="48" y="150" width="44" height="40" fill="#C9C0AD"/>'
             f'<path d="M 40 190 h 60 l -6 60 h -48 z" fill="{GOLD}" stroke="#111" stroke-width="4"/></svg>')
    layers_html = (f'<div class="fadein">{wood}</div><div class="sweep" style="--a:{paint:.3f}s;--d:.8s">{yellow}</div>'
                   f'<div class="appear" style="--a:{paint + .85:.3f}s">{chips}</div>'
                   f'<div class="appear" style="--a:{paint:.3f}s;top:350px;animation:{cid}-brush .8s ease-out {paint:.3f}s both, fade-in .1s linear {paint:.3f}s both;inset:auto;left:0">{brush}</div>')
    return [layer(cid, start, end, track, Z_DRAWING, layers_html)], keyframes


SCENES.update({"balance": balance, "balance_jeunesse": scale_youth, "poisson": fish_scene, "famille": family, "ruee_or": gold_rush, "lingot_bois": wood_ingot})
SOUND_WORDS.update({"balance_jeunesse": (("noeud", "youth"), ("noeud", "innovation"), ("noeud", "energy"), ("mot", "seniority")), "poisson": (("detail", "eye"), ("mot", "water")),
                    "famille": (("noeud", "grandchildren"),), "ruee_or": (("mot", "gold"), ("detail", "also")), "lingot_bois": (("mot", "painted"),)})
BIG_WORDS.update({"balance_jeunesse": "seniority", "poisson": "back", "famille": "grandchildren", "ruee_or": "gold", "lingot_bois": "painted"})
