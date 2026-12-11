"""Montage motivation (vidéo « How I Cut out Distractions… ») : talking head + B-roll de Juvon, accroche en ouverture,
noir et blanc pour le passé ou la négativité, Kinetic Type pour les mots forts, sous-titres avec un mot-clé.

Le son et l'image sont posés séparément (segments), comme dans build_pro_001b.py : l'accroche peut venir d'un autre moment
du clip. La source a des sous-titres incrustés aux lignes 725-767 : la caméra zoome au moins x1,15 depuis le haut."""
import json
import shutil
import subprocess
from pathlib import Path

import shorts as S
import house_style
import pro
import soft
from house_style import bw, hook, kt  # noqa: F401  (réexportés pour les scripts de montage)

PROJECT = Path(r"D:\clipping-system\projects\2026-10-29_how-i-cut-out-distractions-to-become-a")
CANCUN = Path(r"C:\Users\Gigabyte\Downloads\Spending $7,000 In Cancun on a random Tuesday.mp4")
DRIVE = S.ROOT / "assets" / "broll_drive"
STOCK = S.ROOT / "assets" / "broll_stock"
JUVON_IN_SHOT = {"cancun": "yes", "jetski": "partial", "beachfood": "yes", "pool": "yes", "newcar": "yes", "hourglass": "no", "hourglass_b": "no", "privatejet": "yes", "club": "yes", "hotel": "yes"}
SOURCES = {"cancun": CANCUN, "jetski": DRIVE / "jetski.mov", "beachfood": DRIVE / "beachfood.mp4", "pool": DRIVE / "pool.mp4",
           "newcar": DRIVE / "newcar.mp4", "hourglass": STOCK / "hourglass_a.mp4", "hourglass_b": STOCK / "hourglass_b.mp4",
           "privatejet": DRIVE / "privatejet1.mp4", "club": DRIVE / "club1.mp4", "hotel": DRIVE / "hotel.mp4"}

CSS = house_style.HOUSE_CSS


class Cut:
    """Montage par segments : (début son, fin son, début image) ; l'image peut venir d'ailleurs (pics)."""

    def __init__(self, raw: str, segs: list, pics: list = None):
        self.raw, self.segs = raw, segs
        self.starts, m = [], 0.0
        for a, b, _p in segs:
            self.starts.append(round(m, 3))
            m += b - a
        self.dur = round(m, 3)
        self.pics = pics or [(m0, m0 + b - a, p) for (a, b, p), m0 in zip(segs, self.starts)]

    def am(self, t: float, nth: int = -1) -> float:
        """Instant source du son → instant monté (dernier segment qui le contient, sauf nth)."""
        hits = [round(m0 + t - a, 3) for (a, b, _p), m0 in zip(self.segs, self.starts) if a <= t <= b]
        if not hits:
            raise ValueError(f"{t} hors des segments")
        return hits[nth]

    def words(self) -> list:
        data = json.loads((PROJECT / "clips_raw" / f"{self.raw}_words.json").read_text(encoding="utf-8"))
        out = []
        for (a, b, _p), m0 in zip(self.segs, self.starts):
            seg = []
            for w in data:
                if not a <= w["start"] < b:
                    continue
                text = w["word"].strip()
                start, end = m0 + w["start"] - a, m0 + min(w["end"], b) - a
                if text.startswith("'") and seg:
                    seg[-1] = {**seg[-1], "text": seg[-1]["text"] + text, "end": end}
                    continue
                seg.append(dict(text=text, start=start, end=end))
            out += seg
        return out

    def video(self, src: str, left: int) -> str:
        return "".join(f'<video id="v{i}" class="clip" src="{src}" muted playsinline data-start="{m0:.3f}" '
                       f'data-duration="{m1 - m0:.3f}" data-media-start="{p:.3f}" data-track-index="0" data-volume="0" '
                       f'style="left:{left}px"></video>' for i, (m0, m1, p) in enumerate(self.pics))

    def voice(self) -> str:
        return "\n".join(f'<audio id="voice{i}" src="assets/sfx/voice.wav" data-start="{m0:.3f}" data-duration="{b - a:.3f}" '
                         f'data-media-start="{a:.3f}" data-track-index="3" data-volume="1" data-audio-group="master"></audio>'
                         for i, ((a, b, _p), m0) in enumerate(zip(self.segs, self.starts)))


def broll(name: str, src_key: str, src_t: float, start: float, end: float, xfrac: float = .5, zoom: str = "in",
          yfrac: float = .35, juvon: str = "") -> str:
    """Plan d'illustration recadré 1080x800 (extrait une fois avec ffmpeg), son coupé, léger zoom."""
    dur = end - start
    out = S.ROOT / "assets" / "video" / f"mb_{name}.mp4"
    if not out.is_file():
        vf = (f"scale=1080:800:force_original_aspect_ratio=increase:flags=lanczos,"
              f"crop=1080:800:(iw-1080)*{xfrac}:(ih-800)*{yfrac},fps=30")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{src_t:.3f}", "-i", str(SOURCES[src_key]), "-t", f"{dur + .3:.3f}",
                        "-an", "-vf", vf, "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", str(out)],
                       check=True)
    shutil.copy2(out, S.OUT / "assets" / "video" / out.name)
    cls = "zoom out" if zoom == "out" else "zoom"
    return (f'<div class="kb"><div class="{cls}" style="--kd:{dur:.3f}s;--k0:{start:.3f}s"><video id="mb-{name}" class="clip" '
            f'src="assets/video/{out.name}" muted playsinline data-start="{start:.3f}" data-duration="{dur:.3f}" '
            f'data-media-start="0" data-track-index="1" data-volume="0" data-juvon="{juvon or JUVON_IN_SHOT[src_key]}"></video></div></div>')


def broll_id(entry_id: str, start: float, end: float, offset: float = 0.0, **kw) -> str:
    """Plan d'illustration choisi dans l'index (assets/broll_index.json) : source, instant et présence de Juvon viennent de
    l'index. `offset` décale le début dans le plan (secondes). Ex. : M.broll_id("new_car", 12.0, 13.6)."""
    import broll_index
    e = broll_index.get(entry_id)
    if not e.get("telecharge"):
        raise ValueError(f"{entry_id} n'est pas téléchargé (demander l'accord de l'utilisateur d'abord)")
    kw.setdefault("juvon", e["juvon"])
    return broll(f"id_{entry_id}_{int(round(offset * 10))}", e["source"], e["t0"] + offset, start, end, **kw)


def camera(cut: Cut, left: int, scale: list) -> S.Camera:
    """Caméra du talking head : zoom ancré en haut (sous-titres incrustés hors cadre), visage suivi."""
    follow = []
    for m0, m1, p in cut.pics:
        follow += [(round(m0 + t - p, 3), x) for t, x in S.face_track(cut.raw, p, p + m1 - m0, left) if p <= t <= p + m1 - m0]
    return S.Camera(origin=(540, 0), left=left, scale=scale, follow=sorted(follow))


def build(name: str, cut: Cut, left: int, scale: list, overlays: list, canvas: list, tones: dict, sfx: list,
          topbar: str = "", extra_css: str = "") -> str:
    soft.CANCUN_PROJECT = PROJECT
    soft.use_cancun()
    censored = soft.bleep_source(cut.raw, name, soft.bleep_spans(cut.raw))
    S.prepare_project(name)
    shutil.copy2(censored, S.OUT / "assets" / "video" / censored.name)
    shutil.copy2(S.ROOT / "assets" / "img" / "grain.png", S.OUT / "assets" / "img" / "grain.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(censored), "-vn", "-ac", "2", "-ar", "48000",
                    str(S.OUT / "assets" / "sfx" / "voice.wav")], check=True)
    caps = S.captions(cut.words(), cut.dur, [], tones, soft.PROFANITY, top=pro.CAPTION_TOP)
    tags = {"A": [cut.video(f"assets/video/{censored.name}", left)]}
    tag = house_style.tag(cut.dur)
    css = pro.PRO_CSS + f"\n:root {{ --dur-all: {cut.dur}s; }}\n" + CSS + house_style.topbar_css(topbar) + extra_css
    built = [b() if callable(b) else b for b in overlays]
    return S.page(name.replace("_", "-"), name, cut.dur, tags, {"A": camera(cut, left, scale)}, built,
                  caps + "\n" + "\n".join(canvas + [tag]), cut.voice() + "\n" + S.sfx_tags(sfx), f"<span>{topbar}</span>", css)


def write(html: str, cut: Cut, sfx: list) -> None:
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"{S.OUT.name}/index.html écrit, {cut.dur} s, {len(sfx)} sons")
