"""COPIE v7 de `signal_smj.py` (l'original n'est pas modifié) : prototype de la direction « Le point rouge » sur le clip 2.
Ajouts : `like_v7` (le point, l'anneau et les lettres JOY / LACK), `Timeline` (valeurs au cours du temps avec la vraie courbe de Bézier),
`v7_roles` (un seul tic de signature), `poster_layer(with_dot=False)`. Voir plans_v7_redesign/14_PLAN_DE_CONSTRUCTION_S02.md.

    python -X utf8 tools/signal_smj_v7.py s02_v7 page

Système « Signal » de Social Media Justice : l'étape `page` d'un clip, dans la matière de la chaîne (plans/DIRECTION_ARTISTIQUE.md).

Éléments : mot d'affiche derrière la tête (avec le point rouge), pastilles plates, scènes plein cadre sur papier avec animations Noto, cartouche de nom, sous-titres
a14s_v1. Une seule palette, une seule famille de polices en plus des sous-titres, des entrées de 240 ms qui partent vite et arrivent
doucement, des sorties de 140 ms, rien qui rebondit. Texte affiché = mots dits : `check_texts` le vérifie avant d'écrire la page.
"""
import html
import json
import math
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import ImageFont

import build_rl as B
import carte_rl as C
import edit_rl as E
import fx_rl as X
import hybrid_rl as H
import lottie_rl as LT
import montage_rl as M
import shorts as S
import sfx_lhm as SFX
import style_rl as S0
import variete_rl as V
import v7_kit as K7
import v7_stories as V7S

ROOT = Path(__file__).resolve().parent.parent
PAPER, INK, SIGNAL, GREY = "#F4F1EA", "#0B0D0E", "#FF3B30", "#8A9099"
EASE_OUT, EASE_MOVE = "cubic-bezier(.23,1,.32,1)", "cubic-bezier(.77,0,.175,1)"
IN_S, OUT_S, STAGGER_S, LEAD_S = .24, .14, .05, .04
Z_POSTER, Z_UI, Z_TAG = X.Z_BEHIND, 34, 46
TRACK_UI = 60
POSTER_WIDTH, POSTER_MAX, POSTER_MIN_TOP = 840, 285, 170
POSTER_OVERLAP, CAP_HEIGHT, DOT_PX = .08, .70, 28
HAIR_ABOVE_FACE = .70           # le sommet des cheveux est à 70 % de la hauteur du visage détecté, au-dessus de son centre
PILL_LEFT, PILL_TOP, PILL_W, PILL_H, PILL_GAP = 72, 188, 936, 112, 14
FONTS = Path("C:/Windows/Fonts")
SOUND_END_LEAD_S = .6          # la note de fin tombe sur l'image tenue, après le coup du dernier mot d'affiche
MAX_SOUNDS = 9
Z_SHEET = 36                   # feuille de papier : au-dessus des éléments plats (34), sous les sous-titres (40)
SHEET_IN_S, SHEET_OUT_S = .38, .30
SWAP_IN_S, SWAP_OUT_S = .15, .12       # le bord du volet est passé sur la zone des sous-titres : ils changent de couleur à ce moment
MIN_PIECE_S = .05              # un bloc de sous-titres plus court ne se découpe pas : un calque de durée nulle resterait affiché jusqu'à la fin
SCENE_LEAD_S = .16            # une scène plein cadre s'ouvre un peu avant le mot qu'elle montre : le volet met 0,2 s à découvrir le haut de la page
PAGE_LEFT = 72
SCENE_WORD_MAX, SCENE_WORD_TOP, SCENE_WORD_W = 520, 300, 936
SCENE_LABEL_TOP, SCENE_EMOJI_AT, SCENE_EMOJI_SIZE = 762, (540, 965), 420
LIST_TOP, LIST_BOTTOM, LIST_GAP, LIST_TEXT_W = 330, 1130, 64, 600
LIST_EMOJI_X, LIST_EMOJI_SIZE = 884, 230
Z_EMOJI = 37                   # animations Noto sur l'image : au-dessus des éléments plats, sous les sous-titres
ROW_EMOJI_AT, ROW_EMOJI_SIZE, ROW_EMOJI_TAIL_S = (880, 290), 260, .2
PAGE_W, PAGE_TOP, PAGE_BOTTOM = 936, 330, 1130
PAGE_MAX, PAGE_MIN, PAGE_GAP = 190, 90, .16          # tailles en px ; PAGE_GAP : écart entre deux lignes, en part de la taille
BOX_PAD, BOX_BORDER, BOX_SIDE = 16, 5, 36            # cadre en pointillés autour d'une ligne de liste : marge haute, trait, marge latérale

SIGNAL_CSS = f"""
@font-face {{ font-family: "Narrow"; src: url("assets/fonts/bahnschrift.ttf"); font-weight: 300 700; font-stretch: 75% 100%; }}
:root {{ --ease: {EASE_OUT}; --move: {EASE_MOVE}; }}
.stk.real {{ color: {PAPER}; }}
.stk.real .key {{ color: {SIGNAL}; }}
.stk .gros {{ font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: var(--fs, 120px); line-height: 1.02; letter-spacing: .005em;
  text-transform: uppercase; color: {PAPER}; }}
.stk.real .gros .key {{ color: {SIGNAL}; }}
.pw {{ position: absolute; left: 0; right: 0; display: flex; justify-content: center; align-items: center; gap: {DOT_PX}px; white-space: nowrap;
  font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: var(--fs); line-height: .82; letter-spacing: .005em; text-transform: uppercase;
  color: var(--c); animation: pw-in {IN_S}s var(--ease) both, pw-out {OUT_S}s ease-in var(--o) forwards; }}
.pw.first {{ animation-name: pw-first, pw-out; }}
.dot {{ flex: none; width: {DOT_PX}px; height: {DOT_PX}px; border-radius: 50%; background: {SIGNAL}; }}
@keyframes pw-in {{ from {{ opacity: 0; transform: translateY(12px) scale(.96); }} to {{ opacity: 1; transform: none; }} }}
@keyframes pw-first {{ from {{ transform: translateY(6px) scale(.96); }} to {{ transform: none; }} }}
@keyframes pw-out {{ to {{ opacity: 0; transform: translateY(-6px); }} }}
.pls {{ position: absolute; left: {PILL_LEFT}px; top: {PILL_TOP}px; width: {PILL_W}px; display: flex; flex-wrap: wrap; align-items: flex-start; gap: {PILL_GAP}px; }}
.pl {{ display: inline-flex; align-items: center; height: {PILL_H}px; padding: 0 40px; border-radius: {PILL_H // 2}px; background: rgba(11,13,14,.92);
  border: 2px solid rgba(255,255,255,.14); box-shadow: 0 10px 28px rgba(0,0,0,.32); font-family: "Narrow"; font-weight: 600; font-stretch: 100%;
  font-size: 60px; letter-spacing: .04em; text-transform: uppercase; color: {PAPER}; opacity: 0;
  animation: pl-in {IN_S}s var(--ease) var(--a) forwards, pl-out {OUT_S}s ease-in var(--o) forwards; }}
@keyframes pl-in {{ from {{ opacity: 0; transform: translateY(12px) scale(.96); }} to {{ opacity: 1; transform: none; }} }}
@keyframes pl-out {{ to {{ opacity: 0; transform: translateY(6px); }} }}
@keyframes v-out {{ to {{ opacity: 0; filter: blur(3px); }} }}
@keyframes v-in {{ from {{ opacity: 0; filter: blur(3px); }} to {{ opacity: 1; filter: none; }} }}
.ntag {{ position: absolute; left: 72px; top: 1010px; padding: 12px 26px 14px; background: rgba(11,13,14,.9); border-left: 6px solid {PAPER}; border-radius: 6px;
  animation: pl-in {IN_S}s var(--ease) both, pl-out {OUT_S}s ease-in var(--o) forwards; }}
.ntag b {{ display: block; font-family: "UI"; font-weight: 700; font-size: 44px; line-height: 1.15; color: {PAPER}; }}
.ntag span {{ display: block; font-family: "Narrow"; font-weight: 600; font-size: 28px; letter-spacing: .14em; text-transform: uppercase; color: {GREY}; }}
.stk.ink {{ color: {INK}; }}
.stk.ink .key {{ color: {SIGNAL}; }}
.stk.ink .gros {{ font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: var(--fs, 120px); line-height: 1.02; letter-spacing: .005em;
  text-transform: uppercase; color: {INK}; }}
.stk.ink .gros .key {{ color: {SIGNAL}; }}
.sheet {{ position: absolute; inset: 0; background: {PAPER};
  animation: sheet-in {SHEET_IN_S}s cubic-bezier(.77,0,.175,1) both, sheet-out {SHEET_OUT_S}s cubic-bezier(.77,0,.175,1) var(--o) forwards; }}
@keyframes sheet-in {{ from {{ clip-path: inset(100% 0 0 0); }} to {{ clip-path: inset(0); }} }}
@keyframes sheet-out {{ from {{ clip-path: inset(0); }} to {{ clip-path: inset(0 0 100% 0); }} }}
.lab {{ position: absolute; left: {PAGE_LEFT}px; top: 190px; font-family: "Narrow"; font-weight: 600; font-size: 40px; letter-spacing: .16em; text-transform: uppercase;
  color: {GREY}; }}
.lab.s1 {{ animation: v-out .2s ease var(--f) forwards; }}
.lab.s2 {{ opacity: 0; animation: v-in .2s ease var(--f) forwards; }}
.clab {{ position: absolute; font-family: "Narrow"; font-weight: 600; font-size: 40px; letter-spacing: .16em; text-transform: uppercase; color: {GREY}; opacity: 0;
  animation: pl-in {IN_S}s var(--ease) var(--a) forwards, pl-out {OUT_S}s ease-in var(--o, 99s) forwards; }}
.hv {{ position: absolute; left: 60px; top: {SCENE_WORD_TOP}px; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: var(--fs); line-height: .86;
  letter-spacing: .005em; text-transform: uppercase; white-space: nowrap; transform-origin: 0 50%; }}
.hv.v1 {{ color: {INK}; animation: hug 7s linear both, v-out .2s ease var(--f) forwards; }}
.hv.v2 {{ color: {SIGNAL}; opacity: 0; animation: hug 7s linear var(--f) both, v-in .2s ease var(--f) forwards; }}
@keyframes hug {{ from {{ transform: scale(1); }} to {{ transform: scale(1.04); }} }}
.emo {{ position: absolute; inset: 0; opacity: 0; animation: pl-in {IN_S}s var(--ease) var(--a) forwards, pl-out {OUT_S}s ease-in var(--o) forwards; }}
.itm {{ position: absolute; left: {PAGE_LEFT}px; display: flex; align-items: flex-start; gap: 36px; opacity: 0;
  animation: pl-in {IN_S}s var(--ease) var(--a) forwards; }}
.itm span {{ font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: var(--fs); line-height: .9; letter-spacing: .005em; text-transform: uppercase;
  color: {INK}; white-space: nowrap; }}
.itm .dot {{ margin-top: calc(var(--fs) * .45 - {DOT_PX // 2}px + var(--bx, 0px)); animation: pl-out {OUT_S}s ease-in var(--d) forwards; }}
.itm .box {{ padding: {BOX_PAD}px {BOX_SIDE}px; border: {BOX_BORDER}px dashed {INK}; border-radius: 64px; }}
.pl.dashed {{ background: rgba(11,13,14,.55); border: {BOX_BORDER}px dashed rgba(244,241,234,.92); box-shadow: none; }}
.hv.v1.late {{ opacity: 0; animation: hug 7s linear both, v-in .24s var(--ease) var(--j) forwards, v-out .2s ease var(--f) forwards; }}
.sheet.first {{ animation: sheet-out {SHEET_OUT_S}s cubic-bezier(.77,0,.175,1) var(--o) forwards; }}
.pgl {{ position: absolute; left: {PAGE_LEFT}px; font-family: "Narrow"; font-weight: 700; font-stretch: 75%; font-size: var(--fs); line-height: .9; letter-spacing: .005em;
  text-transform: uppercase; color: {INK}; white-space: nowrap; opacity: 0; animation: pl-in {IN_S}s var(--ease) var(--a) forwards; }}
.pgl.first {{ opacity: 1; animation: pw-first {IN_S}s var(--ease) both; }}
.kw {{ font-weight: inherit; animation: kw-on .12s linear var(--k) both, kw-off .12s linear var(--e) forwards; }}
@keyframes kw-on {{ from {{ color: {INK}; }} to {{ color: {SIGNAL}; }} }}
@keyframes kw-off {{ from {{ color: {SIGNAL}; }} to {{ color: {INK}; }} }}
.pgdot {{ display: inline-block; width: calc(var(--fs) * .2); height: calc(var(--fs) * .2); margin-left: calc(var(--fs) * .08); border-radius: 50%; background: {SIGNAL};
  opacity: 0; animation: pl-in {IN_S}s var(--ease) var(--a) forwards; }}
"""


def find_word(rows: list, index: int, reach: int, token: str, nth: int = 1) -> dict:
    """Le `nth`-ième mot dit `token` dans la ligne `index` et les `reach` lignes suivantes."""
    seen = 0
    for row in rows[index:index + reach + 1]:
        for word in row["_words"]:
            if C.token(word["text"]) == token:
                seen += 1
                if seen == nth:
                    return word
    raise ValueError(f"mot absent des lignes {index} à {index + reach} : « {token} » (n° {nth})")


def spoken_tokens(rows: list, index: int, reach: int) -> set:
    return {C.token(w["text"]) for row in rows[index:index + reach + 1] for w in row["_words"]}


def check_texts(rows: list) -> None:
    """Tout mot affiché par un élément graphique doit être dit dans les lignes que l'élément couvre."""
    for i, row in enumerate(rows):
        pools = []
        if row.get("affiche"):
            pools.append((row["affiche"]["mot"], 0))
        for pill in row.get("pastilles", []):
            pools.append((pill["texte"], row.get("etendre", 0)))
        card = row.get("carte")
        if card:
            reach = card.get("etendre", 0)
            pools += [(card["etiquette"], reach), (card["etiquette_apres"], reach), (card["valeur"], reach), (card["bascule"], reach)]
            pools += [(item["etiquette"], reach) for item in card.get("animations", []) if item.get("etiquette")]
        scene = row.get("liste")
        if scene:
            reach = scene.get("etendre", 0)
            pools += [(scene["etiquette"]["texte"], reach), *[(item["texte"], reach) for item in scene["elements"]]]
        page = row.get("page")
        if page:
            reach = page.get("etendre", 0)
            pools += [(line["texte"].replace("/", " "), reach) for line in page["lignes"]]
            pools += [(page["etiquette"]["texte"], reach, page.get("avant", 0))] if page.get("etiquette") else []      # `avant` : lignes précédentes où l'étiquette a été dite
        for entry in pools:
            text, reach, back = entry[0], entry[1], (entry[2] if len(entry) > 2 else 0)
            spoken = spoken_tokens(rows, max(i - back, 0), reach + back)
            missing = [w for w in text.split() if C.token(w) not in spoken]
            if missing:
                raise ValueError(f"« {' '.join(missing)} » est affiché mais n'est pas dit dans « {row['phrase']} »")


def poster_size(text: str) -> float:
    font = ImageFont.truetype(str(FONTS / "bahnschrift.ttf"), 100)
    font.set_variation_by_axes([700, 75])
    return min(POSTER_WIDTH / (font.getlength(text.upper()) / 100), POSTER_MAX)


def mask_tops(clip_dir: Path, window_id: int) -> list:
    """Ligne la plus haute de la silhouette détourée, image par image (mesure exacte du sommet des cheveux)."""
    source = clip_dir / "assets" / "video" / f"person_{window_id}.webm"
    raw = subprocess.run(["ffmpeg", "-v", "error", "-c:v", "libvpx-vp9", "-i", str(source), "-vf", "alphaextract,scale=108:192:flags=area,format=gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    tops = []
    for frame in np.frombuffer(raw, np.uint8).reshape(-1, 192, 108):
        rows = np.where((frame > 128).sum(axis=1) >= 8)[0]
        if len(rows):
            tops.append(float(rows[0]) * 10)
    return tops


def hair_top_of(rows: list, windows: list, clip_dir: Path) -> float:
    """Sommet des cheveux le plus haut atteint pendant les mots d'affiche (le zoom `punch` monte la tête) : les lettres restent lisibles à tout instant."""
    tops = [t for w in windows if rows[w["row"]].get("affiche") for t in mask_tops(clip_dir, w["id"])]
    return float(np.percentile(tops, 5)) if tops else 0.0


def poster_center(hair_top: float, size: float) -> float:
    """Centre vertical du mot. Tous les mots d'affiche partagent la même ligne de base, un peu sous le sommet des cheveux."""
    baseline = hair_top + POSTER_OVERLAP * CAP_HEIGHT * POSTER_MAX
    return max(baseline - CAP_HEIGHT * size / 2, POSTER_MIN_TOP + .41 * size)


def poster_layer(cid: str, spec: dict, start: float, end: float, track: int, centre: float, first: bool, hold: bool, with_dot: bool = True) -> str:
    size = poster_size(spec["mot"])
    colour = SIGNAL if spec.get("couleur") == "rouge" else PAPER
    out = "--o:99s" if hold else f"--o:{max(end - start - OUT_S, 0):.3f}s"
    dot = '<i class="dot"></i>' if with_dot else ""      # v7 : le point rouge est un objet à lui, il n'accompagne plus le mot d'affiche
    body = (f'<div class="pw{" first" if first else ""}" style="top:{centre - .41 * size:.0f}px;--fs:{size:.0f}px;--c:{colour};{out}">'
            f'{dot}<span>{html.escape(spec["mot"])}</span></div>')
    return X.layer(cid, start, end, track, Z_POSTER, body)


def place_tags(blocks: list, windows: list, card: dict, sheet_spans: list) -> list:
    """Cartouche de nom. Avec `a` (instant monté) il est posé exactement là, à condition de tenir dans un plan d'AJ et de ne jamais tomber sur une feuille ;
    sans `a`, on garde le choix automatique du style (clip 1)."""
    spec = card.get("cartouche")
    if not spec or "a" not in spec:
        return S0.auto_tags(blocks, windows, card)
    at, length = float(spec["a"]), float(spec.get("duree", S0.TAG_S))
    fitting = [r for r in S0.visible_runs(blocks, windows) if r["who"] == "john" and r["start"] <= at + 1e-6 and at + length <= r["end"] + 1e-6]
    if not fitting:
        raise ValueError(f"le cartouche demandé à {at:.2f} s ne tient pas dans un plan d'AJ")
    clash = [span for span in sheet_spans if at < span[1] and at + length > span[0]]
    if clash:
        raise ValueError(f"le cartouche demandé à {at:.2f} s tombe sur une feuille {clash}")
    return [(spec, at, length)]


def pills_end(rows: list, index: int, reach: int, blocks: list) -> float:
    """Les pastilles restent 0,3 s après le dernier mot, mais s'effacent sur une coupe qui montre une autre personne."""
    last = rows[min(index + reach, len(rows) - 1)]["t1"]
    who = S0.block_at(last - .02, blocks)["who"]
    cut = next((b["t0"] for b in blocks if last - .02 < b["t0"] <= last + .3 and b["who"] != who), None)
    return cut if cut is not None else last + .3


def pills_layer(cid: str, row: dict, rows: list, index: int, track: int, blocks: list) -> tuple:
    reach = row.get("etendre", 0)
    items = [(p["texte"], find_word(rows, index, reach, C.token(p["mot"]))["start"] - LEAD_S) for p in row["pastilles"]]
    start = max(min(at for _t, at in items) - .06, 0)
    end = pills_end(rows, index, reach, blocks)
    delays, last = [], -1.0
    for _text, at in items:
        last = max(at - start, last + STAGGER_S)
        delays.append(last)
    dashed = [" dashed" if p.get("pointille") else "" for p in row["pastilles"]]
    cells = "".join(f'<span class="pl{style}" style="--a:{d:.3f}s">{html.escape(t)}</span>' for (t, _a), d, style in zip(items, delays, dashed))
    body = f'<div class="pls" style="--o:{max(end - start - OUT_S, 0):.3f}s">{cells}</div>'
    return X.layer(cid, start, end, track, Z_UI, body), start, end, [start + d + LEAD_S for d in delays]


def tag_layer(cid: str, spec: dict, at: float, length: float, track: int) -> str:
    sub = f'<span>{html.escape(spec["sous"])}</span>' if spec.get("sous") else ""
    body = f'<div class="ntag" style="--o:{max(length - OUT_S, 0):.3f}s"><b>{html.escape(spec["texte"])}</b>{sub}</div>'
    return X.layer(cid, at, at + length, track, Z_TAG, body)


def caption_blocks(rows: list, blocks: list, duration: float, hold_last: bool = False) -> list:
    """Blocs de sous-titres : (identifiant, lignes, début, fin, haut, plan, mots en rouge). Un mot en rouge au plus, là où la ligne le demande (`cles`)."""
    out = []
    for i, row in enumerate(rows):
        if row.get("sans_texte"):
            continue
        spoken = row["_words"]
        keys = {"".join(c for c in C.token(k) if c.isalpha()) for k in row.get("cles", [])}
        following = rows[i + 1]["t0"] if i + 1 < len(rows) else duration
        if row.get("texte"):
            block = S0.block_at(row["t0"], blocks)
            end = duration if hold_last and i == len(rows) - 1 else min(row["t1"] + row.get("reste_texte", .45), following, S0.block_at(row["t1"] - .02, blocks)["t1"])      # `hold_last` : la dernière ligne reste sur l'image tenue
            out.append((f"tx{i}", S0.explicit_lines(row, spoken), spoken[0]["start"], end, row.get("y") or S0.TEXT_TOP[block["layout"]], block, keys))
            continue
        groups = S0.auto_groups(spoken)
        for k, group in enumerate(groups):
            start = group[0]["start"]
            block = S0.block_at(start, blocks)
            later = groups[k + 1][0]["start"] if k + 1 < len(groups) else following       # un groupe s'efface quand le suivant arrive
            end = min(group[-1]["end"] + .4, later, S0.block_at(group[-1]["end"] - .02, blocks)["t1"])      # le bloc de la fin du groupe : une coupe de montage au milieu ne l'écourte pas
            end = duration if hold_last and i == len(rows) - 1 and k == len(groups) - 1 else end
            out.append((f"tx{i}_{k}", [("cap", [(w["text"], w["start"]) for w in group])], start, end, S0.TEXT_TOP[block["layout"]], block, keys))
    return out


def caption_layers(rows: list, blocks: list, duration: float, ink_spans: list, hold_last: bool = False) -> list:
    """Sous-titres a14s_v1 : blancs sur l'image, à l'encre sur une feuille de papier. Le bloc est coupé aux instants où la feuille passe sur leur zone ;
    dans la suite d'un bloc, les mots déjà dits sont affichés d'emblée (délai négatif), sans rejouer leur entrée."""
    out, track = [], S0.TRACK_TEXT
    for cid, lines, start, end, top, block, keys in caption_blocks(rows, blocks, duration, hold_last):
        for n, (a, b, world, follows) in enumerate(pieces(start, end, ink_spans)):
            layer = X.stack(cid if n == 0 else f"{cid}s{n}", lines, a, b, track, top, world, keys)
            out.append(S0.on_seam(layer.replace("--a:0.000s", "--a:-1s") if follows else layer, block))
            track += 1
    return out


def level_voice(card: dict, clip_dir: Path, duration: float) -> tuple:
    """(piste à mixer, piste pour régler les sons), en chemins relatifs. `niveler: [[début, fin, dB]]` remonte une voix enregistrée plus bas (dans la source, Michael est
    environ 13 dB sous AJ) : filtre passe-haut léger, réduction de bruit, gain, limiteur. Le fichier d'origine reste intact et le résultat est refait à chaque page :
    le gain ne s'additionne pas. Pour régler les sons, la fin est coupée : la note de fin se règle sur le niveau du clip, pas sur un dernier mot dit doucement."""
    spans = card.get("niveler")
    if not spans:
        return "assets/sfx/voice.wav", "assets/sfx/voice.wav"
    source, target = clip_dir / "assets" / "sfx" / "voice.wav", clip_dir / "assets" / "sfx" / "voice_nivelee.wav"
    chain = []
    for begin, end, gain in spans:
        window = f"enable='between(t,{begin:.3f},{end:.3f})'"
        chain += [f"highpass=f=70:{window}", f"afftdn=nr=12:nf=-58:{window}", f"volume={gain}dB:{window}"]
    chain.append("alimiter=limit=0.89:level=disabled")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(source), "-af", ",".join(chain), "-c:a", "pcm_s16le", str(target)], check=True)
    planning = clip_dir / "assets" / "sfx" / "voice_pour_sons.wav"
    cut = duration - SOUND_END_LEAD_S - .7
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(target), "-af", f"volume=0:enable='gte(t,{cut:.3f})'", "-c:a", "pcm_s16le", str(planning)], check=True)
    return "assets/sfx/voice_nivelee.wav", "assets/sfx/voice_pour_sons.wav"


def plan_sounds(clip: str, clip_dir: Path, duration: float, events: list, voice_file: str = "assets/sfx/voice.wav", roles: dict = None) -> list:
    """Six sons doux au plus : chacun sur un événement visuel, jamais de remplissage, un silence avant la chute."""
    roles = roles or M.event_roles()
    S.OUT, S.ROOT = clip_dir, ROOT
    SFX.ROLES_V2, SFX.END_SOUNDS = roles, ["end_tink"]
    SFX.MAX_SOUNDS_V2, SFX.GAP_V2 = MAX_SOUNDS, M.EVENT_SOUND_GAP_S
    candidates = [c for c in events if c[0] != "end"] + [("end", duration - SOUND_END_LEAD_S)]
    return SFX.plan_v2(clip, duration, candidates, clip_dir / voice_file)


def narrow_font() -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(FONTS / "bahnschrift.ttf"), 100)
    font.set_variation_by_axes([700, 75])
    return font


def scene_word_size(text: str) -> float:
    return min(SCENE_WORD_W / (narrow_font().getlength(text.upper()) / 100), SCENE_WORD_MAX)


def wrap_words(text: str, size: float, width: float) -> list:
    font = narrow_font()
    lines, current = [], ""
    for word in text.upper().split():
        trial = f"{current} {word}".strip()
        if current and font.getlength(trial) / 100 * size > width:
            lines.append(current)
            current = word
        else:
            current = trial
    return [*lines, current]


def sheet_layer(cid: str, start: float, exit_at: float, track: int, body: str, first: bool = False) -> tuple:
    """Feuille de papier : un volet la découvre du bas vers le haut en 380 ms, elle tient, puis se referme vers le haut en 300 ms à partir de `exit_at`.
    `first` : la feuille est déjà là à la première image (ouverture à froid), sans volet d'entrée."""
    end = exit_at + SHEET_OUT_S
    return X.layer(cid, start, end, track, Z_SHEET, f'<div class="{"sheet first" if first else "sheet"}" style="--o:{exit_at - start:.3f}s">{body}</div>'), end


def beat_spans(rows: list, index: int, reach: int, items: list, end_at: float) -> list:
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
    value_at = word(card["valeur"])["start"]
    late = bool(card.get("depuis"))          # la feuille s'ouvre sur l'étiquette, le grand mot n'entre qu'à son propre mot
    start = (word(card["depuis"])["start"] if late else value_at) - SCENE_LEAD_S
    flip = word(card["bascule"])["start"]
    stop = word(card["fin"]["mot"], card["fin"].get("n", 1))
    exit_at = stop["end"] + card.get("tenir", 0)
    size = min(scene_word_size(card["valeur"]), scene_word_size(card["bascule"]))
    flip_style = f"--f:{flip - start:.3f}s"
    enter_style = f";--j:{max(value_at - LEAD_S - start, 0):.3f}s" if late else ""
    items = card["animations"]
    spans = beat_spans(rows, index, reach, items, exit_at + SHEET_OUT_S + OUT_S)
    cells = []
    for item, (begin, end) in zip(items, spans):
        cells.append(emoji_cell(item, begin, end, start, SCENE_EMOJI_AT, item.get("taille", SCENE_EMOJI_SIZE)))
        if item.get("etiquette"):
            cells.append(f'<small class="clab" style="left:{PAGE_LEFT}px;top:{SCENE_LABEL_TOP}px;--a:{begin - start:.3f}s;--o:{max(end - start - OUT_S, 0):.3f}s">'
                         f'{html.escape(item["etiquette"])}</small>')
    body = (f'<small class="lab s1" style="{flip_style}">{html.escape(card["etiquette"])}</small>'
            f'<small class="lab s2" style="{flip_style}">{html.escape(card["etiquette_apres"])}</small>'
            f'<span class="hv v1{" late" if late else ""}" style="--fs:{size:.0f}px;{flip_style}{enter_style}">{html.escape(card["valeur"])}</span>'
            f'<span class="hv v2" style="--fs:{size:.0f}px;{flip_style}">{html.escape(card["bascule"])}</span>' + "".join(cells))
    layer, _end = sheet_layer(cid, start, exit_at, track, body)
    return {"layer": layer, "start": start, "exit": exit_at, "events": [("scene", start), ("detail", flip)],
            "graphics": [start, flip, *[begin for begin, _end in spans]], "animation_starts": [begin + LEAD_S for begin, _end in spans], "inner": [flip]}


def list_layout(items: list, boxed: list = None) -> tuple:
    """La plus grande taille de lettres pour laquelle la liste tient entre LIST_TOP et LIST_BOTTOM, sans qu'une ligne dépasse LIST_TEXT_W : (taille, [(y, lignes, hauteur)]).
    Une ligne dans un cadre en pointillés (`boxed`) perd la place de sa marge et de son trait."""
    font = narrow_font()
    boxed = boxed or [False] * len(items)
    side, high = 2 * (BOX_SIDE + BOX_BORDER), 2 * (BOX_PAD + BOX_BORDER)
    for size in range(170, 89, -2):
        wrapped = [wrap_words(text, size, LIST_TEXT_W - (side if box else 0)) for (text, _at), box in zip(items, boxed)]
        heights = [len(lines) * size * .9 + (high if box else 0) for lines, box in zip(wrapped, boxed)]
        widest = max(font.getlength(line) / 100 * size + (side if box else 0) for lines, box in zip(wrapped, boxed) for line in lines)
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
    start = word(spec["etiquette"]["mot"], spec["etiquette"].get("n", 1))["start"] - SCENE_LEAD_S
    items = [(item["texte"], word(item["mot"], item.get("n", 1))["start"] - LEAD_S) for item in spec["elements"]]
    stop = word(spec["fin"]["mot"], spec["fin"].get("n", 1))
    exit_at = stop["end"] + spec.get("tenir", 0)
    boxed = [item.get("boite") == "pointille" for item in spec["elements"]]
    size, placed = list_layout(items, boxed)
    centres = [top + height / 2 for top, _lines, height in placed]
    icon = min([LIST_EMOJI_SIZE, *[b - a - 6 for a, b in zip(centres, centres[1:])]])      # deux icônes voisines ne se touchent pas
    cells = []
    for k, (item, (_text, at), (top, lines, height), box) in enumerate(zip(spec["elements"], items, placed, boxed)):
        gone = items[k + 1][1] - start if k + 1 < len(items) else 99
        text = "<br>".join(html.escape(line) for line in lines)
        shift = f";--bx:{BOX_PAD + BOX_BORDER}px" if box else ""
        cells.append(f'<div class="itm" style="top:{top:.0f}px;--fs:{size}px;--a:{at - start:.3f}s{shift}"><i class="dot" style="--d:{gone:.3f}s"></i>'
                     f'<span{" class=box" if box else ""}>{text}</span></div>')
        if item.get("anim"):
            cells.append(emoji_cell({"nom": item["anim"], "boucle": True}, at, exit_at + SHEET_OUT_S + OUT_S, start, (LIST_EMOJI_X, top + height / 2), icon))
    label = f'<small class="lab">{html.escape(spec["etiquette"]["texte"])}</small>'
    layer, _end = sheet_layer(cid, start, exit_at, track, label + "".join(cells))
    appear = [at + LEAD_S for _text, at in items]
    return {"layer": layer, "start": start, "exit": exit_at, "events": [("scene", start)] + [("detail", at) for at in appear], "graphics": [start, *appear], "inner": appear}


def word_from(rows: list, index: int, reach: int, token: str, after: float) -> dict:
    """Le premier mot dit `token` à partir de l'instant `after`, dans la ligne `index` et les `reach` lignes suivantes."""
    for row in rows[index:index + reach + 1]:
        for word in row["_words"]:
            if C.token(word["text"]) == token and word["start"] >= after:
                return word
    raise ValueError(f"mot absent après {after:.2f} s : « {token} »")


def mark_word(lines: list, token: str, markup: str) -> list:
    """Dans des lignes de texte, enveloppe le premier mot qui correspond à `token` dans `markup` (le `{}` de `markup` reçoit le mot) ; le reste est échappé."""
    out, done = [], False
    for line in lines:
        shown = []
        for text in line.split():
            if not done and C.token(text) == token:
                shown.append(markup.format(html.escape(text)))
                done = True
            else:
                shown.append(html.escape(text))
        out.append(" ".join(shown))
    return out


def page_layout(texts: list) -> tuple:
    """La plus grande taille pour laquelle toutes les lignes tiennent entre PAGE_TOP et PAGE_BOTTOM (une ligne trop longue passe sur deux lignes ou plus) :
    (taille, [(haut, lignes)]), le bloc étant centré dans la hauteur de la page."""
    font = narrow_font()
    for size in range(PAGE_MAX, PAGE_MIN - 1, -2):
        wrapped = [[sub for part in text.split("/") if part.strip() for sub in wrap_words(part.strip(), size, PAGE_W)] for text in texts]      # `/` : coupe de ligne imposée
        heights = [len(lines) * size * .9 for lines in wrapped]
        total = sum(heights) + size * PAGE_GAP * (len(texts) - 1)
        widest = max(font.getlength(line) / 100 * size for lines in wrapped for line in lines)
        if widest <= PAGE_W and total <= PAGE_BOTTOM - PAGE_TOP:
            break
    else:
        raise ValueError(f"la page ne tient pas à {PAGE_MIN} px : {texts}")
    top, placed = PAGE_TOP + (PAGE_BOTTOM - PAGE_TOP - total) / 2, []
    for lines, height in zip(wrapped, heights):
        placed.append((top, lines))
        top += height + size * PAGE_GAP
    return size, placed


def page_scene(cid: str, row: dict, rows: list, index: int, track: int) -> dict:
    """Feuille « page » : des lignes de texte composées en grand, chacune à son premier mot dit. Un seul mot rouge à la fois, qui passe d'une ligne à la suivante ;
    un point rouge final, posé comme un point de fin de phrase, prend la suite du dernier. `premiere` : la feuille est déjà là à la première image."""
    spec = row["page"]
    reach = spec.get("etendre", 0)
    word = lambda token, nth=1: find_word(rows, index, reach, C.token(token), nth)
    lines = spec["lignes"]
    first = bool(spec.get("premiere"))
    opener = spec.get("etiquette") or lines[0]
    start = 0.0 if first else max(word(opener["mot"], opener.get("n", 1))["start"] - SCENE_LEAD_S, 0.0)
    stop = word(spec["fin"]["mot"], spec["fin"].get("n", 1))
    exit_at = stop["end"] + spec.get("tenir", 0)
    appear = [word(line["mot"], line.get("n", 1))["start"] - LEAD_S for line in lines]
    size, placed = page_layout([line["texte"] for line in lines])
    dot_at = stop["start"] + (stop["end"] - stop["start"]) / 2 if spec.get("point") else None
    reds = [(k, word_from(rows, index, reach, C.token(line["rouge"]), appear[k])["start"]) for k, line in enumerate(lines) if line.get("rouge")]
    ends = [*[on for _k, on in reds[1:]], dot_at if dot_at is not None else exit_at + 1]
    marks = {k: (on, off) for (k, on), off in zip(reds, ends)}
    cells = []
    for k, (line, (top, sub)) in enumerate(zip(lines, placed)):
        if k in marks:
            on, off = marks[k]
            sub = mark_word(sub, C.token(line["rouge"]), f'<b class="kw" style="--k:{on - start:.3f}s;--e:{off - start:.3f}s">{{}}</b>')
        else:
            sub = [html.escape(text) for text in sub]
        if dot_at is not None and k == len(lines) - 1:
            sub[-1] += f'<i class="pgdot" style="--a:{dot_at - start:.3f}s"></i>'
        cells.append(f'<div class="pgl{" first" if first and k == 0 else ""}" style="top:{top:.0f}px;--fs:{size}px;--a:{max(appear[k] - start, 0):.3f}s">{"<br>".join(sub)}</div>')
    label = f'<small class="lab">{html.escape(spec["etiquette"]["texte"])}</small>' if spec.get("etiquette") else ""
    layer, _end = sheet_layer(cid, start, exit_at, track, label + "".join(cells), first)
    shown = [at + LEAD_S for at in appear]
    return {"layer": layer, "start": start, "exit": exit_at, "first": first, "events": [("scene", start)],
            "graphics": [start, *shown, *([dot_at] if dot_at is not None else [])], "inner": shown}


def row_animation_layers(index: int, row: dict, rows: list, track: int, total: float) -> tuple:
    """Animations Noto posées sur l'image d'AJ, dans la bande du haut : chacune de son mot jusqu'à `jusqua`, pendant `duree` secondes, jusqu'à la fin du clip (`reste`)
    ou jusqu'à la suivante."""
    items = row["animations"]
    reach = row.get("etendre", 0)
    starts = [find_word(rows, index, reach, C.token(item["mot"]), item.get("n", 1))["start"] - item.get("avant", LEAD_S) for item in items]
    layers, spans = [], []
    for k, item in enumerate(items):
        if item.get("reste"):
            end = total
        elif item.get("duree"):
            end = starts[k] + item["duree"]
        elif item.get("jusqua"):
            end = find_word(rows, index, reach, C.token(item["jusqua"]))["end"] + ROW_EMOJI_TAIL_S
        else:
            end = starts[k + 1] if k + 1 < len(items) else row["t1"] + ROW_EMOJI_TAIL_S
        at = (item.get("x", ROW_EMOJI_AT[0]), item.get("y", ROW_EMOJI_AT[1]))
        cell = emoji_cell(item, starts[k], end + (5 if item.get("reste") else 0), starts[k], at, item.get("taille", ROW_EMOJI_SIZE))      # `reste` : pas de fondu de sortie
        layers.append(X.layer(f"emo{index}_{k}", starts[k], end, track + k, Z_EMOJI, cell))
        spans.append((starts[k], end))
    return layers, spans


def pieces(start: float, end: float, ink_spans: list) -> list:
    """Coupe un bloc de sous-titres aux instants où une feuille recouvre ou libère leur zone : (début, fin, monde, est_une_suite)."""
    edges = [start]
    for t in sorted({t for span in ink_spans for t in span}):
        if t - edges[-1] >= MIN_PIECE_S and end - t >= MIN_PIECE_S:
            edges.append(t)
    edges.append(end)
    out = []
    for n, (a, b) in enumerate(zip(edges, edges[1:])):
        if b - a < MIN_PIECE_S:
            raise ValueError(f"bloc de sous-titres de {b - a:.3f} s entre {a:.2f} et {b:.2f} : une couche sans durée reste affichée jusqu'à la fin")
        world = "ink" if any(s <= (a + b) / 2 < e for s, e in ink_spans) else "real"
        out.append((a, b, world, n > 0))
    return out


def write_report(clip_dir: Path, card: dict, state: dict, rows: list, graphics: list, changes: list) -> None:
    accents = [{"t": round(r["t0"], 2), "kind": r["camera"]} for r in rows if r.get("camera") not in (None, False, "aucune")]
    accents += [{"t": round(t, 2), "kind": "graphique"} for t in graphics]
    words = state["words"]
    data = {"duration": round(state["duration"], 2), "holds": len(card.get("tenir", [])), "accents": accents,
            "pauses": [round(b["start"] - a["end"], 2) for a, b in zip(words, words[1:])], "scenes": sorted({round(t, 2) for t in changes}),
            "frames": [{"t": round(b["t0"], 2), "end": round(b["t1"], 2), "layout": b["layout"], "step": b["step"], "who": b["who"]} for b in state["blocks"]]}
    (clip_dir / "events.json").write_text(json.dumps(data), encoding="utf-8")


def stage_page(name: str) -> None:
    card = C.load(name)
    clip_dir = S0.clip_dir_of(card)
    V.install(clip_dir)
    LT.reset()
    state = json.loads((clip_dir / "state.json").read_text(encoding="utf-8"))
    montage = E.build_montage(card)
    if abs(montage.duration - state["duration"]) > 1e-3:
        raise SystemExit("le montage a changé : refaire l'étape base")
    blocks, words, duration = state["blocks"], montage.words, state["duration"]
    rows = C.resolve(card, words)
    for row in rows:
        row["_words"] = S0.row_words(row, words)
    check_texts(rows)
    faces = json.loads((clip_dir / "faces.json").read_text(encoding="utf-8"))
    windows = json.loads((clip_dir / "windows.json").read_text(encoding="utf-8"))
    layers, graphics, changes, events, ink_spans, sheet_spans, track = [], [], [], [], [], [], TRACK_UI
    hair_top = hair_top_of(rows, windows, clip_dir)
    print(f"sommet des cheveux (silhouette) : {hair_top:.0f} px")
    for window in windows:
        layers.append(X.person(f"person{window['id']}", f"assets/video/person_{window['id']}.webm", window["start"], window["end"], track, ""))
        track += 1
    for i, row in enumerate(rows):
        spec = row.get("affiche")
        if spec:
            centre = poster_center(hair_top, poster_size(spec["mot"]))
            first = bool(spec.get("premier"))
            start = 0.0 if first else find_word(rows, i, 0, C.token(spec["depuis"]))["start"] - LEAD_S if spec.get("depuis") else row["t0"]
            leave = spec.get("sortie") == "ligne"            # v7 : le mot sort avec la fenêtre de détourage de sa ligne (jamais devant le visage)
            hold = not first and not leave
            window_end = next((w["end"] for w in windows if w["row"] == i), duration)
            end = duration if hold else (min(row["t1"] + .3, window_end) if leave else row["t1"] + .3)
            layers.append(poster_layer(f"big{i}", spec, start, end, track, centre, first, hold, with_dot=not card.get("histoire")))
            track += 1
            graphics.append(start)
            changes += [start] + ([] if hold else [end])
            events.append(("mot", start + .1 if first else start))
        if row.get("pastilles"):
            layer, start, end, appear = pills_layer(f"pills{i}", row, rows, i, track, blocks)
            layers.append(layer)
            track += 1
            graphics += appear
            changes += [start, end]
            events.append(("detail", appear[0]))
        for sound in row.get("sons", []):          # son demandé sur un mot : {mot, role, n}
            events.append((sound["role"], find_word(rows, i, row.get("etendre", 0), C.token(sound["mot"]), sound.get("n", 1))["start"]))
        builders = [free_pay_scene] if row.get("carte") else []
        builders += [list_scene] if row.get("liste") else []
        builders += [page_scene] if row.get("page") else []
        for build in builders:
            scene = build(f"scene{i}", row, rows, i, track)
            layers.append(scene["layer"])
            track += 1
            graphics += scene["graphics"]
            changes += [scene["start"], scene["exit"], *scene.get("inner", [])]      # une ligne qui arrive sur la feuille change l'écran
            events += scene["events"]
            if card.get("sons_animations"):
                events += [("detail", at) for at in scene.get("animation_starts", [])]
            ink_spans.append((scene["start"] if scene.get("first") else scene["start"] + SWAP_IN_S, scene["exit"] + SWAP_OUT_S))
            sheet_spans.append((scene["start"], scene["exit"] + SHEET_OUT_S))
        if row.get("animations"):
            sticker_layers, spans = row_animation_layers(i, row, rows, track, duration)
            layers += sticker_layers
            track += len(sticker_layers)
            graphics += [begin for begin, _end in spans]
            if card.get("sons_animations"):
                events += [("detail", begin + LEAD_S) for begin, _end in spans]
    extra_css = ""
    if card.get("histoire"):
        story = V7S.build(card, rows, duration, track, blocks)
        layers += story["layers"]
        track += story["tracks"]
        graphics += story["graphics"]
        changes += story["changes"]
        events += story["events"]
        extra_css = story["css"]
    tags = place_tags(blocks, windows, card, sheet_spans)
    for k, (spec, at, length) in enumerate(tags):
        layers.append(tag_layer(f"tag{k}", spec, at, length, track + k))
        graphics.append(at)
    captions = caption_layers(rows, blocks, duration, ink_spans, bool(card.get("texte_final_tenu")))
    graphics += [at for row in rows if not row.get("sans_texte") for at, strong in M.line_starts(row) if strong]       # un mot en gros qui arrive est un événement
    voice_file, planning_file = level_voice(card, clip_dir, duration)
    sounds = plan_sounds(card["clip"], clip_dir, duration, events, planning_file, V7S.v7_roles() if card.get("histoire") else None)
    video = (f'<video id="base" class="clip" src="assets/video/base.mp4" muted playsinline data-start="0" data-duration="{duration:.3f}" '
             f'data-media-start="0" data-track-index="0" data-volume="0"></video>')
    voice = (f'<audio id="voice" src="{voice_file}" data-start="0" data-duration="{duration:.3f}" data-media-start="0" '
             f'data-track-index="9" data-volume="1" data-audio-group="master"></audio>')
    body = "\n".join([video, *layers, *captions, voice, S.sfx_tags(sounds)])
    lottie = LT.script(duration)
    if lottie:
        LT.install(clip_dir)
        (clip_dir / "attribution.txt").write_text(LT.ATTRIBUTION + chr(10), encoding="utf-8")
    page = (f'<!doctype html>\n<html lang="en" data-resolution="portrait">\n<head>\n<meta charset="UTF-8" />\n'
            f'<meta name="viewport" content="width=1080, height=1920" />\n<title>{card["clip"]}</title>\n'
            f'<style>:root {{ --accent: {SIGNAL}; }}{B.CSS}{X.FX_CSS}{H.HYBRID_CSS}{V.VARIETE_CSS}{SIGNAL_CSS}{K7.KIT_CSS}{extra_css}</style>\n</head>\n<body>\n'
            f'<div id="root" data-composition-id="smj-{card["clip"]}" data-start="0" data-width="1080" data-height="1920" '
            f'data-duration="{duration:.3f}" data-no-timeline>\n{body}\n</div>\n{lottie}\n</body>\n</html>\n')
    (clip_dir / "index.html").write_text(page, encoding="utf-8")
    write_report(clip_dir, card, state, rows, graphics, changes)
    print(f"{card['clip']}: {len(layers)} calques graphiques, {len(captions)} blocs de texte, {len(sounds)} sons, {duration:.1f} s")


if __name__ == "__main__":
    {"page": stage_page}[sys.argv[2]](sys.argv[1])
