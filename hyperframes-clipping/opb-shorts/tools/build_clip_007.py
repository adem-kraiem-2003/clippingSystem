"""Génère clips/clip_007/index.html : « pire chocolat chaud, meilleur pain perdu », monté entièrement dans HyperFrames."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VIDEO = "clip_007", "assets/video/clip_007_source.mp4"
EDIT = S.Edit(18.560, [(4.96, 5.64)])
DUR = EDIT.duration
o = EDIT.out

# (enveloppe, début source, fin source, décalage) : un cadrage par plan, visage vers x = 420 dans la bande
SHOTS = [("cam1", 0.0, 6.8, -504), ("cam2", 6.8, 8.0, -516), ("cam3", 8.0, 9.8, -36), ("cam4", 9.8, 11.0, -357),
         ("cam5", 11.0, 11.6, -429), ("cam6", 11.6, 17.2, -322), ("cam7", 17.2, 18.56, -658)]
CAMERAS = {
    "cam1": S.Camera(origin=(300, 300), left=-504,
                     scale=[(0, 1.22), *S.punch(o(0.62), 1.46, 1.22, 0.30), *S.punch(o(3.02), 1.50, 1.22, 0.35),
                            *S.punch(o(4.38), 1.40, 1.22, 0.25), (o(5.64) - 0.01, 1.22), (o(5.64), 1.36), (o(6.8), 1.40)],
                     tx=S.shake(o(3.02), 16), glitch=[(o(3.00), 0), (o(3.02), 1), (o(3.14), 0)]),
    "cam2": S.Camera(origin=(300, 360), left=-516, scale=[(o(6.8), 1.15), (o(8.0), 1.24)]),
    "cam3": S.Camera(origin=(420, 480), left=-36, scale=[(o(8.0), 1.12), *S.punch(o(8.34), 1.30, 1.12, 0.5), (o(9.8), 1.18)]),
    "cam4": S.Camera(origin=(450, 450), left=-357, scale=[(o(9.8), 1.18), *S.punch(o(10.54), 1.36, 1.18, 0.3)]),
    "cam5": S.Camera(origin=(540, 450), left=-429, scale=[(o(11.0), 1.10), (o(11.6), 1.16)]),
    "cam6": S.Camera(origin=(420, 340), left=-322,
                     scale=[(o(11.6), 1.18), *S.punch(o(11.82), 1.46, 1.18, 0.30), (o(12.6), 1.20), (o(15.3), 1.32),
                            *S.punch(o(15.54), 1.48, 1.32, 0.45), (o(17.2), 1.34)],
                     tx=S.shake(o(11.82), 14), glitch=[(o(11.80), 0), (o(11.82), 1), (o(11.94), 0)]),
    "cam7": S.Camera(origin=(345, 340), left=-658, scale=[(o(17.2), 1.18), *S.punch(o(17.40), 1.36, 1.18, 0.4), (DUR, 1.26)]),
}
HIDE = []
TONES = {"worst": "red", "bad": "red", "undrinkable": "red", "10": "gold", "right": "red", "looked": "gold",
         "taste": "gold", "best": "green", "toasters": "green", "tap": "green"}
CORRECT = {"fucking": "F***ING", "shit": "SH*T", "toasters": "TOAST STICKS"}

SFX = [("boom_low", 0.02, -24), ("whoosh_soft", 0.50, -31), ("hit_punch_heavy", 0.62, -25), ("ui_swipe_in", 0.98, -31),
       ("glitch_zap", o(3.00), -29), ("hit_punch_medium", o(3.02), -27), ("crunch_hit", o(4.38), -27),
       ("transition_swoosh", o(4.94), -30), ("ui_error", o(6.14), -28), ("whoosh_field", o(6.78), -31),
       ("ui_count_a", o(8.34), -30), ("pop_bubble", o(8.96), -29), ("chime_three", o(8.98), -28),
       ("ui_swipe_in", o(10.32), -31), ("ui_switch", o(10.54), -30), ("record_scratch", o(11.18), -27),
       ("glitch_zap", o(11.80), -29), ("hit_punch_medium", o(11.82), -27), ("pop_bubble", o(13.38), -30),
       ("whoosh_soft", o(13.52), -32), ("ui_tick_a", o(14.46), -30), ("whoosh_field", o(15.40), -31),
       ("hit_punch_heavy", o(15.54), -26), ("notification_ding", o(15.72), -29), ("ui_confirm_a", o(17.40), -29),
       ("chime_two", o(18.02), -28)]

CSS = r"""
.right { position: absolute; left: 590px; top: 60px; width: 470px; }
.right .kicker { left: 0; }
.low { position: absolute; left: 0; right: 0; top: 560px; text-align: center; }
.photo { position: absolute; left: 600px; top: 60px; width: 440px; height: 300px; border-radius: 26px; overflow: hidden;
  border: 6px solid #F5C451; box-shadow: 0 0 60px rgba(245,196,81,.7), 0 20px 50px rgba(0,0,0,.6);
  animation: pop .26s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.photo img { width: 100%; height: 100%; object-fit: cover; }
.rate { position: absolute; left: 600px; top: 390px; width: 440px; padding: 18px 0 10px; text-align: center;
  animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.rate .roll, .rate .of { --lh: 150px; color: #F5C451; -webkit-text-stroke: 10px #000; paint-order: stroke fill; vertical-align: top; }
.rate .of { display: inline-block; font: 400 150px/150px "Impact"; }
.no { position: absolute; left: 600px; top: 90px; width: 440px; text-align: center; }
.no .tag { position: relative; font-size: 70px; white-space: nowrap; }
.hookk { top: 360px; }
.versus .side b { font-size: 100px; }
.versus .side small { font-size: 34px; }
#cam3 video, #cam4 video, #cam5 video, #cam6 video { filter: brightness(1.38) contrast(1.06); }
.no .x { position: absolute; left: 175px; top: -80px; width: 90px; height: 90px; animation: pop .18s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.no .x svg { width: 100%; height: 100%; }
.no .stamp { position: relative; display: inline-block; margin-top: 70px; font-size: 104px; white-space: nowrap; }
.low .tag { font-size: 120px; }
.low .stamp { position: relative; display: inline-block; font-size: 150px; }
.tapin { position: absolute; left: 610px; top: 110px; width: 440px; text-align: center; }
.tapin .tag { font-size: 120px; }
.tapin svg { width: 96px; height: 96px; display: block; margin: 20px auto 0; animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
"""


def overlays() -> list:
    L = S.layer
    t0 = 0.0
    hook = (S.shutter("WORST", 590, o(0.62) - t0, S.RED)
            + f'<div class="right hookk">{S.kicker("THE REVIEW", "HOT CHOCOLATE", 0, o(0.98) - t0, S.RED)}</div>')
    t1 = o(4.20)
    bad = f'<div class="low"><span class="stamp" style="--d:{o(4.38) - t1:.3f}s">BAD</span></div>'
    t2 = o(5.64)
    undrinkable = (f'<div class="low"><span class="tag r" style="--d:{o(6.14) - t2:.3f}s">UNDRINKABLE</span></div>')
    t3 = o(8.20)
    rated = (f'<div class="photo" style="--d:{o(8.96) - t3:.3f}s"><img src="assets/img/french_toast.jpg" alt=""></div>'
             f'<div class="rate glass" style="--d:{o(8.34) - t3:.3f}s"><span style="--n:10;--go:{o(8.34) - t3 + .05:.3f}s">'
             f'{S.roll(10)}</span><span class="of">/10</span></div>'
             + S.confetti(26, 7, [S.GOLD, "#fff", S.GREEN], (100, 240), 820, 210))
    t4 = o(9.80)
    dislike = (f'<div class="no"><span class="x" style="--d:{o(9.94) - t4:.3f}s">{S.ICONS["cross"]}</span>'
               f'<span class="tag" style="--d:{o(10.32) - t4:.3f}s">FRENCH TOAST'
               f'<i class="strike" style="--d:{o(10.54) - t4:.3f}s"></i></span><br>'
               f'<span class="stamp" style="--d:{o(11.18) - t4:.3f}s">NOT RIGHT</span></div>')
    t5 = o(13.30)
    looked = (f'<div class="photo" style="--d:{o(13.38) - t5:.3f}s"><img src="assets/img/french_toast.jpg" alt=""></div>'
              + S.marker_circle(840, 215, 540, 400, o(13.52) - t5)
              + S.ticker(["LOOKED", "TASTE"], 640, 410, o(14.46) - t5, 120, S.GOLD))
    t6 = o(15.34)
    verdict = (S.versus(("WORST", "HOT CHOCOLATE", S.RED), ("BEST", "FRENCH TOAST STICKS", S.GREEN), 560, o(15.54) - t6)
               + S.confetti(24, 11, [S.GREEN, "#fff"], (90, 230), 800, 640))
    t7 = o(17.24)
    tapin = (f'<div class="tapin"><span class="tag g" style="--d:{o(17.40) - t7:.3f}s">TAP IN</span>'
             f'<span style="--d:{o(18.02) - t7:.3f}s">{S.ICONS["check"]}</span></div>')
    return [
        L("hook", t0, o(3.40), hook),
        L("life-red", o(3.02), o(3.48), '<div class="redflash"></div>'),
        L("glitch1", o(3.00), o(3.16), '<div class="glitch"></div>'),
        L("bad", t1, o(4.96), bad),
        L("undrinkable", t2, o(6.78), undrinkable),
        L("rated", t3, t4, rated),
        L("dislike", t4, o(11.70), dislike),
        L("glitch2", o(11.80), o(11.96), '<div class="glitch"></div>'),
        L("looked", t5, o(15.30), looked),
        L("verdict", t6, t7, verdict),
        L("tapin", t7, DUR, tapin),
    ]


def build() -> str:
    S.prepare_project(CLIP)
    (S.OUT / "assets" / "img" / "french_toast.jpg").write_bytes((S.ROOT / "assets" / "img" / "french_toast.jpg").read_bytes())
    ws = S.words(CLIP, EDIT)
    topbar = '<span style="color:#FF3B3B">Worst drink</span><span>vs</span><span style="color:#2BFF6B">best breakfast</span>'
    return S.page("clip-007", "clip_007 — Worst vs best", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(ws, DUR, HIDE, TONES, CORRECT), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_007/index.html écrit,", DUR, "s,", len(SFX), "sons")
