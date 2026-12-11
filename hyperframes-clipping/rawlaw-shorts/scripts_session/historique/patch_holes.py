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


patch(ROOT / "tools/build_rl.py", [
    ('''def shot_list(start: float, end: float) -> list:
''', '''def black_spans(start: float, end: float) -> list:
    """Le master contient des trous noirs de quelques secondes : le son continue, l'image manque."""
    shots = json.loads((ROOT / "review" / "shots.json").read_text())
    return [(exact_cut(s["start"]), exact_cut(s["end"])) for s in shots if s["group"] == BLACK_GROUP and s["end"] > start and s["start"] < end]


def shot_list(start: float, end: float) -> list:
'''),
    ('''def exact_cut(rough: float) -> float:
''', '''BLACK_GROUP = 2


def exact_cut(rough: float) -> float:
'''),
])

patch(ROOT / "tools/montage_rl.py", [
    ('''    marks = [s["start"] for s in shots] + [t for c in card.get("cadres", []) for t in c[:2]]
''', '''    holes = B.black_spans(*card["source"])
    marks = [s["start"] for s in shots] + [t for c in card.get("cadres", []) for t in c[:2]] + [t for hole in holes for t in hole]
'''),
    ('''                           "who": speaker((left + right) / 2, card)})
''', '''                           "who": speaker((left + right) / 2, card), "noir": E.inside((left + right) / 2, holes)})
'''),
    ('''        forced = None if block["solo"] and forced not in SOLO else forced      # le plan seul ne contient pas l'hôte ni le plan large
''', '''        forced = None if block["solo"] and forced not in SOLO else forced      # le plan seul ne contient pas l'hôte ni le plan large
        forced = "john" if block.get("noir") else forced
'''),
    ('''    eyes = FR.median_eyes(B.MASTER, block["src"], end, 2)
    known["pair"] = eyes or known.get("pair") or FR.median_eyes(B.MASTER, block["src"] - 2, end + 2, 2)
''', '''    eyes = [] if block.get("noir") else FR.median_eyes(B.MASTER, block["src"], end, 2)
    known["pair"] = eyes or known.get("pair") or FR.median_eyes(B.MASTER, block["src"] - 2, end + 2, 2) or FR.median_eyes(B.MASTER, *WIDE_SAMPLE, 2)
'''),
    ('''HOST_TAG_MIN_S = 0.6
''', '''HOST_TAG_MIN_S = 0.6
WIDE_SAMPLE = (2.0, 4.0)
'''),
])

patch(ROOT / "tools/style_rl.py", [
    ('''"matte": not (fx.get("sans_personne") and fx.get("image") and image_path(clip, fx["image"]))})
''', '''"matte": not (fx.get("vide") or (fx.get("sans_personne") and fx.get("image") and image_path(clip, fx["image"])))})
'''),
    ('''def free_moment(at: float, windows: list) -> float:
    """Premier instant après `at` hors du monde papier, où la personne est bien à l'écran."""
    for window in windows:
        if window["kind"] == "papier" and window["start"] - .1 <= at < window["end"]:
            return window["end"] + .05
    return at


def auto_tags(card: dict, words: list, edges: list, windows: list) -> list:
    """Cartouches : John sur ses premiers mots, l'hôte sur les siens ou, s'il ne parle pas, sur son premier plan à l'écran."""
    def speaking(who: str):
        return next((w["start"] for w in words if M.speaker(w["source"], card) == who), None)

    def layout(at: float) -> str:
        return next((e["layout"] for e in edges if e["start"] - .01 <= at < e["end"]), edges[-1]["layout"])

    john = free_moment((speaking("john") or 0) + .1, windows)
    host = speaking("host")
    if host is None:
        host = next((e["start"] for e in edges if e["layout"] in ("split", "split_john", "host")), 0.0)
    host = free_moment(host + .1, windows)
    in_split = {"split", "split_john"}
    return [("John Morgan", TAG_BOTTOM if layout(john) in in_split else TAG_FULL, john, TAG_S),
            (M.HOST_TAG, TAG_TOP if layout(host) in in_split else TAG_FULL, host, TAG_S)]
''', '''def visible_runs(blocks: list, windows: list) -> list:
    """Suites de blocs au même cadre où les personnes sont à l'écran : ni trou noir, ni monde papier."""
    papers = [w for w in windows if w["kind"] == "papier"]
    runs = []
    for block in blocks:
        middle = (block["t0"] + block["t1"]) / 2
        if block.get("noir") or any(w["start"] <= middle < w["end"] for w in papers):
            continue
        if runs and runs[-1]["layout"] == block["layout"] and abs(runs[-1]["end"] - block["t0"]) < .02:
            runs[-1] = {**runs[-1], "end": block["t1"]}
        else:
            runs.append({"start": block["t0"], "end": block["t1"], "layout": block["layout"]})
    return runs


def tag_on(label: str, layouts: tuple, split_top: int, runs: list) -> list:
    """Le cartouche reste sur un seul cadre : il ne doit jamais glisser sur l'autre personne."""
    fitting = [r for r in runs if r["layout"] in layouts]
    if not fitting:
        print(f"  ATTENTION : pas de plan pour le cartouche « {label} »")
        return []
    run = next((r for r in fitting if r["end"] - r["start"] >= TAG_MIN_S), max(fitting, key=lambda r: r["end"] - r["start"]))
    top = split_top if run["layout"] in ("split", "split_john") else TAG_FULL
    return [(label, top, run["start"] + TAG_LEAD_S, min(TAG_S, run["end"] - run["start"] - TAG_LEAD_S))]


def auto_tags(blocks: list, windows: list) -> list:
    runs = visible_runs(blocks, windows)
    return tag_on("John Morgan", ("john", "split", "split_john", *M.SOLO), TAG_BOTTOM, runs) + tag_on(M.HOST_TAG, ("host", "split", "split_john"), TAG_TOP, runs)


def without_missing_images(rows: list, clip: str) -> list:
    """Image pas encore fournie sur un passage sans personne : pas de page vide, seul le texte reste."""
    out = list(rows)
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        if fx.get("vide") and not image_path(clip, fx["image"]):
            for k in range(i, i + fx.get("etendre", 0) + 1):
                out[k] = {key: value for key, value in out[k].items() if key not in ("fx", "y", "monde")}
    return out
'''),
    ('TAG_FULL, TAG_TOP, TAG_BOTTOM, TAG_S = 1040, 850, 1420, 2.2\n', 'TAG_FULL, TAG_TOP, TAG_BOTTOM, TAG_S = 1040, 850, 1420, 2.2\nTAG_MIN_S, TAG_LEAD_S = 1.0, .1\nPERSON_FX = ("derriere", "arc", "ruban", "ecailles", "suivi", "papier")\n'),
    ('''    tags = auto_tags(card, words, edges, windows)
''', '''    tags = auto_tags(blocks, windows)
'''),
    ('''    edges = [{"start": b["t0"], "end": b["t1"], "layout": b["layout"]} for b in blocks]
    sounds = M.plan_sounds(''', '''    sounds = M.plan_sounds('''),
    ('''    rows, blocks, words, duration = state["rows"], state["blocks"], state["words"], state["duration"]
''', '''    blocks, words, duration = state["blocks"], state["words"], state["duration"]
    rows = without_missing_images(state["rows"], card["clip"])
'''),
    ('''    effects = [(row.get("fx") or {}).get("type") for row in rows if row.get("fx")]
''', '''    holes = B.black_spans(*card["source"])
    for row in rows:
        fx = row.get("fx") or {}
        spoken = row_words(row, montage.words)
        if fx.get("type") in PERSON_FX and not fx.get("vide") and any(E.inside(w["source"], holes) for w in spoken):
            raise ValueError(f"effet sur la personne dans un trou noir du master : « {row['phrase']} »")
    effects = [(row.get("fx") or {}).get("type") for row in rows if row.get("fx")]
'''),
])

patch(SCRATCH / "make_cards.py", [
    ('''def img(name, shift=0, extend=0):
    fx = {"type": "papier", "image": name, "decalage": shift, "sans_personne": True}
''', '''def img(name, shift=0, extend=0, vide=False):
    fx = {"type": "papier", "image": name, "decalage": shift, "sans_personne": True}
    if vide:
        fx["vide"] = True
'''),
    # f03 : trois trous noirs du master, plus d'effet sur la personne à ces endroits
    ('''                    row("one different turn changes everything", RUBAN, ["md:one different turn", "xl:changes everything"], "poussee", 2, "statement", "la promesse de l'histoire"),
                    row("and what i know is that there were 1,000 left turns 1,000 right turns 1,000 u-turns and", img("chemins", 0), ["sm:and what i know is that there were", "md:1,000 left turns", "md:1,000 right turns", "md:1,000 u-turns", "sm:and"], son="transition", why="des chemins qui se séparent", y=1240),
''', '''                    row("one different turn", None, ["xl:one different turn"], "aucune", 2, "statement", "le mot arrive sur le noir du master, puis John apparaît"),
                    row("changes everything", RUBAN, ["xl:changes everything"], "poussee", 2, None, "la promesse de l'histoire"),
                    row("and what i know is that there were 1,000 left turns 1,000 right turns 1,000 u-turns and", img("chemins", 0, 1, True), ["sm:and what i know is that there were", "md:1,000 left turns", "md:1,000 right turns", "md:1,000 u-turns", "sm:and"], son="transition", why="des chemins qui se séparent, l'image couvre le trou noir", y=1240),
                    row("one turn one different turn", None, ["md:one turn", "xl:one different turn"], why="le chemin en or", monde="papier", y=1240),
                    row("changes everything", None, ["xl:changes everything"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
'''),
    ('''                    row("but one day i decided to go to mass on a wednesday just to clear my head", big("WEDNESDAY"), ["sm:but one day i decided to go to mass", "xl:on a wednesday", "sm:just to clear my head"], "poussee", 2, None, "le jour qui change tout"),
''', '''                    row("but one day i decided to go to mass on a wednesday just to clear my head", img("eglise", 0, 0, True), ["sm:but one day i decided to go to mass", "xl:on a wednesday", "sm:just to clear my head"], son="transition", why="le jour qui change tout, l'image couvre le trou noir", y=LOW),
'''),
    ('''                    row("and i get a date", None, ["sm:and i get", "xl:a date"], "punch", 2, "payoff", "petite victoire"),
                    row("if i don't go by chance to church that day", big("CHANCE"), ["sm:if i don't go", "xl:by chance", "sm:to church that day"], "poussee", 3, "riser", "le tournant"),
                    row("i don't marry her i don't have my kids i don't have my grandkids", img("famille", 0), ["md:i don't marry her", "md:i don't have my kids", "md:i don't have my grandkids"], son="transition", why="tout ce qui n'aurait pas existé", y=LOW),
                    row("she's the one that would always say go", None, ["sm:she's the one that would always say", "xl:go"], "punch", 3, "end", "la fin touchante"),
''', '''                    row("and i get a date", big("DATE"), ["sm:and i get", "xl:a date"], "punch", 2, "payoff", "petite victoire"),
                    row("if i don't go by chance to church that day", None, ["sm:if i don't go", "xl:by chance", "sm:to church that day"], "aucune", 3, "riser", "le tournant, en grand sur le noir du master"),
                    row("i don't marry her i don't have my kids i don't have my grandkids", img("famille", 0, 0, True), ["md:i don't marry her", "md:i don't have my kids", "md:i don't have my grandkids"], son="transition", why="tout ce qui n'aurait pas existé", y=LOW),
                    row("she's the one that would always say go", big("GO"), ["sm:she's the one that would always say", "xl:go"], "punch", 3, "end", "la fin touchante"),
'''),
    # f04 : la phrase d'ouverture tombe dans un trou noir du master, l'image du lionceau la porte
    ('''                    row("and all they did was be born", big("BORN"), ["sm:and all they did was", "xl:be born"], "punch", 2, "statement", "la chute en premier"),
''', '''                    row("and all they did was be born", img("lion", 0, 0, True), ["sm:and all they did was", "xl:be born"], "aucune", 2, "statement", "la chute en premier, sur le noir du master", y=LOW),
'''),
    ('''                    row("a lion is born and he's the king she's the queen", img("lion", 0), ["md:a lion is born", "md:and he's", "xl:the king", "sm:she's the queen"], son="transition", why="le contraste avec le paresseux", y=LOW),
                    row("and all they did was be born", None, ["sm:and all they did was", "xl:be born"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
''', '''                    row("a lion is born and he's the king she's the queen", img("lion", 0, 1, True), ["md:a lion is born", "md:and he's", "xl:the king", "sm:she's the queen"], son="transition", why="le contraste avec le paresseux", y=LOW),
                    row("and all they did was be born", None, ["sm:and all they did was", "xl:be born"], "aucune", 3, "payoff", "la phrase d'ouverture revient", monde="papier", y=LOW),
'''),
    ('''                    row("because it wasn't", None, ["xl:because it wasn't"], "punch", 3, "end", "la leçon"),
                ]),
    "f06"''', '''                    row("it was all me", big("ME", "rouge"), ["sm:it was all", "xl:me"], "poussee", 3, "riser", "ce qu'on ne peut pas dire"),
                    row("because it wasn't", None, ["xl:because it wasn't"], "punch", 3, "end", "la leçon"),
                ]),
    "f06"'''),
])

patch(SCRATCH / "make_prompts.py", [
    ('''    "f03": [("chemins",''', '''    "f03": [("eglise", "« on a Wednesday »", "A small quiet stone church at the end of a street at dusk, warm light in its stained glass windows, simple cross on the roof, an empty sidewalk in front and a large calendar page shape floating behind the church like a moon, blank with no numbers. The mood is calm and ordinary."),
            ("chemins",'''),
])
print("ok")
