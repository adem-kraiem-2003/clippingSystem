"""pro_004 : « Financial freedom for my son's son » (Cancún 11:50-12:11), montage pro."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import house_style  # noqa: E402
import pro  # noqa: E402
import soft  # noqa: E402

RAW, NAME = "clip_004", "pro_004"
VIDEO = f"assets/video/{NAME}_source.mp4"
EDIT = S.Edit(23.8155, [(0.0, 2.22), (23.32, 23.8155)])     # commence sur « Literally », finit sur « generations »
DUR = EDIT.duration
o = EDIT.out
FACE_X = 700
L = {"c1": soft.left_for(.51, FACE_X), "c2": soft.left_for(.36), "c3": soft.left_for(.37), "c4": soft.left_for(.5),
     "c5": soft.left_for(.45)}
SHOTS = [("c1", 2.22, 13.2215, L["c1"]), ("c2", 13.2215, 14.8899, L["c2"]), ("c3", 14.8899, 17.4341, L["c3"]),
         ("c4", 17.4341, 20.3954, L["c4"]), ("c5", 20.3954, 23.8155, L["c5"])]
T_ZT = o(13.2215)


def track(cam: str, a: float, b: float) -> list:
    return [(o(t), x) for t, x in S.face_track(RAW, a, b, L[cam])]


def cameras() -> dict:
    out_s, out_b = pro.zoom_through_out(T_ZT, 1.46)
    in_s, in_b = pro.zoom_through_in(T_ZT, 1.12)
    return {
        "c1": S.Camera(origin=(FACE_X, 300), left=L["c1"], follow=track("c1", 2.22, 13.2215), blur=out_b,
                       scale=[(0, 1.40), *S.punch(o(2.66), 1.5, 1.40, 1.2, back=.3), *S.punch(o(5.24), 1.5, 1.40, 1.4, back=.3),
                              *S.punch(o(7.36), 1.52, 1.42, 2.4, back=.3), (o(12.9), 1.46), *out_s]),
        "c2": S.Camera(origin=(540, 350), left=L["c2"], follow=track("c2", 13.2215, 14.8899), scale=[*in_s, (o(14.8899), 1.16)], blur=in_b),
        "c3": S.Camera(origin=(540, 380), left=L["c3"], follow=track("c3", 14.8899, 17.4341), scale=[(o(14.8899), 1.10), (o(17.4341), 1.16)]),
        "c4": S.Camera(origin=(540, 400), left=L["c4"], scale=[(o(17.4341), 1.0), (o(20.3954), 1.05)]),
        "c5": S.Camera(origin=(540, 400), left=L["c5"], scale=[*pro.pull_back(o(20.3954), o(21.6), 1.45, 1.08), (DUR, 1.12)]),
    }


TONES = {"90": "gold", "monk": "green", "achieved": "green", "financial": "gold", "freedom": "gold", "son's": "gold", "generations": "green", "cut": "red"}
SFX = [("hit_soft", o(2.66), -30), ("hit_soft", o(5.24), -30), ("whoosh_soft", o(7.28), -30), ("hit_punch_medium", o(7.36), -29),
       ("whoosh_soft", o(10.36), -31), ("tink_glass", o(10.78), -30), ("swell_reverse", T_ZT - .3, -31), ("hit_soft", T_ZT, -28),
       ("ui_swipe_in", o(15.88), -31), ("ui_confirm_a", o(16.64), -30), ("whoosh_field", o(17.42), -30),
       ("rise_phaser", o(20.40), -32), ("transition_swoosh", o(22.20), -30), ("chime_two", o(22.70), -28)]


def overlays() -> list:
    lay = S.layer
    k0 = o(7.28)
    g0 = o(10.36)
    d0 = o(15.60)
    h0 = o(17.42)
    p0 = o(22.20)
    return [
        lay("ninety", k0, o(10.20), S.ktype([("for", "w", 48, 70, 104, 0.0), ("90 days", "R", 40, 160, 140, o(7.36) - k0),
                                            ("go as hard", "w", 48, 370, 92, o(8.36) - k0), ("as you can", "w", 48, 460, 92, o(8.72) - k0)])),
        lay("monk", g0, o(13.10), pro.glass([("I", 0.0, False), ("go", o(10.42) - g0, False), ("in", o(10.58) - g0, False),
                                              ("monk", o(10.78) - g0, True), ("mode", o(10.98) - g0, True)], 40, "", 84)),
        lay("burst", T_ZT - .05, T_ZT + .2, '<div class="burst"></div>'),
        lay("forme", d0, o(17.40), pro.doodle_label("for me", 300, 150, o(15.88) - d0, "#fff", 104)
            + pro.doodle("M 140 210 L 470 100", o(16.10) - d0, "#FF3B3B", .3)
            + pro.doodle("M 120 330 L 170 390 L 280 260", o(16.64) - d0, "#2BFF6B", .3)
            + pro.doodle_label("already achieved", 400, 470, o(16.80) - d0, "#fff", 76)),
        lay("son", h0, o(20.30), pro.headline(["FINANCIAL FREEDOM", "FOR MY *SON'S SON*"], 50, 0.0, "", 84)),
        lay("gen", p0, DUR, pro.paper("FOR GENERATIONS", 60, 270, 0.0, 58)),
    ]


def build() -> str:
    pro.prepare(NAME, RAW)
    cams_ = cameras()
    tags = S.video_tags(VIDEO, SHOTS, EDIT)
    canvas = [house_style.hook("financial freedom", "for my son's son", 0, 3.2), house_style.tag(DUR)]
    return pro.page(NAME, "For my son's son", EDIT, tags, cams_, overlays(), canvas, TONES, SFX, RAW,
                    topbar="What drives him: his family")


if __name__ == "__main__":
    pro.write(build(), EDIT, SFX)
