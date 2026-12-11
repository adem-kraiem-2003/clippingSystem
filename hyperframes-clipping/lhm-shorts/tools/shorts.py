"""Bibliothèque commune des Shorts Juvon montés dans HyperFrames (clips 005 et suivants).

Une composition = la vidéo brute découpée en plans (coupes de silences, cadrage par plan ou suivi du visage),
une caméra par plan (zoom, panoramique, secousse, flou, effet d'écran) en animations CSS sur des enveloppes non
datées, des éléments graphiques datés, des sous-titres mot à mot, des sons CC0 ou générés localement et un bus de
mixage. Aucune bibliothèque externe : le runtime CSS de HyperFrames recale chaque animation à l'image près."""
import json
import math
import random
import statistics
import subprocess
from dataclasses import dataclass, field
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT          # projet HyperFrames du clip en cours (voir prepare_project)
SOURCE_PROJECT = Path(r"D:\clipping-system\projects\2026-10-20_spending-9-700-in-72-hours-in-2")
SFX_LIBRARY = Path(r"D:\clipping-system\assets\sfx")
MASK_MODEL = Path(r"D:\tools\models\u2net_human_seg.onnx")
W, H, BAND_TOP, BAND_H = 1080, 1920, 410, 1090
SCALED_W = round(1920 * BAND_H / 1080)
GREEN, RED, CREAM, GOLD = "#2BFF6B", "#FF3B3B", "#F3ECD9", "#F5C451"
CAPTION_TOP = 1236


def prepare_project(clip: str, source: str = "") -> Path:
    """Projet HyperFrames autonome du clip : clips/<clip>/ avec ses propres ressources (polices, vidéo, sons, images).
    `source` nomme la vidéo brute quand le projet est une variante (clip_003b monte clip_003)."""
    global OUT
    import shutil
    OUT = ROOT / "clips" / clip
    for sub in ("fonts", "video", "sfx", "img"):
        (OUT / "assets" / sub).mkdir(parents=True, exist_ok=True)
    for font in (ROOT / "assets" / "fonts").glob("*.ttf"):
        shutil.copy2(font, OUT / "assets" / "fonts" / font.name)
    video = OUT / "assets" / "video" / f"{source or clip}_source.mp4"
    if not video.is_file():
        shutil.copy2(ROOT / "assets" / "video" / f"{source or clip}_source.mp4", video)
    for name in ("hyperframes.json", "meta.json", "package.json"):
        shutil.copy2(ROOT / name, OUT / name)
    return OUT


# ---------------------------------------------------------------------------------------------- temps et plans
@dataclass
class Edit:
    """Coupes dans la source : chaque (début, fin) est retiré du clip monté."""
    source_duration: float
    cuts: list = field(default_factory=list)

    def out(self, t: float) -> float:
        return t - sum(min(b, t) - a for a, b in self.cuts if t > a)

    @property
    def duration(self) -> float:
        return round(self.out(self.source_duration), 3)

    def kept(self, a: float, b: float) -> list:
        parts, cursor = [], a
        for ca, cb in sorted(self.cuts):
            if cb <= cursor or ca >= b:
                continue
            if ca > cursor:
                parts.append((cursor, ca))
            cursor = max(cursor, cb)
        if cursor < b:
            parts.append((cursor, b))
        return [(x, y) for x, y in parts if y - x > 1e-3]


def video_tags(video: str, shots: list, edit: Edit) -> dict:
    """shots : (enveloppe, début source, fin source, décalage horizontal). Renvoie le HTML des vidéos par enveloppe."""
    cams, n = {}, 0
    for cam, a, b, left in shots:
        for x, y in edit.kept(a, b):
            n += 1
            start, end = edit.out(x), edit.out(y)
            cams.setdefault(cam, []).append(
                f'<video id="v{n}" class="clip" src="{video}" playsinline data-has-audio="true" data-start="{start:.3f}" '
                f'data-duration="{end - start:.3f}" data-media-start="{x:.3f}" data-track-index="0" data-volume="1" '
                f'data-audio-group="master" style="left:{left}px"></video>')
    return cams


# ---------------------------------------------------------------------------------------------- caméra
def _interp(points: list, t: float, default: float) -> float:
    if not points:
        return default
    pts = sorted(points)
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, v0), (t1, v1) in zip(pts, pts[1:]):
        if t0 <= t <= t1:
            return v0 if t1 == t0 else v0 + (v1 - v0) * (t - t0) / (t1 - t0)
    return pts[-1][1]


def face_track(clip: str, src_a: float, src_b: float, left: float, step: float = 0.4) -> list:
    """Position x du visage dans la bande (échelle 1), lissée, pour le panoramique de suivi : [(t source, x)]."""
    data = json.loads((SOURCE_PROJECT / "edit" / "analysis" / f"{clip}.tracking.json").read_text(encoding="utf-8"))
    raw = [(s["t"], (s["faces"][0][0] + s["faces"][0][2] / 2) * SCALED_W + left)
           for s in data["samples"] if s["faces"] and src_a - 1 <= s["t"] <= src_b + 1]
    if not raw:
        return []
    out, t = [], src_a
    while t <= src_b + 1e-6:
        near = [x for ts, x in raw if abs(ts - t) <= 0.6] or [min(raw, key=lambda r: abs(r[0] - t))[1]]
        out.append((round(t, 3), statistics.median(near)))
        t += step
    return out


@dataclass
class Camera:
    origin: tuple
    scale: list = field(default_factory=lambda: [(0, 1.0)])
    tx: list = field(default_factory=list)
    blur: list = field(default_factory=list)
    glitch: list = field(default_factory=list)
    follow: list = field(default_factory=list)     # [(t monté, x du visage)] : le visage reste à origin[0]
    ty: list = field(default_factory=list)         # [(t monté, décalage vertical en px)], sans butée : à l'appelant de garder la bande pleine
    left: float = -429
    width: float = SCALED_W                         # largeur de la vidéo à l'échelle 1 (1080 pour une source déjà verticale)

    def css(self, name: str, duration: float) -> str:
        times = sorted({0.0, duration, *[t for series in (self.scale, self.tx, self.blur, self.glitch, self.follow, self.ty)
                                         for t, _ in series]})
        ox, oy = self.origin
        stops = []
        for t in times:
            s = _interp(self.scale, t, 1.0)
            tx = _interp(self.tx, t, 0.0)
            if self.follow:
                tx += s * (ox - _interp(self.follow, t, ox))
            if s * self.width >= W:      # butées seulement si la vidéo couvre la largeur (une carte réduite est plus étroite)
                hi = -ox - s * (self.left - ox)
                lo = W - ox - s * (self.left + self.width - ox)
                tx = min(max(tx, lo), hi)
            g, b = _interp(self.glitch, t, 0.0), _interp(self.blur, t, 0.0)
            stops.append(f"  {t / duration * 100:.4f}% {{ transform: translate({tx:.1f}px, {_interp(self.ty, t, 0.0):.1f}px) scale({s:.4f}); "
                         f"filter: blur({b:.1f}px) saturate({1 + 1.4 * g:.2f}) contrast({1 + .45 * g:.2f}) "
                         f"hue-rotate({28 * g:.0f}deg); }}")
        return (f"#{name} {{ transform-origin: {ox}px {oy}px; animation: {name}-move {duration}s linear both; }}\n"
                f"@keyframes {name}-move {{\n" + "\n".join(stops) + "\n}")


def punch(t: float, to: float, frm: float, hold: float = 0.0, snap: float = 0.07, back: float = 0.35) -> list:
    """Zoom sec : de frm à to en `snap` secondes, tenu `hold`, puis retour en `back` (0 = pas de retour)."""
    pts = [(t, frm), (t + snap, to)]
    if hold and back:
        pts += [(t + snap + hold, to), (t + snap + hold + back, frm)]
    return pts


def shake(t: float, amp: float = 16, n: int = 5, step: float = 0.04) -> list:
    return [(t, 0)] + [(t + (i + 1) * step, amp * (1 if i % 2 == 0 else -1) * (1 - i / n)) for i in range(n)] + \
           [(t + (n + 1) * step, 0)]


# ---------------------------------------------------------------------------------------------- sous-titres
def words(clip: str, edit: Edit) -> list:
    data = json.loads((SOURCE_PROJECT / "clips_raw" / f"{clip}_words.json").read_text(encoding="utf-8"))
    merged = []
    for w in data:
        if any(a <= w["start"] < b for a, b in edit.cuts):
            continue
        text = w["word"].strip()
        if text.startswith("'") and merged:
            merged[-1] = {**merged[-1], "text": merged[-1]["text"] + text, "end": edit.out(w["end"])}
            continue
        merged.append(dict(text=text, start=edit.out(w["start"]), end=edit.out(w["end"])))
    return merged


def captions(ws: list, duration: float, hide: list, tones: dict, corrections: dict, top: int = CAPTION_TOP) -> str:
    groups, current = [], []
    for w in ws:
        if any(a <= w["start"] < b for a, b in hide):
            if current:
                groups.append(current)
                current = []
            continue
        current.append(w)
        chars = len(" ".join(x["text"] for x in current))
        if (len(current) == 3 or chars > 13 or w["text"].endswith((".", "?"))
                or (w["text"].endswith(",") and len(current) >= 2)):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    items = []
    for i, g in enumerate(groups):
        start = g[0]["start"]
        nxt = groups[i + 1][0]["start"] if i + 1 < len(groups) else duration
        end = min(nxt, g[-1]["end"] + 0.6, duration)
        for a, _ in hide:
            if start < a < end:
                end = a
        spans = []
        for w in g:
            key = w["text"].strip(".,?!").lower()
            text = corrections.get(key, w["text"]).upper()
            d0, d1 = w["start"] - start, max(w["end"] - start, w["start"] - start + 0.12)
            spans.append(f'<span class="w {tones.get(key, "")}" style="--a:{d0:.3f}s;--b:{d1 - d0:.3f}s"><i></i>'
                         f'<b>{text}</b></span>')
        items.append(clip_tag("div", f"cap{i:02d}", start, end, 3, " ".join(spans), "cap", f' style="top:{top}px"'))
    return "\n".join(items)


# ---------------------------------------------------------------------------------------------- sons et mixage
def sfx_levels(names: list) -> dict:
    cache = OUT / "assets" / "sfx" / "_levels.json"
    levels = json.loads(cache.read_text(encoding="utf-8")) if cache.is_file() else {}
    for name in names:
        target = OUT / "assets" / "sfx" / f"{name}.wav"
        if not target.is_file():
            web = ROOT / "assets" / "sfx_web" / f"{name}.wav"     # sons téléchargés avec accord (voir LICENSES.md)
            target.write_bytes((web if web.is_file() else SFX_LIBRARY / f"{name}.wav").read_bytes())
        if name in levels:
            continue
        probe = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(target), "-af", "volumedetect", "-f",
                                "null", "-"], capture_output=True, text=True, errors="replace").stderr
        mean = float(probe.split("mean_volume:")[1].split("dB")[0])
        dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                    str(target)], capture_output=True, text=True).stdout.strip())
        levels[name] = {"mean_db": mean, "duration": round(dur, 3)}
    cache.write_text(json.dumps(levels, indent=1), encoding="utf-8")
    return levels


# Bus de mixage sans effet : la dynamique de HyperFrames 0.8.141 n'atteint pas -14 LUFS de façon fiable (mesures du
# 27 oct.) ; le niveau final est fixé après le rendu par tools/master.py (EBU R128 en deux passes, vidéo copiée).
MASTER_CHAIN = None


def sfx_tags(events: list) -> str:
    """events : (nom, instant monté, niveau visé en dB). Le gain compense le niveau moyen mesuré du fichier."""
    levels = sfx_levels(sorted({e[0] for e in events}))
    chain = f" data-fx-chain='{json.dumps(MASTER_CHAIN)}'" if MASTER_CHAIN else ""
    tags = [f'<hf-audio-group id="master" data-label="Mix final" data-volume="1"{chain}></hf-audio-group>']
    for i, (name, at, target) in enumerate(events):
        lv = levels[name]
        tags.append(f'<audio id="sfx{i:02d}" src="assets/sfx/{name}.wav" data-start="{at:.3f}" '
                    f'data-duration="{lv["duration"]:.3f}" data-track-index="{5 + i % 3}" '
                    f'data-volume="{10 ** ((target - lv["mean_db"]) / 20):.4f}" data-audio-group="master"></audio>')
    return "\n".join(tags)


# ---------------------------------------------------------------------------------------------- détourage
def freeze_assets(video: Path, src_t: float, name: str, left: float, zoom: float = 1.0,
                  center: tuple = (540, 545)) -> None:
    """Image de la bande à l'instant src_t (cadrée comme le plan, zoomée autour de `center`) et sa version détourée."""
    import onnxruntime as ort
    cap = cv2.VideoCapture(str(video))
    cap.set(cv2.CAP_PROP_POS_MSEC, src_t * 1000)
    ok, frame = cap.read()
    if not ok:
        raise RuntimeError(f"image introuvable à {src_t} s dans {video}")
    scaled = cv2.resize(frame, (SCALED_W, BAND_H), interpolation=cv2.INTER_AREA)
    band = scaled[:, int(-left):int(-left) + W]
    if zoom != 1.0:
        m = np.float32([[zoom, 0, center[0] * (1 - zoom)], [0, zoom, center[1] * (1 - zoom)]])
        band = cv2.warpAffine(band, m, (W, BAND_H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    out = OUT / "assets" / "img"
    out.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out / f"{name}_bg.jpg"), band, [cv2.IMWRITE_JPEG_QUALITY, 92])
    sess = ort.InferenceSession(str(MASK_MODEL), providers=["CPUExecutionProvider"])
    small = cv2.resize(band, (320, 320))[:, :, ::-1] / 255.0
    x = ((small - [0.485, 0.456, 0.406]) / [0.229, 0.224, 0.225]).transpose(2, 0, 1)[None].astype(np.float32)
    soft = sess.run(None, {sess.get_inputs()[0].name: x})[0][0, 0]
    soft = (soft - soft.min()) / max(soft.max() - soft.min(), 1e-6)
    alpha = np.clip((cv2.resize(soft.astype(np.float32), (W, BAND_H), interpolation=cv2.INTER_CUBIC) - .35) / .3, 0, 1)
    n, labels, stats, _ = cv2.connectedComponentsWithStats((alpha > .5).astype(np.uint8))
    if n > 1:
        main = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        alpha = alpha * cv2.dilate((labels == main).astype(np.uint8), np.ones((9, 9), np.uint8))
    alpha = cv2.GaussianBlur(alpha, (0, 0), 1.2)
    cv2.imwrite(str(out / f"{name}_cut.png"), np.dstack([band, (alpha * 255).astype(np.uint8)]))


# ---------------------------------------------------------------------------------------------- composants
def clip_tag(tag: str, cid: str, start: float, end: float, track: int, inner: str = "", cls: str = "",
             attrs: str = "") -> str:
    return (f'<{tag} id="{cid}" class="clip {cls}" data-start="{start:.3f}" data-duration="{end - start:.3f}" '
            f'data-track-index="{track}"{attrs}>{inner}</{tag}>')


def layer(cid: str, start: float, end: float, inner: str, cls: str = "") -> str:
    return clip_tag("div", cid, start, end, 2, inner, f"layer {cls}")


def confetti(n: int, seed: int, colors: list, dist: tuple = (90, 210), x: int = 0, y: int = 0) -> str:
    rnd = random.Random(seed)
    parts = []
    for i in range(n):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(*dist)
        parts.append(f'<s style="--dx:{math.cos(a) * d:.0f}px;--dy:{math.sin(a) * d:.0f}px;'
                     f'--fall:{rnd.uniform(60, 140):.0f}px;--rot:{rnd.uniform(-300, 300):.0f}deg;'
                     f'--d:{rnd.uniform(0, .06):.3f}s;width:{rnd.choice([10, 14, 18])}px;'
                     f'height:{rnd.choice([10, 22, 28])}px;background:{colors[i % len(colors)]}"></s>')
    return f'<div class="confetti" style="left:{x}px;top:{y}px">{"".join(parts)}</div>'


def bills(n: int, seed: int, x: int, y: int, dist: tuple = (160, 420)) -> str:
    """Billets dessinés qui jaillissent (SVG fait ici, sans image externe)."""
    rnd = random.Random(seed)
    parts = []
    for _ in range(n):
        a = rnd.uniform(-math.pi * .95, -math.pi * .05)
        d = rnd.uniform(*dist)
        parts.append(f'<s class="bill" style="--dx:{math.cos(a) * d:.0f}px;--dy:{math.sin(a) * d:.0f}px;'
                     f'--fall:{rnd.uniform(160, 320):.0f}px;--rot:{rnd.uniform(-220, 220):.0f}deg;'
                     f'--d:{rnd.uniform(0, .12):.3f}s">{ICONS["bill"]}</s>')
    return f'<div class="confetti bills" style="left:{x}px;top:{y}px">{"".join(parts)}</div>'


def roll(final: int) -> str:
    return '<span class="roll"><span class="col">' + "".join(f"<em>{k}</em>" for k in range(final + 1)) + "</span></span>"


ICONS = {
    "ball": ('<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="46" fill="#F07A1F" stroke="#1b0d03" stroke-width="5"/>'
             '<path d="M4 50h92M50 4v92M17 17c18 18 18 48 0 66M83 17c-18 18-18 48 0 66" fill="none" stroke="#1b0d03" '
             'stroke-width="5"/></svg>'),
    "bill": ('<svg viewBox="0 0 120 60"><rect x="2" y="2" width="116" height="56" rx="6" fill="#2fbf5e" stroke="#0d4d22" '
             'stroke-width="4"/><circle cx="60" cy="30" r="15" fill="#bff5cf" stroke="#0d4d22" stroke-width="3"/>'
             '<text x="60" y="38" font-family="Impact" font-size="22" text-anchor="middle" fill="#0d4d22">$</text>'
             '<circle cx="18" cy="30" r="5" fill="#0d4d22"/><circle cx="102" cy="30" r="5" fill="#0d4d22"/></svg>'),
    "cap": ('<svg viewBox="0 0 120 90"><path d="M60 8L4 32l56 24 56-24z" fill="#1d1f26" stroke="#fff" stroke-width="4" '
            'stroke-linejoin="round"/><path d="M26 44v22c0 8 15 16 34 16s34-8 34-16V44L60 58z" fill="#1d1f26" stroke="#fff" '
            'stroke-width="4" stroke-linejoin="round"/><path d="M104 36v26" stroke="' + GOLD + '" stroke-width="5"/>'
            '<circle cx="104" cy="66" r="6" fill="' + GOLD + '"/></svg>'),
    "hourglass": ('<svg viewBox="0 0 80 120"><rect x="6" y="4" width="68" height="10" rx="4" fill="' + GOLD + '"/>'
                  '<rect x="6" y="106" width="68" height="10" rx="4" fill="' + GOLD + '"/>'
                  '<path d="M14 14c0 26 22 32 22 46S14 80 14 106h52c0-26-22-32-22-46s22-20 22-46z" fill="rgba(255,255,255,.12)" '
                  'stroke="#fff" stroke-width="4"/><path class="sand-top" d="M20 22h40c-4 16-14 22-20 30-6-8-16-14-20-30z" '
                  'fill="' + GOLD + '"/><path class="sand-bot" d="M20 100h40c-2-10-12-16-20-18-8 2-18 8-20 18z" fill="' + GOLD
                  + '"/></svg>'),
    "check": '<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="' + GREEN + '"/><path d="M11 21l6 6 12-14" fill="none" stroke="#04140a" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "cross": '<svg viewBox="0 0 40 40"><circle cx="20" cy="20" r="19" fill="' + RED + '"/><path d="M13 13l14 14M27 13L13 27" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round"/></svg>',
}

BASE_CSS = r"""
@font-face { font-family: "Black"; src: url("assets/fonts/seguibl.ttf"); font-weight: 900; }
@font-face { font-family: "UI"; src: url("assets/fonts/segoeuib.ttf"); font-weight: 700; }
@font-face { font-family: "Impact"; src: url("assets/fonts/impact.ttf"); font-weight: 400; }
@font-face { font-family: "Hand"; src: url("assets/fonts/segoeprb.ttf"); font-weight: 700; }
@font-face { font-family: "Serif"; src: url("assets/fonts/georgiaz.ttf"); font-weight: 700; font-style: italic; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; color: #fff; }
#band { position: absolute; left: 0; top: 410px; width: 1080px; height: 1090px; overflow: hidden; background: #000; }
.cam { position: absolute; inset: 0; }
.cam video { position: absolute; top: 0; height: 1090px; width: __SCALED_W__px; object-fit: cover; }
.vignette { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,.42) 100%); }
.layer { position: absolute; inset: 0; }
#topbar { position: absolute; left: 0; right: 0; top: 340px; height: 64px; display: flex; align-items: center;
  justify-content: center; gap: 16px; font: 700 42px "UI"; animation: rise .5s cubic-bezier(.16,1,.3,1) both; }
#progress { position: absolute; left: 0; top: 404px; width: 1080px; height: 6px; background: __GREEN__;
  transform-origin: 0 50%; animation: grow __DUR__s linear both; }
@keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@keyframes rise { from { opacity: 0; transform: translateY(-14px); } to { opacity: 1; transform: none; } }
/* sous-titres */
.cap { position: absolute; left: 40px; right: 40px; text-align: center; line-height: 1.12;
  animation: cap-in .16s cubic-bezier(.34,1.56,.64,1) both; }
.cap .w { position: relative; display: inline-block; margin: 0 20px; }
.cap .w b { position: relative; z-index: 1; display: inline-block; font: 900 86px "Black"; color: #fff;
  -webkit-text-stroke: 11px #000; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(0,0,0,.55);
  animation: word-on var(--b) cubic-bezier(.34,1.56,.64,1) var(--a) forwards; }
.cap .w i { display: none; position: absolute; left: -16px; right: -16px; top: 10px; bottom: 0; border-radius: 18px;
  transform: rotate(-2deg) scale(.6); opacity: 0; animation: word-box .2s cubic-bezier(.34,1.56,.64,1) var(--a) both; }
.cap .w.red i, .cap .w.green i, .cap .w.gold i { display: block; }
.cap .w.red i { background: __RED__; } .cap .w.green i { background: __GREEN__; } .cap .w.gold i { background: __GOLD__; }
.cap .w.red b { animation-name: word-key; } .cap .w.green b, .cap .w.gold b { animation-name: word-dark; }
@keyframes cap-in { from { transform: scale(.72) translateY(26px); opacity: 0; } to { transform: none; opacity: 1; } }
@keyframes word-box { from { transform: rotate(-2deg) scale(.6); opacity: 0; } to { transform: rotate(-2deg) scale(1); opacity: 1; } }
@keyframes word-on { 0% { color: __GREEN__; transform: scale(1.12); } 25%, 99.9% { color: __GREEN__; transform: scale(1); }
  100% { color: #fff; transform: scale(1); } }
@keyframes word-key { 0% { transform: scale(1.14); } 25%, 100% { transform: scale(1); } }
@keyframes word-dark { 0% { transform: scale(1.14); color: #04140a; -webkit-text-stroke-color: transparent; text-shadow: none; }
  25%, 100% { transform: scale(1); color: #04140a; -webkit-text-stroke-color: transparent; text-shadow: none; } }
/* briques d'animation */
.flash { position: absolute; inset: 0; background: #fff; animation: flash .12s linear both; }
@keyframes flash { from { opacity: .9; } to { opacity: 0; } }
@keyframes pop { from { transform: scale(.3); opacity: 0; } to { transform: scale(1); opacity: 1; } }
@keyframes fade-in { from { opacity: 0; } to { opacity: 1; } }
@keyframes out { to { transform: scale(.85); opacity: 0; } }
@keyframes shake { 0% { transform: translate(9px,-5px); } 33% { transform: translate(-8px,6px); } 66% { transform: translate(5px,3px); } 100% { transform: none; } }
@keyframes slam { from { transform: scale(2.6); filter: blur(10px); opacity: 0; } to { transform: scale(1); filter: blur(0); opacity: 1; } }
@keyframes slide-l { from { transform: translateX(-120%) rotate(-5deg); } to { transform: none; } }
@keyframes slide-r { from { transform: translateX(120%) rotate(5deg); } to { transform: none; } }
@keyframes ring { 0% { transform: scale(.3); opacity: 0; } 2% { opacity: 1; } 100% { transform: scale(5.5); opacity: 0; } }
@keyframes stamp { 0% { transform: scale(3) rotate(-14deg); opacity: 0; } 60% { transform: scale(.92) rotate(-9deg); opacity: 1; }
  100% { transform: scale(1) rotate(-9deg); opacity: 1; } }
@keyframes strike { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@keyframes red { 0% { opacity: 0; } 15% { opacity: 1; } 100% { opacity: 0; } }
.slam-word { display: block; font: 400 220px/0.9 "Impact"; -webkit-text-stroke: 14px #000; paint-order: stroke fill;
  text-shadow: 0 14px 0 rgba(0,0,0,.6); animation: slam .2s cubic-bezier(.2,.9,.3,1.25) var(--d) both, shake .1s steps(3) calc(var(--d) + .2s) 1; }
.ring { position: absolute; width: 160px; height: 160px; margin: -80px 0 0 -80px; border: 10px solid __GREEN__;
  border-radius: 50%; animation: ring .5s cubic-bezier(.16,1,.3,1) var(--d) both; }
.glass { position: absolute; background: rgba(10,12,16,.76); border: 2px solid rgba(255,255,255,.16);
  box-shadow: 0 18px 44px rgba(0,0,0,.5); border-radius: 26px; }
.pill { display: inline-block; font: 700 26px "UI"; letter-spacing: .14em; color: rgba(255,255,255,.85); padding: 10px 20px;
  border-radius: 99px; background: rgba(10,12,16,.76); border: 2px solid rgba(255,255,255,.16); }
.tag { display: inline-block; font: 400 110px/1 "Impact"; color: #0b0b0b; background: __CREAM__; padding: 10px 22px 4px;
  box-shadow: 0 10px 0 rgba(0,0,0,.35); animation: pop .16s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.tag.g { background: __GREEN__; } .tag.r { background: __RED__; color: #fff; } .tag.gold { background: __GOLD__; }
.stamp { position: absolute; font: 400 120px/1 "Impact"; color: __RED__; border: 12px solid __RED__; padding: 12px 26px 4px;
  border-radius: 14px; background: rgba(0,0,0,.25); animation: stamp .22s cubic-bezier(.2,.9,.3,1.2) var(--d) both; }
.strike { position: absolute; left: -4%; right: -4%; top: 50%; height: 12px; background: __RED__; border-radius: 9px;
  transform-origin: 0 50%; transform: scaleX(0); animation: strike .18s cubic-bezier(.16,1,.3,1) var(--d) forwards; }
/* arrêt sur image détouré */
.freeze .bg { position: absolute; inset: 0; width: 100%; height: 100%; animation: dim .14s ease-out both; }
.freeze .paper-a { position: absolute; border-radius: 12px; animation: paper-in .2s cubic-bezier(.16,1,.3,1) .04s both; }
.freeze .paper-b { position: absolute; box-shadow: 0 18px 40px rgba(0,0,0,.35); animation: paper-in2 .22s cubic-bezier(.16,1,.3,1) .08s both; }
.freeze .tape { position: absolute; width: 230px; height: 64px; background: rgba(255,240,200,.75);
  animation: pop .16s cubic-bezier(.34,1.56,.64,1) .2s both; }
.freeze .cut { position: absolute; inset: 0; width: 100%; height: 100%; transform-origin: 50% 100%;
  filter: drop-shadow(8px 0 0 #fff) drop-shadow(-8px 0 0 #fff) drop-shadow(0 8px 0 #fff) drop-shadow(0 -8px 0 #fff)
    drop-shadow(0 22px 26px rgba(0,0,0,.55)); animation: lift .22s cubic-bezier(.34,1.56,.64,1) .02s both; }
.freeze .labels { position: absolute; left: 50px; right: 50px; text-align: center; transform: rotate(-3deg); }
.freeze .labels .tag { margin: 6px; }
@keyframes dim { from { filter: none; } to { filter: brightness(.42) blur(7px) saturate(.6); } }
@keyframes paper-in { from { transform: rotate(var(--r)) translateX(-115%); } to { transform: rotate(var(--r)); } }
@keyframes paper-in2 { from { transform: rotate(var(--r)) translateX(115%); } to { transform: rotate(var(--r)); } }
@keyframes lift { from { transform: scale(1) rotate(0); } to { transform: scale(var(--s, .8)) rotate(-2.5deg); } }
/* compteur à rouleau, barres */
.roll { display: inline-block; height: var(--lh, 104px); overflow: hidden; font: 400 var(--lh, 104px)/var(--lh, 104px) "Impact"; }
.roll .col { display: flex; flex-direction: column; animation: roll .36s cubic-bezier(.16,1,.3,1) var(--go) both; }
.roll .col em { font-style: normal; height: var(--lh, 104px); }
@keyframes roll { from { transform: translateY(0); } to { transform: translateY(calc(-1 * var(--lh, 104px) * var(--n))); } }
@keyframes fill { from { transform: scaleX(0); } to { transform: scaleX(1); } }
/* confettis, billets, éclair rouge, effet d'écran */
.confetti { position: absolute; }
.confetti s { position: absolute; left: 0; top: 0; border-radius: 3px; opacity: 0;
  animation: burst .55s cubic-bezier(.16,1,.3,1) var(--d) both, drop .6s cubic-bezier(.5,0,.75,0) calc(var(--d) + .5s) forwards; }
.bills s { width: 120px; height: 60px; border-radius: 0; }
.bills s svg { width: 100%; height: 100%; }
@keyframes burst { from { transform: translate(0,0) rotate(0); opacity: 1; } to { transform: translate(var(--dx),var(--dy)) rotate(var(--rot)); opacity: 1; } }
@keyframes drop { from { transform: translate(var(--dx),var(--dy)) rotate(var(--rot)); opacity: 1; }
  to { transform: translate(var(--dx),calc(var(--dy) + var(--fall))) rotate(calc(var(--rot) * 1.6)); opacity: 0; } }
.redflash { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 50%, transparent 40%, rgba(255,40,40,.65) 100%);
  animation: red .45s ease-out both; }
.glitch { position: absolute; inset: 0; mix-blend-mode: screen;
  background: repeating-linear-gradient(0deg, rgba(255,0,80,.28) 0 3px, transparent 3px 9px),
              repeating-linear-gradient(90deg, rgba(0,255,220,.16) 0 40px, transparent 40px 110px);
  animation: glitch-move .14s steps(4) both; }
@keyframes glitch-move { 0% { transform: translateX(-18px); opacity: 1; } 50% { transform: translateX(14px); } 100% { transform: none; opacity: 0; } }
"""


def page(comp_id: str, title: str, duration: float, cams: dict, cameras: dict, overlays: list, caps: str, sfx: str,
         topbar: str, extra_css: str = "", windows: bool = False) -> str:
    css = (BASE_CSS.replace("__GREEN__", GREEN).replace("__RED__", RED).replace("__CREAM__", CREAM)
           .replace("__GOLD__", GOLD).replace("__DUR__", f"{duration}").replace("__SCALED_W__", str(SCALED_W)))
    css += "\n" + "\n".join(cam.css(name, duration) for name, cam in cameras.items()) + "\n" + extra_css
    band = "".join(f'<div class="cam" id="{c}">{"".join(v)}</div>' for c, v in cams.items())
    if windows:   # fenêtre fixe autour de chaque caméra, pour un écran partagé qui change dans le temps (clip-path, build_podcast)
        band = "".join(f'<div class="win" id="win-{c}"><div class="cam" id="{c}">{"".join(v)}</div></div>' for c, v in cams.items())
    return (f'<!doctype html>\n<html lang="en" data-resolution="portrait">\n<head>\n<meta charset="UTF-8" />\n'
            f'<meta name="viewport" content="width={W}, height={H}" />\n<title>{title}</title>\n<style>{css}</style>\n'
            f'</head>\n<body>\n<div id="root" data-composition-id="{comp_id}" data-start="0" data-width="{W}" '
            f'data-height="{H}" data-duration="{duration}" data-no-timeline>\n'
            f'<div id="band">{band}<div class="vignette"></div>\n' + "\n".join(overlays) + "\n</div>\n"
            + clip_tag("div", "topbar", 0, duration, 1, topbar) + "\n" + clip_tag("div", "progress", 0, duration, 1) + "\n"
            + caps + "\n" + sfx + "\n</div>\n</body>\n</html>\n")


# ---------------------------------------------------------------------------------------------- styles ajoutés (catalogue HyperFrames)
MORE_CSS = r"""
/* cercle et soulignement au marqueur (hw-callout-circle, marker-highlight) */
.marker { position: absolute; clip-path: inset(-20px 100% -20px -20px);
  animation: reveal var(--dur, .45s) cubic-bezier(.65,0,.35,1) var(--d) forwards; }
.marker svg { width: 100%; height: 100%; overflow: visible; }
.marker path { fill: none; stroke: var(--c, #F5C451); stroke-width: 9; stroke-linecap: round; }
@keyframes reveal { from { clip-path: inset(-20px 100% -20px -20px); } to { clip-path: inset(-20px -20px -20px -20px); } }
/* mot qui défile puis se verrouille (ticker-takeover) */
.ticker { position: absolute; height: var(--lh); overflow: hidden; font: 400 var(--lh)/var(--lh) "Impact"; }
.ticker .col { display: flex; flex-direction: column; animation: tick-roll .6s cubic-bezier(.2,.8,.2,1) var(--d) both; }
.ticker .col span { height: var(--lh); }
.ticker .col span:last-child { color: var(--c, #2BFF6B); }
@keyframes tick-roll { from { transform: translateY(0); } to { transform: translateY(calc(-1 * var(--lh) * var(--n))); } }
/* mot projeté avec obturateur (shutter-slam) */
.shutter { position: absolute; left: 0; right: 0; text-align: center; font: 400 190px/1 "Impact"; -webkit-text-stroke: 12px #000;
  paint-order: stroke fill; animation: shutter .32s cubic-bezier(.2,.9,.3,1) var(--d) both; }
@keyframes shutter { 0% { transform: translateX(-60%) skewX(-25deg) scaleX(1.6); filter: blur(14px); opacity: 0; }
  60% { transform: translateX(4%) skewX(6deg); filter: blur(0); opacity: 1; } 100% { transform: none; opacity: 1; } }
/* deux cartes face à face (split-tilt-cards) */
.versus { position: absolute; left: 40px; right: 40px; display: flex; gap: 24px; perspective: 900px; }
.versus .side { flex: 1; padding: 22px; border-radius: 24px; text-align: center; background: rgba(10,12,16,.8);
  border: 3px solid var(--c); box-shadow: 0 0 30px var(--c); animation: tilt-in .4s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.versus .side:first-child { --from: -70deg; } .versus .side:last-child { --from: 70deg; }
.versus .side b { display: block; font: 400 64px/1.05 "Impact"; color: var(--c); }
.versus .side small { display: block; margin-top: 8px; font: 700 30px "UI"; letter-spacing: .08em; }
.versus .mid { align-self: center; font: 400 70px "Impact"; color: #fff; animation: pop .2s ease-out var(--d) both; }
@keyframes tilt-in { from { transform: rotateY(var(--from)) translateY(40px); opacity: 0; } to { transform: none; opacity: 1; } }
/* bandeau de titre avec étiquette (lt-kicker-name) */
.kicker { position: absolute; left: 40px; animation: slide-l .34s cubic-bezier(.16,1,.3,1) var(--d) both; }
.kicker em { display: inline-block; font: 700 28px "UI"; font-style: normal; letter-spacing: .14em; color: #04140a;
  background: var(--c, #2BFF6B); padding: 6px 14px; border-radius: 8px; }
.kicker b { display: block; margin-top: 8px; font: 900 76px/1 "Black"; -webkit-text-stroke: 9px #000; paint-order: stroke fill; }
.kicker i { display: block; height: 8px; margin-top: 10px; background: var(--c, #2BFF6B); border-radius: 4px; transform-origin: 0 50%;
  animation: strike .4s cubic-bezier(.16,1,.3,1) calc(var(--d) + .15s) both; }
"""
BASE_CSS += MORE_CSS


def marker_circle(x: int, y: int, w: int, h: int, d: float, color: str = GOLD) -> str:
    """Ellipse tracée à main levée autour d'une zone (coordonnées de la bande), dessinée en 0,45 s."""
    rx, ry = w / 2, h / 2
    path = (f"M {rx * 1.9:.0f} {ry * 0.55:.0f} C {rx * 2.1:.0f} {ry * 1.6:.0f}, {rx * 0.3:.0f} {ry * 2.15:.0f}, "
            f"{rx * 0.05:.0f} {ry * 1.1:.0f} S {rx * 1.2:.0f} {-ry * .1:.0f}, {rx * 1.95:.0f} {ry * 0.75:.0f}")
    return (f'<div class="marker" style="left:{x - rx:.0f}px;top:{y - ry:.0f}px;width:{w}px;height:{h}px;--d:{d:.3f}s;--c:{color}">'
            f'<svg viewBox="0 0 {w} {h}"><path d="{path}"/></svg></div>')


def marker_underline(x: int, y: int, w: int, d: float, color: str = GOLD) -> str:
    return (f'<div class="marker" style="left:{x}px;top:{y}px;width:{w}px;height:40px;--d:{d:.3f}s;--c:{color};--dur:.3s">'
            f'<svg viewBox="0 0 {w} 40"><path d="M 4 26 C {w * .3:.0f} 14, {w * .6:.0f} 34, {w - 4} 18"/></svg></div>')


def ticker(words_: list, x: int, y: int, d: float, lh: int = 120, color: str = GREEN) -> str:
    """Fait défiler des mots (déjà dits) puis s'arrête sur le dernier, en couleur."""
    col = "".join(f"<span>{w}</span>" for w in words_)
    return (f'<div class="ticker" style="left:{x}px;top:{y}px;--lh:{lh}px;--d:{d:.3f}s;--n:{len(words_) - 1};--c:{color}">'
            f'<div class="col">{col}</div></div>')


def shutter(text: str, y: int, d: float, color: str = "#fff") -> str:
    return f'<div class="shutter" style="top:{y}px;--d:{d:.3f}s;color:{color}">{text}</div>'


def versus(left: tuple, right: tuple, y: int, d: float, mid: str = "VS") -> str:
    """left/right : (titre, sous-titre, couleur)."""
    sides = [f'<div class="side" style="--c:{c};--d:{d + i * .12:.3f}s"><b>{t}</b><small>{s}</small></div>'
             for i, (t, s, c) in enumerate((left, right))]
    return f'<div class="versus" style="top:{y}px">{sides[0]}<span class="mid" style="--d:{d + .2:.3f}s">{mid}</span>{sides[1]}</div>'


def kicker(tag: str, title: str, y: int, d: float, color: str = GREEN) -> str:
    return f'<div class="kicker" style="top:{y}px;--d:{d:.3f}s;--c:{color}"><em>{tag}</em><b>{title}</b><i></i></div>'


# ---------------------------------------------------------------------------------------------- styles ajoutés, lot 2 (split-flap-board, notification-cascade, hw-text-cloud, jauge, liste de tâches)
MORE_CSS_2 = r"""
/* tableau à palettes : chaque case fait défiler ses caractères par à-coups */
.flap { position: absolute; display: flex; gap: 8px; }
.flap .cell { position: relative; width: calc(var(--lh) * .62); height: var(--lh); overflow: hidden; border-radius: 10px;
  background: linear-gradient(#1c1f26 0 49.5%, #0b0d11 50.5% 100%); box-shadow: 0 10px 24px rgba(0,0,0,.5);
  font: 400 calc(var(--lh) * .82)/var(--lh) "Impact"; text-align: center; color: var(--c, #F3ECD9); }
.flap .cell::after { content: ""; position: absolute; left: 0; right: 0; top: 50%; height: 3px; background: rgba(0,0,0,.7); }
.flap .col { display: flex; flex-direction: column; animation: tick-roll var(--t) steps(var(--n)) var(--d) both; }
.flap .col span { height: var(--lh); }
/* notification de téléphone qui tombe du haut */
.notif { position: absolute; left: 60px; right: 60px; display: flex; gap: 22px; align-items: center; padding: 22px 26px;
  border-radius: 34px; background: rgba(28,30,36,.86); border: 2px solid rgba(255,255,255,.14);
  box-shadow: 0 24px 50px rgba(0,0,0,.55); animation: notif-in .45s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.notif .ic { flex: none; width: 92px; height: 92px; border-radius: 22px; display: flex; align-items: center; justify-content: center;
  background: var(--c, #2BFF6B); font: 400 54px "Impact"; color: #04140a; }
.notif .tx small { display: block; font: 700 26px "UI"; letter-spacing: .06em; color: rgba(255,255,255,.6); }
.notif .tx b { display: block; font: 900 46px/1.1 "Black"; }
.notif .tx span { display: block; font: 700 32px "UI"; color: rgba(255,255,255,.85); }
@keyframes notif-in { from { transform: translateY(-160%) scale(.92); opacity: 0; } to { transform: none; opacity: 1; } }
/* bulle dessinée à la main */
.bubble { position: absolute; overflow: visible; }
.bubble .bd { position: absolute; inset: 0; clip-path: inset(-20px 100% -20px -20px);
  animation: reveal .4s cubic-bezier(.65,0,.35,1) var(--d) forwards; }
.bubble svg { width: 100%; height: 100%; overflow: visible; }
.bubble path { fill: #F3ECD9; stroke: #111; stroke-width: 7; stroke-linejoin: round; }
.bubble b { position: absolute; inset: 0 0 18% 0; display: flex; align-items: center; justify-content: center; padding: 0 30px;
  text-align: center; font: 700 var(--fs, 56px)/1.05 "Hand"; color: #111; animation: pop .2s cubic-bezier(.34,1.56,.64,1) calc(var(--d) + .3s) both; }
/* jauge demi-cercle pour une note */
.gauge { position: absolute; text-align: center; animation: pop .24s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.gauge svg { width: 100%; overflow: visible; }
.gauge .arc { position: relative; }
.gauge .arc.top { position: absolute; inset: 0; clip-path: inset(-30px 100% -30px -30px);
  animation: reveal .9s cubic-bezier(.16,1,.3,1) calc(var(--d) + .1s) forwards; }
.gauge .bg { fill: none; stroke: rgba(255,255,255,.14); stroke-width: 34; stroke-linecap: round; }
.gauge .val { fill: none; stroke: var(--c); stroke-width: 34; stroke-linecap: round; stroke-dasharray: 100;
  stroke-dashoffset: var(--off); filter: drop-shadow(0 0 14px var(--c)); }
.gauge b { display: block; margin-top: -120px; font: 400 130px/1 "Impact"; color: var(--c); -webkit-text-stroke: 9px #000; paint-order: stroke fill; }
.gauge small { display: block; font: 700 32px "UI"; letter-spacing: .14em; }
/* liste de tâches : chaque ligne entre, puis reçoit sa coche ou sa croix */
.todo { position: absolute; padding: 26px 30px; }
.todo .row { display: flex; align-items: center; gap: 22px; height: 112px; font: 400 64px/1 "Impact";
  animation: slide-r .3s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.todo .box { position: relative; flex: none; width: 70px; height: 70px; border: 6px solid #fff; border-radius: 14px; }
.todo .box svg { width: 100%; height: 100%; }
.todo .box .mk { position: absolute; inset: -10px; width: 78px; height: 78px; opacity: 0; animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--m) both; }
.todo .row .lbl { position: relative; }
.todo .row.miss .strike { --d: var(--m); }
"""
BASE_CSS += MORE_CSS_2


def flap(before: str, after: str, x: int, y: int, d: float, lh: int = 130, color: str = CREAM, t: float = .7) -> str:
    """Case par case, de `before` à `after` ; les chiffres passent par chaque valeur intermédiaire."""
    width = max(len(before), len(after))
    before, after = before.rjust(width), after.rjust(width)
    cells = []
    for i, (a, b) in enumerate(zip(before, after)):
        if a == b:
            seq = [a]
        elif a.isdigit() and b.isdigit() and int(b) > int(a):
            seq = [str(k) for k in range(int(a), int(b) + 1)]
        else:
            seq = [a, b]
        col = "".join(f"<span>{c if c != ' ' else '&nbsp;'}</span>" for c in seq)
        cells.append(f'<div class="cell"><div class="col" style="--n:{len(seq) - 1};--d:{d + i * .05:.3f}s;--t:{t}s">'
                     f'{col}</div></div>')
    return f'<div class="flap" style="left:{x}px;top:{y}px;--lh:{lh}px;--c:{color}">{"".join(cells)}</div>'


def notif(icon: str, app: str, title: str, body: str, y: int, d: float, color: str = GREEN) -> str:
    return (f'<div class="notif" style="top:{y}px;--d:{d:.3f}s;--c:{color}"><span class="ic">{icon}</span>'
            f'<span class="tx"><small>{app}</small><b>{title}</b><span>{body}</span></span></div>')


def bubble(text: str, x: int, y: int, w: int, h: int, d: float, tail: str = "left", fs: int = 56) -> str:
    """Bulle de BD tracée puis remplie ; `tail` (left ou right) indique le côté de la pointe."""
    b = h * .8
    if tail == "left":
        bottom = f"H {w * .22 + 40:.0f} L {w * .08:.0f} {h - 4} L {w * .22:.0f} {b} H 30"
    else:
        bottom = f"H {w * .78:.0f} L {w * .92:.0f} {h - 4} L {w * .78 - 40:.0f} {b} H 30"
    path = (f"M 30 6 H {w - 30} Q {w - 4} 6 {w - 4} 34 V {b - 28} Q {w - 4} {b} {w - 30} {b} {bottom}"
            f" Q 4 {b} 4 {b - 28} V 34 Q 4 6 30 6 Z")
    return (f'<div class="bubble" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;--d:{d:.3f}s;--fs:{fs}px">'
            f'<div class="bd"><svg viewBox="0 0 {w} {h}"><path d="{path}"/></svg></div><b>{text}</b></div>')


def gauge(value: float, maximum: float, label: str, x: int, y: int, w: int, d: float, color: str = GOLD) -> str:
    return (f'<div class="gauge" style="left:{x}px;top:{y}px;width:{w}px;--d:{d:.3f}s;--c:{color};'
            f'--off:{100 - 100 * value / maximum:.1f}"><div class="arc"><svg viewBox="-20 -20 240 130">'
            '<path class="bg" d="M 0 100 A 100 100 0 0 1 200 100"/></svg>'
            '<div class="arc top"><svg viewBox="-20 -20 240 130">'
            '<path class="val" pathLength="100" d="M 0 100 A 100 100 0 0 1 200 100"/></svg></div></div>'
            f'<b>{value:g}</b><small>{label}</small></div>')


def todo(items: list, x: int, y: int, w: int) -> str:
    """items : (texte, entrée, verdict, fait ?), instants locaux au calque ; une tâche manquée est barrée."""
    rows = []
    for text, d, m, done in items:
        mark = ICONS["check"] if done else ICONS["cross"]
        strike = "" if done else '<i class="strike"></i>'
        rows.append(f'<div class="row{"" if done else " miss"}" style="--d:{d:.3f}s;--m:{m:.3f}s"><span class="box"><span class="mk">{mark}</span></span>'
                    f'<span class="lbl">{text}{strike}</span></div>')
    return f'<div class="todo glass" style="left:{x}px;top:{y}px;width:{w}px">{"".join(rows)}</div>'


# ---------------------------------------------------------------------------------------------- Kinetic Type (lot 3)
# Style relevé sur un Reel de pub IA (captures de l'utilisateur, 29 oct.) : typographie cinétique serrée en gris
# helvétique, mots blancs en minuscules qui se superposent à un mot rouge gras en italique, mot de titre rouge
# en capitales lourdes courbé autour de la tête, tuiles à bord fin reliées par un ruban dégradé, sous-titre minuscule
# en bas à gauche, micro-étiquettes de coin répétées, transition en mosaïque de cases. Aucun logo ni nom de marque :
# les tuiles prennent n'importe quel pictogramme.
MORE_CSS_3 = r"""
@font-face { font-family: "Grot"; src: url("assets/fonts/arialbd.ttf"); font-weight: 700; }
@font-face { font-family: "GrotI"; src: url("assets/fonts/arialbi.ttf"); font-weight: 700; font-style: italic; }
@font-face { font-family: "GrotBlack"; src: url("assets/fonts/ariblk.ttf"); font-weight: 900; }
/* mots cinétiques : blanc minuscule (w), rouge italique gras (r), rouge lourd capitales (R) ; débordent du cadre */
.kt { position: absolute; white-space: nowrap; color: #fff; text-shadow: 0 6px 30px rgba(0,0,0,.5);
  animation: kt-in .36s cubic-bezier(.16,1,.3,1) var(--d) both, kt-out .22s ease-in var(--o, 999s) forwards; }
.kt.w { font: 700 var(--fs, 120px)/.9 "Grot"; letter-spacing: -.06em; }
.kt.r { font: italic 700 var(--fs, 120px)/.9 "GrotI"; letter-spacing: -.05em; color: #D8321F; }
.kt.R { font: 900 var(--fs, 120px)/.9 "GrotBlack"; letter-spacing: -.04em; color: #D8321F; text-transform: uppercase; }
@keyframes kt-in { from { transform: translateY(46%) skewY(5deg) scale(.96); opacity: 0; filter: blur(10px); }
  to { transform: none; opacity: 1; filter: blur(0); } }
@keyframes kt-out { to { opacity: 0; transform: translateY(-18%); } }
/* mot courbé autour de la tête : le texte suit un arc (SVG fixe), c'est l'habillage HTML qui est révélé */
.arcwrap { position: absolute; left: 0; top: 0; width: 1080px; height: 760px; clip-path: inset(-60px 100% -60px -60px);
  animation: reveal .55s cubic-bezier(.65,0,.35,1) var(--d) forwards; }
.arcwrap svg { width: 100%; height: 100%; overflow: visible; }
.arcwrap text { font: 900 var(--fs, 170px) "GrotBlack"; fill: #D8321F; letter-spacing: -.02em; text-transform: uppercase; }
/* tuiles à bord fin et ruban dégradé */
.tile { position: absolute; display: flex; align-items: center; justify-content: center; border-radius: 8px;
  border: 2px solid rgba(255,255,255,.78); background: rgba(14,14,18,.55); box-shadow: 0 12px 30px rgba(0,0,0,.45);
  animation: tile-in .36s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.tile svg { width: 58%; height: 58%; }
@keyframes tile-in { from { transform: scale(.55) rotate(-6deg); opacity: 0; } to { transform: none; opacity: 1; } }
.ribbon { position: absolute; left: 0; top: 0; width: 1080px; height: 1090px; clip-path: inset(-30px 100% -30px -30px);
  animation: reveal var(--dur, .9s) cubic-bezier(.45,0,.2,1) var(--d) forwards; }
.ribbon svg { width: 100%; height: 100%; overflow: visible; }
.ribbon path { fill: none; stroke-width: 16; stroke-linecap: round; }
/* micro-étiquettes de coin */
.micro { position: absolute; font: 700 22px/1.12 "Grot"; letter-spacing: -.04em; color: #fff; text-shadow: 0 2px 8px rgba(0,0,0,.7);
  animation: fade-in .3s ease-out var(--d) both; }
.micro span { display: block; }
/* mosaïque de cases : transition qui recouvre puis dévoile l'image */
.mosaic { position: absolute; inset: 0; display: grid; grid-template-columns: repeat(var(--cols), 1fr);
  grid-template-rows: repeat(var(--rows), 1fr); }
.mosaic i { background: var(--bg); box-shadow: inset 0 0 0 1px rgba(0,0,0,.3); transform: scale(0);
  animation: cell-on .2s cubic-bezier(.2,.9,.3,1.2) var(--a) both, cell-off .2s ease-in var(--b) forwards; }
.mosaic i.white { background: #EFEAE4; }
.mosaic i.gap { background: transparent; box-shadow: none; }
@keyframes cell-on { from { transform: scale(0); } to { transform: scale(1); } }
@keyframes cell-off { to { transform: scale(0); } }
"""
BASE_CSS += MORE_CSS_3

KINETIC_RED = "#D8321F"
# à passer en `extra_css` d'un clip : sous-titre minuscule en bas à gauche, étalonnage chaud et contrasté
KINETIC_STYLE = r"""
.cam video { filter: contrast(1.1) saturate(1.06) brightness(.92); }
#topbar, #progress { display: none; }
.cap { left: 56px; right: auto; width: 780px; text-align: left; animation: none; }
.cap .w { margin: 0 .24em 0 0; }
.cap .w b, .cap .w.red b, .cap .w.green b, .cap .w.gold b { font: 700 36px/1.15 "Grot"; letter-spacing: -.05em; color: #fff;
  -webkit-text-stroke: 0; paint-order: normal; text-shadow: 0 2px 10px rgba(0,0,0,.7); animation: none; opacity: 1; }
.cap .w.red b { color: #D8321F; }
.cap .w i, .cap .w.red i, .cap .w.green i, .cap .w.gold i { display: none; }
"""

ICONS.update({
    "spark": ('<svg viewBox="0 0 100 100"><g stroke="#F08A5D" stroke-width="7" stroke-linecap="round">'
              + "".join(f'<path d="M50 50L{50 + 44 * math.cos(math.radians(a)):.1f} {50 + 44 * math.sin(math.radians(a)):.1f}"/>'
                        for a in range(0, 360, 30)) + '</g></svg>'),
    "cube": ('<svg viewBox="0 0 100 100"><path d="M50 8L88 28V72L50 92L12 72V28Z" fill="#cfd3da" stroke="#fff" stroke-width="3"/>'
             '<path d="M50 50L12 28M50 50L88 28M50 50V92" stroke="#51555e" stroke-width="3" fill="none"/>'
             '<path d="M50 8L88 28L50 50L12 28Z" fill="#f4f6fa"/></svg>'),
    "ring": ('<svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="30" fill="none" stroke="#fff" stroke-width="10"/>'
             '<circle cx="50" cy="50" r="12" fill="#fff"/></svg>'),
})


def ktype(words_: list) -> str:
    """Mots cinétiques posés à des coordonnées libres (ils peuvent déborder la bande).
    words_ : (texte, style 'w'|'r'|'R', gauche, haut, corps en px, instant local d'entrée[, instant local de sortie])."""
    parts = []
    for item in words_:
        text, kind, x, y, fs, d, *rest = item
        out = f"--o:{rest[0]:.3f}s;" if rest else ""
        parts.append(f'<span class="kt {kind}" style="left:{x}px;top:{y}px;--fs:{fs}px;--d:{d:.3f}s;{out}">{text}</span>')
    return "".join(parts)


def arc_text(text: str, cx: int, cy: int, r: int, d: float, fs: int = 170, start: float = 212, end: float = 328,
             uid: str = "a") -> str:
    """Mot en capitales lourdes courbé sur un arc de cercle (angles en degrés, 270 = sommet), révélé de gauche à droite.
    (cx, cy) est le centre du cercle : la ligne de base passe par le sommet (cx, cy - r)."""
    def point(angle: float) -> tuple:
        return cx + r * math.cos(math.radians(angle)), cy + r * math.sin(math.radians(angle))
    (x0, y0), (x1, y1) = point(start), point(end)
    return (f'<div class="arcwrap" style="--d:{d:.3f}s;--fs:{fs}px"><svg viewBox="0 0 1080 760">'
            f'<path id="arc-{uid}" d="M {x0:.1f} {y0:.1f} A {r} {r} 0 0 1 {x1:.1f} {y1:.1f}" fill="none"/>'
            f'<text><textPath href="#arc-{uid}" startOffset="50%" text-anchor="middle">{text}</textPath></text></svg></div>')


def tile(icon: str, x: int, y: int, d: float, size: int = 124) -> str:
    return (f'<div class="tile" style="left:{x}px;top:{y}px;width:{size}px;height:{size}px;--d:{d:.3f}s">'
            f'{ICONS.get(icon, icon)}</div>')


def ribbon(path: str, d: float, dur: float = .9) -> str:
    """Ruban dégradé (rouge, rose, violet, bleu) tracé le long d'un chemin SVG, révélé de gauche à droite."""
    return (f'<div class="ribbon" style="--d:{d:.3f}s;--dur:{dur}s"><svg viewBox="0 0 1080 1090">'
            '<defs><linearGradient id="rbg" x1="0" x2="1" y1="0" y2="0"><stop offset="0" stop-color="#E5423A"/>'
            '<stop offset=".4" stop-color="#D6479A"/><stop offset=".7" stop-color="#7A58E0"/>'
            '<stop offset="1" stop-color="#5B72FF"/></linearGradient></defs>'
            f'<path d="{path}" stroke="url(#rbg)"/></svg></div>')


def micro(lines_: list, x: int, y: int, d: float, align: str = "left") -> str:
    """Petite étiquette de coin (une ou plusieurs lignes) ; en alignement droit, x est le bord droit."""
    side = f"left:{x}px;text-align:left" if align == "left" else f"right:{W - x}px;text-align:right"
    return f'<div class="micro" style="{side};top:{y}px;--d:{d:.3f}s">' + "".join(f"<span>{t}</span>" for t in lines_) + "</div>"


def mosaic(cols: int, rows: int, hold: float, seed: int = 4, color: str = "#6E130B", d: float = 0.0) -> str:
    """Cases qui apparaissent en vague, tiennent `hold` secondes (une tache blanche et quelques fenêtres sur l'image),
    puis disparaissent. Instants locaux au calque."""
    rnd = random.Random(seed)
    cells = []
    for r_ in range(rows):
        for c_ in range(cols):
            dist = math.hypot((c_ + .5) / cols - .5, (r_ + .5) / rows - .5) + rnd.uniform(-.14, .14)
            kind = "white" if dist < .27 else ("gap" if rnd.random() < .1 else "")
            wave = c_ / cols * .22 + rnd.uniform(0, .12)
            cells.append(f'<i class="{kind}" style="--a:{d + wave:.3f}s;--b:{d + hold + wave:.3f}s"></i>')
    return f'<div class="mosaic" style="--cols:{cols};--rows:{rows};--bg:{color}">{"".join(cells)}</div>'
