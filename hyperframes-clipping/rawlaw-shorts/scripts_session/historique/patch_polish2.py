from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
SCRATCH = Path(__file__).parent


def patch(path: Path, pairs: list) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {path.name} : {old[:80]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch(ROOT / "tools/hybrid_rl.py", [
    ('''        top = max(head["y"] - head["h"] * HEAD_OVERLAP - size, CHROME_TOP_MIN)    # le haut de la tête mord le bas du mot, le mot reste lisible
''', '''        top = max(head["y"] - head["h"] * HEAD_TOP - size * WORD_ABOVE, CHROME_TOP_MIN)    # le haut de la tête mord le bas du mot, le mot reste lisible
'''),
    ('HEAD_OVERLAP = .37\n', 'HEAD_TOP = .75\nWORD_ABOVE = .7\n'),
    ('''PATH_FIRST_Y, PATH_LAST_Y = 640, 1460
''', '''PATH_FIRST_Y, PATH_STEP, PATH_TAIL_Y = 640, 410, 300
'''),
    ('PATH_END = (560, 1620)\n', ''),
    ('''    step = (PATH_LAST_Y - PATH_FIRST_Y) / max(count - 1, 1)
    spots = [(PATH_X[k % 2], round(PATH_FIRST_Y + k * step)) for k in range(count)]
    points = [PATH_START, *spots, PATH_END]
''', '''    spots = [(PATH_X[k % 2], PATH_FIRST_Y + k * PATH_STEP) for k in range(count)]
    points = [PATH_START, *spots, (560, spots[-1][1] + PATH_TAIL_Y)]
'''),
    ('''.nlabel {{ position: absolute; width: 420px; font:''', '''.nlabel {{ position: absolute; width: 420px; white-space: nowrap; font:'''),
    ('''.stk.paper.wide {{ width: 930px; }}
''', '''.stk.paper.wide {{ width: 930px; }}
.stk.paper .caps {{ font-size: 50px; }}
.dim {{ position: absolute; inset: 0; animation: fade-in .18s ease-out both;
  background: linear-gradient(180deg, rgba(6,10,14,.86) 0%, rgba(6,10,14,.66) 42%, rgba(6,10,14,.38) 100%); }}
.sway {{ position: absolute; inset: 0; transform-origin: 540px 340px; animation: sway 3.2s ease-in-out both; }}
@keyframes sway {{ from {{ transform: rotate(-2.2deg); }} to {{ transform: rotate(2.2deg); }} }}
.crown {{ position: absolute; inset: 0; animation: crown-drop .34s cubic-bezier(.3,.8,.3,1) var(--a) both; }}
@keyframes crown-drop {{ from {{ opacity: 0; transform: translateY(-380px); }} to {{ opacity: 1; transform: none; }} }}
'''),
    ('''def lot_svg(lit: bool) -> str:
''', '''def dim(cid: str, start: float, end: float, track: int, z: int) -> str:
    """Le fond s'assombrit derrière la personne détourée : le mot se lit même devant la fenêtre, et on retrouve la profondeur de la Ref 2."""
    return layer(cid, start, end, track, z, '<div class="dim"></div>')


def sloth(cid: str, start: float, end: float, track: int) -> str:
    fur, face, dark = "#8A6B4F", "#E9D9BF", "#3A2A1E"
    leaves = "".join(f'<path d="{d}" fill="#2F7D55"/>' for d in ("M 860 262 q 96 -96 190 -30 q -74 96 -190 30 z", "M 170 372 q -40 -120 -150 -110 q 16 118 150 110 z", "M 330 330 q 70 -110 170 -66 q -56 104 -170 66 z"))
    art = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
           f'<path d="M 408 392 C 372 520, 392 640, 440 720" stroke="{fur}" stroke-width="92" fill="none" stroke-linecap="round"/>'
           f'<path d="M 668 344 C 706 500, 690 640, 640 720" stroke="{fur}" stroke-width="92" fill="none" stroke-linecap="round"/>'
           f'<path d="M 330 1000 C 170 860, 190 560, 262 412" stroke="{fur}" stroke-width="84" fill="none" stroke-linecap="round"/>'
           f'<path d="M 750 1000 C 912 860, 890 520, 806 318" stroke="{fur}" stroke-width="84" fill="none" stroke-linecap="round"/>'
           f'<ellipse cx="540" cy="860" rx="236" ry="270" fill="{fur}"/><ellipse cx="540" cy="640" rx="172" ry="156" fill="{fur}"/>'
           f'<ellipse cx="540" cy="656" rx="130" ry="108" fill="{face}"/>'
           f'<path d="M 436 662 q 46 -58 96 -14 q -34 52 -96 14 z" fill="{dark}"/><path d="M 644 662 q -46 -58 -96 -14 q 34 52 96 14 z" fill="{dark}"/>'
           f'<path d="M 462 654 q 22 16 44 0" stroke="{face}" stroke-width="7" fill="none" stroke-linecap="round"/>'
           f'<path d="M 574 654 q 22 16 44 0" stroke="{face}" stroke-width="7" fill="none" stroke-linecap="round"/>'
           f'<ellipse cx="540" cy="694" rx="22" ry="15" fill="{dark}"/><path d="M 502 730 q 38 26 76 0" stroke="{dark}" stroke-width="8" fill="none" stroke-linecap="round"/></svg>')
    branch = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
              f'<path d="M -40 420 C 300 372, 700 318, 1120 232" stroke="#4A3526" stroke-width="58" fill="none" stroke-linecap="round"/>{leaves}</svg>')
    return layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein"><div class="sway">{art}</div>{branch}</div>')


def lion(cid: str, start: float, end: float, track: int, king_at: float) -> str:
    """Lionceau : la couronne tombe sur le mot « king »."""
    mane = "".join(f'<circle cx="{540 + 236 * x:.0f}" cy="{680 + 236 * y:.0f}" r="84" fill="#B5651D"/>' for x, y in
                   ((1, 0), (.87, .5), (.5, .87), (0, 1), (-.5, .87), (-.87, .5), (-1, 0), (-.87, -.5), (-.5, -.87), (0, -1), (.5, -.87), (.87, -.5)))
    art = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
           f'<circle cx="540" cy="650" r="430" fill="#F6B90F" opacity=".3"/>{mane}<circle cx="540" cy="680" r="250" fill="#B5651D"/>'
           '<circle cx="384" cy="512" r="62" fill="#E8A64B"/><circle cx="696" cy="512" r="62" fill="#E8A64B"/>'
           '<circle cx="384" cy="512" r="32" fill="#B5651D"/><circle cx="696" cy="512" r="32" fill="#B5651D"/>'
           '<circle cx="540" cy="680" r="182" fill="#F2B45A"/><ellipse cx="540" cy="756" rx="96" ry="72" fill="#FBE6C2"/>'
           '<circle cx="468" cy="648" r="22" fill="#111"/><circle cx="612" cy="648" r="22" fill="#111"/><circle cx="476" cy="640" r="7" fill="#fff"/><circle cx="620" cy="640" r="7" fill="#fff"/>'
           '<path d="M 508 716 h 64 l -32 36 z" fill="#5B3A22"/><path d="M 540 752 v 20 M 498 776 q 42 36 42 -4 q 0 40 42 4" stroke="#5B3A22" stroke-width="8" fill="none" stroke-linecap="round"/></svg>')
    crown = ('<svg width="1080" height="1920" viewBox="0 0 1080 1920" style="position:absolute;inset:0">'
             '<path d="M 424 476 L 412 320 L 488 398 L 540 286 L 592 398 L 668 320 L 656 476 Z" fill="#F6B90F" stroke="#111" stroke-width="8" stroke-linejoin="round"/>'
             '<circle cx="540" cy="436" r="17" fill="#E5392F"/><circle cx="470" cy="442" r="11" fill="#fff"/><circle cx="610" cy="442" r="11" fill="#fff"/></svg>')
    return layer(cid, start, end, track, Z_DRAWING, f'<div class="fadein">{art}</div><div class="crown" style="--a:{max(king_at - start, 0):.3f}s">{crown}</div>')


def lot_svg(lit: bool) -> str:
'''),
])

patch(ROOT / "tools/style_rl.py", [
    ('''            start = block_at(row["t0"], blocks)["t0"]
            last = rows[i + fx.get("etendre", 0)]
            end = block_at(last["t1"] - WORD_TAIL_S, blocks)["t1"]     # la fin d'un mot peut déborder de quelques images sur le bloc suivant
            windows.append({"id": i, "row": i, "kind": fx["type"], "start": round(start, 3), "end": round(end, 3),
                            "matte": not (fx.get("vide") or fx.get("sans_personne") or fx["type"] == "panneau")})
''', '''            last_index = i + fx.get("etendre", 0)
            last = rows[last_index]
            on_person = not (fx.get("vide") or fx.get("sans_personne") or fx["type"] == "panneau")
            if on_person:
                start = block_at(row["t0"], blocks)["t0"]
                end = block_at(last["t1"] - WORD_TAIL_S, blocks)["t1"]     # la fin d'un mot peut déborder de quelques images sur le bloc suivant
            else:                                                          # sans personne, rien n'oblige à attendre une coupe : l'effet tombe sur le mot
                following = rows[last_index + 1]["t0"] - .02 if last_index + 1 < len(rows) else last["t1"] + SCENE_TAIL_S
                start, end = max(row["t0"] - SCENE_LEAD_S, 0), min(last["t1"] + SCENE_TAIL_S, following)
            windows.append({"id": i, "row": i, "kind": fx["type"], "start": round(start, 3), "end": round(end, 3), "matte": on_person})
'''),
    ('FIRST_WAVE_S = .15\n', 'FIRST_WAVE_S = .15\nSCENE_LEAD_S, SCENE_TAIL_S = .06, .14\n'),
    ('''        on_person = fx.get("type") in (*MATTE_TYPES, "suivi") and not fx.get("vide") and not fx.get("sans_personne")
        if not on_person and not row.get("plein"):
            continue
        first, last = words[row["first"]], words[row["last"]]
        start, end = first["source"] - .06, last["source"] + last["end"] - last["start"] + .06
        who = M.speaker((start + end) / 2, card)
        frames.append([start, end, "host" if who == "host" else "john"])
''', '''        on_person = fx.get("type") in (*MATTE_TYPES, "suivi") and not fx.get("vide") and not fx.get("sans_personne")
        if not on_person and not row.get("plein") and not row.get("cadre"):
            continue
        first, last = words[row["first"]], words[row["last"]]
        start, end = first["source"] - .06, last["source"] + last["end"] - last["start"] + .06
        who = M.speaker((start + end) / 2, card)
        frames.append([start, end, row.get("cadre") or ("host" if who == "host" else "john")])
'''),
    ('''def text_layers(rows: list, words: list, blocks: list, keywords: set, duration: float) -> list:
''', '''def text_layers(rows: list, words: list, blocks: list, keywords: set, duration: float, plain_size: str) -> list:
'''),
    ('''[("md", [(w["text"], w["start"]) for w in group])]''', '''[(plain_size, [(w["text"], w["start"]) for w in group])]'''),
    ('''    text = text_layers(rows, words, blocks, keywords, duration)
''', '''    text = text_layers(rows, words, blocks, keywords, duration, "cap" if card.get("mixte") else "md")
'''),
    ('''    fx, keyframes = fx_layers(rows, windows, faces, blocks, clip_dir)
''', '''    fx, keyframes = fx_layers(rows, windows, faces, blocks, clip_dir, bool(card.get("mixte")))
'''),
    ('''def fx_layers(rows: list, windows: list, faces: list, blocks: list, clip_dir: Path) -> tuple:
''', '''def fx_layers(rows: list, windows: list, faces: list, blocks: list, clip_dir: Path, mixed: bool) -> tuple:
'''),
    ('''        if kind == "derriere" and fx.get("style") == "chrome":
''', '''        if kind == "derriere" and mixed and not fx.get("vide"):
            layers.append(H.dim(f"dim{n}", start, end, track, Z_DIM))
            track += 1
        if kind == "derriere" and fx.get("style") == "chrome":
'''),
    ('CARD_TOP = 1290\n', 'CARD_TOP = 1290\nZ_DIM = 8\n'),
    ('''            if found:
                wrapper = "reveal" if fx.get("revele") else "fadein"
''', '''            if fx.get("repli") == "paresseux" and not found:
                layers.append(H.sloth(f"art{n}", start, end, track))
            elif fx.get("repli") == "lion" and not found:
                layers.append(H.lion(f"art{n}", start, end, track, word_time(rows, window["row"], "king")))
            if found:
                wrapper = "reveal" if fx.get("revele") else "fadein"
'''),
    ('''        if fx.get("image") and not image_path(clip, fx["image"]):
            for k in range''', '''        if fx.get("image") and not fx.get("repli") and not image_path(clip, fx["image"]):
            for k in range'''),
])

patch(SCRATCH / "make_hybrid_cards.py", [
    ('''OVER_CARD = 1070
''', '''OVER_CARD = 1020
'''),
    ('''def image(name, extend=0):
    fx = {"type": "papier", "image": name, "decalage": 0, "sans_personne": True, "vide": True}
''', '''def image(name, extend=0):
    fx = {"type": "papier", "image": name, "repli": name, "decalage": 0, "sans_personne": True, "vide": True}
'''),
    ('''retirer=[[262.80, 268.70, "adresse d'un autre site"], [270.90, 300.70, "passage long"]], mots_cles=["truth", "fact"],
''', '''retirer=[[262.80, 268.70, "adresse d'un autre site"], [270.90, 305.10, "passage long"]], mots_cles=["truth", "fact"],
'''),
    ('''                    row("look people have been saying it for a long time", None, ["cap:look people have been saying it", "cap:for a long time"], "poussee", 1, None, "il prépare la fin"),
                    row("but the numbers don't lie", None, ["cap:but the", "xl:numbers", "cap:don't lie"], "punch", 2, None, "montée finale"),
''', '''                    row("the numbers don't lie", None, ["cap:the", "xl:numbers", "cap:don't lie"], "punch", 2, None, "montée finale"),
'''),
    ('''"poussee", 2, None, "retour sur John, les deux puces opposent les deux vies",
                        puces=''', '''"poussee", 2, None, "retour sur John, les deux puces opposent les deux vies", cadre="solo_cu",
                        puces='''),
    ('''                    row("it was all me", serif("ME", "rouge"),''', '''                    row("and when you end up here you can't just say hey", None, ["cap:and when you end up here", "it:you can't just say hey"], "poussee", 2, None, "le ton se durcit, l'hôte écoute"),
                    row("it was all me", serif("ME", "rouge"),'''),
    ('''    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump({"clip": name, **card}, allow_unicode=True''', '''    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump({"clip": name, "mixte": True, **card}, allow_unicode=True'''),
])
print("ok")
