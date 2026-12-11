"""Version 2 du style mixte : transition diagonale fluide, lisibilité, son par événement, chemin lumineux, vignette, mot or."""
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")


def patch(path: Path, pairs: list) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {path.name} : {old[:80]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch(ROOT / "tools/hybrid_rl.py", [
    ('''LEAD_DOT_S = .3
''', '''LEAD_DOT_S = .3
WIPE_S = .42
EDGE_TRAVEL = (-324, 1404)                 # centre du trait, du coin bas gauche au coin haut droit
VIGNETTE_TOP = 640
'''),
    ('''.stk .caps {{ font: 700 42px/1.26 "UI"; text-transform: uppercase; letter-spacing: .02em; }}
''', '''.stk .caps {{ font: 700 46px/1.26 "UI"; text-transform: uppercase; letter-spacing: .02em; }}
.stk.real {{ isolation: isolate; }}
.stk.real::before {{ content: ""; position: absolute; z-index: -1; left: -60px; right: -60px; top: -54px; bottom: -54px; animation: fade-in .16s ease-out both;
  background: radial-gradient(ellipse 58% 60% at 50% 50%, rgba(8,10,12,.66), rgba(8,10,12,.4) 56%, transparent 100%); }}
.arcw {{ font-size: 62px; }}
.hud b {{ font: 700 44px/1 "UI"; color: #fff; padding: 9px 16px; border-radius: 13px; background: rgba(14,18,22,.74); border: 1.5px solid rgba(255,255,255,.26); text-shadow: none; }}
.scene {{ position: absolute; inset: 0; animation: wipe-in {WIPE_S}s cubic-bezier(.65,0,.2,1) both, wipe-out {WIPE_S}s cubic-bezier(.65,0,.2,1) var(--out) forwards; }}
.scene.stay {{ animation: wipe-in {WIPE_S}s cubic-bezier(.65,0,.2,1) both; }}
.scene .paperbg, .scene .ribbed {{ animation: none; }}
.person.sil.scene {{ animation: wipe-in {WIPE_S}s cubic-bezier(.65,0,.2,1) both, wipe-out {WIPE_S}s cubic-bezier(.65,0,.2,1) var(--out) forwards; }}
@keyframes wipe-in {{ from {{ clip-path: polygon(-60% 0, 0% 0, -60% 100%, -60% 100%); }} to {{ clip-path: polygon(-60% 0, 160% 0, 100% 100%, -60% 100%); }} }}
@keyframes wipe-out {{ from {{ clip-path: polygon(0% 0, 160% 0, 100% 100%, -60% 100%); }} to {{ clip-path: polygon(160% 0, 160% 0, 100% 100%, 100% 100%); }} }}
.edge {{ position: absolute; left: 0; top: -12%; width: 9px; height: 124%; background: linear-gradient(180deg, transparent, #fff 18%, #fff 82%, transparent);
  box-shadow: 0 0 34px 13px rgba(139,230,255,.7), 0 0 90px 30px rgba(255,255,255,.28); animation: edge-go {WIPE_S}s cubic-bezier(.65,0,.2,1) both; }}
@keyframes edge-go {{ from {{ transform: translateX({EDGE_TRAVEL[0]}px) rotate(18.65deg); }} to {{ transform: translateX({EDGE_TRAVEL[1]}px) rotate(18.65deg); }} }}
.chm.or b {{ background: linear-gradient(180deg, #fff4cc 8%, #f8cf55 34%, #96660f 52%, #ffe391 60%, #c48e20 90%); -webkit-background-clip: text; background-clip: text; }}
.draw-back {{ position: absolute; inset: 0; animation: draw-back var(--d) cubic-bezier(.3,.6,.3,1) var(--a) both; }}
@keyframes draw-back {{ from {{ clip-path: inset(0 0 0 100%); }} to {{ clip-path: inset(0 0 0 0); }} }}
.vcard {{ position: absolute; left: 56px; top: {VIGNETTE_TOP}px; width: 320px; height: 470px; border-radius: 30px; overflow: hidden; background: #EFE8DA;
  border: 2px solid rgba(255,255,255,.75); box-shadow: 0 18px 46px rgba(0,0,0,.5); transform: rotate(-3deg); animation: rise-in .24s ease-out both; }}
.vcard .trunk {{ position: absolute; left: 134px; top: -10px; width: 52px; height: 500px; background: #4A3526; border-radius: 14px; }}
.vcard .climber {{ position: absolute; left: 10px; top: 0; width: 300px; }}
.person.fillgreen {{ filter: brightness(0) invert(52%) sepia(64%) saturate(520%) hue-rotate(96deg) brightness(.92); transform-origin: 100% 100%; transform: scale(.72);
  animation: fill-up var(--d) ease-out var(--a) both; }}
@keyframes fill-up {{ from {{ clip-path: inset(100% 0 0 0); }} to {{ clip-path: inset(0 0 0 0); }} }}
'''),
    ('''  font: 700 36px/1 "UI"; color: #fff; background: rgba(18,22,26,.62);''', '''  font: 700 42px/1 "UI"; color: #fff; background: rgba(18,22,26,.7);'''),
    ('''def chrome_word(cid: str, word: str, start: float, end: float, track: int, z: int, head) -> str:
''', '''def in_scene(block: str, span: float, stay: bool) -> str:
    """Enveloppe un calque dans le balayage diagonal : tous les calques d'une scène entrent et sortent ensemble."""
    out = max(span - WIPE_S, .2)
    if block.startswith("<video"):
        return block.replace('class="clip person', 'class="scene clip person').replace('style="z-index', f'style="--out:{out:.3f}s;z-index')
    head, body = block.split(">", 1)
    return f'{head}><div class="scene{" stay" if stay else ""}" style="--out:{out:.3f}s">{body[:-len("</div>")]}</div></div>'


def wipe_edge(cid: str, at: float, track: int) -> str:
    """Le trait de lumière qui porte le balayage, au-dessus de la scène et sous le texte."""
    return layer(cid, max(at, 0), at + WIPE_S + .02, track, Z_FRONT + 5, '<i class="edge"></i>')


def twist(cid: str, start: float, end: float, track: int, head: dict, arrive_at: float) -> list:
    """Le chemin lumineux passe derrière la tête, revient devant lui, et se pose sur lui au mot « here »."""
    x, y = head["x"], head["y"]
    back = f"M -40 {y + 420:.0f} C {x - 520:.0f} {y + 120:.0f}, {x - 430:.0f} {y - 430:.0f}, {x:.0f} {y - 470:.0f} S {x + 470:.0f} {y - 260:.0f}, {x + 400:.0f} {y + 40:.0f}"
    front = f"M {x + 400:.0f} {y + 40:.0f} C {x + 340:.0f} {y + 330:.0f}, {x - 300:.0f} {y + 200:.0f}, {x - 380:.0f} {y + 420:.0f} S {x - 120:.0f} {y + 640:.0f}, {x - 10:.0f} {y + 560:.0f}"
    total = max(arrive_at - start, .6)
    half = total / 2

    def line(path: str) -> str:
        return (f'<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0"><path d="{path}" fill="none" stroke="{CYAN}" '
                'stroke-width="7" stroke-dasharray="18 14" stroke-linecap="round"/></svg>')

    rear = (f'<div class="pathbox"><div class="draw" style="--d:{half:.3f}s">{line(back)}</div></div>'
            f'<i class="traveller" style="offset-path:path(\\'{back}\\');--a:0s;--d:{half:.3f}s;animation:tip var(--d) linear var(--a) both"></i>')
    near = (f'<div class="pathbox"><div class="draw-back" style="--a:{half:.3f}s;--d:{half:.3f}s">{line(front)}</div></div>'
            f'<i class="traveller" style="offset-path:path(\\'{front}\\');--a:{half:.3f}s;--d:{half:.3f}s;animation:tip var(--d) linear var(--a) both"></i>'
            f'<i class="node" style="left:{x - 10:.0f}px;top:{y + 560:.0f}px;--a:{total:.3f}s"></i>')
    return [layer(f"{cid}b", start, end, track, Z_DRAWING, rear), layer(f"{cid}f", start, end, track + 1, Z_FRONT, near)]


def sloth_card(cid: str, start: float, end: float, track: int, down_at: float, up_at: float) -> tuple:
    """Vignette papier dans un cadre : le paresseux descend de l'arbre quand John le dit, puis remonte."""
    span = end - start
    down, up = max(down_at - start, .05) / span * 100, max(up_at - start, .1) / span * 100
    settle = min(down + 1.6 / span * 100, up - .1)
    climb = min(up + 1.2 / span * 100, 100)
    keyframes = (f"@keyframes {cid}-climb {{ 0% {{ transform: translateY(-30px); }} {down:.2f}% {{ transform: translateY(-30px); }} {settle:.2f}% {{ transform: translateY(170px); }} "
                 f"{up:.2f}% {{ transform: translateY(170px); }} {climb:.2f}% {{ transform: translateY(-30px); }} 100% {{ transform: translateY(-30px); }} }}\\n")
    art = sloth_art().replace('width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0"', 'viewBox="120 300 840 860" width="300" height="307"')
    body = (f'<div class="vcard"><i class="trunk"></i><div class="climber" style="animation:{cid}-climb {span:.3f}s ease-in-out both">{art}</div></div>')
    return layer(cid, start, end, track, Z_FRONT, body), keyframes


def chrome_word(cid: str, word: str, start: float, end: float, track: int, z: int, head, tint: str = "") -> str:
'''),
    ('''    body = (f'<div class="chm" style="left:{left}px;''', '''    body = (f'<div class="chm {tint}" style="left:{left}px;'''),
    ('''def sloth(cid: str, start: float, end: float, track: int) -> str:
    fur, face, dark = "#8A6B4F", "#E9D9BF", "#3A2A1E"
    leaves =''', '''def sloth_art() -> str:
    fur, face, dark = "#8A6B4F", "#E9D9BF", "#3A2A1E"
    return ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
            f'<path d="M 408 392 C 372 520, 392 640, 440 720" stroke="{fur}" stroke-width="92" fill="none" stroke-linecap="round"/>'
            f'<path d="M 668 344 C 706 500, 690 640, 640 720" stroke="{fur}" stroke-width="92" fill="none" stroke-linecap="round"/>'
            f'<path d="M 340 1000 C 230 860, 250 560, 312 400" stroke="{fur}" stroke-width="84" fill="none" stroke-linecap="round"/>'
            f'<path d="M 750 1000 C 912 860, 890 520, 806 318" stroke="{fur}" stroke-width="84" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="540" cy="860" rx="236" ry="270" fill="{fur}"/><ellipse cx="540" cy="640" rx="172" ry="156" fill="{fur}"/>'
            f'<ellipse cx="540" cy="656" rx="130" ry="108" fill="{face}"/>'
            f'<path d="M 436 662 q 46 -58 96 -14 q -34 52 -96 14 z" fill="{dark}"/><path d="M 644 662 q -46 -58 -96 -14 q 34 52 96 14 z" fill="{dark}"/>'
            f'<path d="M 462 654 q 22 16 44 0" stroke="{face}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<path d="M 574 654 q 22 16 44 0" stroke="{face}" stroke-width="7" fill="none" stroke-linecap="round"/>'
            f'<ellipse cx="540" cy="694" rx="22" ry="15" fill="{dark}"/><path d="M 502 730 q 38 26 76 0" stroke="{dark}" stroke-width="8" fill="none" stroke-linecap="round"/></svg>')


def sloth(cid: str, start: float, end: float, track: int) -> str:
    leaves ='''),
])

text = (ROOT / "tools/hybrid_rl.py").read_text(encoding="utf-8")
start = text.index("""    art = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
           f'<path d="M 408 392""")
end = text.index("""    branch = ('<svg width="1080\"""")
text = text[:start] + "    art = sloth_art()\n" + text[end:]
text = text.replace("\\\\'", "\\'").replace('both; }} }}\\\\n")', 'both; }} }}\\n")').replace('{ transform: translateY(-30px); }} }}\\\\n")', '{ transform: translateY(-30px); }} }}\\n")')
(ROOT / "tools/hybrid_rl.py").write_text(text, encoding="utf-8")

patch(ROOT / "tools/montage_rl.py", [
    ('''def plan_sounds(rows: list, clip: str, duration: float, clip_dir: Path) -> list:
    S.OUT, S.ROOT = clip_dir, ROOT
    SFX.ROLES_V2, SFX.END_SOUNDS = SOUND_ROLES, ["end_tink"]
    SFX.MAX_SOUNDS_V2, SFX.GAP_V2 = MAX_SOUNDS, SOUND_GAP_S
    candidates = [(row["son"], row["t0"]) for row in rows if row.get("son")]
    return SFX.plan_v2(clip, duration, candidates, clip_dir / "assets" / "sfx" / "voice.wav")
''', '''def copies(recipe: str, count: int) -> list:
    """plan_v2 n'emploie jamais deux fois la même recette : des copies nommées permettent de répéter un son sur chaque événement."""
    names = [f"{recipe}_{k}" for k in range(count)]
    for name in names:
        SFX.RECIPES[name] = SFX.RECIPES[recipe]
    return names


def event_roles() -> dict:
    SFX.RECIPES.update(tick=("click_tick", 200, 9000, None), blip=("ui_count_a", 200, 9000, None))
    return {**SOUND_ROLES, "scene": (copies("smooth_whoosh", 10), 12, 0, 10), "mot": (copies("sub_hit", 6), 8, 1, 6),
            "noeud": (copies("blip", 6), 14, 2, 6), "detail": (copies("tick", 12), 14, 3, 12)}


def plan_sounds(rows: list, clip: str, duration: float, clip_dir: Path, events: list = None) -> list:
    S.OUT, S.ROOT = clip_dir, ROOT
    SFX.ROLES_V2, SFX.END_SOUNDS = (event_roles() if events else SOUND_ROLES), ["end_tink"]
    SFX.MAX_SOUNDS_V2, SFX.GAP_V2 = (MAX_EVENT_SOUNDS, EVENT_SOUND_GAP_S) if events else (MAX_SOUNDS, SOUND_GAP_S)
    candidates = [(row["son"], row["t0"]) for row in rows if row.get("son")] + (events or [])
    return SFX.plan_v2(clip, duration, candidates, clip_dir / "assets" / "sfx" / "voice.wav")
'''),
    ('SOUND_GAP_S = 1.6\n', 'SOUND_GAP_S = 1.6\nMAX_EVENT_SOUNDS = 24\nEVENT_SOUND_GAP_S = .5\n'),
])

patch(ROOT / "tools/style_rl.py", [
    ('MATTE_TYPES = ("derriere", "arc", "papier", "ruban", "ecailles")', 'MATTE_TYPES = ("derriere", "arc", "papier", "ruban", "ecailles", "chemin")'),
    ('PERSON_FX = ("derriere", "arc", "ruban", "ecailles", "suivi", "papier")', 'PERSON_FX = ("derriere", "arc", "ruban", "ecailles", "suivi", "papier", "chemin")'),
    ('SCENE_LEAD_S, SCENE_TAIL_S = .06, .14\n', 'SCENE_LEAD_S, SCENE_TAIL_S = .2, .3\nADJACENT_S = .36\n'),
    ('''                following = rows[last_index + 1]["t0"] - .02 if last_index + 1 < len(rows) else last["t1"] + SCENE_TAIL_S
                start, end = max(row["t0"] - SCENE_LEAD_S, 0), min(last["t1"] + SCENE_TAIL_S, following)
''', '''                start, end = max(row["t0"] - SCENE_LEAD_S, 0), last["t1"] + SCENE_TAIL_S
'''),
    ('''            windows.append({"id": i, "row": i, "kind": fx["type"], "start": round(start, 3), "end": round(end, 3), "matte": on_person})
    return windows
''', '''            windows.append({"id": i, "row": i, "kind": fx["type"], "start": round(start, 3), "end": round(end, 3), "matte": on_person})
    return chained(windows)


def chained(windows: list) -> list:
    """Deux scènes voisines : la première reste en place sous le balayage de la seconde, sans repasser par la vidéo."""
    out = list(windows)
    for k, (first, second) in enumerate(zip(windows, windows[1:])):
        if is_scene(first) and is_scene(second) and second["start"] - first["end"] < ADJACENT_S:
            out[k] = {**first, "end": round(second["start"] + H.WIPE_S, 3), "stay": True}
    return out


def is_scene(window: dict) -> bool:
    return not window["matte"] or window["kind"] == "papier"
'''),
    ('''    for i, row in enumerate(rows):
        if row.get("puces"):
''', '''    for i, row in enumerate(rows):
        if row.get("vignette"):
            reach = row["vignette"]["etendre"]
            end = block_at(rows[i + reach]["t1"] - .02, blocks)["t1"]
            layer, frames = H.sloth_card(f"vign{i}", row["t0"], end, track, word_time(rows, i, "down"), word_time(rows, i, "back", reach))
            layers.append(layer)
            keyframes += frames
            track += 1
        if row.get("puces"):
'''),
    ('''        if window.get("matte", True):
            layers.append(X.person(f"person{n}", src, start, end, track, cls))
            track += 1
        if kind == "derriere" and mixed and not fx.get("vide"):
''', '''        first_layer = len(layers)
        if window.get("matte", True):
            layers.append(X.person(f"person{n}", src, start, end, track, cls))
            track += 1
        if fx.get("vert"):
            at = word_time(rows, window["row"], "thick")
            span = max(word_time(rows, window["row"], "green") + .3 - at, .4)
            green = X.person(f"green{n}", src, start, end, track, "fillgreen").replace('style="z-index', f'style="--a:{at - start:.3f}s;--d:{span:.3f}s;z-index')
            layers.append(green)
            track += 1
        if kind == "derriere" and fx.get("vide"):
            layers.append(H.ribbed(f"panel{n}", start, end, track))
            track += 1
        if kind == "derriere" and mixed and not fx.get("vide"):
'''),
    ('''            layers.append(H.chrome_word(f"big{n}", fx["mot"], start, end, track, X.Z_BEHIND, None if fx.get("vide") else head))
''', '''            layers.append(H.chrome_word(f"big{n}", fx["mot"], start, end, track, X.Z_BEHIND, None if fx.get("vide") else head, fx.get("teinte", "")))
'''),
    ('''        elif kind == "ruban":
            layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track, head)
            track += 1
''', '''        elif kind == "ruban":
            layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track, head)
            track += 1
        elif kind == "chemin":
            layers += H.twist(f"tw{n}", start, end, track, head, word_time(rows, window["row"], "here"))
            track += 1
'''),
    ('''                picture = f'<img class="fullimg" src="assets/img/{fx["image"]}.jpg" alt="" style="top:{fx.get("decalage", 0)}px">'
                layers.append(X.layer(f"draw{n}", start, end, track, X.Z_BEHIND, f'<div class="{wrapper}">{picture}</div>'))
''', '''                picture = f'<img class="fullimg" src="assets/img/{fx["image"]}.jpg" alt="" style="top:{fx.get("decalage", 0)}px">'
                delay = word_time(rows, window["row"], fx["revele_sur"]) - start - REVEAL_LEAD_S if fx.get("revele_sur") else 0
                layers.append(X.layer(f"draw{n}", start, end, track, X.Z_BEHIND, f'<div class="{wrapper}" style="animation-delay:{max(delay, 0):.3f}s">{picture}</div>'))
'''),
    ('''                layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track + 1, X.silhouette_head(head), X.GREEN)
                track += 1
        track += 1
    return layers, keyframes
''', '''                layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track + 1, X.silhouette_head(head), X.GREEN)
                track += 1
        track += 1
        if mixed and is_scene(window):
            stay = bool(window.get("stay"))
            layers[first_layer:] = [H.in_scene(block, end - start, stay) for block in layers[first_layer:]]
            layers.append(H.wipe_edge(f"edge{n}", start, track))
            track += 1
            if not stay:
                layers.append(H.wipe_edge(f"edgeo{n}", end - H.WIPE_S, track))
                track += 1
    return layers, keyframes
'''),
    ('''def extra_events(rows: list) -> list:
    """Événements qui ne changent pas de ligne : un nœud, une vague de points, une puce."""
    found = []
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        reach = fx.get("etendre", 0)
        found += [word_time(rows, i, node["mot"], reach) for node in fx.get("noeuds", [])]
        found += waves_of(rows, i, fx) if fx.get("grille") else []
        found += [word_time(rows, i, chip["mot"]) for chip in row.get("puces", [])]
    return found
''', '''def extra_events(rows: list) -> list:
    """Événements qui ne changent pas de ligne : un nœud, une vague de points, une puce, une carte. Renvoie (rôle sonore, instant)."""
    found = []
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        reach = fx.get("etendre", 0)
        found += [("noeud", word_time(rows, i, node["mot"], reach)) for node in fx.get("noeuds", [])]
        found += [("detail", at) for at in waves_of(rows, i, fx)] if fx.get("grille") else []
        found += [("detail", word_time(rows, i, chip["mot"])) for chip in row.get("puces", [])]
        found += [("detail", row["t0"])] if row.get("carte") or row.get("vignette") else []
    return found


def scene_sounds(rows: list, windows: list) -> list:
    """Un souffle sur chaque balayage et un coup sourd sur chaque mot géant, calés sur le milieu du geste."""
    found = []
    for window in windows:
        if is_scene(window):
            found.append(("scene", window["start"] + H.WIPE_S / 2))
            if not window.get("stay"):
                found.append(("scene", window["end"] - H.WIPE_S / 2))
        if window["kind"] == "derriere":
            found.append(("mot", rows[window["row"]]["t0"] + .04))
    return found
'''),
    ('''    accents += [{"t": round(at, 2), "kind": "détail"} for at in extra_events(rows)]
''', '''    accents += [{"t": round(at, 2), "kind": "détail"} for _role, at in extra_events(rows)]
'''),
    ('''    sounds = M.plan_sounds(rows, card["clip"], duration, clip_dir)
''', '''    events = extra_events(rows) + scene_sounds(rows, windows) if card.get("mixte") else None
    sounds = M.plan_sounds(rows, card["clip"], duration, clip_dir, events)
'''),
    ('Z_DIM = 8\n', 'Z_DIM = 8\nREVEAL_LEAD_S = .25\n'),
])
print("ok")
