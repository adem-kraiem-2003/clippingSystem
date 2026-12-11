"""Clip au style Ref 1, depuis sa carte. Deux étapes, avec le détourage entre les deux :

    python -X utf8 tools/style_rl.py a14s base
    python tools/matte_rl.py a14s          (Python de clipper)
    python -X utf8 tools/style_rl.py a14s page
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np

import build_rl as B
import carte_rl as C
import compose_rl as K
import edit_rl as E
import drawings_rl as D
import fx_rl as X
import hybrid_rl as H
import lottie_rl as LT
import noto_rl as N
import variete_rl as V
import montage_rl as M
import phone_smj as P

import shorts as S

ROOT = Path(__file__).resolve().parent.parent
FACE_STEP = 4
FACE_MODEL = "D:/tools/models/face_detection_yunet_2023mar.onnx"
MATTE_TYPES = ("derriere", "arc", "papier", "ruban", "ecailles", "chemin")
TEXT_TOP = {"split": 985, "split_john": 985, "solo_cu": 1200, "solo_ms": 1200, "john": 1200, "host": 1200}
PAPER_TOP = 500
PAPER_MIDDLE = 760
FIRST_WAVE_S = .15
SCENE_LEAD_S, SCENE_TAIL_S = .2, .3
LAST_SCENE_S = .5
ADJACENT_S = .36
CARD_TOP = 1290
Z_DIM = 8
ACCENT, TRANSITION = "#F6B90F", "balayage"       # couleur d'accent et transition du clip, lues dans la carte au début de l'étape page
FREEZE_GRAB_S = .02
CARD_TEXT_TOP = 930
HEAD_ZONE = 300
TITLE_TOP, TITLE_TAIL_S, TITLE_MAX_S = 92, .3, 2.6
REVEAL_LEAD_S = .25
LINE_WORDS, LINE_CHARS = 3, 20
HUD_SIDE_MARGIN = 40
TAG_FULL, TAG_TOP, TAG_BOTTOM, TAG_S = 1040, 850, 1420, 2.2
TAG_MIN_S, TAG_LEAD_S = 1.0, .1
PERSON_FX = ("derriere", "arc", "ruban", "ecailles", "suivi", "papier", "chemin")
WORD_TAIL_S = .1
HUD_TOP_MARGIN = 230      # l'étiquette du cadre reste sous la zone des plateformes
TRACK_TEXT, TRACK_FX = 20, 40
GRADE_LUT = np.stack([np.clip(255 * (np.arange(256) / 255) ** gamma * gain, 0, 255) for gamma, gain in
                      ((1.16, .93), (1.08, .97), (1.04, 1.0))], axis=1).astype(np.uint8)   # bleu, vert, rouge : plus chaud et plus dense


def clip_dir_of(card: dict) -> Path:
    return ROOT / "clips" / card["clip"]


def grade(image: np.ndarray) -> np.ndarray:
    return cv2.merge([cv2.LUT(image[:, :, i], GRADE_LUT[:, i]) for i in range(3)])


def detect_faces(video: Path) -> list:
    """Visage principal toutes les FACE_STEP images, dans l'image finale."""
    capture = cv2.VideoCapture(str(video))
    detector = cv2.FaceDetectorYN.create(FACE_MODEL, "", (K.OUT_W, K.OUT_H), .6)
    found, index = [], 0
    while True:
        ok, image = capture.read()
        if not ok:
            break
        if index % FACE_STEP == 0:
            _status, faces = detector.detect(image)
            if faces is not None:
                f = max(faces, key=lambda face: face[3])
                found.append({"t": round(index / K.FPS, 3), "x": float(f[0] + f[2] / 2), "y": float(f[1] + f[3] / 2), "w": float(f[2]),
                              "h": float(f[3]), "mouth_y": float((f[11] + f[13]) / 2)})
        index += 1
    capture.release()
    return found


def block_at(at: float, blocks: list) -> dict:
    return next((b for b in blocks if b["t0"] - .01 <= at < b["t1"]), blocks[-1])


def image_path(clip: str, name: str):
    return next(iter(sorted((ROOT / "assets" / "ia" / clip).glob(f"{name}.*"))), None)


def auto_frames(card: dict, rows: list, words: list) -> list:
    """Un effet sur la personne demande un plein cadre : on l'impose à la phrase, selon qui parle."""
    frames = []
    for row in rows:
        fx = row.get("fx") or {}
        on_person = fx.get("type") in (*MATTE_TYPES, "suivi") and not fx.get("vide") and not fx.get("sans_personne")
        if not on_person and not row.get("plein") and not row.get("cadre") and not row.get("carte"):       # une carte en verre couvrirait le visage en écran partagé
            continue
        first, last = words[row["first"]], words[row["last"]]
        start, end = first["source"] - .06, last["source"] + last["end"] - last["start"] + .06 + row.get("cadre_apres", 0.0)      # `cadre_apres` : parole que l'alignement ne voit pas (chiffre dit en plus de temps)
        who = M.speaker((start + end) / 2, card)
        frames.append([start, end, row.get("cadre") or ("host" if who == "host" else "john")])
    return frames


def fx_windows(rows: list, blocks: list, clip: str) -> list:
    """Plage de chaque effet : du début du bloc où il commence à la fin du bloc où sa phrase s'arrête."""
    windows = []
    for i, row in enumerate(rows):
        fx = row.get("fx")
        if fx and fx["type"] in (*MATTE_TYPES, "panneau"):
            last_index = i + fx.get("etendre", 0)
            last = rows[last_index]
            on_person = not (fx.get("vide") or fx.get("sans_personne") or fx["type"] == "panneau")
            if on_person:
                start = block_at(row["t0"], blocks)["t0"]
                end = block_at(last["t1"] - WORD_TAIL_S, blocks)["t1"]     # la fin d'un mot peut déborder de quelques images sur le bloc suivant
            else:                                                          # sans personne, rien n'oblige à attendre une coupe : l'effet tombe sur le mot
                start, end = max(row["t0"] - SCENE_LEAD_S, 0), last["t1"] + SCENE_TAIL_S
            limit, keep = blocks[-1]["t1"], False
            if not on_person and end >= limit - LAST_SCENE_S:       # la dernière scène porte la chute : elle reste jusqu'à la dernière image
                end, keep = limit, True
            windows.append({"id": i, "row": i, "kind": fx["type"], "start": round(start, 3), "end": round(end, 3), "matte": on_person, "keep": keep})
    return chained(windows)


def tail_windows(windows: list, blocks: list, duration: float) -> list:
    """Un détourage qui va jusqu'au dernier bloc continue sur l'image tenue qui suit."""
    last = blocks[-1]["t1"]
    return [{**w, "end": round(duration, 3)} if w.get("matte") and duration > last and w["end"] >= last - .01 else w for w in windows]


def chained(windows: list) -> list:
    """Deux scènes voisines : la première reste en place sous le balayage de la seconde, sans repasser par la vidéo."""
    out = list(windows)
    for k, (first, second) in enumerate(zip(windows, windows[1:])):
        if is_scene(first) and is_scene(second) and second["start"] - first["end"] < ADJACENT_S:
            out[k] = {**first, "end": round(second["start"] + H.WIPE_S, 3), "stay": True}
    return out


def is_scene(window: dict) -> bool:
    return not window["matte"] or window["kind"] == "papier"


def stage_base(name: str) -> None:
    card = C.load(name)
    clip_dir = clip_dir_of(card)
    M.prepare(clip_dir)
    for font in ("georgiaz.ttf", "consolab.ttf", "impact.ttf", "constani.ttf"):
        source = B.FONTS / font
        shutil.copy(source if source.is_file() else Path("C:/Windows/Fonts") / font, clip_dir / "assets" / "fonts" / font)
    montage = E.build_montage(card)
    rows = C.resolve(card, montage.words)
    C.write_view(name, card, rows, montage.duration)
    card["cadres"] = card.get("cadres", []) + auto_frames(card, rows, montage.words)
    shots = B.shot_list(*card["source"])
    pieces = M.split_long(M.raw_blocks(montage, shots, card), montage.words)
    pieces = [{**piece, "who": M.speaker(piece["src"] + (piece["t1"] - piece["t0"]) / 2, card)} for piece in pieces]
    blocks = M.assign_layouts(pieces, montage.words, card)
    known = {}
    blocks = [{**block, "views": M.views_of(block, known)} for block in blocks]
    E.render_voice(B.MASTER, montage.segments, clip_dir / "assets" / "sfx" / "voice.wav", card.get("queue", 0))
    K.TAIL_S = card.get("queue", 0)
    K.GRADE = None      # le studio est déjà sombre et froid : aucun étalonnage chaud
    base = clip_dir / "assets" / "video" / "base.mp4"
    K.render(B.MASTER, blocks, K.beats_from(rows), base)
    (clip_dir / "faces.json").write_text(json.dumps(detect_faces(base)), encoding="utf-8")
    (clip_dir / "windows.json").write_text(json.dumps(tail_windows(fx_windows(rows, blocks, card["clip"]), blocks, montage.duration)), encoding="utf-8")
    state = {"duration": montage.duration, "words": montage.words, "rows": rows, "blocks": blocks}
    (clip_dir / "state.json").write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    print(f"{card['clip']}: {montage.duration:.1f} s, {len(blocks)} blocs, {len(fx_windows(rows, blocks, card['clip']))} passages à détourer")


def row_words(row: dict, words: list) -> list:
    return words[row["first"]:row["last"] + 1]


def explicit_lines(row: dict, words: list) -> list:
    """Lignes de `texte` : chaque mot affiché doit être le mot dit, dans le même ordre."""
    lines, cursor = [], 0
    for entry in row["texte"]:
        size, text = entry.split(":", 1)
        items = []
        for shown in text.split():
            spoken = words[cursor]
            if C.token(shown) != C.token(spoken["text"]):
                raise ValueError(f"« {shown} » ne correspond pas au mot dit « {spoken['text']} »")
            items.append((shown, spoken["start"]))
            cursor += 1
        lines.append((size, items))
    if cursor != len(words):
        raise ValueError(f"texte incomplet pour « {row['phrase']} »")
    return lines


def auto_groups(words: list) -> list:
    """Groupes courts d'une seule ligne, pour les phrases sans mise en page imposée."""
    groups, current = [], []
    for word in words:
        chars = sum(len(w["text"]) + 1 for w in current) + len(word["text"])
        if current and (len(current) >= LINE_WORDS or chars > LINE_CHARS or current[-1]["text"][-1] in ".,?!"):
            groups.append(current)
            current = []
        current.append(word)
    return groups + [current] if current else groups


def topic_label(card: dict, rows: list) -> list:
    """Étiquette-titre jaune pendant l'accroche, comme sur a14s_v1 : le sujet du moment, jamais une citation."""
    if not card.get("mixte") or not card.get("sujet") or card.get("titre") is False:
        return []
    end = min(rows[0]["t1"] + TITLE_TAIL_S, TITLE_MAX_S)
    return [X.layer("topic", 0, end, 94, X.Z_TEXT + 6, f'<div class="hook" style="top:{TITLE_TOP}px"><i>{B.html.escape(card["sujet"])}</i></div>')]


def on_seam(layer: str, block: dict) -> str:
    """Sur la couture de l'écran partagé, le texte tombe sur le ciel : il lui faut une bande pleine largeur, pas un halo."""
    return layer.replace('class="stk real', 'class="stk real seam') if block["layout"] in ("split", "split_john") else layer


def text_layers(rows: list, words: list, blocks: list, keywords: set, duration: float, plain_size: str) -> list:
    out, track = [], TRACK_TEXT
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        if row.get("sans_texte") or fx.get("type") == "arc" or fx.get("affiche"):
            continue
        spoken = row_words(row, words)
        world = "paper" if fx.get("type") == "papier" or row.get("monde") == "papier" else "real"
        wide = world == "paper" and bool(row.get("y"))
        following = rows[i + 1]["t0"] if i + 1 < len(rows) else duration
        if row.get("texte"):
            top = row.get("y") or (PAPER_TOP if world == "paper" else TEXT_TOP[block_at(row["t0"], blocks)["layout"]])
            top = min(top, CARD_TEXT_TOP) if row.get("carte") else top      # le texte reste au-dessus de la carte de verre, même quand une ligne passe sur deux lignes
            end = min(row["t1"] + .45, following, block_at(row["t1"] - .02, blocks)["t1"])
            layer = on_seam(X.stack(f"tx{i}", explicit_lines(row, spoken), spoken[0]["start"], end, track, top, world, keywords, wide), block_at(row["t0"], blocks))
            out.append(layer.replace('class="stk ', 'class="stk head ') if top < HEAD_ZONE else layer)     # en haut, le titre reste au-dessus du logo
            track += 1
            continue
        groups = auto_groups(spoken)
        for k, group in enumerate(groups):
            start = group[0]["start"]
            later = groups[k + 1][0]["start"] if k + 1 < len(groups) else following
            end = min(group[-1]["end"] + .4, later, block_at(start, blocks)["t1"])
            top = TEXT_TOP[block_at(start, blocks)["layout"]]
            out.append(on_seam(X.stack(f"tx{i}_{k}", [(plain_size, [(w["text"], w["start"]) for w in group])], start, end, track, top, "real", keywords), block_at(start, blocks)))
            track += 1
    return out


def head_in(window: dict, faces: list) -> dict:
    inside = [f for f in faces if window["start"] <= f["t"] <= window["end"]] or faces
    return {key: float(np.median([f[key] for f in inside])) for key in ("x", "y", "w", "h")}


def zone_point(face: dict, zone: str) -> tuple:
    if zone == "menton":
        return face["x"], face["mouth_y"] + face["h"] * .34
    if zone == "tete":
        return face["x"], face["y"] - face["h"] * .12
    return face["x"], face["y"]


def zone_size(head: dict, zone: str) -> tuple:
    return {"menton": (head["w"] * .95, head["h"] * .42), "visage": (head["w"] * 1.15, head["h"] * 1.2),
            "tete": (head["w"] * 1.35, head["h"] * 1.4)}[zone]


def tracking_layer(i: int, row: dict, rows: list, faces: list, blocks: list, track: int) -> tuple:
    fx = row["fx"]
    spoken = row["_words"]
    start = next((w["start"] for w in spoken if C.token(w["text"]) == fx.get("depart")), row["t0"])     # le cadre arrive sur le mot, pas avant
    end = min(rows[i + 1]["t0"] if i + 1 < len(rows) else row["t1"], block_at(row["t1"] - .02, blocks)["t1"])
    inside = [f for f in faces if start - .2 <= f["t"] <= end + .2] or faces[:1]
    head = {key: float(np.median([f[key] for f in inside])) for key in ("w", "h")}
    size = zone_size(head, fx["zone"])
    lowest = size[1] / 2 + HUD_TOP_MARGIN
    widest = K.OUT_W - HUD_SIDE_MARGIN - size[0] / 2
    points = sorted({(min(max(f["t"], start), end), min(zone_point(f, fx["zone"])[0], widest), max(zone_point(f, fx["zone"])[1], lowest))
                     for f in inside})
    return X.hud(f"hud{i}", fx["label"], start, end, track, points, size, fx["zone"] == "menton")


def prepare_image(name: str, clip_dir: Path):
    """Image IA réduite à la largeur du clip ; renvoie la couleur de son papier, pour fondre les bords dans le monde crème.
    Sans image pour l'instant, renvoie None : le passage reste en monde papier, avec la silhouette."""
    path = image_path(clip_dir.name, name)
    if path is None:
        print(f"  image manquante : {name}")
        return None
    source = cv2.imread(str(path))
    height = round(source.shape[0] * K.OUT_W / source.shape[1])
    cv2.imwrite(str(clip_dir / "assets" / "img" / f"{name}.jpg"), cv2.resize(source, (K.OUT_W, height), interpolation=cv2.INTER_AREA),
                [cv2.IMWRITE_JPEG_QUALITY, 92])
    blue, green, red = np.median(source[:40].reshape(-1, 3), axis=0)
    return f"#{int(red):02x}{int(green):02x}{int(blue):02x}"


def fx_layers(rows: list, windows: list, faces: list, blocks: list, clip_dir: Path, mixed: bool) -> tuple:
    """Calques des effets et images clés du suivi, dans l'ordre de la carte."""
    layers, keyframes, track = [], "", TRACK_FX
    for i, row in enumerate(rows):
        fx = row.get("fx")
        if fx and fx["type"] == "suivi":
            layer, frames = tracking_layer(i, row, rows, faces, blocks, track)
            layers.append(layer)
            keyframes += frames
            track += 1
    talk = [i for i, row in enumerate(rows) if row.get("bulle")]
    if talk:
        items = [(rows[i]["bulle"]["de"], rows[i]["bulle"]["texte"], rows[i]["bulle"]["cote"], word_time(rows, i, rows[i]["bulle"]["mot"])) for i in talk]
        layers.append(H.chat("chat", items, rows[talk[0]]["t0"], block_at(rows[talk[-1]]["t1"] - .02, blocks)["t1"], track))
        track += 1
    for i, row in enumerate(rows):
        if row.get("vignette"):
            reach = row["vignette"]["etendre"]
            end = block_at(rows[i + reach]["t1"] - .02, blocks)["t1"]
            if row["vignette"].get("noto"):
                layer, frames = N.sloth_card(f"vign{i}", row["t0"], end, track)
            else:
                layer, frames = H.sloth_card(f"vign{i}", row["t0"], end, track, word_time(rows, i, "down"), word_time(rows, i, "back", reach))
            layers.append(layer)
            keyframes += frames
            track += 1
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
        src = f"assets/video/person_{n}.webm"
        kind = fx["type"]
        cls = "sil" if kind == "papier" else ("pop" if fx.get("eclair") or (n == 0 and not mixed) else "")
        first_layer = len(layers)
        if window.get("matte", True):
            layers.append(X.person(f"person{n}", src, start, end, track, cls))
            track += 1
        if fx.get("vert"):
            at = word_time(rows, window["row"], "thick")
            span = max(word_time(rows, window["row"], "green") + .3 - at, .4)
            green = X.person(f"green{n}", src, start, end, track, "fillgreen").replace('style="z-index', f'style="--a:{at - start:.3f}s;--d:{span:.3f}s;z-index')
            layers.append(green)
            track += 1
        if kind == "derriere" and fx.get("vide") and not fx.get("affiche"):
            layers.append(H.ribbed(f"panel{n}", start, end, track))
            track += 1
        if kind == "derriere" and mixed and not fx.get("vide"):
            layers.append(H.dim(f"dim{n}", start, end, track, Z_DIM))
            track += 1
        if kind == "derriere" and fx.get("affiche"):
            layers.append(poster_layer(f"big{n}", rows, window, start, end, track))
        elif kind == "derriere" and fx.get("style") in V.STYLES:
            colour = V.colour(fx.get("couleur", ""), "")
            layers.append(V.giant(f"big{n}", fx["mot"], fx["style"], start, end, track, X.Z_BEHIND, None if fx.get("vide") else head, colour))
        elif kind == "derriere" and fx.get("style") == "chrome":
            layers.append(H.chrome_word(f"big{n}", fx["mot"], start, end, track, X.Z_BEHIND, None if fx.get("vide") else head, fx.get("teinte", "")))
        elif kind == "derriere":
            layers.append(X.behind(f"big{n}", fx["mot"], fx.get("couleur", "or"), start, end, track, head))
        elif kind == "panneau":
            layers.append(H.ribbed(f"panel{n}", start, end, track))
            track += 1
            if fx.get("noeuds"):
                nodes = [(node["label"], word_time(rows, window["row"], node["mot"], fx.get("etendre", 0))) for node in fx["noeuds"]]
                layer, frames = H.path_nodes(f"path{n}", nodes, start, end, track)
                layers += [layer, H.lead_dot(f"lead{n}", start, track + 1)]
                keyframes += frames
                track += 1
            if fx.get("dessin") in D.SCENES:
                drawn, frames = draw_scene(fx, f"scn{n}", start, end, track, rows, window["row"])
                layers += drawn
                keyframes += frames
            if fx.get("grille"):
                waves = waves_of(rows, window["row"], fx)
                layers.append(H.dot_grid(f"grid{n}", waves, start, end, track))
        elif kind == "arc":
            layers.append(X.arc(f"arc{n}", [(w["text"], w["start"]) for w in row["_words"]], start, end, track, head))
        elif kind == "ruban":
            layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track, head)
            track += 1
        elif kind == "chemin":
            layers += H.twist(f"tw{n}", start, end, track, head, word_time(rows, window["row"], fx.get("arrive", "here")))
            track += 1
        elif kind == "papier":
            found = prepare_image(fx["image"], clip_dir) if fx.get("image") else None
            layers.append(X.layer(f"paper{n}", start, end, track, X.Z_PAPER, f'<div class="paperbg" style="--paper:{found or X.CREAM}"></div>'))
            track += 1
            if fx.get("dessin") in D.SCENES:
                drawn, frames = draw_scene(fx, f"scn{n}", start, end, track, rows, window["row"])
                layers += drawn
                keyframes += frames
            if fx.get("dessin") == "parking_plein":
                layers.append(H.parking_full(f"lot{n}", start, end, track, word_time(rows, window["row"], "full"), word_time(rows, window["row"], "line", 1)))
            elif fx.get("dessin") == "parking_vide":
                layer, frames = H.parking_empty(f"lot{n}", start, end, track, word_time(rows, window["row"], "into"), word_time(rows, window["row"], "out", 1))
                layers.append(layer)
                keyframes += frames
            if fx.get("repli") == "paresseux" and not found:
                layers.append(H.sloth(f"art{n}", start, end, track))
            elif fx.get("repli") == "lion" and not found:
                layers.append(H.lion(f"art{n}", start, end, track, word_time(rows, window["row"], "king")))
            if found:
                wrapper = "reveal" if fx.get("revele") else "fadein"
                picture = f'<img class="fullimg" src="assets/img/{fx["image"]}.jpg" alt="" style="top:{fx.get("decalage", 0)}px">'
                delay = word_time(rows, window["row"], fx["revele_sur"]) - start - REVEAL_LEAD_S if fx.get("revele_sur") else 0
                layers.append(X.layer(f"draw{n}", start, end, track, X.Z_BEHIND, f'<div class="{wrapper}" style="animation-delay:{max(delay, 0):.3f}s">{picture}</div>'))
            if fx.get("dessin") == "ruban_vert":
                layers += X.ribbon_pair(f"rib{n}", row["t0"], end, track + 1, X.silhouette_head(head), X.GREEN)
                track += 1
        track += 1
        if mixed and is_scene(window):
            stay = bool(window.get("stay"))
            opening = start < H.WIPE_S / 4
            kind_of_cut = fx.get("transition", TRANSITION)
            wrapped = [H.in_scene(block, end - start, opening, bool(window.get("keep"))) for block in layers[first_layer:]]     # deux scènes voisines : l'une sort sur le même trait que l'autre entre
            layers[first_layer:] = wrapped if kind_of_cut == "balayage" else [V.transition_class(block, kind_of_cut) for block in wrapped]
            edges = []
            if not opening:
                edges.append(("edge", start))
            if not stay and not window.get("keep"):
                edges.append(("edgeo", end - H.WIPE_S))
            for label, at in edges:
                if kind_of_cut == "balayage":
                    layers.append(H.wipe_edge(f"{label}{n}", at, track))
                elif kind_of_cut == "flash":
                    layers.append(V.flash(f"{label}{n}", at + (H.WIPE_S if label == "edgeo" else 0) - V.FLASH_S / 2, track))
                track += 1
    layers += row_overlays(rows, faces, clip_dir, track)
    return layers, keyframes


def poster_layer(cid: str, rows: list, window: dict, start: float, end: float, track: int) -> str:
    """Famille C : la phrase de la ligne remplit l'écran, mot à mot, sur l'aplat choisi dans la carte."""
    poster = rows[window["row"]]["fx"]["affiche"]
    words = [(w["text"], w["start"]) for w in rows[window["row"]]["_words"]]
    background = V.colour(poster.get("fond", ""), ACCENT)
    ink = V.colour(poster.get("encre", ""), X.INK)
    return V.poster(cid, words, start, end, track, background, ink, {C.token(k) for k in poster.get("cle", [])}, V.colour(poster.get("cle_couleur", ""), ""))


def row_overlays(rows: list, faces: list, clip_dir: Path, track: int) -> list:
    """Calques posés sur l'image sans détourage : image figée annotée (famille E) et mot tampon de réaction (famille F)."""
    out = []
    for i, row in enumerate(rows):
        if row.get("fige"):
            out.append(freeze_layer(f"fige{i}", rows, i, faces, clip_dir, track))
            track += 1
        if row.get("mot_geant"):
            big = row["mot_geant"]
            colour = V.colour(big.get("couleur", ""), "")
            start = word_time(rows, i, C.token(big["mot"])) - .04
            out.append(V.stamp(f"stamp{i}", big.get("texte", big["mot"]), big.get("style", "tampon"), start, row["t1"] + big.get("tenir", .5), track, X.Z_TEXT - 1, big.get("y", 300), colour,
                           big.get("taille"), strike_after(rows, i, big, start)))
            track += 1
        if row.get("ui"):
            made = P.ui_layers(f"ui{i}", rows, i, track, word_time)
            out += made
            track += len(made)
    return out


def strike_after(rows: list, index: int, big: dict, start: float) -> float:
    """Délai du trait qui barre le mot : sur le mot `barre_sur` s'il est donné, sinon juste après l'écriture."""
    return max(word_time(rows, index, C.token(big["barre_sur"])) - start, .1) if big.get("barre_sur") else .4


def freeze_layer(cid: str, rows: list, index: int, faces: list, clip_dir: Path, track: int) -> str:
    """L'image se fige sur le mot `depuis`, l'instantané vient de la vidéo de base au même instant, le cercle se trace sur `mot`."""
    spec = rows[index]["fige"]
    start, end = freeze_span(rows, index)
    picture = clip_dir / "assets" / "img" / f"{cid}.jpg"
    picture.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{start + FREEZE_GRAB_S:.3f}", "-i", str(clip_dir / "assets" / "video" / "base.mp4"),
                    "-frames:v", "1", "-q:v", "2", str(picture)], check=True)
    head = min(faces, key=lambda f: abs(f["t"] - start))
    return V.freeze(cid, f"assets/img/{cid}.jpg", start, end, track, head, word_time(rows, index, spec["mot"]), spec.get("marque", "cercle"))


def word_time(rows: list, index: int, token: str, reach: int = 0) -> float:
    """Instant du mot `token` dans la ligne `index` ou dans les `reach` lignes suivantes."""
    for row in rows[index:index + reach + 1]:
        for word in row["_words"]:
            if C.token(word["text"]) == token:
                return word["start"]
    raise ValueError(f"mot absent de la carte : {token}")


def spoken_in(rows: list, index: int, reach: int) -> list:
    return [w for row in rows[index:index + reach + 1] for w in row["_words"]]


def draw_scene(fx: dict, cid: str, start: float, end: float, track: int, rows: list, index: int) -> tuple:
    """Scène de drawings_rl : elle reçoit de quoi retrouver ses mots dans la ligne et les lignes qu'elle couvre."""
    reach = fx.get("etendre", 0)

    def at(word: str) -> float:
        return word_time(rows, index, C.token(word), reach)

    def every(word: str) -> list:
        return [w["start"] for w in spoken_in(rows, index, reach) if C.token(w["text"]) == C.token(word)]

    at.words = spoken_in(rows, index, reach)          # toute la plage couverte par la scène
    at.main = spoken_in(rows, index, 0)               # seulement la ligne qui porte la scène
    return D.SCENES[fx["dessin"]](cid, start, end, track, at, every)


def waves_of(rows: list, index: int, fx: dict) -> list:
    """Chaque occurrence du mot de `grille` déclenche une vague de points."""
    spoken = [w for row in rows[index:index + fx.get("etendre", 0) + 1] for w in row["_words"]]
    return [rows[index]["t0"] + FIRST_WAVE_S, *[w["start"] for w in spoken if C.token(w["text"]) == fx["grille"]]]


def extra_events(rows: list) -> list:
    """Événements qui ne changent pas de ligne : un nœud, une vague de points, une puce, une carte. Renvoie (rôle sonore, instant)."""
    found = []
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        reach = fx.get("etendre", 0)
        found += [("noeud", word_time(rows, i, node["mot"], reach)) for node in fx.get("noeuds", [])]
        found += [("detail", at) for at in waves_of(rows, i, fx)] if fx.get("grille") else []
        found += [("detail", word_time(rows, i, chip["mot"])) for chip in row.get("puces", [])]
        found += [("detail", row["t0"])] if row.get("carte") or row.get("vignette") else []
        found += [("detail", word_time(rows, i, row["bulle"]["mot"]))] if row.get("bulle") else []
        found += [("couronne", word_time(rows, i, "king"))] if fx.get("repli") == "lion" else []
        if row.get("fige"):
            found += [("mot", word_time(rows, i, row["fige"]["depuis"]) if row["fige"].get("depuis") else row["t0"]), ("detail", word_time(rows, i, row["fige"]["mot"]))]
        found += [("mot", word_time(rows, i, C.token(row["mot_geant"]["mot"])))] if row.get("mot_geant") else []
        found += P.ui_events(rows, i, word_time)
        for role, word in D.SOUND_WORDS.get(fx.get("dessin"), ()):
            found += [(role, w["start"]) for w in spoken_in(rows, i, reach) if C.token(w["text"]) == word]
    return found


def inner_changes(rows: list) -> list:
    """Grands changements à l'intérieur d'une scène dessinée, comme le zoom sur la semaine."""
    return [round(word_time(rows, i, D.BIG_WORDS[row["fx"]["dessin"]]), 2) for i, row in enumerate(rows) if (row.get("fx") or {}).get("dessin") in D.BIG_WORDS]


def freeze_span(rows: list, index: int) -> tuple:
    spec = rows[index]["fige"]
    start = word_time(rows, index, spec["depuis"]) if spec.get("depuis") else rows[index]["t0"]
    following = rows[index + 1]["t0"] if index + 1 < len(rows) else start + spec.get("duree", 1.6)
    return start, min(start + spec.get("duree", 1.6), following)


def overlay_changes(rows: list) -> list:
    """Grands changements posés sur l'image : l'image qui se fige puis repart, le mot tamponné qui couvre le cadre, la carte de verre qui
    prend le bas de l'écran."""
    found = []
    for i, row in enumerate(rows):
        if row.get("carte"):
            found += [round(row["t0"], 2)] + [round(word_time(rows, i, v["mot"]) if v.get("mot") else row["t0"] + v["apres"], 2) for v in row["carte"]["valeurs"]]
        if row.get("fige"):
            found += [round(t, 2) for t in freeze_span(rows, i)]
        if row.get("mot_geant"):
            found.append(round(word_time(rows, i, C.token(row["mot_geant"]["mot"])), 2))
        found += P.ui_changes(rows, i, word_time)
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


def visible_runs(blocks: list, windows: list) -> list:
    """Suites de blocs au même cadre où les personnes sont à l'écran : ni trou noir, ni monde papier."""
    papers = [w for w in windows if w["kind"] in ("papier", "panneau") or (w["kind"] == "derriere" and not w["matte"])]       # l'affiche plein écran couvre aussi l'image
    runs = []
    for block in blocks:
        middle = (block["t0"] + block["t1"]) / 2
        if block.get("noir") or any(w["start"] <= middle < w["end"] for w in papers):
            continue
        if runs and runs[-1]["layout"] == block["layout"] and runs[-1].get("cam") == block.get("cam") and abs(runs[-1]["end"] - block["t0"]) < .02:
            runs[-1] = {**runs[-1], "end": block["t1"]}
        else:
            runs.append({"start": block["t0"], "end": block["t1"], "layout": block["layout"], "who": block["who"], "cam": block.get("cam")})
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


def auto_tags(blocks: list, windows: list, card: dict) -> list:
    """Un seul cartouche, demandé par la carte : le nom de la personne qui parle, posé sur un plan où elle est à l'écran."""
    spec = card.get("cartouche")
    if not spec:
        return []
    runs = [r for r in visible_runs(blocks, windows) if r["who"] == "john" and r["start"] >= spec.get("apres", 0)]
    run = next((r for r in runs if r["end"] - r["start"] >= TAG_MIN_S), None)
    if run is None:
        print("  ATTENTION : pas de plan pour le cartouche")
        return []
    return [(spec, run["start"] + TAG_LEAD_S, min(spec.get("duree", TAG_S), run["end"] - run["start"] - TAG_LEAD_S))]


def without_missing_images(rows: list, clip: str) -> list:
    """Image pas encore fournie : la page crème reste, avec le texte au milieu plutôt qu'en bas."""
    out = list(rows)
    for i, row in enumerate(rows):
        fx = row.get("fx") or {}
        if fx.get("image") and not fx.get("repli") and not image_path(clip, fx["image"]):
            for k in range(i, i + fx.get("etendre", 0) + 1):
                out[k] = {**out[k], "y": PAPER_MIDDLE}
    return out


def report(clip_dir: Path, card: dict, state: dict, windows: list) -> None:
    rows, blocks, words = state["rows"], state["blocks"], state["words"]
    accents = [{"t": round(r["t0"], 2), "kind": (r.get("fx") or {}).get("type", r.get("camera"))} for r in rows
               if r.get("fx") or r.get("camera") not in (None, False, "aucune")]
    accents += [{"t": round(at, 2), "kind": "détail"} for _role, at in extra_events(rows)]
    gaps = [round(b["start"] - a["end"], 2) for a, b in zip(words, words[1:])]
    data = {"duration": round(state["duration"], 2), "holds": len(card.get("tenir", [])), "pauses": gaps, "accents": accents,
            "scenes": sorted({round(t, 2) for w in windows if w["kind"] in ("papier", "panneau", "derriere") for t in (w["start"], w["end"])} | set(inner_changes(rows)) | set(overlay_changes(rows))),
            "frames": [{"t": round(b["t0"], 2), "end": round(b["t1"], 2), "layout": b["layout"], "step": b["step"], "who": b["who"]} for b in blocks]}
    (clip_dir / "events.json").write_text(json.dumps(data), encoding="utf-8")


def stage_page(name: str) -> None:
    card = C.load(name)
    clip_dir = clip_dir_of(card)
    LT.reset()
    global ACCENT, TRANSITION
    ACCENT = V.colour(card.get("accent", ""), X.GOLD)
    TRANSITION = card.get("transition", "balayage")
    V.install(clip_dir)
    state = json.loads((clip_dir / "state.json").read_text(encoding="utf-8"))
    faces = json.loads((clip_dir / "faces.json").read_text(encoding="utf-8"))
    blocks, words, duration = state["blocks"], state["words"], state["duration"]
    rows = without_missing_images(state["rows"], card["clip"])
    windows = fx_windows(rows, blocks, card["clip"])
    for row in rows:
        row["_words"] = row_words(row, words)
    events = extra_events(rows) + scene_sounds(rows, windows) if card.get("mixte") else None
    sounds = M.plan_sounds(rows, card["clip"], duration, clip_dir, events)
    keywords = {k.lower() for k in card["mots_cles"]}
    fx, keyframes = fx_layers(rows, windows, faces, blocks, clip_dir, bool(card.get("mixte")))
    text = text_layers(rows, words, blocks, keywords, duration, "cap" if card.get("mixte") else "md")
    tags = auto_tags(blocks, windows, card)
    tag_html = [X.layer(f"tag{i}", at, at + length, 90 + i, X.Z_TEXT + 5, P.name_tag(spec)) for i, (spec, at, length) in enumerate(tags)]
    title = topic_label(card, rows)
    credit = X.layer("credit", duration - 2.0, duration, 95, X.Z_TEXT + 5, '<div class="credit2">From the Raw Law Media podcast</div>')
    mark = X.layer("wm", 0, duration, 97, X.Z_TEXT + 10,
                   '<div id="mark"><img src="assets/img/logo.png" alt="Raw Law Media"><span>@rawlawmedia</span></div>')
    video = (f'<video id="base" class="clip" src="assets/video/base.mp4" muted playsinline data-start="0" data-duration="{duration:.3f}" '
             f'data-media-start="0" data-track-index="0" data-volume="0"></video>')
    voice = (f'<audio id="voice" src="assets/sfx/voice.wav" data-start="0" data-duration="{duration:.3f}" data-media-start="0" '
             f'data-track-index="9" data-volume="1" data-audio-group="master"></audio>')
    body = "\n".join([video, '<div id="grade"></div>', *fx, *text, *tag_html, *title, voice, S.sfx_tags(sounds)])
    lottie = LT.script(duration)
    if lottie:
        LT.install(clip_dir)
        (clip_dir / "attribution.txt").write_text(LT.ATTRIBUTION + chr(10), encoding="utf-8")
    page = (f'<!doctype html>\n<html lang="en" data-resolution="portrait">\n<head>\n<meta charset="UTF-8" />\n'
            f'<meta name="viewport" content="width=1080, height=1920" />\n<title>{card["clip"]}</title>\n<style>:root {{ --accent: {ACCENT}; --accent-paper: {V.on_paper(ACCENT)}; }}{B.CSS}{X.FX_CSS}{H.HYBRID_CSS}{D.DRAW_CSS}{V.VARIETE_CSS}{P.PHONE_CSS}{keyframes}</style>\n</head>\n<body>\n'
            f'<div id="root" data-composition-id="rl-{card["clip"]}" data-start="0" data-width="1080" data-height="1920" '
            f'data-duration="{duration:.3f}" data-no-timeline>\n{body}\n</div>\n{lottie}\n</body>\n</html>\n')
    (clip_dir / "index.html").write_text(page, encoding="utf-8")
    report(clip_dir, card, state, windows)
    print(f"{card['clip']}: {len(fx)} calques d'effet, {len(text)} blocs de texte, {len(sounds)} sons")


def stage_rows(name: str) -> None:
    """Relit la carte sans refaire la vidéo de base : les lignes (effets, textes, scènes) sont recalculées, les blocs, les mots et le cadrage
    restent ceux du dernier rendu complet. Refuse si le montage, le nombre de lignes, les passages détourés ou les cadres imposés ont changé."""
    card = C.load(name)
    clip_dir = clip_dir_of(card)
    path = clip_dir / "state.json"
    state = json.loads(path.read_text(encoding="utf-8"))
    montage = E.build_montage(card)
    if abs(montage.duration - state["duration"]) > 1e-3 or len(montage.words) != len(state["words"]):
        raise SystemExit("le montage a changé : refaire le rendu complet (base)")
    rows = C.resolve(card, montage.words)
    if len(rows) != len(state["rows"]):
        raise SystemExit("le nombre de lignes a changé : refaire le rendu complet (base)")

    def person_windows(items: list) -> list:
        return [(i, (row.get("fx") or {}).get("type")) for i, row in enumerate(items) if (row.get("fx") or {}).get("type") in MATTE_TYPES and not (row.get("fx") or {}).get("vide")
                and not (row.get("fx") or {}).get("sans_personne") and (row.get("fx") or {}).get("type") != "papier"]

    if person_windows(rows) != person_windows(state["rows"]):
        raise SystemExit("les passages détourés ont changé : refaire le rendu complet (base)")
    if auto_frames(card, rows, montage.words) != auto_frames(card, state["rows"], montage.words):
        raise SystemExit("les cadres imposés ont changé : refaire le rendu complet (base)")
    state["rows"] = rows
    path.write_text(json.dumps(state, ensure_ascii=False), encoding="utf-8")
    C.write_view(name, card, rows, montage.duration)
    print(f"{card['clip']}: lignes relues ({len(rows)}), vidéo de base conservée")


def stage_check(name: str) -> None:
    """Contrôle à blanc d'une carte, sans rendu : chaque mot affiché doit être un mot dit."""
    card = C.load(name)
    montage = E.build_montage(card)
    rows = C.resolve(card, montage.words)
    for row in rows:
        if row.get("texte"):
            explicit_lines(row, row_words(row, montage.words))
    holes = B.black_spans(*card["source"])
    for row in rows:
        fx = row.get("fx") or {}
        spoken = row_words(row, montage.words)
        if fx.get("type") in PERSON_FX and not fx.get("vide") and not fx.get("sans_personne") and any(E.inside(w["source"], holes) for w in spoken):
            raise ValueError(f"effet sur la personne dans un trou noir du master : « {row['phrase']} »")
    effects = [(row.get("fx") or {}).get("type") for row in rows if row.get("fx")]
    images = sorted({row["fx"]["image"] for row in rows if (row.get("fx") or {}).get("image")})
    print(f"{card['clip']}: {montage.duration:.1f} s, {len(rows)} lignes, {len(effects)} effets {effects}, images {images}")


if __name__ == "__main__":
    {"base": stage_base, "page": stage_page, "check": stage_check, "rows": stage_rows}[sys.argv[2]](sys.argv[1])
