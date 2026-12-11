"""cancun_004 : « It's not about financial freedom for me anymore », style sobre (soft.py). Source : Cancún, 11:50-12:11."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_004", "cancun_004"
EDIT = S.Edit(23.8155, [(0.0, 2.22), (23.32, 23.8155)])    # commence sur « Literally », finit sur « generations »
DUR = EDIT.duration
o = EDIT.out

SPEC = [
    ("c1", 2.22, 13.2215, .51, 300, 1.40, 1.50, RAW),
    ("c2", 13.2215, 14.8899, .36, 350, 1.10, 1.15, RAW),
    ("c3", 14.8899, 17.4341, .37, 380, 1.10, 1.15, RAW),
    ("c4", 17.4341, 20.3954, .50, 400, 1.00, 1.04, None),
    ("c5", 20.3954, 23.8155, .45, 400, 1.10, 1.20, None),
]
TONES = {w: "gold" for w in ("monk", "financial", "freedom", "son's", "son.", "generations.", "generations")}

SFX = [("whoosh_soft", o(10.70), -33), ("tink_glass", o(10.85), -31),
       ("whoosh_soft", o(14.95), -33), ("tink_glass", o(15.10), -31),
       ("whoosh_soft", o(17.45), -33), ("tink_glass", o(17.60), -31),
       ("whoosh_soft", o(21.05), -33), ("chime_two", o(22.20), -29)]


def overlays() -> list:
    L = S.layer
    a, ea = o(10.70), o(13.00)
    b, eb = o(14.95), o(17.30)
    c, ec = o(17.45), o(20.10)
    d = o(21.05)
    return [
        L("plate", 0, DUR, '<div class="plate-solid"></div>'),
        L("t-monk", a, ea, soft.title("I GO IN", "Monk mode", 60, ea - a)),
        L("t-goal", b, eb, soft.title("THE MAIN GOAL IS NOT", "Financial freedom", 80, eb - b)),
        L("t-son", c, ec, soft.title("FINANCIAL FREEDOM FOR", "My son's son", 80, ec - c)),
        L("t-gen", d, DUR, soft.title("I WANTED TO TAKE CARE OF MY FAMILY", "For generations", 80, DUR - d)),
    ]


if __name__ == "__main__":
    html = soft.build_clip(RAW, NAME, "Not about financial freedom for me", EDIT, SPEC, overlays(), TONES, SFX,
                           "<span>Doing it for generations</span>")
    soft.write_index(html, EDIT, SFX)
