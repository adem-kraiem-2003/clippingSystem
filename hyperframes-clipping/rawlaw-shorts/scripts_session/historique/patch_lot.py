from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")


def patch(name: str, pairs: list) -> None:
    path = ROOT / name
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in text:
            raise SystemExit(f"introuvable dans {name} : {old[:70]}")
        text = text.replace(old, new)
    path.write_text(text, encoding="utf-8")


patch("tools/edit_rl.py", [
    ('''def source_words(start: float, end: float) -> list:
    words = json.loads((ROOT / "source" / "words_aligned.json").read_text(encoding="utf-8"))
    return [w for w in words if start <= w["start"] < end]
''', '''def joined(words: list) -> list:
    """Whisper coupe certains mots en deux (« 1 ,000 », « drive -thru », « M &Ms ») : on les recolle pour l'affichage."""
    out = []
    for word in words:
        if out and word["text"][0] in JOINERS and len(word["text"]) > 1 and word["start"] - out[-1]["end"] < JOIN_GAP_S:
            out[-1] = {**out[-1], "text": out[-1]["text"] + word["text"], "end": word["end"]}
        else:
            out.append(dict(word))
    return out


def source_words(start: float, end: float, fixes: dict = None) -> list:
    words = json.loads((ROOT / "source" / "words_aligned.json").read_text(encoding="utf-8"))
    fixes = fixes or {}
    inside_words = joined([w for w in words if start <= w["start"] < end])
    return [{**w, "text": fixes.get(round(w["start"], 2), w["text"])} for w in inside_words]
'''),
    ('''AUDIO_FADE_S = 0.008
''', '''AUDIO_FADE_S = 0.008
JOINERS = "-,.&'"
JOIN_GAP_S = 0.4
'''),
    ('''    words = source_words(start, end)
    opening = card.get("ouverture")
''', '''    words = source_words(start, end, card.get("corriger"))
    opening = card.get("ouverture")
'''),
])

patch("tools/carte_rl.py", [
    ('''def load(name: str) -> dict:
    return yaml.safe_load((ROOT / "cartes" / f"{name}.yaml").read_text(encoding="utf-8"))
''', '''def load(name: str) -> dict:
    card = yaml.safe_load((ROOT / "cartes" / f"{name}.yaml").read_text(encoding="utf-8"))
    card.setdefault("hote", [])
    card.setdefault("mots_cles", [])
    return card
'''),
    ('''    rows, cursor = [], 0
    for line in card["lignes"]:
        first, last = locate(line["phrase"], words, cursor)
        rows.append({**line, "t0": words[first]["start"], "t1": words[last]["end"], "first": first, "last": last})
        cursor = first + 1
    return rows
''', '''    rows, cursor = [], 0
    for line in card["lignes"]:
        first, last = locate(line["phrase"], words, cursor)
        if first > cursor:
            rows.append(plain_row(words, cursor, first - 1))
        rows.append({**line, "t0": words[first]["start"], "t1": words[last]["end"], "first": first, "last": last})
        cursor = last + 1
    if cursor < len(words):
        rows.append(plain_row(words, cursor, len(words) - 1))
    return rows


def plain_row(words: list, first: int, last: int) -> dict:
    """Mots sans ligne dans la carte : ils restent affichés, en texte simple."""
    phrase = " ".join(w["text"] for w in words[first:last + 1])
    return {"phrase": phrase, "role": "texte", "camera": "aucune", "t0": words[first]["start"], "t1": words[last]["end"],
            "first": first, "last": last}
'''),
])

patch("tools/matte_rl.py", [
    ('''SCALES = scale_texture()
''', '''SCALES = scale_texture() if SKIN_IMAGE.is_file() else None
'''),
])

patch("tools/style_rl.py", [
    ('''def fx_windows(rows: list, blocks: list) -> list:
''', '''def image_path(clip: str, name: str):
    return next(iter(sorted((ROOT / "assets" / "ia" / clip).glob(f"{name}.*"))), None)


def auto_frames(card: dict, rows: list, words: list) -> list:
    """Un effet sur la personne demande un plein cadre : on l'impose à la phrase, selon qui parle."""
    frames = []
    for row in rows:
        fx = row.get("fx") or {}
        if fx.get("type") not in (*MATTE_TYPES, "suivi"):
            continue
        first, last = words[row["first"]], words[row["last"]]
        start, end = first["source"] - .06, last["source"] + last["end"] - last["start"] + .06
        who = M.speaker((start + end) / 2, card)
        frames.append([start, end, "host" if who == "host" else "john"])
    return frames


def fx_windows(rows: list, blocks: list, clip: str) -> list:
'''),
    ('''                            "matte": not fx.get("sans_personne")})
''', '''                            "matte": not (fx.get("sans_personne") and fx.get("image") and image_path(clip, fx["image"]))})
'''),
    ('''    shots = B.shot_list(*card["source"])
''', '''    card["cadres"] = card.get("cadres", []) + auto_frames(card, rows, montage.words)
    shots = B.shot_list(*card["source"])
'''),
    ('''    (clip_dir / "windows.json").write_text(json.dumps(fx_windows(rows, blocks)), encoding="utf-8")
''', '''    (clip_dir / "windows.json").write_text(json.dumps(fx_windows(rows, blocks, card["clip"])), encoding="utf-8")
'''),
    ('''{len(fx_windows(rows, blocks))} passages à détourer")
''', '''{len(fx_windows(rows, blocks, card["clip"]))} passages à détourer")
'''),
    ('''def prepare_image(name: str, clip_dir: Path) -> str:
    """Image IA réduite à la largeur du clip ; renvoie la couleur de son papier, pour fondre les bords dans le monde crème."""
    source = cv2.imread(str(ROOT / "assets" / "ia" / IMAGE_FOLDER / f"{name}.jpg"))
''', '''def prepare_image(name: str, clip_dir: Path):
    """Image IA réduite à la largeur du clip ; renvoie la couleur de son papier, pour fondre les bords dans le monde crème.
    Sans image pour l'instant, renvoie None : le passage reste en monde papier, avec la silhouette."""
    path = image_path(clip_dir.name, name)
    if path is None:
        print(f"  image manquante : {name}")
        return None
    source = cv2.imread(str(path))
'''),
    ('''            paper = prepare_image(fx["image"], clip_dir) if fx.get("image") else X.CREAM
            layers.append(X.layer(f"paper{n}", start, end, track, X.Z_PAPER, f'<div class="paperbg" style="--paper:{paper}"></div>'))
            track += 1
            if fx.get("image"):
''', '''            found = prepare_image(fx["image"], clip_dir) if fx.get("image") else None
            layers.append(X.layer(f"paper{n}", start, end, track, X.Z_PAPER, f'<div class="paperbg" style="--paper:{found or X.CREAM}"></div>'))
            track += 1
            if found:
'''),
    ('''    windows = fx_windows(rows, blocks)
''', '''    windows = fx_windows(rows, blocks, card["clip"])
'''),
    ('''    tags = M.tag_list(card, words)
''', '''    tags = auto_tags(card, words, edges, windows)
'''),
    ('''def report(clip_dir: Path, card: dict, state: dict, windows: list) -> None:
''', '''def free_moment(at: float, windows: list) -> float:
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


def report(clip_dir: Path, card: dict, state: dict, windows: list) -> None:
'''),
    ('HUD_SIDE_MARGIN = 40\n', 'HUD_SIDE_MARGIN = 40\nTAG_FULL, TAG_TOP, TAG_BOTTOM, TAG_S = 1040, 850, 1420, 2.2\n'),
    ('''if __name__ == "__main__":
    {"base": stage_base, "page": stage_page}[sys.argv[2]](sys.argv[1])
''', '''def stage_check(name: str) -> None:
    """Contrôle à blanc d'une carte, sans rendu : chaque mot affiché doit être un mot dit."""
    card = C.load(name)
    montage = E.build_montage(card)
    rows = C.resolve(card, montage.words)
    for row in rows:
        if row.get("texte"):
            explicit_lines(row, row_words(row, montage.words))
    effects = [(row.get("fx") or {}).get("type") for row in rows if row.get("fx")]
    images = sorted({row["fx"]["image"] for row in rows if (row.get("fx") or {}).get("image")})
    print(f"{card['clip']}: {montage.duration:.1f} s, {len(rows)} lignes, {len(effects)} effets {effects}, images {images}")


if __name__ == "__main__":
    {"base": stage_base, "page": stage_page, "check": stage_check}[sys.argv[2]](sys.argv[1])
'''),
])
patch("tools/montage_rl.py", [
    ('''MAX_SOUNDS = 9
''', '''HOST_TAG = "Raw Law Media podcast host"
MAX_SOUNDS = 9
'''),
])
print("ok")
