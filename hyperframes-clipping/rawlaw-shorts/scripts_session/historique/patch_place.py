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


patch("cartes/a14s.yaml", [
    ('  - [3131.88, 3136.30, john]\n', '  - [3131.88, 3135.15, john]\n  - [3135.15, 3136.30, split]\n'),
    ('    fx: {type: suivi, zone: menton, label: DOUBLE CHIN}\n', '    fx: {type: suivi, zone: menton, label: DOUBLE CHIN, depart: double}\n'),
    ('    fx: {type: suivi, zone: visage, label: FAT FACE}\n', '    fx: {type: suivi, zone: visage, label: FAT FACE, depart: fat}\n'),
    ('    fx: {type: suivi, zone: tete, label: BIG HEAD}\n', '    fx: {type: suivi, zone: tete, label: BIG HEAD, depart: big}\n'),
    ('    fx: {type: papier, dessin: iceberg}\n', '    fx: {type: papier, image: iceberg, decalage: 130, revele: oui}\n'),
    ('    animation: "monde papier, l\'hôte en silhouette, l\'iceberg se révèle sous la ligne d\'eau"\n    graphique: iceberg dessiné\n    image_ia: "à remplacer par une image si besoin"\n',
     '    animation: "monde papier, l\'hôte en silhouette, la masse de l\'iceberg se révèle sous la ligne d\'eau"\n    graphique: non\n    image_ia: "iceberg.jpg"\n'),
    ('    fx: {type: papier, dessin: ecran}\n    texte: ["sm:people that get to be", "xl:behind", "md:a screen"]\n    animation: "monde papier, silhouette derrière un cadre d\'écran"\n    graphique: écran générique\n    image_ia: "silhouette sans visage éclairée par un écran"\n',
     '    fx: {type: papier, image: silhouette_ecran, decalage: -180, sans_personne: oui, etendre: 1}\n    y: 1330\n    texte: ["sm:people that get to be", "xl:behind", "md:a screen"]\n    animation: "la figure encapuchonnée derrière l\'écran, jamais John : il parle des autres"\n    graphique: non\n    image_ia: "silhouette_ecran.jpg"\n'),
    ('  - phrase: "and anonymous"\n    role: affirmation\n    texte: ["sm:and", "xl:anonymous"]\n    animation: "retour au plan réel"\n',
     '  - phrase: "and anonymous"\n    role: affirmation\n    monde: papier\n    y: 1330\n    texte: ["sm:and", "xl:anonymous"]\n    animation: "la figure reste : c\'est elle, l\'anonyme"\n'),
    ('    animation: "le corps de John se couvre d\'écailles vertes, visage intact"\n    graphique: texture d\'écailles\n    image_ia: "peau d\'alligator en gros plan, à utiliser comme texture"\n',
     '    animation: "le corps de John se couvre de vraie peau d\'alligator, visage intact"\n    graphique: non\n    image_ia: "alligator_peau.jpg"\n'),
])

patch("tools/fx_rl.py", [
    ('BIG_WIDTH = 1000\nBIG_TOP = 172\n', 'BIG_WIDTH = 880\nBIG_TOP = 92\nBIG_MAX = 215           # le mot géant s\'arrête au-dessus du logo\n'),
    ('''    size = int(min(BIG_WIDTH / (max(len(word), 1) * CAPS_RATIO), 330))
''', '''    size = int(min(BIG_WIDTH / (max(len(word), 1) * CAPS_RATIO), BIG_MAX))
'''),
    ('.paperbg {{ position: absolute; inset: 0; background: {CREAM}; animation: paper-in .13s steps(1, end) both; }}',
     '.paperbg {{ position: absolute; inset: 0; background: var(--paper, {CREAM}); animation: paper-in .13s steps(1, end) both; }}'),
    ('@keyframes paper-in {{ 0% {{ background: #000; }} 100% {{ background: {CREAM}; }} }}',
     '@keyframes paper-in {{ 0% {{ background: #000; }} 100% {{ background: var(--paper, {CREAM}); }} }}\n'
     '.fullimg {{ position: absolute; left: 0; width: 1080px; height: auto; animation: img-push 4s linear both; transform-origin: 50% 60%; }}\n'
     '@keyframes img-push {{ from {{ transform: scale(1); }} to {{ transform: scale(1.05); }} }}\n'
     '.reveal {{ position: absolute; inset: 0; animation: reveal-in .75s cubic-bezier(.3,.7,.2,1) both; }}\n'
     '@keyframes reveal-in {{ from {{ clip-path: inset(0 0 44% 0); }} to {{ clip-path: inset(0 0 0 0); }} }}\n'
     '.fadein {{ position: absolute; inset: 0; animation: fade-in .25s ease-out both; }}\n'
     '@keyframes fade-in {{ from {{ opacity: 0; }} to {{ opacity: 1; }} }}\n'
     '.credit2 {{ position: absolute; left: 90px; top: 492px; font: 700 30px/1.2 "UI"; color: #fff; text-shadow: 0 2px 8px rgba(0,0,0,.85); }}'),
    ('.hud b {{ position: absolute; left: 0; top: -62px; font: 700 48px/1 "Mono";', '.hud.under b {{ top: auto; bottom: -62px; }}\n.hud b {{ position: absolute; left: 0; top: -62px; font: 700 48px/1 "Mono";'),
    ('''def hud(cid: str, label: str, start: float, end: float, track: int, points: list, size: tuple) -> tuple:
''', '''def hud(cid: str, label: str, start: float, end: float, track: int, points: list, size: tuple, under: bool = False) -> tuple:
'''),
    ('''    box = (f'<div class="hud" style=''', '''    box = (f'<div class="hud{" under" if under else ""}" style='''),
])

patch("tools/style_rl.py", [
    ('''            start = block_at(row["t0"], blocks)["t0"]
            end = block_at(row["t1"] - .02, blocks)["t1"]
            windows.append({"id": i, "row": i, "kind": fx["type"], "start": round(start, 3), "end": round(end, 3)})
''', '''            start = block_at(row["t0"], blocks)["t0"]
            last = rows[i + fx.get("etendre", 0)]
            end = block_at(last["t1"] - .02, blocks)["t1"]
            windows.append({"id": i, "row": i, "kind": fx["type"], "start": round(start, 3), "end": round(end, 3),
                            "matte": not fx.get("sans_personne")})
'''),
    ('''        world = "paper" if fx.get("type") == "papier" else "real"
''', '''        world = "paper" if fx.get("type") == "papier" or row.get("monde") == "papier" else "real"
'''),
    ('''            top = PAPER_TOP if world == "paper" else TEXT_TOP[block_at(row["t0"], blocks)["layout"]]
''', '''            top = row.get("y") or (PAPER_TOP if world == "paper" else TEXT_TOP[block_at(row["t0"], blocks)["layout"]])
'''),
    ('''def zone_point(face: dict, zone: str) -> tuple:
    if zone == "menton":
        return face["x"], face["mouth_y"] + face["h"] * .22
''', '''def zone_point(face: dict, zone: str) -> tuple:
    if zone == "menton":
        return face["x"], face["mouth_y"] + face["h"] * .34
'''),
    ('''    return {"menton": (head["w"] * 1.0, head["h"] * .52), "visage": (head["w"] * 1.15, head["h"] * 1.2),
            "tete": (head["w"] * 1.5, head["h"] * 1.5)}[zone]
''', '''    return {"menton": (head["w"] * .95, head["h"] * .42), "visage": (head["w"] * 1.15, head["h"] * 1.2),
            "tete": (head["w"] * 1.35, head["h"] * 1.4)}[zone]
'''),
    ('''    start = row["t0"]
    end = min(rows[i + 1]["t0"] if i + 1 < len(rows) else row["t1"], block_at(row["t1"] - .02, blocks)["t1"])
''', '''    spoken = row["_words"]
    start = next((w["start"] for w in spoken if C.token(w["text"]) == fx.get("depart")), row["t0"])     # le cadre arrive sur le mot, pas avant
    end = min(rows[i + 1]["t0"] if i + 1 < len(rows) else row["t1"], block_at(row["t1"] - .02, blocks)["t1"])
'''),
    ('''    points = sorted({(min(max(f["t"], start), end), zone_point(f, fx["zone"])[0], max(zone_point(f, fx["zone"])[1], lowest)) for f in inside})
    return X.hud(f"hud{i}", fx["label"], start, end, track, points, size)
''', '''    widest = K.OUT_W - HUD_SIDE_MARGIN - size[0] / 2
    points = sorted({(min(max(f["t"], start), end), min(zone_point(f, fx["zone"])[0], widest), max(zone_point(f, fx["zone"])[1], lowest))
                     for f in inside})
    return X.hud(f"hud{i}", fx["label"], start, end, track, points, size, fx["zone"] == "menton")
'''),
    ('HUD_TOP_MARGIN = 230 ', 'HUD_SIDE_MARGIN = 40\nHUD_TOP_MARGIN = 230 '),
    ('''def drawing(kind: str) -> tuple:
    if kind == "iceberg":
        return f'<div class="down">{X.iceberg_svg()}</div>', X.Z_BEHIND
    if kind == "ecran":
        return f'<div class="down">{X.screen_svg()}</div>', X.Z_FRONT
    return "", X.Z_BEHIND


''', '''def prepare_image(name: str, clip_dir: Path) -> str:
    """Image IA réduite à la largeur du clip ; renvoie la couleur de son papier, pour fondre les bords dans le monde crème."""
    source = cv2.imread(str(ROOT / "assets" / "ia" / IMAGE_FOLDER / f"{name}.jpg"))
    height = round(source.shape[0] * K.OUT_W / source.shape[1])
    cv2.imwrite(str(clip_dir / "assets" / "img" / f"{name}.jpg"), cv2.resize(source, (K.OUT_W, height), interpolation=cv2.INTER_AREA),
                [cv2.IMWRITE_JPEG_QUALITY, 92])
    blue, green, red = np.median(source[:40].reshape(-1, 3), axis=0)
    return f"#{int(red):02x}{int(green):02x}{int(blue):02x}"


'''),
    ('''def fx_layers(rows: list, windows: list, faces: list, blocks: list) -> tuple:
''', '''def fx_layers(rows: list, windows: list, faces: list, blocks: list, clip_dir: Path) -> tuple:
'''),
    ('''        layers.append(X.person(f"person{n}", src, start, end, track, cls))
        track += 1
''', '''        if window.get("matte", True):
            layers.append(X.person(f"person{n}", src, start, end, track, cls))
            track += 1
'''),
    ('''            layers.append(X.layer(f"paper{n}", start, end, track, X.Z_PAPER, '<div class="paperbg"></div>'))
            track += 1
            body, depth = drawing(fx.get("dessin", ""))
            if body:
                layers.append(X.layer(f"draw{n}", start, end, track, depth, body))
''', '''            paper = prepare_image(fx["image"], clip_dir) if fx.get("image") else X.CREAM
            layers.append(X.layer(f"paper{n}", start, end, track, X.Z_PAPER, f'<div class="paperbg" style="--paper:{paper}"></div>'))
            track += 1
            if fx.get("image"):
                wrapper = "reveal" if fx.get("revele") else "fadein"
                picture = f'<img class="fullimg" src="assets/img/{fx["image"]}.jpg" alt="" style="top:{fx.get("decalage", 0)}px">'
                layers.append(X.layer(f"draw{n}", start, end, track, X.Z_BEHIND, f'<div class="{wrapper}">{picture}</div>'))
'''),
    ('''    fx, keyframes = fx_layers(rows, windows, faces, blocks)
''', '''    fx, keyframes = fx_layers(rows, windows, faces, blocks, clip_dir)
'''),
    ('''    last = edges[-1]["layout"]
    credit_top = 860 if last.startswith("split") else 1500
    credit = X.layer("credit", duration - 2.0, duration, 95, X.Z_TEXT + 5,
                     f'<div class="credit" style="top:{credit_top}px">From the Raw Law Media podcast</div>')
    chip = X.layer("hook", 0, 2.3, 96, X.Z_TEXT + 5, f'<div class="hook"><i>{B.html.escape(card["sujet"])}</i></div>')
''', '''    credit = X.layer("credit", duration - 2.0, duration, 95, X.Z_TEXT + 5, '<div class="credit2">From the Raw Law Media podcast</div>')
'''),
    ('''*tag_html, credit, chip, mark, voice,''', '''*tag_html, credit, mark, voice,'''),
    ('TRACK_TEXT, TRACK_FX = 20, 40\n', 'TRACK_TEXT, TRACK_FX = 20, 40\nIMAGE_FOLDER = "a14s"\n'),
])

patch("tools/matte_rl.py", [
    ('''def scale_texture() -> np.ndarray:
    """Écailles vertes procédurales : un pavage décalé, plus sombre sur les bords de chaque écaille."""
    ys, xs = np.mgrid[0:HEIGHT, 0:WIDTH].astype(np.float32)
    row = np.floor(ys / SCALE_CELL)
    shifted = xs + (row % 2) * SCALE_CELL / 2
    u = (shifted % SCALE_CELL) / SCALE_CELL - .5
    v = (ys % SCALE_CELL) / SCALE_CELL - .5
    relief = 1 - np.clip(np.sqrt(u * u + v * v) * 1.7, 0, 1)
    noise = cv2.GaussianBlur(np.random.default_rng(7).random((HEIGHT, WIDTH), dtype=np.float32), (0, 0), 3)
    shade = (.35 + .85 * relief + (noise - .5) * .5)[..., None]
    return np.clip(np.array([52, 118, 44], np.float32) * shade, 0, 255)
''', '''def scale_texture() -> np.ndarray:
    """Peau d'alligator de la carte, à la taille du clip."""
    image = cv2.imread(str(SKIN_IMAGE))
    return cv2.resize(image, (WIDTH, HEIGHT), interpolation=cv2.INTER_AREA).astype(np.float32)
'''),
    ('SCALE_CELL = 46\n', 'SKIN_IMAGE = ROOT / "assets" / "ia" / "a14s" / "alligator_peau.jpg"\n'),
    ('''    covered = np.clip(SCALES * (.25 + 1.5 * light), 0, 255)      # les plis, les mains et les ombres restent visibles
''', '''    covered = np.clip(SCALES * (.7 + .9 * light), 0, 255)      # les plis, les mains et les ombres restent visibles
'''),
    ('''    for window in windows:
        began = time.time()
''', '''    for window in [w for w in windows if w.get("matte", True)]:
        began = time.time()
'''),
])
print("ok")
