"""pro_002 : « The first one to launch an AI avatar channel » (Cancún 6:37-7:16), montage pro."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import house_style  # noqa: E402
import pro  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_002", "pro_002"
VIDEO = f"assets/video/{NAME}_source.mp4"
EDIT = S.Edit(41.4998, [(3.72, 5.70), (7.95, 8.42), (9.66, 9.98), (39.01, 41.4998)])
DUR = EDIT.duration
o = EDIT.out
FACE_X = 680
L1 = soft.left_for(.42, FACE_X)
T_ZT = o(27.110)
T_DZ = o(17.84)
SHOTS = [("c1", 0.0, 27.110, L1), ("c2", 27.110, 41.4998, L1)]


def cameras() -> dict:
    follow1 = [(o(t), x) for t, x in S.face_track(RAW, 0.0, 27.110, L1)]
    follow2 = [(o(t), x) for t, x in S.face_track(RAW, 27.110, 39.04, L1)]
    dz_s, dz_g = pro.digital_zoom(T_DZ, 1.06, 1.32, .5)
    out_s, out_b = pro.zoom_through_out(T_ZT, 1.08)
    in_s, in_b = pro.zoom_through_in(T_ZT, 1.06)
    return {
        "c1": S.Camera(origin=(FACE_X, 300), left=L1, follow=follow1, glitch=dz_g, blur=out_b,
                       scale=[(0, 1.04), *S.punch(o(2.64), 1.12, 1.04, .9, back=.3), (o(12.0), 1.06), *dz_s,
                              (o(23.3), 1.08), *out_s]),
        "c2": S.Camera(origin=(FACE_X, 300), left=L1, follow=follow2, blur=in_b,
                       scale=[*in_s, *S.punch(o(38.02), 1.14, 1.06, .6, back=0), (DUR, 1.15)]),
    }


TONES = {"first": "gold", "425k": "gold", "100": "gold", "mandatory": "gold", "asap": "gold", "money": "green", "internet": "green", "next": "green", "further": "green"}
SFX = [("boom_low", 0.05, -29), ("pop_bubble", 1.34, -30), ("whoosh_soft", o(2.08), -31), ("ui_swipe_in", o(5.82), -30),
       ("notification_ding", o(6.20), -31), ("notification_ding", o(8.54), -31), ("notification_ding", o(9.18), -31),
       ("notification_ding", o(10.08), -30), ("pop_bubble", o(10.80), -29), ("pop_bubble", o(13.08), -29),
       ("whoosh_field", o(17.20), -31), ("glitch_computer_a", T_DZ, -29), ("whoosh_soft", o(18.32), -30),
       ("ui_swipe_in", o(21.30), -31), ("ui_count_a", o(23.34), -30), ("swell_reverse", T_ZT - .3, -31), ("hit_soft", T_ZT, -28),
       ("ui_select_a", o(28.50), -31), ("transition_swoosh", o(29.32), -31), ("ui_select_a", o(29.80), -31),
       ("ui_select_a", o(31.70), -31), ("hit_punch_medium", o(33.86), -29), ("chime_two", o(38.10), -28)]


def overlays() -> list:
    lay = S.layer
    p0 = o(5.82)
    c0 = o(10.78)
    k0 = o(17.20)
    h0 = o(18.32)
    g0 = o(21.30)
    r0 = o(27.17)
    v0 = o(33.86)
    return [
        lay("yt-nerd", 1.20, 2.05, pro.logo("youtube_icon", 70, 560, 1.34 - 1.20, 150)),
        lay("computer", o(2.08), o(3.70), S.ktype([("on my", "w", 48, 120, 104, o(2.44) - o(2.08)),
                                                   ("computer", "r", 40, 220, 128, o(2.64) - o(2.08)),
                                                   ("right now", "w", 48, 380, 92, o(3.08) - o(2.08))])),
        lay("phone", p0, o(10.62), pro.phone([("let's check on one of the channels, yo", o(6.20) - p0, "me"),
                                               ("MANDATORY", o(8.54) - p0, "me"), ("NEED", o(9.18) - p0, "me"),
                                               ("ASAP", o(10.08) - p0, "me")], "left")),
        lay("cards", c0, o(14.50), pro.ui_card("MY GUY", "JUST HIT ME BACK", 375, 210, 0.0, -3)
            + pro.ui_card("BIG PROJECT", "COMING FOR Y'ALL", 390, 440, o(13.08) - c0, 2)),
        lay("internet", k0, o(18.20), S.ktype([("take over", "w", 48, 120, 104, 0.0), ("the internet", "r", 40, 224, 118, o(17.70) - k0)])),
        lay("scan", T_DZ, T_DZ + .16, '<div class="scan"></div>'),
        lay("yt-first", o(20.20), o(21.20), pro.logo("youtube_icon", 70, 60, o(20.28) - o(20.20), 140)),
        lay("first", h0, o(21.20), pro.headline(["THE *FIRST* ONE", "TO LAUNCH AN", "*AI AVATAR*"], 430, 0.0, "", 76)),
        lay("chart", g0, o(26.90), pro.chart("MOST OF Y'ALL KNOW ME FOR", [("100 DAYS", .66, "425K", o(23.34) - g0)], 40, 40, 520, 360, 200, 84)),
        lay("burst", T_ZT - .05, T_ZT + .2, '<div class="burst"></div>'),
        pro.broll("fountain", 260.4, o(29.32), o(30.80)),
        lay("orbit", r0, o(33.80), pro.orbit("AI AVATARS", [("GREAT PROJECTS", o(28.50) - r0, 40, 150),
                                                             ("GREAT MONEY", o(29.80) - r0, 40, 260),
                                                             ("GREAT THINGS", o(31.70) - r0, 40, 370)],
                                              (-120, 60, 760, 640), (170, 500, 250), 36)),
        lay("cover", v0, DUR, pro.cover("WHAT'S NEXT?", [("THE FIRST ONE", "AI AVATAR CHANNEL", .3),
                                                         ("425K", "IN 100 DAYS", .6)],
                                        "You gotta think *further*", o(34.84) - v0, o(38.02) - v0, 128, 80)),
    ]


def build() -> str:
    raw_video = pro.prepare(NAME, RAW)
    wall = pro.matte_file(raw_video, "m002_wall", 0.0, 2.10)
    cams_ = cameras()
    tags = S.video_tags(VIDEO, SHOTS, EDIT)
    tags["c1"] += [pro.wall_tag("wall", ["NERD"], 60, 70, 0.05, 2.0, 330),
                   pro.cutout_tag("cut-wall", wall, 0.0, 2.10, L1)]
    canvas = [house_style.hook("the first one to launch", "an AI avatar YouTube channel", 0, 3.7, 170, 54, 66), house_style.tag(DUR)]
    return pro.page(NAME, "The first one", EDIT, tags, cams_, overlays(), canvas, TONES, SFX, RAW,
                    topbar="The first AI avatar YouTube channel")


if __name__ == "__main__":
    pro.write(build(), EDIT, SFX)
