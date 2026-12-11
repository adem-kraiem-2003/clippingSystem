"""Monte un clip depuis sa carte mot à mot : montage serré, cadres, caméra, sons, sous-titres, composition HyperFrames.

    python -X utf8 tools/montage_rl.py a14
"""
import itertools
import json
import shutil
import sys
from pathlib import Path

import build_rl as B
import carte_rl as C
import compose_rl as K
import edit_rl as E
import framing_rl as FR

import shorts as S
import sfx_lhm as SFX

ROOT = Path(__file__).resolve().parent.parent
MAX_BLOCK_S = 1.9
MIN_CHANGE_S = 0.35
MIN_FRAME_S = 1.5
EDGE_S = 0.05
MIN_BLOCK_S = 0.12
MIN_OTHER_CAMERA_S = 0.06
ZOOM_PIVOT_X = 0.50
MAX_HOLD_S = 3.6
ZOOM_STEPS = (1.0, 1.07, 1.14)
HOST_TAG = "Mindful Podcast host"
MAX_SOUNDS = 9
SOUND_GAP_S = 1.6
MAX_EVENT_SOUNDS = 26
MAX_SILENT_S = 3.8
FILL_ROUNDS = 4
SOUNDS_PER_S = .62
FILLER_MARGIN_S = .8
END_SOUND_LEAD_S = 1.3
END_CLEAR_S = .55
SOUND_FOLDERS = (Path("D:/clippingsystem/hyperframes-clipping/lhm-shorts/assets/sfx_web"), Path("D:/clippingsystem/hyperframes-clipping/lhm-shorts/assets/sfx"), Path("D:/clippingsystem/clipping-system/assets/sfx"))
EVENT_RECIPES = (("wipe_simple", "whoosh_simple", 120, 12000), ("wipe_fast", "swoosh_fast", 120, 12000), ("wipe_air", "ov_air_swoosh", 180, 10000),
                 ("word_plate", "hit_plate", 60, 6000), ("word_soft", "hit_soft", 60, 6000), ("node_blip", "blip_tone", 200, 9000), ("node_confirm", "ui_confirm_a", 200, 9000),
                 ("tick_a", "ui_tick_a", 200, 9000), ("tick_b", "ui_tick_b", 200, 9000), ("tick_select", "ui_select_a", 200, 9000),
                 ("crown_chime", "chime_two", 300, 9000), ("till", "cash_register", 120, 9000),
                 ("accent_air", "whoosh_soft", 200, 10000), ("accent_pluck", "ui_pluck", 200, 9000))
SCENE_SOUNDS = ("wipe_simple", "wipe_fast", "wipe_air")
WORD_SOUNDS = ("sub_hit", "word_plate", "word_soft")
NODE_SOUNDS = ("node_blip", "node_confirm")
DETAIL_SOUNDS = ("tick_a", "tick_b", "tick_select")
ACCENT_SOUNDS = ("accent_air", "accent_pluck")
EVENT_SOUND_GAP_S = .5
JOHN_WIDE = ("john", "split", "split_john")
HOST_WIDE = ("host", "split")
SOLO = ("solo_cu", "solo_ms")
HOST_TAG_MIN_S = 0.6
WIDE_SAMPLE = (2.0, 4.0)
# Seulement des sons Kenney CC0 ou générés ici : une campagne payante exclut les sons Freesound et le « faah ».
SOUND_ROLES = {"transition": (["smooth_whoosh"], 12, 0, 2), "statement": (["sub_hit"], 8, 1, 2),
               "payoff": (["reveal_impact", "soft_impact"], 11, 1, 2), "riser": (["short_riser"], 14, 2, 1),
               "humor": (["comic_pop", "scratch"], 10, 2, 2), "end": (["end_tink"], 13, 3, 1)}


def speaker(at: float, card: dict) -> str:
    return "host" if E.inside(at, card["hote"]) else "john"


def raw_blocks(montage: E.Montage, shots: list, card: dict) -> list:
    """Un bloc par morceau de montage, coupé aux changements de caméra de la source et aux cadres imposés par la carte."""
    holes = B.black_spans(*card["source"])
    moved = {round(float(k), 3): v for k, v in card.get("coupes", {}).items()}      # coupe du master vue une image trop tard par exact_cut
    marks = [moved.get(round(s["start"], 3), s["start"]) for s in shots] + [t for c in card.get("cadres", []) for t in c[:2]] + [t for hole in holes for t in hole]
    blocks, cursor = [], 0.0
    for a, b in montage.segments:
        edges = sorted({a, b, *[m for m in marks if a + EDGE_S < m < b - EDGE_S]})
        for left, right in zip(edges, edges[1:]):
            shot = next((s for s in shots if s["start"] <= (left + right) / 2 < s["end"]), {"solo": True, "cam": -1})
            solo = shot["solo"]
            blocks.append({"src": left, "t0": cursor + left - a, "t1": cursor + right - a, "solo": solo, "cam": shot.get("cam", -1),
                           "who": speaker((left + right) / 2, card), "noir": E.inside((left + right) / 2, holes)})
        cursor += b - a
    return absorb_slivers(blocks)


def absorb_slivers(blocks: list) -> list:
    """Un repère du master qui tombe à quelques images d'une coupe ne doit pas créer un bloc parasite."""
    out = []
    for block in blocks:
        length = block["t1"] - block["t0"]
        same_camera = bool(out) and out[-1].get("cam") == block.get("cam")
        if out and length < MIN_BLOCK_S and (same_camera or length < MIN_OTHER_CAMERA_S):
            out[-1] = {**out[-1], "t1": block["t1"]}
        else:
            out.append(block)       # un bout d'une autre caméra reste un bloc : absorbé, il serait cadré pour la mauvaise caméra
    return out


def split_point(block: dict, words: list) -> float:
    """Fin de mot la plus proche du milieu du bloc, de préférence une fin de phrase ou une virgule."""
    middle = (block["t0"] + block["t1"]) / 2
    inner = [w for w in words if block["t0"] + 1 < w["end"] < block["t1"] - 1]
    if not inner:
        return middle
    marked = [w for w in inner if w["text"][-1] in ".,?!"] or inner
    return min(marked, key=lambda w: abs(w["end"] - middle))["end"]


def split_long(blocks: list, words: list) -> list:
    """Aucun bloc ne dépasse MAX_BLOCK_S : un cadre inchangé trop longtemps fait décrocher."""
    out = []
    for block in blocks:
        if block["t1"] - block["t0"] <= MAX_BLOCK_S:
            out.append(block)
            continue
        cut = split_point(block, words)
        first, second = {**block, "t1": cut}, {**block, "t0": cut, "src": block["src"] + cut - block["t0"]}
        out += split_long([first, second], words)
    return out


def after_sentence(at: float, words: list) -> bool:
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
        forced = "solo_ms" if block["solo"] and forced == "john" else forced      # le plan moyen laisse de la place au-dessus de la tête
        forced = None if block["solo"] and forced not in SOLO else forced      # le plan seul ne contient pas l'hôte ni le plan large
        forced = "john" if block.get("noir") else forced
        previous = out[-1] if out else None
        changed = previous is None or (previous["solo"], previous.get("cam")) != (block["solo"], block.get("cam")) or previous["who"] != block["who"]
        meaning = after_sentence(block["t0"], words) and held >= MIN_FRAME_S
        if forced or was_forced or (length >= MIN_CHANGE_S and (changed or meaning)) or held + length >= MAX_HOLD_S or previous is None \
                or (previous["solo"], previous.get("cam")) != (block["solo"], block.get("cam")):
            repeated = forced == layout
            fresh = forced or next(cycles[kind])
            layout = fresh if forced or fresh != layout else next(cycles[kind])
            held, step = 0.0, step + 1 if repeated else 0
        else:
            step += 1
        was_forced = bool(forced)
        out.append({**block, "layout": layout, "step": ZOOM_STEPS[step % len(ZOOM_STEPS)], "drift": 1 if len(out) % 2 == 0 else -1})
        held += length
    return out


def views_of(block: dict, known: dict) -> list:
    """Cadres du bloc depuis les yeux détectés ; un bloc sans visage fiable reprend la dernière position."""
    end = block["src"] + block["t1"] - block["t0"]
    if block["solo"]:
        eyes = FR.median_eyes(B.MASTER, block["src"], end, 1)
        key = ("solo", block.get("cam"))        # une position par caméra : chacune montre une autre personne
        known[key] = eyes[0] if eyes else known.get(key) or (FR.SOURCE_W / 2, FR.SOURCE_H * .3)
        return [view(known[key], block["layout"])]
    eyes = [] if block.get("noir") else FR.median_eyes(B.MASTER, block["src"], end, 2)
    known["pair"] = eyes or known.get("pair") or FR.median_eyes(B.MASTER, block["src"] - 2, end + 2, 2) or FR.median_eyes(B.MASTER, *WIDE_SAMPLE, 2)
    host, john = known["pair"]
    if block["layout"] == "host":
        return [view(host, "host_full")]
    if block["layout"] == "john":
        return [view(john, "john_full")]
    bottom = "split_bottom_tight" if block["layout"] == "split_john" else "split_bottom"
    return [view(host, "split_top"), view(john, bottom)]


def view(eye: tuple, name: str) -> dict:
    """Le point fixe du zoom est à gauche du visage, donc une tête qui grossit s'éloigne du logo ; dans le panneau du bas il est
    en haut, pour qu'elle s'éloigne aussi des sous-titres posés sur la couture."""
    frame = FR.FRAMES[name]
    box = FR.crop_box(eye, frame)
    pivot_y = box[1] if name.startswith("split_bottom") else K.anchor(box, frame)[1]
    return {"box": box, "eyes": (box[0] + ZOOM_PIVOT_X * box[2], pivot_y)}


def copies(recipe: str, count: int) -> list:
    """plan_v2 n'emploie jamais deux fois la même recette : des copies nommées permettent de répéter un son sur chaque événement."""
    names = [f"{recipe}_{k}" for k in range(count)]
    for name in names:
        SFX.RECIPES[name] = SFX.RECIPES[recipe]
    return names


def library_source(base: str) -> Path:
    """Bibliothèque des campagnes précédentes : originaux, Kenney CC0, Pixabay et Openverse CC0. Le « faah », sans licence, n'y est jamais pris."""
    return next(folder / f"{base}.wav" for folder in SOUND_FOLDERS if (folder / f"{base}.wav").is_file())


def event_roles() -> dict:
    SFX._source = library_source
    S.SFX_LIBRARY = SOUND_FOLDERS[-1]      # shorts.py (LHM, figé) garde l'ancien chemin d'avant le déplacement du disque
    SFX.RECIPES.update({name: (base, low, high, None) for name, base, low, high in EVENT_RECIPES})
    rotation = lambda names, rounds: [f"{name}_{k}" for k in range(rounds) for name in names]     # sons différents d'un événement à l'autre
    for names, rounds in ((SCENE_SOUNDS, 3), (WORD_SOUNDS, 3), (NODE_SOUNDS, 3), (DETAIL_SOUNDS, 4), (ACCENT_SOUNDS, 8)):
        for name in names:
            copies(name, rounds)
    return {**SOUND_ROLES, "scene": (rotation(SCENE_SOUNDS, 3), 12, 0, 10), "mot": (rotation(WORD_SOUNDS, 3), 8, 1, 6),
            "noeud": (rotation(NODE_SOUNDS, 3), 14, 2, 6), "detail": (rotation(DETAIL_SOUNDS, 4), 16, 3, 12),
            "end": (["end_tink"], 13, 0, 1), "couronne": (["crown_chime"], 12, 1, 1), "caisse": (["till"], 10, 1, 1), "accent": (rotation(ACCENT_SOUNDS, 8), 17, 4, 16)}


def plan_sounds(rows: list, clip: str, duration: float, clip_dir: Path, events: list = None) -> list:
    S.OUT, S.ROOT = clip_dir, ROOT
    SFX.ROLES_V2, SFX.END_SOUNDS = (event_roles() if events else SOUND_ROLES), ["end_tink"]
    SFX.MAX_SOUNDS_V2, SFX.GAP_V2 = (max(MAX_EVENT_SOUNDS, int(duration * SOUNDS_PER_S)), EVENT_SOUND_GAP_S) if events else (MAX_SOUNDS, SOUND_GAP_S)
    candidates = [(row["son"], row["t0"]) for row in rows if row.get("son")] + (events or [])
    voice = clip_dir / "assets" / "sfx" / "voice.wav"
    if not events:
        return SFX.plan_v2(clip, duration, candidates, voice)
    end_at = duration - END_SOUND_LEAD_S
    candidates = [c for c in candidates if c[0] != "end" and abs(c[1] - end_at) >= END_CLEAR_S] + [("end", end_at)]     # la signature de fin garde sa place
    plan, tried = SFX.plan_v2(clip, duration, candidates, voice), set()
    for _round in range(FILL_ROUNDS):
        fillers = gap_fillers(rows, peaks_of(plan), duration, tried)
        if not fillers:
            break
        tried |= {at for _role, at in fillers}
        candidates += fillers
        plan = SFX.plan_v2(clip, duration, candidates, voice)
    return plan


def peaks_of(plan: list) -> list:
    """Instant du pic de chaque son planifié : le silence s'entend entre deux pics, pas entre deux débuts de fichier."""
    return [start + SFX._STATS[stem]["peak_t"] for stem, start, _level in plan]


def gap_fillers(rows: list, peaks: list, duration: float, tried: set) -> list:
    """Aucun silence sonore de plus de MAX_SILENT_S : on avance dans chaque trou et on pose un accent discret sur le repère le plus fort
    qui tombe avant la limite (début de ligne, ou mot mis en valeur dans une ligne longue), puis on repart de lui."""
    marks = sorted({(round(r["t0"], 3), accented(r)) for r in rows} | {(round(at, 3), strong) for at, strong in emphasis_times(rows)})
    marks = [m for m in marks if m[0] not in tried]
    fillers = []
    points = [0.0, *sorted(peaks), duration]
    for a, b in zip(points, points[1:]):
        cursor = a
        while b - cursor > MAX_SILENT_S:
            reach = [m for m in marks if cursor + FILLER_MARGIN_S < m[0] < min(cursor + MAX_SILENT_S, b - FILLER_MARGIN_S)]
            later = [m for m in marks if cursor + FILLER_MARGIN_S < m[0] < b - FILLER_MARGIN_S]
            if not reach and not later:
                break
            pick = max(reach, key=lambda m: (m[1], m[0])) if reach else min(later)
            fillers.append(("accent", pick[0]))
            cursor = pick[0]
    return fillers


def emphasis_times(rows: list) -> list:
    """Début de chaque ligne de texte affichée : l'œil y attend un événement, l'oreille y accepte un accent discret."""
    return [(at, strong) for row in rows for at, strong in line_starts(row)]


def line_starts(row: dict) -> list:
    found, spoken, cursor = [], row.get("_words") or [], 0
    for line in row.get("texte") or []:
        size, text = line.split(":", 1)
        if cursor < len(spoken):
            found.append((spoken[cursor]["start"], size in ("it", "xl", "gros", "brut", "espace")))
        cursor += len(text.split())
    return found


def accented(row: dict) -> bool:
    return row.get("camera") in ("punch", "humour") or any(line.split(":")[0] in ("xl", "it", "gros", "brut", "espace") for line in row.get("texte") or [])


def tag_list(card: dict, words: list) -> list:
    tags, cursor = [], 0
    for tag in card["cartouches"]:
        first, _last = C.locate(tag["phrase"], words, cursor)
        tags.append((tag["texte"], tag["y"], words[first]["start"] + .1, tag["duree"]))
        cursor = first + 1
    return tags


def write_page(clip: str, card: dict, montage: E.Montage, blocks: list, tags: list, sounds: list, clip_dir: Path) -> None:
    caption_blocks = [{"start": b["t0"], "end": b["t1"], "layout": b["layout"].replace("solo_cu", "solo").replace("solo_ms", "solo")}
                      for b in blocks]
    cuts = tuple(b["t0"] for b in blocks[1:])
    lines = B.caption_lines(montage.words, cuts)
    last = caption_blocks[-1]["layout"]
    spec = {"start": 0.0, "hook": "", "topic": card["sujet"], "hook_s": 2.4, "keywords": card["mots_cles"], "tags": tags,
            "credit_top": 860 if last.startswith("split") else 1500}
    page = B.compose(clip, spec, lines, montage.duration, caption_blocks)
    page = page.replace('data-track-index="7" data-volume="1"></audio>',
                        'data-track-index="9" data-volume="1" data-audio-group="master"></audio>')
    page = page.replace("assets/voice.wav", "assets/sfx/voice.wav")
    page = page.replace("\n</div>\n</body>", "\n" + S.sfx_tags(sounds) + "\n</div>\n</body>")
    (clip_dir / "index.html").write_text(page, encoding="utf-8")


def report(clip_dir: Path, card: dict, montage: E.Montage, blocks: list, rows: list, tags: list) -> None:
    accents = [{"t": round(r["t0"], 2), "kind": r["camera"]} for r in rows if r.get("camera") not in (None, False, "aucune")]
    accents += [{"t": round(t[2], 2), "kind": "cartouche"} for t in tags]
    gaps = [round(b["start"] - a["end"], 2) for a, b in zip(montage.words, montage.words[1:])]
    data = {"duration": round(montage.duration, 2), "holds": len(card.get("tenir", [])), "pauses": gaps, "accents": accents,
            "frames": [{"t": round(b["t0"], 2), "end": round(b["t1"], 2), "layout": b["layout"], "step": b["step"], "who": b["who"]} for b in blocks]}
    (clip_dir / "events.json").write_text(json.dumps(data), encoding="utf-8")


def prepare(clip_dir: Path) -> None:
    for sub in ("assets/video", "assets/fonts", "assets/img", "assets/sfx", "renders"):
        (clip_dir / sub).mkdir(parents=True, exist_ok=True)
    for font in ("seguibl.ttf", "segoeuib.ttf"):
        shutil.copy(B.FONTS / font, clip_dir / "assets" / "fonts" / font)


def main(name: str) -> None:
    card = C.load(name)
    clip, (start, end) = card["clip"], card["source"]
    clip_dir = ROOT / "clips" / clip
    prepare(clip_dir)
    montage = E.build_montage(card)
    rows = C.resolve(card, montage.words)
    C.write_view(name, card, rows, montage.duration)
    shots = B.shot_list(start, end)
    pieces = split_long(raw_blocks(montage, shots, card), montage.words)
    pieces = [{**piece, "who": speaker(piece["src"] + (piece["t1"] - piece["t0"]) / 2, card)} for piece in pieces]
    blocks = assign_layouts(pieces, montage.words, card)
    known = {}
    blocks = [{**block, "views": views_of(block, known)} for block in blocks]
    E.render_voice(B.MASTER, montage.segments, clip_dir / "assets" / "sfx" / "voice.wav")
    frames = K.render(B.MASTER, blocks, K.beats_from(rows), clip_dir / "assets" / "video" / "base.mp4")
    sounds = plan_sounds(rows, clip, montage.duration, clip_dir)
    tags = tag_list(card, montage.words)
    write_page(clip, card, montage, blocks, tags, sounds, clip_dir)
    report(clip_dir, card, montage, blocks, rows, tags)
    print(f"{clip}: {montage.duration:.1f} s, {frames} images, {len(blocks)} blocs, {len(sounds)} sons")


if __name__ == "__main__":
    main(sys.argv[1])
