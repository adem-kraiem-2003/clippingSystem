"""Monte un clip Raw Law : image de base depuis le master 4K, puis composition HyperFrames.

Plan large : écran partagé, l'hôte en haut et John en bas. Plan seul : John plein cadre.

    python -X utf8 tools/build_rl.py a14    → clips/a14/ (index.html, assets)
"""
import html
import itertools
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

import framing_rl as FR
from clips_rl import CLIPS

ROOT = Path(__file__).resolve().parent.parent
MASTER = Path("C:/Users/Gigabyte/Downloads/0ba4165e-4a72-4bbf-9e8d-d59f51afbd37/John-Morgan_Raw-Law-Media_Full-Podcast_4K_Master.mp4")
FONTS = Path("D:/clippingsystem/hyperframes-clipping/lhm-shorts/assets/fonts")
LOGO = ROOT / "brief" / "Raw-Law-Media-Original-Logo.png"

SOLO_GROUP = 1
FPS = 24
HOST_CROP = (110, 20, 1350, 1200)
JOHN_CROP = (2309, 287, 1350, 1200)
SOLO_CROP = (1153, 0, 1215, 2160)
CUT_DISTANCE = 0.05
SEARCH_MARGIN_S = 0.5
MAX_LINE_CHARS = 16
MAX_LINE_WORDS = 3
MAX_WORD_GAP_S = 0.35
WATERMARK_OPACITY = 0.9
BRAND_YELLOW = "#F6B90F"
MIN_BLOCK_S = 0.1
CAPTION_TOP = {"split": 985, "split_john": 985, "solo": 1330, "host": 1330, "john": 1330}    # sur la couture en écran partagé, sur la poitrine en plein cadre


def run(*args: str) -> None:
    subprocess.run(args, check=True)


BLACK_GROUP = 2


def exact_cut(rough: float) -> float:
    """Instant de la coupe à l'image près, autour de la valeur trouvée sur le proxy à 5 images/s."""
    start = max(rough - SEARCH_MARGIN_S, 0)
    size = (64, 36)
    raw = subprocess.run(
        ["ffmpeg", "-v", "error", "-hwaccel", "cuda", "-ss", f"{start:.3f}", "-t", f"{2 * SEARCH_MARGIN_S:.3f}", "-i", str(MASTER),
         "-vf", f"scale={size[0]}:{size[1]},format=gray", "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, size[1], size[0]).astype(np.float32) / 255
    jumps = np.abs(np.diff(frames, axis=0)).mean(axis=(1, 2))
    best = int(np.argmax(jumps))
    if jumps[best] < CUT_DISTANCE:
        return rough
    return round(start + (best + 1) * 1001 / 24000, 3)


def black_spans(start: float, end: float) -> list:
    """Le master contient des trous noirs de quelques secondes : le son continue, l'image manque."""
    shots = json.loads((ROOT / "review" / "shots.json").read_text())
    return [(exact_cut(s["start"]), exact_cut(s["end"])) for s in shots if s["group"] == BLACK_GROUP and s["end"] > start and s["start"] < end]


def shot_list(start: float, end: float) -> list:
    shots = json.loads((ROOT / "review" / "shots.json").read_text())
    inside = [s for s in shots if s["end"] > start and s["start"] < end]
    out = []
    for i, shot in enumerate(inside):
        a = start if i == 0 else exact_cut(shot["start"])
        out.append({"start": a, "solo": shot["group"] == SOLO_GROUP})
    for current, following in zip(out, out[1:] + [{"start": end}]):
        current["end"] = following["start"]
    return merge_same_layout(out)


def merge_same_layout(shots: list) -> list:
    merged = []
    for shot in shots:
        if merged and merged[-1]["solo"] == shot["solo"]:
            merged[-1] = {**merged[-1], "end": shot["end"]}
        else:
            merged.append(shot)
    return merged


def insert_block(blocks: list, start: float, end: float, layout: str) -> list:
    """Remplace par `layout` la plage [start, end] d'un bloc, sans changer le temps de la source."""
    out = []
    for block in blocks:
        if end <= block["start"] or start >= block["end"]:
            out.append(block)
            continue
        if start - block["start"] >= MIN_BLOCK_S:
            out.append({**block, "end": start})
        out.append({**block, "start": max(start, block["start"]), "end": min(end, block["end"]), "layout": layout})
        if block["end"] - end >= MIN_BLOCK_S:
            out.append({**block, "start": end})
    return [block for block in out if block["end"] - block["start"] >= MIN_BLOCK_S]


def block_crops(block: dict, solo_frame: str, known: dict) -> list:
    """Cadres du bloc, de haut en bas de l'écran. `known` garde les derniers yeux fiables : un bloc où le visage n'est pas
    vu (profil, main devant) reprend la dernière position, ce qui convient à une caméra sur pied."""
    if block["layout"] == "solo":
        eyes = FR.median_eyes(MASTER, block["start"], block["end"], 1)
        known["solo"] = eyes[0] if eyes else known["solo"]
        return [FR.crop_box(known["solo"], FR.FRAMES[solo_frame])]
    eyes = FR.median_eyes(MASTER, block["start"], block["end"], 2)
    known["pair"] = eyes or known["pair"]
    host, john = known["pair"]
    if block["layout"] == "host":
        return [FR.crop_box(host, FR.FRAMES["host_full"])]
    bottom = "split_bottom_tight" if block["layout"] == "split_john" else "split_bottom"
    return [FR.crop_box(host, FR.FRAMES["split_top"]), FR.crop_box(john, FR.FRAMES[bottom])]


def framed_blocks(spec: dict, shots: list) -> list:
    """Blocs à cadre calculé, si la fiche demande `framing` ; sinon les cadres fixes d'origine."""
    plan = spec.get("framing")
    if plan is None:
        return shots
    blocks = [{**shot, "layout": "solo" if shot["solo"] else "split"} for shot in shots]
    for start, end, layout in plan.get("inserts", ()):
        blocks = insert_block(blocks, start, end, layout)
    solo_frames = itertools.cycle(plan["solo"])
    framed, known = [], {}
    for block in blocks:
        frame = next(solo_frames) if block["layout"] == "solo" else ""
        framed.append({**block, "crops": block_crops(block, frame, known)})
    return framed


def crop_filter(box: tuple, width: int, height: int) -> str:
    x, y, w, h = box
    return f"crop={w}:{h}:{x}:{y},scale={width}:{height}:flags=lanczos,setsar=1"


def shot_chain(index: int, shot: dict, origin: float) -> str:
    a, b = shot["start"] - origin, shot["end"] - origin
    trimmed = f"[in{index}]trim={a:.4f}:{b:.4f},setpts=PTS-STARTPTS"
    crops = shot.get("crops")
    if crops and len(crops) == 1:
        return f"{trimmed},{crop_filter(crops[0], 1080, 1920)}[s{index}]"
    if crops:
        return (f"{trimmed},split[h{index}][j{index}];"
                f"[h{index}]{crop_filter(crops[0], 1080, 960)}[ht{index}];"
                f"[j{index}]{crop_filter(crops[1], 1080, 960)}[jt{index}];"
                f"[ht{index}][jt{index}]vstack[s{index}]")
    if shot["solo"]:
        return f"{trimmed},{crop_filter(SOLO_CROP, 1080, 1920)}[s{index}]"
    return (f"{trimmed},split[h{index}][j{index}];"
            f"[h{index}]{crop_filter(HOST_CROP, 1080, 960)}[ht{index}];"
            f"[j{index}]{crop_filter(JOHN_CROP, 1080, 960)}[jt{index}];"
            f"[ht{index}][jt{index}]vstack[s{index}]")


def render_base(clip_dir: Path, start: float, end: float, shots: list) -> None:
    outputs = "".join(f"[in{i}]" for i in range(len(shots)))
    chains = [f"[0:v]split={len(shots)}{outputs}"] + [shot_chain(i, s, start) for i, s in enumerate(shots)]
    joined = "".join(f"[s{i}]" for i in range(len(shots)))
    graph = ";".join(chains) + f";{joined}concat=n={len(shots)}:v=1:a=0,fps={FPS}[v]"
    run("ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(MASTER),
        "-filter_complex", graph, "-map", "[v]", "-c:v", "libx264", "-preset", "medium", "-crf", "14", "-pix_fmt", "yuv420p",
        str(clip_dir / "assets" / "video" / "base.mp4"))
    run("ffmpeg", "-y", "-v", "error", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}", "-i", str(MASTER), "-vn", "-ac", "2",
        "-ar", "48000", "-c:a", "pcm_s16le", str(clip_dir / "assets" / "voice.wav"))


def clip_words(spec: dict) -> list:
    words = json.loads((ROOT / "source" / "words_aligned.json").read_text(encoding="utf-8"))
    fixes = spec.get("word_fix", {})
    out = []
    for word in words:
        if not spec["start"] <= word["start"] < spec["end"]:
            continue
        text = fixes.get(round(word["start"], 2), word["text"])
        if text:
            out.append({"text": text, "start": word["start"] - spec["start"], "end": word["end"] - spec["start"]})
    return out


def caption_lines(words: list, cuts: tuple = ()) -> list:
    """Lignes de sous-titres ; une ligne ne chevauche jamais `cuts`, car le cadre change de place à ces instants."""
    lines, current = [], []
    for word in words:
        chars = sum(len(w["text"]) + 1 for w in current) + len(word["text"])
        too_far = current and word["start"] - current[-1]["end"] > MAX_WORD_GAP_S
        ended = current and re.search(r"[.?!,]$", current[-1]["text"])
        crosses = current and any(current[0]["start"] < cut <= word["start"] for cut in cuts)
        if current and (chars > MAX_LINE_CHARS or len(current) >= MAX_LINE_WORDS or too_far or ended or crosses):
            lines.append(current)
            current = []
        current.append(word)
    return lines + [current] if current else lines


def clean(text: str) -> str:
    return text.rstrip(",.").upper()


def caption_top(at: float, blocks: list, origin: float) -> str:
    """Style de position d'une ligne de sous-titres selon le cadre à cet instant ; vide pour les clips à cadre fixe."""
    for block in blocks:
        if "layout" in block and block["start"] - origin <= at < block["end"] - origin:
            return f' style="top:{CAPTION_TOP[block["layout"]]}px"'
    return ""


def caption_html(lines: list, keywords: set, total: float, blocks: list, origin: float) -> str:
    out = []
    for i, line in enumerate(lines):
        start = line[0]["start"]
        following = lines[i + 1][0]["start"] if i + 1 < len(lines) else total
        end = min(line[-1]["end"] + 0.5, following, *[b["end"] - origin - 1 / FPS for b in blocks if b["end"] - origin > start + 1 / FPS])
        spans = []
        for word in line:
            is_key = re.sub(r"\W", "", word["text"]).lower() in keywords
            spans.append(f'<span class="w{" key" if is_key else ""}" style="--a:{word["start"] - start:.3f}s">'
                         f'{html.escape(clean(word["text"]))}</span>')
        out.append(f'<div id="cap{i:03d}" class="clip cap" data-start="{start:.3f}" data-duration="{end - start:.3f}" '
                   f'data-track-index="3"{caption_top(start, blocks, origin)}>{" ".join(spans)}</div>')
    return "\n".join(out)


def timed_layer(element_id: str, start: float, length: float, track: int, body: str) -> str:
    return (f'<div id="{element_id}" class="clip layer" data-start="{start:.3f}" data-duration="{length:.3f}" '
            f'data-track-index="{track}">{body}</div>')


CSS = f"""
@font-face {{ font-family: "Black"; src: url("assets/fonts/seguibl.ttf"); font-weight: 900; }}
@font-face {{ font-family: "UI"; src: url("assets/fonts/segoeuib.ttf"); font-weight: 700; }}
* {{ margin: 0; padding: 0; box-sizing: border-box; }}
html, body {{ width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; color: #fff; }}
#base {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
.layer {{ position: absolute; inset: 0; }}
#mark {{ position: absolute; left: 90px; top: 300px; padding: 12px 14px 10px; border-radius: 12px; background: rgba(0,0,0,.4);
  opacity: {WATERMARK_OPACITY}; }}
#mark img {{ display: block; width: 138px; height: auto; }}
#mark span {{ display: block; margin-top: 6px; font: 700 23px "UI"; color: #fff; }}
.cap {{ position: absolute; left: 60px; right: 150px; top: 985px; text-align: center; }}
.cap .w {{ display: inline-block; margin: 0 7px; font: 900 76px/1.06 "Black"; color: #fff; -webkit-text-stroke: 9px #000;
  paint-order: stroke fill; text-shadow: 0 6px 0 rgba(0,0,0,.5); animation: word-in .14s ease-out var(--a) both; }}
.cap .w.key {{ color: {BRAND_YELLOW}; }}
@keyframes word-in {{ from {{ opacity: 0; transform: translateY(8px) scale(.96); }} to {{ opacity: 1; transform: none; }} }}
.hook {{ position: absolute; left: 60px; right: 60px; top: 120px; text-align: center; text-wrap: balance; animation: hook-in .3s ease-out both; }}
.hook b {{ display: block; font: 900 58px/1.08 "Black"; color: #fff; -webkit-text-stroke: 7px #000; paint-order: stroke fill; }}
.hook i {{ display: inline-block; margin-top: 10px; padding: 5px 20px; background: {BRAND_YELLOW}; color: #000;
  font: 900 26px/1.3 "Black"; font-style: normal; letter-spacing: .03em; }}
@keyframes hook-in {{ from {{ opacity: 0; transform: translateY(-10px); }} to {{ opacity: 1; transform: none; }} }}
.tag {{ position: absolute; left: 60px; padding: 8px 18px; background: rgba(0,0,0,.72); border-left: 7px solid {BRAND_YELLOW};
  font: 700 34px/1.2 "UI"; color: #fff; animation: tag-in .25s ease-out both; }}
@keyframes tag-in {{ from {{ opacity: 0; transform: translateX(-14px); }} to {{ opacity: 1; transform: none; }} }}
.credit {{ position: absolute; left: 60px; right: 150px; top: 1500px; text-align: center; font: 700 36px/1.25 "UI";
  color: #fff; text-shadow: 0 2px 10px #000, 0 0 4px #000; animation: tag-in .25s ease-out both; }}
"""


def compose(clip_id: str, spec: dict, lines: list, total: float, blocks: list) -> str:
    keywords = {k.lower() for k in spec.get("keywords", [])}
    layers = [
        f'<video id="base" class="clip" src="assets/video/base.mp4" muted playsinline data-start="0" data-duration="{total:.3f}" '
        f'data-media-start="0" data-track-index="0" data-volume="0"></video>',
        timed_layer("wm", 0, total, 1, '<div id="mark"><img src="assets/img/logo.png" alt="Raw Law Media"><span>@rawlawmedia</span></div>'),
        caption_html(lines, keywords, total, blocks, spec["start"]),
        timed_layer("hook", 0, spec["hook_s"], 4, f'<div class="hook"><b>{html.escape(spec["hook"])}</b><i>{html.escape(spec["topic"])}</i></div>'),
    ]
    for i, (text, top, at, length) in enumerate(spec["tags"]):
        layers.append(timed_layer(f"tag{i}", at, length, 5, f'<div class="tag" style="top:{top}px">{html.escape(text)}</div>'))
    layers.append(timed_layer("credit", total - spec.get("credit_s", 2.2), spec.get("credit_s", 2.2), 6,
                              f'<div class="credit" style="top:{spec.get("credit_top", 1500)}px">From the Raw Law Media podcast</div>'))
    layers.append(f'<audio id="voice" src="assets/voice.wav" data-start="0" data-duration="{total:.3f}" data-media-start="0" '
                  f'data-track-index="7" data-volume="1"></audio>')
    body = "\n".join(layers)
    return (f'<!doctype html>\n<html lang="en" data-resolution="portrait">\n<head>\n<meta charset="UTF-8" />\n'
            f'<meta name="viewport" content="width=1080, height=1920" />\n<title>{clip_id}</title>\n<style>{CSS}</style>\n</head>\n<body>\n'
            f'<div id="root" data-composition-id="rl-{clip_id}" data-start="0" data-width="1080" data-height="1920" '
            f'data-duration="{total:.3f}" data-no-timeline>\n{body}\n</div>\n</body>\n</html>\n')


def build(clip_id: str) -> None:
    spec = CLIPS[clip_id]
    clip_dir = ROOT / "clips" / clip_id
    for sub in ("assets/video", "assets/fonts", "assets/img", "renders"):
        (clip_dir / sub).mkdir(parents=True, exist_ok=True)
    for font in ("seguibl.ttf", "segoeuib.ttf"):
        shutil.copy(FONTS / font, clip_dir / "assets" / "fonts" / font)
    shutil.copy(LOGO, clip_dir / "assets" / "img" / "logo.png")
    shots = framed_blocks(spec, shot_list(spec["start"], spec["end"]))
    render_base(clip_dir, spec["start"], spec["end"], shots)
    total = spec["end"] - spec["start"]
    cuts = tuple(block["start"] - spec["start"] for block in shots[1:]) if spec.get("framing") else ()
    lines = caption_lines(clip_words(spec), cuts)
    (clip_dir / "index.html").write_text(compose(clip_id, spec, lines, total, shots), encoding="utf-8")
    (clip_dir / "shots.json").write_text(json.dumps(shots), encoding="utf-8")
    print(f"{clip_id}: {total:.1f} s, {len(shots)} blocs, {len(lines)} lignes de sous-titres")
    print(" / ".join(" ".join(w["text"] for w in line) for line in lines))


if __name__ == "__main__":
    for name in sys.argv[1:]:
        build(name)
