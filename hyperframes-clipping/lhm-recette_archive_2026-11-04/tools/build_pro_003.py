"""pro_003 : « We don't get here on accident » (Cancún 9:58-10:19), montage pro."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import house_style  # noqa: E402
import pro  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_003", "pro_003"
VIDEO = f"assets/video/{NAME}_source.mp4"
EDIT = S.Edit(20.4788, [(19.34, 19.84)])          # respiration entre « more channels » et « more money »
DUR = EDIT.duration
o = EDIT.out
L1 = soft.left_for(.58)
SHOTS = [("c1", 0.0, 20.4788, L1)]


def cameras() -> dict:
    follow = [(o(t), x) for t, x in S.face_track(RAW, 0.0, 20.4788, L1)]
    return {"c1": S.Camera(origin=(540, 330), left=L1, follow=follow,
                           scale=[(0, 1.0), (1.9, 1.02), (5.6, 1.0), *S.punch(7.40, 1.08, 1.0, 1.9, back=.3),
                                  (13.5, 1.0), *pro.pull_back(13.62, 15.0, 1.35, 1.0), *S.punch(o(18.38), 1.08, 1.0, .6, back=0),
                                  (DUR, 1.1)])}


TONES = {"accident": "green", "fun": "green", "work": "green", "strategizing": "green", "money": "green"}
SFX = [("boom_low", 0.10, -28), ("whoosh_field", 1.98, -31), ("pop_bubble", 2.68, -30), ("transition_swoosh", 5.80, -30), ("whoosh_soft", 7.40, -31),
       ("ui_confirm_a", 7.62, -30), ("ui_confirm_a", 8.74, -30), ("ui_swipe_in", 9.20, -31), ("whoosh_field", 10.85, -30),
       ("impact_boom", 11.10, -28), ("hit_soft", 11.52, -29), ("rise_phaser", 13.55, -32), ("ui_pluck", 17.22, -30),
       ("whoosh_soft", o(18.38), -30), ("cash_register", o(20.10), -31)]


def overlays() -> list:
    lay = S.layer
    return [
        lay("yt", 2.60, 4.40, pro.logo("youtube_icon", 60, 60, 2.68 - 2.60, 140)),
        pro.broll("jetski", 682.6, 5.80, 7.40),
        lay("check", 7.40, 9.60, pro.checklist([("HAVING FUN", .02, .12), ("WORKING THE WHOLE TIME", .2, 8.72 - 7.40)],
                                              50, 470, 700, "", 42)),
        lay("head", 9.15, 10.85, pro.doodle(pro.doodle_circle(540, 300, 250, 270), 0.0, "#fff", .55)
            + pro.doodle_label("work", 860, 120, .6, "#2BFF6B")),
        lay("strat", 17.10, o(18.30), pro.doodle(pro.doodle_line(80, 140, 520), .12) + pro.doodle_label("strategizing", 330, 90, 0.0)),
        lay("money", o(18.38), DUR, pro.headline(["MORE CHANNELS,", "MORE *MONEY*"], 40, 0.0, "", 96)),
    ]


def build() -> str:
    raw_video = pro.prepare(NAME, RAW)
    wall = pro.matte_file(raw_video, "m003_wall", 0.0, 2.0)
    green = pro.matte_file(raw_video, "m003_green", 1.95, 5.65)
    brk = pro.matte_file(raw_video, "m003_break", 10.85, 12.0)
    bg = pro.still_from_source("bg_sea", 679.7)
    cams_ = cameras()
    tags = S.video_tags(VIDEO, SHOTS, EDIT)
    tags["c1"] += [pro.wall_tag("wall", ["ON", "ACCIDENT"], 30, 40, 0.10, 1.95, 230),
                   pro.cutout_tag("cut-wall", wall, 0.0, 2.0, L1),
                   pro.green_bg_tag("green-bg", bg, 1.95, 5.65, L1),
                   pro.cutout_tag("cut-green", green, 1.95, 5.65, L1)]
    canvas = [house_style.tag(DUR),
              pro.frame_break("c1", cams_["c1"], brk, 10.85, 12.0, L1, (540, 800), 1.28)]
    return pro.page(NAME, "We don't get here on accident", EDIT, tags, cams_, overlays(), canvas, TONES, SFX, RAW,
                    topbar="Working while having fun")


if __name__ == "__main__":
    pro.write(build(), EDIT, SFX)
