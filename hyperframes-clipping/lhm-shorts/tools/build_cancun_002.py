"""cancun_002 : « He was the first to do AI avatar YouTube », style sobre (soft.py). Source : Cancún, 6:37-7:16."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_002", "cancun_002"
EDIT = S.Edit(41.4998, [(3.72, 5.70), (39.04, 41.4998)])    # retire « Like, dead ass » et la fin sur « and... »
DUR = EDIT.duration
o = EDIT.out

SPEC = [
    ("c1", 0.0, 27.110, .42, 280, 1.04, 1.10, RAW),
    ("c2", 27.110, 41.4998, .40, 280, 1.06, 1.12, RAW),
]
TONES = {w: "gold" for w in ("first", "425k", "100", "next", "further", "mandatory", "asap")}

SFX = [("whoosh_soft", o(18.28), -33), ("tink_glass", o(18.45), -31),
       ("whoosh_soft", o(23.20), -33), ("tink_glass", o(23.34), -31),
       ("whoosh_soft", o(37.28), -33), ("chime_two", o(38.30), -29)]


def overlays() -> list:
    L = S.layer
    t1, e1 = o(18.28), o(21.40)
    t2, e2 = o(23.20), o(26.90)
    t3 = o(37.28)
    return [
        L("plate", 0, DUR, '<div class="plate-lite"></div>'),
        L("t-first", t1, e1, soft.title("THE FIRST ONE TO LAUNCH", "An AI avatar YouTube channel", 560, e1 - t1, 64)),
        L("t-425", t2, e2, soft.title("MOST OF Y'ALL KNOW ME FOR", "425k in 100 days", 610, e2 - t2, 76)),
        L("t-next", t3, DUR, soft.title("YOU GOTTA THINK", "What's next?", 610, DUR - t3, 84)),
    ]


if __name__ == "__main__":
    html = soft.build_clip(RAW, NAME, "First to do AI avatar YouTube", EDIT, SPEC, overlays(), TONES, SFX,
                           "<span>He thinks one step ahead</span>")
    soft.write_index(html, EDIT, SFX)
