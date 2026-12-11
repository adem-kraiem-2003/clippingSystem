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


patch(ROOT / "tools/fx_rl.py", [
    ('''        out.append(f'<span class="ln {size}"{fit}>{" ".join(spans)}</span>')
''', '''        out.append(f'<span class="ln {SIZE_CLASS.get(size, size)}"{fit}>{" ".join(spans)}</span>')
'''),
    ('FINE_RATIO = .44\n', 'FINE_RATIO = .44\nSIZE_CLASS = {"cap": "caps"}      # `.cap` désigne déjà les anciens sous-titres dans build_rl\n'),
])

patch(ROOT / "tools/hybrid_rl.py", [
    ('.stk .cap {{ font: 700 42px/1.26 "UI";', '.stk .caps {{ font: 700 42px/1.26 "UI";'),
    ('''.gcard .gt {{ display: block; font: 700 27px/1.2 "UI";''', '''.gcard .gt {{ display: block; font: 700 31px/1.2 "UI";'''),
    ('''.ribbed {{ position: absolute; inset: 0; animation: fade-in .2s ease-out both;
''', '''.ribbed {{ position: absolute; inset: 0; animation: fade-in .2s ease-out both, ribbed-out .16s ease-in var(--out) forwards;
'''),
    ('''.pathbox {{ position: absolute;''', '''@keyframes ribbed-out {{ to {{ opacity: 0; }} }}
.pathbox {{ position: absolute;'''),
    ('''        top = max(head["y"] - head["h"] * .25 - size * .56, CHROME_TOP_MIN)
''', '''        top = max(head["y"] - head["h"] * HEAD_OVERLAP - size, CHROME_TOP_MIN)    # le haut de la tête mord le bas du mot, le mot reste lisible
'''),
    ('CHROME_TOP_MIN = 120\n', 'CHROME_TOP_MIN = 120\nHEAD_OVERLAP = .37\nLEAD_DOT_S = .3\n'),
    ('''def ribbed(cid: str, start: float, end: float, track: int) -> str:
    return layer(cid, start, end, track, Z_PANEL, '<div class="ribbed"></div>')
''', '''def ribbed(cid: str, start: float, end: float, track: int) -> str:
    return layer(cid, start, end, track, Z_PANEL, f'<div class="ribbed" style="--out:{max(end - start - .16, .2):.3f}s"></div>')


def lead_dot(cid: str, start: float, track: int) -> str:
    """Le point lumineux apparaît sur l'image réelle juste avant le panneau : c'est lui qui annonce le changement de monde."""
    dot = f'<i class="traveller" style="left:{PATH_START[0]}px;top:{PATH_START[1]}px;animation:node-in .16s ease-out both"></i>'
    return layer(cid, max(start - LEAD_DOT_S, 0), start + .1, track, Z_FRONT, dot)
'''),
])

patch(ROOT / "tools/montage_rl.py", [
    ('''        forced = None if block["solo"] and forced not in SOLO else forced      # le plan seul ne contient pas l'hôte ni le plan large
''', '''        forced = "solo_ms" if block["solo"] and forced == "john" else forced      # le plan moyen laisse de la place au-dessus de la tête
        forced = None if block["solo"] and forced not in SOLO else forced      # le plan seul ne contient pas l'hôte ni le plan large
'''),
])

patch(ROOT / "tools/style_rl.py", [
    ('''        if fx.get("type") not in (*MATTE_TYPES, "suivi") or fx.get("vide") or fx.get("sans_personne"):
            continue
''', '''        on_person = fx.get("type") in (*MATTE_TYPES, "suivi") and not fx.get("vide") and not fx.get("sans_personne")
        if not on_person and not row.get("plein"):
            continue
'''),
    ('''                layer, frames = H.path_nodes(f"path{n}", nodes, start, end, track)
                layers.append(layer)
                keyframes += frames
''', '''                layer, frames = H.path_nodes(f"path{n}", nodes, start, end, track)
                layers += [layer, H.lead_dot(f"lead{n}", start, track + 1)]
                keyframes += frames
                track += 1
'''),
    ('''    return [w["start"] for w in spoken if C.token(w["text"]) == fx["grille"]]
''', '''    return [rows[index]["t0"] + FIRST_WAVE_S, *[w["start"] for w in spoken if C.token(w["text"]) == fx["grille"]]]
'''),
    ('PAPER_MIDDLE = 760\n', 'PAPER_MIDDLE = 760\nFIRST_WAVE_S = .15\n'),
    ('''            "frames": [{"t": round(b["t0"], 2), "end": round(b["t1"], 2), "layout": b["layout"], "step": b["step"], "who": b["who"]} for b in blocks]}
''', '''            "scenes": sorted({round(t, 2) for w in windows if w["kind"] in ("papier", "panneau") for t in (w["start"], w["end"])}),
            "frames": [{"t": round(b["t0"], 2), "end": round(b["t1"], 2), "layout": b["layout"], "step": b["step"], "who": b["who"]} for b in blocks]}
'''),
])

patch(ROOT / "tools/check_pacing_rl.py", [
    ('''    cuts = [f["t"] for a, f in zip(frames, frames[1:]) if a["layout"] != f["layout"]]
''', '''    cuts = [f["t"] for a, f in zip(frames, frames[1:]) if a["layout"] != f["layout"]] + data.get("scenes", [])
'''),
])

patch(SCRATCH / "make_hybrid_cards.py", [
    # f02 : le panneau ne couvre que la comparaison, 4,5 s au plus
    ('''                    row("we try more cases than any other firm in the country", {"type": "panneau", "grille": "hundreds", "etendre": 1}, ["cap:we try more cases", "cap:than any other firm in the country"], son="transition", why="on quitte le plateau pour voir la masse", y=HEADER),
''', '''                    row("we try more cases", None, ["cap:we try", "it:more cases"], "punch", 2, None, "l'affirmation, sur John"),
                    row("than any other firm in the country", {"type": "panneau", "grille": "hundreds", "etendre": 1}, ["cap:than any other firm", "cap:in the country"], son="transition", why="on quitte le plateau pour voir la masse", y=HEADER),
'''),
    # f04 : la phrase d'ouverture revient à l'identique sur le noir du master, et le panneau s'arrête avant « good schools »
    ('''image("lion", 1), ["cap:a lion is born", "cap:and he's", "it:the king", "cap:she's the queen"], son="transition", why="le contraste avec le paresseux, l'image couvre le noir du master", y=LOW),
                    row("and all they did was be born", None, ["cap:and all they did was", "it:be born"], "aucune", 3, "payoff", "la phrase d'ouverture revient", monde="papier", y=LOW),
''', '''image("lion"), ["cap:a lion is born", "cap:and he's", "it:the king", "cap:she's the queen"], son="transition", why="le contraste avec le paresseux, l'image couvre le noir du master", y=LOW),
                    row("and all they did was be born", chrome("BORN", vide=True), ["cap:and all they did was", "it:be born"], "aucune", 3, "payoff", "le plan d'ouverture revient à l'identique, c'est le rappel"),
'''),
    ('''{"type": "panneau", "etendre": 2, "noeuds": [{"mot": "america", "label": "America"}, {"mot": "parents", "label": "Good parents"}, {"mot": "schools", "label": "Good schools"}]},
''', '''{"type": "panneau", "etendre": 1, "noeuds": [{"mot": "america", "label": "America"}, {"mot": "parents", "label": "Good parents"}]},
'''),
    ('''                    row("we went to good schools instead of bad schools", None, ["cap:we went to good schools", "cap:instead of bad schools"], why="troisième étape", y=HEADER),
''', '''                    row("we went to good schools instead of bad schools", None, ["cap:we went to", "it:good schools", "cap:instead of bad schools"], "poussee", 2, None, "retour sur John, les deux puces opposent les deux vies",
                        puces=[{"mot": "good", "label": "Good schools", "x": 110, "y": 1085, "icone": "etoile"}, {"mot": "bad", "label": "Bad schools", "x": 590, "y": 1085, "icone": "dossier"}]),
'''),
    ('''                    row("because it wasn't", None, ["it:because it wasn't"], "punch", 3, "end", "la leçon"),
''', '''                    row("because it wasn't", None, ["it:because it wasn't"], "punch", 3, "end", "la leçon, sur John en plein cadre", plein=True),
'''),
])
print("ok")
