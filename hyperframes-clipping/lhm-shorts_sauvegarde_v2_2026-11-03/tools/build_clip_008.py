"""Génère clips/clip_008/index.html : « dauphins et singes ratés, tout planifier avant », monté entièrement dans HyperFrames."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VIDEO = "clip_008", "assets/video/clip_008_source.mp4"
SOURCE_DURATION = 20.103
CUTS = [(8.05, 8.70), (12.10, 12.45), (15.62, 15.93), (18.75, 19.10)]
EDIT = S.Edit(SOURCE_DURATION, CUTS)
DUR = EDIT.duration
o = EDIT.out
LEFT, ORIGIN, BASE = -429, (420, 300), 1.16

follow = [(o(t), x) for t, x in S.face_track(CLIP, 1.2, SOURCE_DURATION, LEFT, step=0.4)
          if not any(a < t < b for a, b in CUTS)]
SHOTS = [("cam1", 0.0, SOURCE_DURATION, LEFT)]
CAMERAS = {
    "cam1": S.Camera(
        origin=ORIGIN, left=LEFT, follow=follow,
        scale=[(0, 1.10), (o(1.2), BASE), *S.punch(o(2.06), 1.34, BASE, 0.4), *S.punch(o(6.28), 1.34, BASE, 0.4),
               *S.punch(o(7.54), 1.34, BASE, 0.4), *S.punch(o(9.34), 1.42, BASE, 0.5), *S.punch(o(11.22), 1.40, BASE, 0.5),
               *S.punch(o(14.72), 1.36, BASE, 0.5), *S.punch(o(17.60), 1.34, BASE, 0.4), (o(19.36), BASE), (DUR, 1.30)],
        tx=[*S.shake(o(9.34), 16), *S.shake(o(11.22), 14)],
        glitch=[(o(9.32), 0), (o(9.34), 1), (o(9.46), 0)]),
}
HIDE = []
TONES = {"two": "gold", "things": "gold", "dolphins": "gold", "monkeys": "gold", "neither": "red", "blow": "red",
         "organize": "green", "nowhere": "red", "planned": "green", "promise": "gold", "swim": "green", "play": "green"}
CORRECT = {"shit": "SH*T"}

SFX = [("boom_low", 0.02, -26), ("ui_swipe_in", o(0.62), -31), ("hit_punch_heavy", o(2.06), -26),
       ("ui_swipe_in", o(4.88), -31), ("pop_bubble", o(6.28), -29), ("pop_bubble", o(7.54), -29), ("chime_two", o(7.56), -30),
       ("record_scratch", o(9.30), -27), ("glitch_zap", o(9.34), -29), ("ui_error", o(9.34), -28),
       ("ui_error", o(9.62), -29), ("hit_punch_medium", o(11.22), -27), ("fall_high", o(11.62), -29),
       ("whoosh_soft", o(12.52), -32), ("ui_select_a", o(12.80), -29), ("ui_tick_a", o(13.22), -30),
       ("hit_punch_heavy", o(14.72), -26), ("whoosh_field", o(15.98), -31), ("notification_ding", o(17.60), -27),
       ("ui_confirm_a", o(19.36), -28), ("chime_three", o(19.38), -29)]

CSS = r"""
.right { position: absolute; left: 560px; top: 70px; width: 490px; }
.todo .row { font-size: 62px; }
.todo .row .lbl .strike { top: 52%; }
.pic { position: absolute; top: 400px; width: 235px; height: 240px; border-radius: 20px; overflow: hidden;
  border: 5px solid #F5C451; box-shadow: 0 0 40px rgba(245,196,81,.6), 0 14px 34px rgba(0,0,0,.6);
  animation: pop .26s cubic-bezier(.34,1.56,.64,1) var(--d) both, gray .3s ease-out var(--g) forwards; }
.pic img { width: 100%; height: 100%; object-fit: cover; }
@keyframes gray { to { filter: grayscale(1) brightness(.55); border-color: #FF3B3B; box-shadow: 0 0 40px rgba(255,59,59,.5); } }
.two { position: absolute; left: 0; right: 0; top: 60px; }
.two .shutter { font-size: 170px; }
.blow { position: absolute; left: 560px; top: 90px; width: 490px; text-align: center; }
.blow .tag { font-size: 88px; white-space: nowrap; }
.nowhere { position: absolute; left: 540px; top: 100px; width: 510px; text-align: center; }
.nowhere .stamp { position: relative; display: inline-block; font-size: 84px; line-height: 1.05; text-align: center; }
.final { position: absolute; left: 40px; top: 70px; width: 720px; }
.final .kicker { left: 0; }
.final .kicker b { font-size: 96px; }
.final .ok { position: absolute; left: 600px; top: 22px; width: 110px; height: 110px; opacity: 0; animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--c2) both; }
.final .ok svg { width: 100%; height: 100%; }
"""


def overlays() -> list:
    L = S.layer
    take = f'<div class="right">{S.kicker("GOT TO", "TAKE THIS OFF", 0, o(0.62) - 0.0, S.GOLD)}</div>'
    t1 = o(1.60)
    two = f'<div class="two">{S.shutter("TWO THINGS", 0, o(2.06) - t1, S.GOLD)}</div>'
    t2 = o(6.20)
    todo = S.todo([("DOLPHINS", o(6.28) - t2, o(9.34) - t2, False), ("MONKEYS", o(7.54) - t2, o(9.62) - t2, False)], 540, 70, 510)
    pics = (f'<div class="pic" style="left:560px;--d:{o(6.28) - t2:.3f}s;--g:{o(9.34) - t2:.3f}s">'
            f'<img src="assets/img/dolphin.jpg" alt=""></div>'
            f'<div class="pic" style="left:815px;--d:{o(7.54) - t2:.3f}s;--g:{o(9.62) - t2:.3f}s">'
            f'<img src="assets/img/monkey.jpg" alt=""></div>')
    t3 = o(11.10)
    blow = f'<div class="blow"><span class="tag r" style="--d:{o(11.22) - t3:.3f}s">LOW-KEY BLOW</span></div>'
    t4 = o(12.50)
    organize = (f'<div class="right">{S.kicker("TIME TO", "ORGANIZE BETTER", 0, o(12.52) - t4, S.GREEN)}</div>'
                + S.marker_underline(560, 250, 450, o(13.22) - t4, S.GREEN))
    t5 = o(14.60)
    nowhere = f'<div class="nowhere"><span class="stamp" style="--d:{o(14.72) - t5:.3f}s">NOT GOING<br>NOWHERE</span></div>'
    t6 = o(16.60)
    planned = S.notif("&#10003;", "BEFORE", "ENTIRE PLAN", "PLANNED OUT", 80, o(17.60) - t6, S.GREEN)
    t7 = o(19.10)
    promise = S.kicker("I", "PROMISE Y'ALL", 0, o(19.36) - t7, S.GOLD)
    final = (f'<div class="final">{promise}'
             f'<span class="ok" style="--c2:{o(19.9) - t7:.3f}s">{S.ICONS["check"]}</span></div>'
             + S.confetti(26, 8, [S.GOLD, "#fff", S.GREEN], (100, 240), 800, 200))
    return [
        L("take", 0.0, o(1.5), take),
        L("two", t1, o(4.0), two),
        L("todo", t2, o(11.10), todo + pics),
        L("neither-red", o(9.34), o(9.80), '<div class="redflash"></div>'),
        L("glitch1", o(9.32), o(9.48), '<div class="glitch"></div>'),
        L("blow", t3, o(12.40), blow),
        L("organize", t4, o(14.50), organize),
        L("nowhere", t5, o(16.50), nowhere),
        L("planned", t6, o(19.00), planned),
        L("final", t7, DUR, final),
    ]


def merged_words() -> list:
    ws = S.words(CLIP, EDIT)
    out = []
    for w in ws:
        if w["text"].startswith("-") and out:
            out[-1] = {**out[-1], "text": out[-1]["text"] + w["text"], "end": w["end"]}
        else:
            out.append(w)
    return out


def build() -> str:
    S.prepare_project(CLIP)
    for name in ("dolphin", "monkey"):
        (S.OUT / "assets" / "img" / f"{name}.jpg").write_bytes((S.ROOT / "assets" / "img" / f"{name}.jpg").read_bytes())
    topbar = '<span style="color:#FF3B3B">Never did</span><span>&rarr;</span><span style="color:#2BFF6B">plan first</span>'
    corrections = {**CORRECT, "low-key": "LOW-KEY"}
    return S.page("clip-008", "clip_008 — Plan first", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(merged_words(), DUR, HIDE, TONES, corrections), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_008/index.html écrit,", DUR, "s,", len(SFX), "sons")
