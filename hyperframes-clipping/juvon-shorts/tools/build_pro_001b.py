"""pro_001b : autre version du clip Cancún 001, signature Kinetic Type, ouverture sur la phrase forte (cold open).

Le son et l'image sont posés séparément : la phrase « everything you're seeing right now came from believing in myself »
ouvre le clip sur le plan de la fenêtre (voix hors champ, il est de dos), « not gonna lie, moments like this » est retiré."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import house_style as H  # noqa: E402
import pro  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_001", "pro_001b"
VIDEO = f"assets/video/{NAME}_source.mp4"
SEGS = [(3.51, 7.01, 2.00), (7.11, 8.60, 7.11), (11.02, 23.08, 11.02), (23.70, 25.40, 23.70), (25.72, 31.698, 25.72)]
STARTS = []
_m = 0.0
for a, b, _ in SEGS:
    STARTS.append(_m)
    _m += b - a
DUR = round(_m, 3)

SHOT_BOUNDS = [("A", 0.0, 4.713, .33), ("B", 4.713, 8.467, .5), ("C", 8.467, 11.22, .52), ("D", 11.22, 16.517, .45),
               ("E", 16.517, 22.397, .55), ("F", 22.397, 24.233, .72), ("G", 24.233, 25.609, .5), ("H", 25.609, 31.698, .47)]
L = {k: soft.left_for(fx) for k, _a, _b, fx in SHOT_BOUNDS}


def am(t: float) -> float:
    """Instant source du son → instant monté."""
    for (a, b, _p), m0 in zip(SEGS, STARTS):
        if a <= t <= b:
            return round(m0 + t - a, 3)
    raise ValueError(f"{t} hors des segments")


def pm(t: float) -> float:
    """Instant source de l'image → instant monté (premier segment qui le montre)."""
    for (a, b, p), m0 in zip(SEGS, STARTS):
        if p <= t <= p + (b - a):
            return round(m0 + t - p, 3)
    raise ValueError(f"{t} hors des images montées")


# Images : (début monté, fin montée, début image source). L'ouverture montre son visage pendant un silence (8,47-9,83),
# puis la fenêtre et la vue, sous la phrase d'accroche ; le reste suit le son.
PICS = [(0.00, 1.36, 8.47), (1.36, 3.07, 3.00), (3.07, 3.50, 4.713), (3.50, 4.99, 7.11)] +        [(m0, m0 + b - a, a) for (a, b, _p), m0 in list(zip(SEGS, STARTS))[2:]]


def video_tags() -> dict:
    cams, n = {}, 0
    for m0, m1, p in PICS:
        p1 = p + (m1 - m0)
        for shot, s0, s1, _fx in SHOT_BOUNDS:
            x, y = max(p, s0), min(p1, s1)
            if y - x < 1e-3:
                continue
            n += 1
            cams.setdefault(shot, []).append(
                f'<video id="v{n}" class="clip" src="{VIDEO}" muted playsinline data-start="{m0 + x - p:.3f}" '
                f'data-duration="{y - x:.3f}" data-media-start="{x:.3f}" data-track-index="0" data-volume="0" '
                f'style="left:{L[shot]}px"></video>')
    return cams


def voice_tags() -> str:
    tags = []
    for i, ((a, b, _p), m0) in enumerate(zip(SEGS, STARTS)):
        tags.append(f'<audio id="voice{i}" src="assets/sfx/voice.wav" data-start="{m0:.3f}" data-duration="{b - a:.3f}" '
                    f'data-media-start="{a:.3f}" data-track-index="3" data-volume="1" data-audio-group="master"></audio>')
    return "\n".join(tags)


def words() -> list:
    data = json.loads((soft.CANCUN_PROJECT / "clips_raw" / f"{RAW}_words.json").read_text(encoding="utf-8"))
    out = []
    for w in data:
        seg = next(((a, b, m0) for (a, b, _p), m0 in zip(SEGS, STARTS) if a <= w["start"] < b), None)
        if seg is None:
            continue
        a, b, m0 = seg
        text = w["word"].strip()
        start, end = m0 + w["start"] - a, m0 + min(w["end"], b) - a
        if text.startswith("'") and out:
            out[-1] = {**out[-1], "text": out[-1]["text"] + text, "end": end}
            continue
        out.append(dict(text=text, start=start, end=end))
    return out


def track(shot: str, a: float, b: float) -> list:
    return [(pm(t), x) for t, x in S.face_track(RAW, a, b, L[shot]) if a <= t <= b]


def cameras() -> dict:
    lost = am(21.23)
    return {
        "A": S.Camera(origin=(540, 520), left=L["A"], scale=[(1.36, 1.15), (3.07, 1.28)]),
        "B": S.Camera(origin=(540, 420), left=L["B"], scale=[(3.07, 1.04), (4.857, 1.12)]),
        "C": S.Camera(origin=(540, 330), left=L["C"], scale=[(0, 1.26), (1.36, 1.14), (4.857, 1.16), (5.19, 1.12)]),
        "D": S.Camera(origin=(540, 560), left=L["D"], scale=[(pm(11.22), 1.10), (pm(16.517), 1.22)]),
        "E": S.Camera(origin=(540, 520), left=L["E"], follow=track("E", 16.517, 22.397), tx=S.shake(lost + .07, 12),
                      scale=[(pm(16.517), 1.22), (lost - .01, 1.28), *S.punch(lost, 1.48, 1.28, .5, back=.3), (pm(22.397), 1.3)]),
        "F": S.Camera(origin=(540, 330), left=L["F"], scale=[(pm(22.397), 1.08), (pm(24.233), 1.12)]),
        "G": S.Camera(origin=(540, 420), left=L["G"], scale=[(pm(24.233), 1.04), (pm(25.40), 1.1)]),
        "H": S.Camera(origin=(540, 560), left=L["H"], scale=[(pm(25.72), 1.12), *S.punch(am(27.63), 1.2, 1.12, .3, back=.25),
                                                           *S.punch(am(28.49), 1.26, 1.12, .4, back=.3), (DUR, 1.2)]),
    }


TONES = {"myself": "green", "anything": "green", "yourself": "green", "lost": "red", "immediately": "red", "grind": "green", "day": "green"}
SFX = [("hit_soft", 1.36, -30), ("whoosh_simple", 3.36, -27), ("riser_swoosh", am(21.23) - .95, -30), ("impact_boom", am(21.23), -27),
       ("swoosh_fast", am(25.40) - .12, -28), ("whoosh_epic", am(31.07) - .45, -28)]

CSS_B = r"""
.wall span { color: #FF3B3B; text-shadow: 0 10px 30px rgba(0,0,0,.35); }
"""


def canvas() -> list:
    k = am
    return [
        H.kt("hook", 0.0, 3.40, [("everything", "w", 56, 140, 118, k(3.51)), ("you're seeing", "w", 56, 252, 118, k(4.39)),
                               ("right now", "w", 56, 364, 118, k(4.63)), ("came from", "w", 60, 560, 96, k(5.23)),
                               ("believing", "r", 44, 650, 172, k(5.85)), ("in myself", "r", 44, 800, 172, k(6.29))]),
        H.kt("anything", k(11.50), k(12.90), [("achieve", "w", 60, 330, 110, k(11.55)), ("anything", "r", 44, 430, 170, k(11.95))]),
        H.kt("yourself", k(13.75), k(14.70), [("believe in", "w", 60, 330, 104, k(13.81)), ("yourself", "r", 44, 430, 170, k(14.21))]),
        H.kt("lost", k(21.10), k(22.30), [("you", "w", 60, 250, 110, k(21.05)), ("lost", "L", 40, 330, 150, k(21.23))]),
        H.kt("world", k(23.79), k(25.38), [("the whole world", "w", 56, 300, 96, k(23.79)), ("against you", "r", 44, 400, 124, k(24.51))]),
        H.kt("day", k(29.85), DUR, [("every", "w", 56, 200, 100, k(29.89)), ("single", "w", 56, 292, 100, k(30.47)),
                                  ("day.", "R", 400, 150, 280, k(31.07))]),
        pro.canvas_layer("tags", 0, DUR, S.micro(["@dwnengine"], 56, 110, 0.0)),
    ]


def overlays() -> list:
    lay = S.layer
    t_view = am(7.77)
    return [
        lay("mosaic1", 3.32, 3.92, S.mosaic(9, 9, .22, seed=7, color="#0d6b2c")),
        lay("view", 3.95, am(8.60), S.arc_text("THIS VIEW", 540, 720, 520, t_view - 3.95, 150, 220, 320, "view")),
        lay("mosaic2", am(25.40) - .2, am(25.40) + .45, S.mosaic(9, 9, .2, seed=11, color="#0d6b2c")),
    ]


def build() -> str:
    raw_video = pro.prepare(NAME, RAW)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_video), "-vn", "-ac", "2", "-ar", "48000",
                    str(S.OUT / "assets" / "sfx" / "voice.wav")], check=True)
    wall = pro.matte_file(raw_video, "m001_wall", 16.55, 18.35)
    tags = video_tags()
    tags["E"] += [pro.wall_tag("wall", ["NOBODY", "ELSE"], 195, 420, pm(16.6), pm(18.3), 160),
                  pro.cutout_tag("cut-wall", wall, pm(16.55), pm(18.35), L["E"])]
    caps = S.captions(words(), DUR, [], TONES, soft.PROFANITY, top=pro.CAPTION_TOP)
    css = pro.PRO_CSS + f"\n:root {{ --dur-all: {DUR}s; }}\n" + H.HOUSE_CSS + H.topbar_css(BAR) + CSS_B
    return S.page("pro-001b", "pro_001b — Believing in myself (Kinetic)", DUR, tags, cameras(), overlays(),
                  caps + "\n" + "\n".join(canvas()), voice_tags() + "\n" + S.sfx_tags(SFX),
                  f"<span>{BAR}</span>", css)


BAR = "Everything came from believing in himself"

if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"{S.OUT.name}/index.html écrit, {DUR} s, {len(SFX)} sons")
