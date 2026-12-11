"""cancun_003 : « We don't get here on accident », style sobre (soft.py). Source : Cancún, 9:58-10:19."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_003", "cancun_003"
EDIT = S.Edit(20.4788, [])
DUR = EDIT.duration
o = EDIT.out

SPEC = [("c1", 0.0, 20.4788, .58, 280, 1.00, 1.04, RAW)]
TONES = {w: "gold" for w in ("accident.", "accident", "breathe", "work,", "work", "strategizing.", "strategizing", "money.", "money")}

SFX = [("whoosh_soft", 0.18, -33), ("tink_glass", 0.34, -31),
       ("whoosh_soft", 10.90, -33), ("tink_glass", 11.05, -31),
       ("whoosh_soft", 18.30, -33), ("chime_two", 19.20, -29)]


def overlays() -> list:
    L = S.layer
    return [
        L("plate", 0, DUR, '<div class="plate-lite"></div>'),
        L("t-accident", 0.15, 2.7, soft.title("WE DON'T GET HERE", "On accident", 30, 2.55)),
        L("t-work", 10.90, 13.5, soft.title("EVERYTHING GOING THROUGH MY HEAD IS", "Work, work", 30, 2.6)),
        L("t-money", 18.30, DUR, soft.title("JUST STRATEGIZING", "More channels, more money", 30, DUR - 18.30, 66)),
    ]


if __name__ == "__main__":
    html = soft.build_clip(RAW, NAME, "We don't get here on accident", EDIT, SPEC, overlays(), TONES, SFX,
                           "<span>Working while having fun</span>")
    soft.write_index(html, EDIT, SFX)
