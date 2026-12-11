"""Remplace les éléments dessinés en code des deux scènes papier (courbe, étiquette de fin) par des animations Noto jouées telles quelles,
et ajoute des animations sur l'image d'AJ (clé `animations` d'une ligne de la carte).

    python -X utf8 scripts_session/patch_animations_noto.py

À lancer une seule fois, après la version 5 de `tools/signal_smj.py` (copie `.v4_scenes_papier_dessinees`). Rien n'est écrit si un remplacement échoue.
"""
import re
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent.parent / "tools" / "signal_smj.py"

CONSTANTS = '''SCENE_WORD_MAX, SCENE_WORD_TOP, SCENE_WORD_W = 520, 300, 936
SCENE_LABEL_TOP, SCENE_EMOJI_AT, SCENE_EMOJI_SIZE = 762, (540, 985), 340
LIST_TOP, LIST_BOTTOM, LIST_GAP, LIST_TEXT_W = 330, 1130, 64, 600
LIST_EMOJI_X, LIST_EMOJI_SIZE = 884, 230
Z_EMOJI = 37                   # animations Noto sur l'image : au-dessus des éléments plats, sous les sous-titres
ROW_EMOJI_AT, ROW_EMOJI_SIZE, ROW_EMOJI_TAIL_S = (880, 280), 230, .2
'''

FUNCTIONS = '''def beat_spans(rows: list, index: int, reach: int, items: list, end_at: float) -> list:
    """Début et fin de chaque animation d'une suite : chacune s'arrête quand la suivante commence, la dernière à `end_at`."""
    starts = [find_word(rows, index, reach, C.token(item["mot"]), item.get("n", 1))["start"] - item.get("avant", LEAD_S) for item in items]
    return list(zip(starts, [*starts[1:], end_at]))


def emoji_cell(item: dict, start: float, end: float, base: float, at: tuple, size: float) -> str:
    """Une animation Noto jouée telle quelle à partir de `start` ; entrée 240 ms, sortie 140 ms avant `end`. `base` : instant où démarre l'horloge CSS du calque."""
    box = LT.box(item["nom"], start, at[0], at[1], size, loop=bool(item.get("boucle")))
    return f'<div class="emo" style="--a:{start - base:.3f}s;--o:{max(end - base - OUT_S, 0):.3f}s">{box}</div>'


def free_pay_scene(cid: str, row: dict, rows: list, index: int, track: int) -> dict:
    """Scène plein cadre : un grand mot qui passe de `valeur` à `bascule` (en rouge) et, au milieu, une suite d'animations Noto, une par moment du récit."""
    card = row["carte"]
    reach = card.get("etendre", 0)
    word = lambda token, nth=1: find_word(rows, index, reach, C.token(token), nth)
    start = word(card["valeur"])["start"] - SCENE_LEAD_S
    flip = word(card["bascule"])["start"]
    stop = word(card["fin"]["mot"], card["fin"].get("n", 1))
    exit_at = stop["end"] + card.get("tenir", 0)
    size = min(scene_word_size(card["valeur"]), scene_word_size(card["bascule"]))
    flip_style = f"--f:{flip - start:.3f}s"
    items = card["animations"]
    spans = beat_spans(rows, index, reach, items, exit_at + SHEET_OUT_S + OUT_S)
    cells = []
    for item, (begin, end) in zip(items, spans):
        cells.append(emoji_cell(item, begin, end, start, SCENE_EMOJI_AT, SCENE_EMOJI_SIZE))
        if item.get("etiquette"):
            cells.append(f'<small class="clab" style="left:{PAGE_LEFT}px;top:{SCENE_LABEL_TOP}px;--a:{begin - start:.3f}s;--o:{max(end - start - OUT_S, 0):.3f}s">'
                         f'{html.escape(item["etiquette"])}</small>')
    body = (f'<small class="lab s1" style="{flip_style}">{html.escape(card["etiquette"])}</small>'
            f'<small class="lab s2" style="{flip_style}">{html.escape(card["etiquette_apres"])}</small>'
            f'<span class="hv v1" style="--fs:{size:.0f}px;{flip_style}">{html.escape(card["valeur"])}</span>'
            f'<span class="hv v2" style="--fs:{size:.0f}px;{flip_style}">{html.escape(card["bascule"])}</span>' + "".join(cells))
    layer, _end = sheet_layer(cid, start, exit_at, track, body)
    return {"layer": layer, "start": start, "exit": exit_at, "events": [("scene", start), ("detail", flip)],
            "graphics": [start, flip, *[begin for begin, _end in spans]]}


def list_layout(items: list) -> tuple:
    """La plus grande taille de lettres pour laquelle la liste tient entre LIST_TOP et LIST_BOTTOM, sans qu'une ligne dépasse LIST_TEXT_W : (taille, [(y, lignes)])."""
    font = narrow_font()
    for size in range(170, 89, -2):
        wrapped = [wrap_words(text, size, LIST_TEXT_W) for text, _at in items]
        heights = [len(lines) * size * .9 for lines in wrapped]
        widest = max(font.getlength(line) / 100 * size for lines in wrapped for line in lines)
        if widest <= LIST_TEXT_W and sum(heights) + LIST_GAP * (len(items) - 1) <= LIST_BOTTOM - LIST_TOP:
            break
    top, placed = LIST_TOP, []
    for lines, height in zip(wrapped, heights):
        placed.append((top, lines, height))
        top += height + LIST_GAP
    return size, placed


def list_scene(cid: str, row: dict, rows: list, index: int, track: int) -> dict:
    """Scène plein cadre : l'étiquette, puis chaque élément de la liste au moment où il est dit, avec son animation Noto à droite ; le point rouge suit le dernier."""
    spec = row["liste"]
    reach = spec.get("etendre", 0)
    word = lambda token, nth=1: find_word(rows, index, reach, C.token(token), nth)
    start = word(spec["etiquette"]["mot"])["start"] - SCENE_LEAD_S
    items = [(item["texte"], word(item["mot"])["start"] - LEAD_S) for item in spec["elements"]]
    stop = word(spec["fin"]["mot"], spec["fin"].get("n", 1))
    exit_at = stop["end"] + spec.get("tenir", 0)
    size, placed = list_layout(items)
    cells = []
    for k, (item, (_text, at), (top, lines, height)) in enumerate(zip(spec["elements"], items, placed)):
        gone = items[k + 1][1] - start if k + 1 < len(items) else 99
        cells.append(f'<div class="itm" style="top:{top:.0f}px;--fs:{size}px;--a:{at - start:.3f}s"><i class="dot" style="--d:{gone:.3f}s"></i>'
                     f'<span>{"<br>".join(html.escape(text) for text in lines)}</span></div>')
        if item.get("anim"):
            cells.append(emoji_cell({"nom": item["anim"], "boucle": True}, at, exit_at + SHEET_OUT_S + OUT_S, start, (LIST_EMOJI_X, top + height / 2), LIST_EMOJI_SIZE))
    label = f'<small class="lab">{html.escape(spec["etiquette"]["texte"])}</small>'
    layer, _end = sheet_layer(cid, start, exit_at, track, label + "".join(cells))
    appear = [at + LEAD_S for _text, at in items]
    return {"layer": layer, "start": start, "exit": exit_at, "events": [("scene", start)] + [("detail", at) for at in appear], "graphics": [start, *appear]}


def row_animation_layers(index: int, row: dict, rows: list, track: int) -> tuple:
    """Animations Noto posées sur l'image d'AJ, dans la bande du haut : chacune de son mot jusqu'à `jusqua` ou jusqu'à la suivante."""
    items = row["animations"]
    reach = row.get("etendre", 0)
    starts = [find_word(rows, index, reach, C.token(item["mot"]), item.get("n", 1))["start"] - item.get("avant", LEAD_S) for item in items]
    layers, spans = [], []
    for k, item in enumerate(items):
        if item.get("jusqua"):
            end = find_word(rows, index, reach, C.token(item["jusqua"]))["end"] + ROW_EMOJI_TAIL_S
        else:
            end = starts[k + 1] if k + 1 < len(items) else row["t1"] + ROW_EMOJI_TAIL_S
        at = (item.get("x", ROW_EMOJI_AT[0]), item.get("y", ROW_EMOJI_AT[1]))
        cell = emoji_cell(item, starts[k], end, starts[k], at, item.get("taille", ROW_EMOJI_SIZE))
        layers.append(X.layer(f"emo{index}_{k}", starts[k], end, track + k, Z_EMOJI, cell))
        spans.append((starts[k], end))
    return layers, spans


'''

CSS_EMO = '''.emo {{ position: absolute; inset: 0; opacity: 0; animation: pl-in {IN_S}s var(--ease) var(--a) forwards, pl-out {OUT_S}s ease-in var(--o) forwards; }}
'''


def replace_once(text: str, old: str, new: str, label: str) -> str:
    if text.count(old) != 1:
        sys.exit(f"{label} : trouvé {text.count(old)} fois au lieu d'une ; rien n'est écrit")
    return text.replace(old, new)


def main() -> None:
    text = TARGET.read_text(encoding="utf-8")
    block = re.search(r"SCENE_WORD_MAX, SCENE_WORD_TOP = .*\nSCENE_CHART_TOP.*\nSCENE_CHART = .*\nLIST_TOP.*\n", text)
    if not block:
        sys.exit("bloc de constantes introuvable ; rien n'est écrit")
    text = text.replace(block.group(0), CONSTANTS)
    for rule in (r"\.sheet \.rule \{\{.*?\}\}\n", r"\.sheet \.rv \{\{.*?\}\}\n", r"\.sheet svg \{\{.*?\}\}\n", r"\.sheet \.ln \{\{.*?\}\}\n"):
        text, count = re.subn(rule, "", text, count=1, flags=re.S)
        if count != 1:
            sys.exit(f"règle CSS introuvable ({rule}) ; rien n'est écrit")
    text = replace_once(text, "  animation: pl-in {IN_S}s var(--ease) var(--a) forwards; }}\n.hv {{",
                        "  animation: pl-in {IN_S}s var(--ease) var(--a) forwards, pl-out {OUT_S}s ease-in var(--o, 99s) forwards; }}\n.hv {{", "animation de .clab")
    text = replace_once(text, ".itm {{ position: absolute;", CSS_EMO + ".itm {{ position: absolute;", "insertion de .emo")
    text = replace_once(text, "import hybrid_rl as H\nimport montage_rl as M\n", "import hybrid_rl as H\nimport lottie_rl as LT\nimport montage_rl as M\n", "import lottie_rl")
    text = replace_once(text, "min(SCENE_CHART_W / (narrow_font()", "min(SCENE_WORD_W / (narrow_font()", "largeur du mot")
    text, count = re.subn(r"def free_pay_scene.*?(?=def pieces)", lambda _m: FUNCTIONS, text, count=1, flags=re.S)
    if count != 1:
        sys.exit("fonctions des scènes introuvables ; rien n'est écrit")
    text = replace_once(text, '''            pools += [(card["etiquette"], reach), (card["etiquette_apres"], reach), (card["valeur"], reach), (card["bascule"], reach), (card["ligne"]["titre"], reach)]
            if card["ligne"].get("etiquette_fin"):
                pools.append((card["ligne"]["etiquette_fin"]["texte"], reach))
''', '''            pools += [(card["etiquette"], reach), (card["etiquette_apres"], reach), (card["valeur"], reach), (card["bascule"], reach)]
            pools += [(item["etiquette"], reach) for item in card.get("animations", []) if item.get("etiquette")]
''', "textes de la scène")
    text = replace_once(text, "    V.install(clip_dir)\n    state = json.loads", "    V.install(clip_dir)\n    LT.reset()\n    state = json.loads", "LT.reset")
    text = replace_once(text, '''            ink_spans.append((scene["start"] + SWAP_IN_S, scene["exit"] + SWAP_OUT_S))
    tags = S0.auto_tags(blocks, windows, card)''', '''            ink_spans.append((scene["start"] + SWAP_IN_S, scene["exit"] + SWAP_OUT_S))
        if row.get("animations"):
            sticker_layers, spans = row_animation_layers(i, row, rows, track)
            layers += sticker_layers
            track += len(sticker_layers)
            graphics += [begin for begin, _end in spans]
    tags = S0.auto_tags(blocks, windows, card)''', "animations de ligne")
    text = replace_once(text, '''    body = "\\n".join([video, *layers, *captions, voice, S.sfx_tags(sounds)])
''', '''    body = "\\n".join([video, *layers, *captions, voice, S.sfx_tags(sounds)])
    lottie = LT.script(duration)
    if lottie:
        LT.install(clip_dir)
        (clip_dir / "attribution.txt").write_text(LT.ATTRIBUTION + chr(10), encoding="utf-8")
''', "script Lottie")
    text = replace_once(text, "data-duration=\"{duration:.3f}\" data-no-timeline>\\n{body}\\n</div>\\n</body>\\n</html>\\n')",
                        "data-duration=\"{duration:.3f}\" data-no-timeline>\\n{body}\\n</div>\\n{lottie}\\n</body>\\n</html>\\n')", "fin de page")
    with open(TARGET, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(text)
    print("signal_smj.py : animations Noto branchées")


if __name__ == "__main__":
    main()
