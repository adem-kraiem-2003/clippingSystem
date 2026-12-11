from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")


def patch(name: str, pairs: list) -> None:
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {name} : {old[:60]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch("cartes/a14.yaml", [(
    "mots_cles: [hate,",
    "cadres:\n  - [3136.60, 3137.00, host]\n  - [3144.30, 3144.85, john]\n  - [3144.85, 3146.05, host]\nmots_cles: [hate,",
)])

patch("tools/framing_rl.py", [(
    '"host_full": Frame(1080, 1920, 1.45, 0.62, 0.30)', '"host_full": Frame(1080, 1920, 1.45, 0.70, 0.30)',
)])

patch("tools/compose_rl.py", [
    ('DRIFT = 0.025\n', 'DRIFT = 0.025\nMAX_SOURCE_ZOOM = 2.0     # au-delà, l\'image agrandie du master devient trop molle\n'),
    ('def panel(image: np.ndarray, box: tuple, eyes: tuple, height: int, zoom: float) -> np.ndarray:\n'
     '    """Recadre `box` en se rapprochant des yeux de `zoom`, sans sortir du master."""\n'
     '    x, y, w, h = box\n',
     'def panel(image: np.ndarray, view: dict, height: int, zoom: float) -> np.ndarray:\n'
     '    """Recadre la vue en se rapprochant des yeux de `zoom`, sans sortir du master."""\n'
     '    x, y, w, h = view["box"]\n'
     '    eyes = view["eyes"]\n'
     '    zoom = min(zoom, MAX_SOURCE_ZOOM * w / OUT_W * (1 if height == OUT_H else 1))\n'),
    ('    drift = drift_at(block, at)\n', '    drift = drift_at(block, at) * block["step"]\n'),
    ('        return panel(image, views[0]["box"], views[0]["eyes"], OUT_H, drift * moment)\n',
     '        return panel(image, views[0], OUT_H, drift * moment)\n'),
    ('    panels = [panel(image, view["box"], view["eyes"], PANEL_H, drift * (moment if i == speaking else 1))\n',
     '    panels = [panel(image, view, PANEL_H, drift * (moment if i == speaking else 1))\n'),
    ('"-i", str(master), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, bufsize=FRAME_BYTES)',
     '"-i", str(master), "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,\n'
     '                            bufsize=FRAME_BYTES)'),
])

text = (ROOT / "tools/montage_rl.py").read_text(encoding="utf-8")
start = text.index("def raw_blocks(")
end = text.index("def split_point(")
text = text[:start] + '''def raw_blocks(montage: E.Montage, shots: list, card: dict) -> list:
    """Un bloc par morceau de montage, coupé aux changements de caméra de la source et aux cadres imposés par la carte."""
    marks = [s["start"] for s in shots] + [t for c in card.get("cadres", []) for t in c[:2]]
    blocks, cursor = [], 0.0
    for a, b in montage.segments:
        edges = sorted({a, b, *[m for m in marks if a + EDGE_S < m < b - EDGE_S]})
        for left, right in zip(edges, edges[1:]):
            solo = next((s["solo"] for s in shots if s["start"] <= (left + right) / 2 < s["end"]), False)
            blocks.append({"src": left, "t0": cursor + left - a, "t1": cursor + right - a, "solo": solo,
                           "who": speaker((left + right) / 2, card)})
        cursor += b - a
    return blocks


''' + text[end:]
start = text.index("def assign_layouts(")
end = text.index("def views_of(")
text = text[:start] + '''def after_sentence(at: float, words: list) -> bool:
    before = [w for w in words if w["end"] <= at + .03]
    return bool(before) and before[-1]["text"][-1] in ".?!"


def assign_layouts(blocks: list, words: list, card: dict) -> list:
    """Deux niveaux de rythme : un vrai changement de cadre sur le sens (phrase, personne, moment imposé), et entre deux un
    simple saut de zoom. Changer de cadre à chaque coupe serait mécanique et fatigant."""
    cycles = {"solo": itertools.cycle(SOLO), "john": itertools.cycle(JOHN_WIDE), "host": itertools.cycle(HOST_WIDE)}
    forced_frames = card.get("cadres", [])
    out, layout, held, step, was_forced = [], None, 0.0, 0, False
    for block in blocks:
        length = block["t1"] - block["t0"]
        kind = "solo" if block["solo"] else block["who"]
        forced = next((c[2] for c in forced_frames if c[0] - .01 <= block["src"] < c[1]), None)
        previous = out[-1] if out else None
        changed = previous is None or previous["solo"] != block["solo"] or previous["who"] != block["who"]
        meaning = after_sentence(block["t0"], words) and held >= MIN_FRAME_S
        if forced or was_forced or (length >= MIN_CHANGE_S and (changed or meaning)) or held >= MAX_FRAME_S or previous is None \\
                or previous["solo"] != block["solo"]:
            fresh = forced or next(cycles[kind])
            layout = next(cycles[kind]) if fresh == layout else fresh
            held, step = 0.0, 0
        else:
            step += 1
        was_forced = bool(forced)
        out.append({**block, "layout": layout, "step": ZOOM_STEPS[step % len(ZOOM_STEPS)], "drift": 1 if len(out) % 2 == 0 else -1})
        held += length
    return out


''' + text[end:]
text = text.replace('''MIN_CHANGE_S = 0.5
''', '''MIN_CHANGE_S = 0.35
MIN_FRAME_S = 1.5
MAX_FRAME_S = 3.2
EDGE_S = 0.05
ZOOM_STEPS = (1.0, 1.07, 1.14)
''')
text = text.replace('''    return {"box": box, "eyes": K.anchor(box, frame)}
''', '''    return {"box": box, "eyes": K.anchor(box, frame)}
''')
text = text.replace('''blocks = assign_layouts(split_long(raw_blocks(montage, shots, card), montage.words))
''', '''blocks = assign_layouts(split_long(raw_blocks(montage, shots, card), montage.words), montage.words, card)
''')
text = text.replace('''"layout": b["layout"], "who": b["who"]} for b in blocks]}''', '''"layout": b["layout"], "step": b["step"], "who": b["who"]} for b in blocks]}''')
(ROOT / "tools/montage_rl.py").write_text(text, encoding="utf-8")

patch("tools/check_pacing_rl.py", [
    ('MAX_FRAME_S = 3.0\n', 'MAX_FRAME_S = 3.0\nFLASH_S = 0.35\n'),
    ('    cuts = [f["t"] for f in frames[1:]]\n    events = [*cuts, *[a["t"] for a in data["accents"]]]\n',
     '    cuts = [f["t"] for a, f in zip(frames, frames[1:]) if a["layout"] != f["layout"]]\n'
     '    events = [*[f["t"] for f in frames[1:]], *[a["t"] for a in data["accents"]]]\n'),
    ('    same = [f["t"] for a, f in zip(frames, frames[1:]) if a["layout"] == f["layout"]]\n',
     '    same = [f["t"] for a, f in zip(frames, frames[1:])\n'
     '            if (a["layout"], a["step"]) == (f["layout"], f["step"]) and f["end"] - f["t"] >= FLASH_S]\n'),
    ('"cadres": len(frames), "événements_par_minute"', '"blocs": len(frames), "grands_changements": len(cuts), "événements_par_minute"'),
])
print("ok")
