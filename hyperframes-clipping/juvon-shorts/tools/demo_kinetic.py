"""demo_kinetic : démonstration du style Kinetic Type (shorts.py, lot 3) sur les 12 premières secondes de cancun_002.
Chaque texte affiché reprend des mots prononcés."""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_002", "demo_kinetic"
VIDEO = f"assets/video/{NAME}_source.mp4"
EDIT = S.Edit(41.4998, [(3.72, 5.70), (12.60, 41.4998)])
DUR = EDIT.duration
o = EDIT.out
FACE_X = 720

SHOTS = [("c1", 0.0, 12.60, soft.left_for(.42, FACE_X))]
CAMERAS = {"c1": S.Camera(origin=(FACE_X, 300), left=soft.left_for(.42, FACE_X), scale=[(0, 1.0), (DUR, 1.06)])}
TONES = {"nerd": "red", "asap": "red", "mandatory": "red"}

SFX = [("whoosh_soft", o(0.55), -30), ("hit_soft", o(0.62), -28), ("whoosh_soft", o(6.16), -31), ("pop_bubble", o(6.60), -29),
       ("pop_bubble", o(7.10), -29), ("whoosh_field", o(8.50), -30), ("hit_punch_medium", o(10.08), -27),
       ("transition_swoosh", o(10.55), -28)]


def overlays() -> list:
    L = S.layer
    a0, a1 = o(0.24), o(2.30)
    b0, b1 = o(2.08), o(3.62) + 0.1
    c0, c1 = o(6.16), o(8.40)
    d0, d1 = o(8.50), o(10.62)
    e0 = o(10.55)
    nerd = S.ktype([("i'm such", "w", 48, 120, 112, 0.0), ("a", "w", 48, 224, 112, 0.34),
                    ("nerd", "r", 40, 300, 250, o(0.60) - a0)])
    cmp_ = (S.ktype([("on my", "w", 48, 130, 112, 0.0), ("computer", "r", 40, 236, 132, o(2.64) - b0),
                     ("right now", "w", 48, 400, 96, o(3.08) - b0)])
            + S.micro(["computer", "computer", "computer"], 1050, 70, o(2.64) - b0, "right"))
    chan = (S.tile("spark", 70, 120, 0.0) + S.tile("cube", 250, 330, o(6.60) - c0) + S.tile("ring", 90, 560, o(7.10) - c0)
            + S.ribbon("M -20 330 C 180 250, 360 520, 330 700 S 120 820, 520 900", o(6.36) - c0, 1.1)
            + S.ktype([("channels", "w", 330, 120, 100, o(7.04) - c0)]))
    asap = (S.arc_text("ASAP", FACE_X, 520, 360, o(10.08) - d0, 190, 214, 326)
            + S.ktype([("mandatory", "w", 40, 150, 110, o(8.54) - d0), ("need", "w", 40, 258, 110, o(9.18) - d0)]))
    ws = S.words(RAW, EDIT)
    return [
        L("nerd", a0, a1, nerd), L("computer", b0, b1, cmp_), L("channels", c0, c1, chan), L("asap", d0, d1, asap),
        L("mosaic", e0, DUR, S.mosaic(9, 9, 0.45, d=0.0)),
    ], ws


def build() -> str:
    soft.use_cancun()
    src = soft.bleep_source(RAW, NAME, soft.bleep_spans(RAW))
    S.prepare_project(NAME)
    shutil.copy2(src, S.OUT / "assets" / "video" / src.name)
    layers, ws = overlays()
    return S.page("demo-kinetic", "demo_kinetic — Kinetic Type", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, layers,
                  S.captions(ws, DUR, [], TONES, soft.PROFANITY, top=1400), S.sfx_tags(SFX), "", S.KINETIC_STYLE)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"{S.OUT.name}/index.html écrit, {DUR} s, {len(SFX)} sons")
