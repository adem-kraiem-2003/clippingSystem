"""pro_001 : « Came from believing in myself » (Cancún 4:55-5:27), montage pro avec les styles du catalogue."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import house_style  # noqa: E402
import pro  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_001", "pro_001"
VIDEO = f"assets/video/{NAME}_source.mp4"
EDIT = S.Edit(31.698, [(8.66, 11.02), (23.08, 23.70), (25.40, 25.72)])   # « motherfucker hip », deux respirations
DUR = EDIT.duration
o = EDIT.out
L = {k: soft.left_for(fx) for k, fx in {"c1": .33, "c2": .5, "c3": .52, "c4": .45, "c5": .55, "c6": .72, "c7": .5, "c8": .47}.items()}

SHOTS = [("c1", 0.0, 4.713, L["c1"]), ("c2", 4.713, 8.467, L["c2"]), ("c3", 8.467, 11.22, L["c3"]), ("c4", 11.22, 16.517, L["c4"]),
         ("c5", 16.517, 22.397, L["c5"]), ("c6", 22.397, 24.233, L["c6"]), ("c7", 24.233, 25.609, L["c7"]),
         ("c8", 25.609, 31.698, L["c8"])]
T_ZT = 4.713
T_DZ = o(23.91)
zt_out_s, zt_out_b = pro.zoom_through_out(T_ZT, 1.08)
zt_in_s, zt_in_b = pro.zoom_through_in(T_ZT, 1.04)
dz_s, dz_g = pro.digital_zoom(T_DZ, 1.06, 1.22, .45)


def track(cam: str, a: float, b: float) -> list:
    return [(o(t), x) for t, x in S.face_track(RAW, a, b, L[cam])]


def cameras() -> dict:
    return {
        "c1": S.Camera(origin=(540, 520), left=L["c1"], scale=[*pro.pull_back(3.3, 4.4, 1.35, 1.08), *zt_out_s], blur=zt_out_b),
        "c2": S.Camera(origin=(540, 420), left=L["c2"], scale=[*zt_in_s, (o(8.467), 1.12)], blur=zt_in_b),
        "c3": S.Camera(origin=(540, 330), left=L["c3"], scale=[(o(8.467), 1.22), (o(11.22), 1.14)], follow=track("c3", 8.467, 11.22)),
        "c4": S.Camera(origin=(540, 560), left=L["c4"], scale=[(o(11.22), 1.10), (o(16.517), 1.20)]),
        "c5": S.Camera(origin=(540, 520), left=L["c5"], scale=[(o(16.517), 1.22), (o(22.397), 1.32)], follow=track("c5", 16.517, 22.397)),
        "c6": S.Camera(origin=(540, 330), left=L["c6"], scale=[(o(22.397), 1.06), *dz_s, (o(24.233), 1.1)], glitch=dz_g),
        "c7": S.Camera(origin=(540, 420), left=L["c7"], scale=[(o(24.233), 1.04), (o(25.609), 1.1)]),
        "c8": S.Camera(origin=(540, 560), left=L["c8"], scale=[(o(25.72), 1.12), *S.punch(o(27.63), 1.2, 1.12, .3, back=.25),
                                                            *S.punch(o(28.49), 1.26, 1.12, .4, back=.3), (DUR, 1.18)]),
    }


TONES = {"myself": "green", "anything": "green", "yourself": "green", "lost": "red", "immediately": "red", "grind": "green", "day": "green"}
SFX = [("whoosh_field", 0.0, -30), ("transition_swoosh", 3.3, -30), ("swell_reverse", 4.40, -31), ("hit_soft", T_ZT, -28),
       ("pop_bubble", 4.85, -29), ("whoosh_soft", 5.80, -30), ("ui_swipe_in", 7.60, -31), ("hit_punch_medium", 8.47, -29),
       ("whoosh_soft", o(11.15), -31), ("boom_low", o(16.6), -28), ("whoosh_field", o(20.15), -30), ("impact_boom", o(20.45), -28),
       ("glitch_computer_a", T_DZ, -29), ("hit_soft", o(27.63), -29), ("hit_soft", o(28.49), -28),
       ("transition_swoosh", o(29.80), -30), ("chime_two", o(30.9), -29)]


def overlays(sticker: tuple) -> list:
    lay = S.layer
    img, w, h = sticker
    sh = 560
    sw = round(w * sh / h)
    g0 = o(11.15)
    glass_words = [(w_, o(t) - g0, hl) for w_, t, hl in [
        ("You", 11.15, False), ("can", 11.43, False), ("achieve", 11.55, True), ("anything", 11.95, True), ("in", 12.65, False),
        ("the", 13.09, False), ("world,", 13.21, False), ("you", 13.57, False), ("believe", 13.81, False), ("in", 14.07, False),
        ("yourself.", 14.21, True)]]
    return [
        pro.broll("drone_wake", 673.2, 0.0, 3.3),
        lay("burst", T_ZT - .05, T_ZT + .2, '<div class="burst"></div>'),
        lay("sticker", 4.85, 8.45, f'<img class="sticker" src="{img}" alt="" style="left:24px;top:{800 - sh + 30}px;width:{sw}px;height:{sh}px">'),
        lay("believing", 5.80, 7.25, pro.headline(["BELIEVING", "IN *MYSELF*"], 60, 0.0, "", 112, 400)),
        lay("view", 7.55, 8.47, pro.doodle(pro.doodle_arrow(470, 470, 780, 300, .2), 0.0) + pro.doodle_label("this view", 820, 250, .3)),
        lay("glass", g0, o(14.62), pro.glass(glass_words, 40, "", 70)),
        lay("ornot", o(24.91), o(25.40), S.ktype([("or not.", "w", 60, 90, 170, 0.0)])),
        lay("scan", T_DZ, T_DZ + .16, '<div class="scan"></div>'),
        lay("every", o(29.80), DUR, pro.paper("EVERY SINGLE DAY", 60, 300, 0.0, 84)),
    ]


def build() -> str:
    raw_video = pro.prepare(NAME, RAW)
    sticker = pro.sticker_file(raw_video, "s001_juvon", 19.2)
    wall = pro.matte_file(raw_video, "m001_wall", 16.55, 18.35)
    brk = pro.matte_file(raw_video, "m001_break2", 20.20, 21.30)
    cams_ = cameras()
    tags = S.video_tags(VIDEO, SHOTS, EDIT)
    tags["c5"] += [pro.wall_tag("wall", ["NOBODY", "ELSE THINKS"], 128, 470, o(16.6), o(18.3), 110),
                   pro.cutout_tag("cut-wall", wall, o(16.55), o(18.35), L["c5"])]
    canvas = [house_style.hook("came from", "believing in myself", 0, 3.4), house_style.tag(DUR),
              pro.frame_break("c5", cams_["c5"], brk, o(20.20), o(21.30), L["c5"], (540, 950), 1.42)]
    return pro.page(NAME, "Came from believing in myself", EDIT, tags, cams_, overlays(sticker), canvas, TONES, SFX, RAW,
                    topbar="Everything came from believing in himself")


if __name__ == "__main__":
    pro.write(build(), EDIT, SFX)
