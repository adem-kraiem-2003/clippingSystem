"""Fil de chat GTA : page HyperFrames (fond transparent) rendue en WebM alpha, posée en calque par le compositeur.

Langage visuel (PLAN_ADAPTATION.md § 7.4) : au plus 3 messages visibles, le plus récent en bas ; entrée glissée de
180 ms, sortie en fondu de 150 ms ; cartouche sombre à 78 %, coins de 18 px, texte blanc ; liseré d'accent de 4 px
pour un message mis en valeur ; pas de pseudonyme (les vrais pseudos restent privés).
Chaque message apparaît à **son** instant (déjà reporté dans le temps du clip par `gta_render`), jamais avant.
Animations CSS à délais fixes : HyperFrames les lit image par image, le rendu est déterministe.
"""
import hashlib
import html
import json
import math
from collections.abc import Sequence
from pathlib import Path

from clipper.assets import AssetError
from clipper.proc import run
from clipper.render_models import ChatFeedSpec, ChatItem

FPS = 30
ENTER_S, EXIT_S, MOVE_S = 0.18, 0.15, 0.18
PAGE_VERSION = 1
CHAR_WIDTH = 0.52
LINE_HEIGHT = 1.25
PAD = 0.45
GAP = 0.3
REFERENCE_WIDTH = 1080


def scaled_font(font_px: int, width: int) -> float:
    return font_px * width / REFERENCE_WIDTH


def bubble_height(text: str, font: float, inner_width: float) -> float:
    per_line = max(1, int(inner_width / (CHAR_WIDTH * font)))
    lines = max(1, sum(max(1, math.ceil(len(part) / per_line)) for part in text.split("\n")))
    return lines * LINE_HEIGHT * font + 2 * PAD * font


def visible_until(items: Sequence[ChatItem], max_visible: int) -> list[float]:
    """Fin effective : sa propre fin, ou l'arrivée du message qui le pousse hors du fil."""
    return [min(item.end, items[i + max_visible].start) if i + max_visible < len(items) else item.end
            for i, item in enumerate(items)]


def positions(items: Sequence[ChatItem], heights: Sequence[float], ends: Sequence[float], gap: float
              ) -> list[list[tuple[float, float]]]:
    """Pour chaque message : (instant, décalage vers le haut) à chaque arrivée ou départ pendant qu'il est visible."""
    events = sorted({t for item, end in zip(items, ends) for t in (item.start, end)})
    tracks: list[list[tuple[float, float]]] = [[] for _ in items]
    for t in events:
        visible = [i for i, (item, end) in enumerate(zip(items, ends)) if item.start <= t < end]
        offset = 0.0
        for i in sorted(visible, key=lambda k: (-items[k].start, -k)):
            tracks[i].append((t, offset))
            offset += heights[i] + gap
    return tracks


def _keyframes(name: str, start: float, end: float, track: Sequence[tuple[float, float]], duration: float) -> str:
    points: list[tuple[float, float, float]] = [(0.0, 0.0, track[0][1] - 20 if track else -20)]

    def add(t: float, opacity: float, offset: float) -> None:
        t = min(max(t, points[-1][0] + 0.001), duration)
        points.append((t, opacity, offset))

    first = track[0][1] if track else 0.0
    add(start, 0.0, first - 20)
    add(start + ENTER_S, 1.0, first)
    for (t, offset), (_, previous) in zip(track[1:], track[:-1]):
        add(t, 1.0, previous)
        add(t + MOVE_S, 1.0, offset)
    last = track[-1][1] if track else 0.0
    add(end, 1.0, last)
    add(end + EXIT_S, 0.0, last)
    if points[-1][0] < duration:
        points.append((duration, 0.0, last))
    steps = "\n".join(f"  {100 * t / duration:.4f}% {{ opacity: {o:g}; transform: translateY({-y:.1f}px); }}"
                      for t, o, y in points)
    return f"@keyframes {name} {{\n{steps}\n}}"


def chat_page(spec: ChatFeedSpec, font_px: int, duration: float) -> str:
    width, height = spec.width, spec.height
    font = scaled_font(font_px, width)
    region = spec.region
    left, top = region.x * width, region.y * height
    box_w, box_h = region.w * width, region.h * height
    inner = box_w - 2 * PAD * font
    items = list(spec.items)
    heights = [bubble_height(item.text, font, inner) for item in items]
    ends = visible_until(items, spec.max_visible)
    tracks = positions(items, heights, ends, GAP * font)
    css, body = [], []
    for index, (item, h, end, track) in enumerate(zip(items, heights, ends, tracks)):
        name = f"chat-{index}"
        css.append(_keyframes(name, item.start, end, track, duration))
        accent = " key" if item.highlight else ""
        body.append(f'<div class="msg{accent}" style="top:{top + box_h - h:.1f}px;height:{h:.1f}px;'
                    f'animation:{name} {duration:g}s linear 0s both">{html.escape(item.text)}</div>')
    radius, border = 18 * width / REFERENCE_WIDTH, 4 * width / REFERENCE_WIDTH
    style = (f"html,body{{margin:0;background:transparent}}\n"
             f".msg{{position:absolute;left:{left:.1f}px;width:{box_w:.1f}px;box-sizing:border-box;"
             f"padding:{PAD * font:.1f}px;border-radius:{radius:.1f}px;background:rgba(0,0,0,0.78);color:#fff;"
             f"font:600 {font:.1f}px/{LINE_HEIGHT} 'Segoe UI',Arial,sans-serif;overflow-wrap:anywhere;opacity:0}}\n"
             f".msg.key{{border-left:{border:.1f}px solid #ffd23f}}\n" + "\n".join(css))
    return (f'<!doctype html>\n<html lang="en">\n<head>\n<meta charset="UTF-8">\n'
            f'<meta name="viewport" content="width={width}, height={height}">\n<title>chat_feed</title>\n'
            f"<style>\n{style}\n</style>\n</head>\n<body>\n"
            f'<div id="root" data-composition-id="chat-feed" data-start="0" data-width="{width}" '
            f'data-height="{height}" data-duration="{duration:g}" data-no-timeline '
            f'style="position:relative;width:{width}px;height:{height}px;overflow:hidden">\n'
            + "\n".join(body) + "\n</div>\n</body>\n</html>\n")


def chat_key(items: Sequence[ChatItem], region: tuple, width: int, height: int, max_visible: int, font_px: int,
             duration: float) -> str:
    payload = {"version": PAGE_VERSION, "items": [i.model_dump(mode="json") for i in items], "region": list(region),
               "size": [width, height], "max_visible": max_visible, "font": font_px, "duration": round(duration, 3)}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:20]


def render_chat_feed(spec: ChatFeedSpec, hyperframes: Path | None, font_px: int, duration: float) -> Path | None:
    """Rend la vidéo du fil (une fois par clé). Renvoie le fichier rendu, ou None s'il était déjà en cache."""
    target = Path(spec.asset)
    if target.is_file():
        return None
    if hyperframes is None or not hyperframes.is_file():
        raise AssetError("HyperFrames introuvable : renseigner paths.hyperframes_bin dans config/hardware.yaml")
    work = target.parent / "work" / target.stem
    work.mkdir(parents=True, exist_ok=True)
    (work / "index.html").write_text(chat_page(spec, font_px, duration), encoding="utf-8")
    partial = target.with_name(f"{target.stem}.partial.webm")
    result = run([hyperframes, "render", "-o", partial, "--fps", FPS, "--format", "webm", "--quality", "high"], cwd=work)
    if result.returncode != 0 or not partial.is_file():
        partial.unlink(missing_ok=True)
        raise AssetError(f"rendu HyperFrames du fil de chat en échec : {(result.stderr or result.stdout).strip()[-600:]}")
    partial.replace(target)
    return target
