from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")


def patch(path: Path, pairs: list) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {path.name} : {old[:80]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch(ROOT / "tools/fx_rl.py", [
    ('''def stack(cid: str, lines: list, start: float, end: float, track: int, top: int, world: str, keywords: set) -> str:
''', '''def stack(cid: str, lines: list, start: float, end: float, track: int, top: int, world: str, keywords: set, wide: bool = False) -> str:
'''),
    ('''        width = PAPER_WIDTH if world == "paper" else TEXT_WIDTH
''', '''        width = PAPER_WIDTH if world == "paper" and not wide else TEXT_WIDTH
'''),
    ('''        fit = f' style="--fs:{int(min(170, width / (chars * SERIF_RATIO)))}px"' if size in ("xl", "vert") else ""
''', '''        fit = f' style="--fs:{int(min(170, width / (chars * SERIF_RATIO)))}px"' if size in ("xl", "vert", "it") else ""
'''),
    ('''f'<div class="stk {world}" style="top:{top}px">{"".join(out)}</div>', f"layer{blend}")
''', '''f'<div class="stk {world}{" wide" if wide else ""}" style="top:{top}px">{"".join(out)}</div>', f"layer{blend}")
'''),
])

patch(ROOT / "tools/montage_rl.py", [
    ('MAX_BLOCK_S = 2.6\n', 'MAX_BLOCK_S = 1.9\n'),
])

patch(ROOT / "tools/style_rl.py", [
    ('''    for font in ("georgiaz.ttf", "consolab.ttf"):
''', '''    for font in ("georgiaz.ttf", "consolab.ttf", "impact.ttf", "constani.ttf"):
'''),
    ('''        fx = row.get("fx") or {}
        if fx.get("type") not in (*MATTE_TYPES, "suivi"):
            continue
        first, last = words[row["first"]], words[row["last"]]
''', '''        fx = row.get("fx") or {}
        if fx.get("type") not in (*MATTE_TYPES, "suivi") or fx.get("vide") or fx.get("sans_personne"):
            continue
        first, last = words[row["first"]], words[row["last"]]
'''),
    ('''        if fx and fx["type"] in MATTE_TYPES:
            start = block_at(row["t0"], blocks)["t0"]
''', '''        if fx and fx["type"] in (*MATTE_TYPES, "panneau"):
            start = block_at(row["t0"], blocks)["t0"]
'''),
    ('''"matte": not (fx.get("vide") or (fx.get("sans_personne") and fx.get("image") and image_path(clip, fx["image"])))})
''', '''"matte": not (fx.get("vide") or fx.get("sans_personne") or fx["type"] == "panneau")})
'''),
    ('''        world = "paper" if fx.get("type") == "papier" or row.get("monde") == "papier" else "real"
''', '''        world = "paper" if fx.get("type") == "papier" or row.get("monde") == "papier" else "real"
        wide = world == "paper" and bool(row.get("y"))
'''),
    ('''            out.append(X.stack(f"tx{i}", explicit_lines(row, spoken), spoken[0]["start"], end, track, top, world, keywords))
''', '''            out.append(X.stack(f"tx{i}", explicit_lines(row, spoken), spoken[0]["start"], end, track, top, world, keywords, wide))
'''),
    ('''    for window in windows:
        row = rows[window["row"]]
        fx, start, end, n = row["fx"], window["start"], window["end"], window["id"]
        head = head_in(window, faces)
''', '''    for i, row in enumerate(rows):
        if row.get("puces"):
            end = block_at(row["t1"] - .02, blocks)["t1"]
            items = [(c["label"], c["x"], c["y"], word_time(rows, i, c["mot"]), c["icone"]) for c in row["puces"]]
            layers.append(H.chips(f"chips{i}", items, row["t0"], end, track))
            track += 1
        if row.get("carte"):
            card = row["carte"]
            end = block_at(row["t1"] - .02, blocks)["t1"]
            values = [(v["texte"], word_time(rows, i, v["mot"]) if v.get("mot") else row["t0"] + v["apres"]) for v in card["valeurs"]]
            layers.append(H.glass_card(f"card{i}", card["titre"], values, row["t0"], end, track, card.get("y", CARD_TOP), row["t1"] - row["t0"]))
            track += 1
    for window in windows:
        row = rows[window["row"]]
        fx, start, end, n = row["fx"], window["start"], window["end"], window["id"]
        head = head_in(window, faces)
'''),
    ('''        if kind == "derriere":
            layers.append(X.behind(f"big{n}", fx["mot"], fx.get("couleur", "or"), start, end, track, head))
''', '''        if kind == "derriere" and fx.get("style") == "chrome":
            layers.append(H.chrome_word(f"big{n}", fx["mot"], start, end, track, X.Z_BEHIND, None if fx.get("vide") else head))
        elif kind == "derriere":
            layers.append(X.behind(f"big{n}", fx["mot"], fx.get("couleur", "or"), start, end, track, head))
        elif kind == "panneau":
            layers.append(H.ribbed(f"panel{n}", start, end, track))
            track += 1
            if fx.get("noeuds"):
                nodes = [(node["label"], word_time(rows, window["row"], node["mot"], fx.get("etendre", 0))) for node in fx["noeuds"]]
                layer, frames = H.path_nodes(f"path{n}", nodes, start, end, track)
                layers.append(layer)
                keyframes += frames
            if fx.get("grille"):
                waves = waves_of(rows, window["row"], fx)
                layers.append(H.dot_grid(f"grid{n}", waves, start, end, track))
'''),
    ('''            if found:
                wrapper = "reveal" if fx.get("revele") else "fadein"
''', '''            if fx.get("dessin") == "parking_plein":
                layers.append(H.parking_full(f"lot{n}", start, end, track, word_time(rows, window["row"], "full"), word_time(rows, window["row"], "line", 1)))
            elif fx.get("dessin") == "parking_vide":
                layer, frames = H.parking_empty(f"lot{n}", start, end, track, word_time(rows, window["row"], "into"), word_time(rows, window["row"], "out", 1))
                layers.append(layer)
                keyframes += frames
            if found:
                wrapper = "reveal" if fx.get("revele") else "fadein"
'''),
    ('''def free_moment''' if False else '''def visible_runs(blocks: list, windows: list) -> list:
''', '''def word_time(rows: list, index: int, token: str, reach: int = 0) -> float:
    """Instant du mot `token` dans la ligne `index` ou dans les `reach` lignes suivantes."""
    for row in rows[index:index + reach + 1]:
        for word in row["_words"]:
            if C.token(word["text"]) == token:
                return word["start"]
    raise ValueError(f"mot absent de la carte : {token}")


def waves_of(rows: list, index: int, fx: dict) -> list:
    """Chaque occurrence du mot de `grille` déclenche une vague de points."""
    spoken = [w for row in rows[index:index + fx.get("etendre", 0) + 1] for w in row["_words"]]
    return [w["start"] for w in spoken if C.token(w["text"]) == fx["grille"]]


def extra_events(rows: list) -> list:
    """Événements qui ne changent pas de ligne : un nœud, une vague de points, une puce."""
    found = []
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        reach = fx.get("etendre", 0)
        found += [word_time(rows, i, node["mot"], reach) for node in fx.get("noeuds", [])]
        found += waves_of(rows, i, fx) if fx.get("grille") else []
        found += [word_time(rows, i, chip["mot"]) for chip in row.get("puces", [])]
    return found


def visible_runs(blocks: list, windows: list) -> list:
'''),
    ('''    papers = [w for w in windows if w["kind"] == "papier"]
''', '''    papers = [w for w in windows if w["kind"] in ("papier", "panneau")]
'''),
    ('''    out = list(rows)
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        if fx.get("vide") and not image_path(clip, fx["image"]):
            for k in range(i, i + fx.get("etendre", 0) + 1):
                out[k] = {key: value for key, value in out[k].items() if key not in ("fx", "y", "monde")}
    return out
''', '''    out = list(rows)
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        if fx.get("image") and not image_path(clip, fx["image"]):
            for k in range(i, i + fx.get("etendre", 0) + 1):
                out[k] = {**out[k], "y": PAPER_MIDDLE}
    return out
'''),
    ('''    """Image pas encore fournie sur un passage sans personne : pas de page vide, seul le texte reste."""
''', '''    """Image pas encore fournie : la page crème reste, avec le texte au milieu plutôt qu'en bas."""
'''),
    ('''    accents = [{"t": round(r["t0"], 2), "kind": (r.get("fx") or {}).get("type", r.get("camera"))} for r in rows
               if r.get("fx") or r.get("camera") not in (None, False, "aucune")]
''', '''    accents = [{"t": round(r["t0"], 2), "kind": (r.get("fx") or {}).get("type", r.get("camera"))} for r in rows
               if r.get("fx") or r.get("camera") not in (None, False, "aucune")]
    accents += [{"t": round(at, 2), "kind": "détail"} for at in extra_events(rows)]
'''),
    ('''<style>{B.CSS}{X.FX_CSS}{keyframes}</style>''', '''<style>{B.CSS}{X.FX_CSS}{H.HYBRID_CSS}{keyframes}</style>'''),
    ('PAPER_TOP = 500\n', 'PAPER_TOP = 500\nPAPER_MIDDLE = 760\nCARD_TOP = 1400\n'),
    ('import fx_rl as X\n', 'import fx_rl as X\nimport hybrid_rl as H\n'),
    ('''        if fx.get("type") in PERSON_FX and not fx.get("vide") and any(E.inside(w["source"], holes) for w in spoken):
''', '''        if fx.get("type") in PERSON_FX and not fx.get("vide") and not fx.get("sans_personne") and any(E.inside(w["source"], holes) for w in spoken):
'''),
])
print("ok")
