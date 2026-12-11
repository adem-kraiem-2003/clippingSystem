"""cancun_001 : « Everything you see came from believing in myself », style sobre (soft.py). Source : Cancún, 4:55-5:27."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_001", "cancun_001"
EDIT = S.Edit(31.698, [(8.66, 11.02)])           # retire « That motherfucker hip »
DUR = EDIT.duration
o = EDIT.out

SPEC = [
    ("c1", 0.0, 4.713, .42, 800, 1.20, 1.30, None),
    ("c2", 4.713, 8.467, .50, 500, 1.00, 1.08, None),
    ("c3", 8.467, 11.22, .52, 300, 1.10, 1.10, RAW),
    ("c4", 11.22, 16.517, .45, 600, 1.12, 1.24, None),
    ("c5", 16.517, 22.397, .55, 620, 1.25, 1.35, RAW),
    ("c6", 22.397, 24.233, .67, 330, 1.05, 1.12, RAW),
    ("c7", 24.233, 25.609, .50, 500, 1.00, 1.06, None),
    ("c8", 25.609, 31.698, .47, 600, 1.12, 1.28, None),
]
TONES = {w: "gold" for w in ("believing", "myself", "yourself", "grind", "every", "single", "day")}

SFX = [("whoosh_soft", 5.72, -33), ("tink_glass", 5.90, -31),
       ("whoosh_soft", o(11.42), -33), ("tink_glass", o(11.55), -31),
       ("whoosh_soft", o(29.78), -33), ("chime_two", o(30.70), -29)]


def overlays() -> list:
    L = S.layer
    t1, t2, t3 = 5.75, o(11.50), o(29.80)
    return [
        L("plate", 0, DUR, '<div class="plate-solid"></div>'),
        L("t-believing", t1, 8.45, soft.title("CAME FROM", "Believing in myself", 90, 8.45 - t1)),
        L("t-achieve", t2, o(14.60), soft.title("YOU CAN", "Achieve anything", 80, o(14.60) - t2)),
        L("t-grind", t3, DUR, soft.title("YOU GOTTA GRIND", "Every single day", 80, DUR - t3)),
    ]


if __name__ == "__main__":
    html = soft.build_clip(RAW, NAME, "Believing in myself", EDIT, SPEC, overlays(), TONES, SFX,
                           "<span>Where it all started</span>")
    soft.write_index(html, EDIT, SFX)
