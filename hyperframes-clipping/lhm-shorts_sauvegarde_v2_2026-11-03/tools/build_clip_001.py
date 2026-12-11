"""Génère clips/clip_001/index.html : « raté la sortie, +7 minutes, Porto Rico », monté entièrement dans HyperFrames."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VIDEO = "clip_001", "assets/video/clip_001_source.mp4"
EDIT = S.Edit(21.563, [(4.40, 5.95), (7.30, 7.62)])
DUR = EDIT.duration
o = EDIT.out

SHOTS = [("cam1", 0.0, 4.6, -450), ("cam2", 4.6, 9.2, -550), ("cam3", 9.2, 13.6, -429), ("cam4", 13.6, 16.4, -510),
         ("cam5", 16.4, 17.0, -510), ("cam6", 17.0, 18.2, -858), ("cam7", 18.2, 21.563, -429)]
CAMERAS = {
    "cam1": S.Camera(origin=(420, 300), left=-450,
                     scale=[(0, 1.14), *S.punch(o(0.59), 1.34, 1.14, 0.4), *S.punch(o(2.73), 1.36, 1.14, 0.4), (o(4.4), 1.20)]),
    "cam2": S.Camera(origin=(430, 320), left=-550,
                     scale=[(o(6.07), 1.14), *S.punch(o(6.07), 1.46, 1.14, 0.45), *S.punch(o(6.87), 1.40, 1.14, 0.25),
                            (o(7.83), 1.16), *S.punch(o(7.83), 1.36, 1.16, 0.45), (o(9.2), 1.20)],
                     tx=S.shake(o(6.07), 16), glitch=[(o(6.05), 0), (o(6.07), 1), (o(6.20), 0)]),
    "cam3": S.Camera(origin=(540, 450), left=-429,
                     scale=[(o(9.2), 1.08), *S.punch(o(10.15), 1.30, 1.08, 0.4), *S.punch(o(11.19), 1.32, 1.08, 0.5),
                            *S.punch(o(12.49), 1.30, 1.08, 0.5), (o(13.6), 1.12)]),
    "cam4": S.Camera(origin=(430, 320), left=-510,
                     scale=[(o(13.6), 1.14), (o(15.13), 1.20), *S.punch(o(16.23), 1.38, 1.20, 0.4), (o(16.4), 1.30)]),
    "cam5": S.Camera(origin=(430, 320), left=-510, scale=[(o(16.4), 1.30), (o(17.0), 1.22)]),
    "cam6": S.Camera(origin=(430, 320), left=-858, scale=[(o(17.0), 1.12), *S.punch(o(17.31), 1.36, 1.12, 0.5), (o(18.2), 1.18)]),
    "cam7": S.Camera(origin=(540, 450), left=-429,
                     scale=[(o(18.2), 1.04), (o(19.73), 1.14), *S.punch(o(20.57), 1.30, 1.14, 0.0, 0.1, 0), (DUR, 1.30)]),
}
HIDE = []
TONES = {"best": "green", "f1": "gold", "fuck": "red", "missed": "red", "exit": "red", "30": "gold", "seven": "red",
         "37": "red", "puerto": "gold", "rico": "gold", "miami": "green", "exits": "red", "agree": "red",
         "moving": "green", "here": "green"}
CORRECT = {"fuck": "F***", "fucking": "F***ING"}

SFX = [("boom_low", 0.02, -26), ("hit_punch_heavy", o(0.59), -26), ("ui_swipe_in", o(2.73), -31), ("chime_two", o(3.95), -30),
       ("record_scratch", o(6.05), -27), ("glitch_zap", o(6.07), -29), ("hit_punch_medium", o(6.09), -27),
       ("hit_punch_medium", o(6.87), -28), ("notification_ding", o(7.83), -27), ("ui_error", o(8.19), -29),
       ("ui_count_a", o(9.29), -30), ("hit_punch_heavy", o(10.15), -26), ("ui_swipe_in", o(10.95), -31),
       ("ui_tick_a", o(11.19), -30), ("ui_tick_a", o(11.40), -30), ("ui_tick_a", o(11.60), -30),
       ("hit_punch_medium", o(12.49), -27), ("whoosh_field", o(13.70), -31), ("pop_bubble", o(13.87), -29),
       ("pop_bubble", o(15.13), -29), ("hit_punch_heavy", o(16.23), -26), ("ui_error", o(17.31), -28),
       ("whoosh_soft", o(18.30), -32), ("ui_switch", o(19.73), -30), ("ui_confirm_a", o(20.57), -28)]

CSS = r"""
.right { position: absolute; left: 570px; top: 60px; width: 480px; }
.tags { position: absolute; left: 560px; top: 70px; width: 490px; text-align: center; }
.tags .tag { margin: 6px 4px; font-size: 96px; }
.photo { position: absolute; left: 560px; top: 330px; width: 480px; height: 310px; border-radius: 24px; overflow: visible;
  border: 6px solid #F5C451; box-shadow: 0 0 50px rgba(245,196,81,.6), 0 18px 44px rgba(0,0,0,.6); background: #000;
  animation: pop .26s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.photo img { width: 100%; height: 100%; object-fit: cover; border-radius: 18px; display: block; }
.photo .tag { position: absolute; left: -26px; top: -34px; font-size: 96px; transform: rotate(-4deg); }
.etabox { position: absolute; left: 540px; top: 70px; width: 510px; padding: 20px 20px 24px; text-align: center; }
.etabox small { display: block; font: 700 30px "UI"; letter-spacing: .14em; margin-bottom: 14px; color: rgba(255,255,255,.8); }
.etabox .flap { position: relative; justify-content: center; }
.etabox .tag { margin-top: 20px; font-size: 62px; }
.plus7 { position: absolute; left: 640px; top: 470px; width: 400px; text-align: center; }
.plus7 .tag { font-size: 110px; }
.pr { position: absolute; left: 560px; top: 70px; width: 490px; }
.pr .kicker { left: 0; }
.pr .exits { position: absolute; left: 0; top: 260px; width: 490px; }
.pr .exits .tag { font-size: 96px; }
.no .stamp { position: relative; display: inline-block; font-size: 90px; white-space: nowrap; }
.nobox { position: absolute; left: 560px; top: 100px; width: 490px; text-align: center; }
.nobox svg { width: 120px; height: 120px; display: block; margin: 0 auto 10px; animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.nobox .stamp { position: relative; display: inline-block; font-size: 88px; white-space: nowrap; }
.finale { position: absolute; left: 40px; top: 70px; width: 700px; }
.finale .kicker { left: 0; }
.finale .kicker b { font-size: 92px; }
.finale .ok { position: absolute; left: 640px; top: 20px; width: 110px; height: 110px; animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--c2) both; }
.finale .ok svg { width: 100%; height: 100%; }
"""


def overlays() -> list:
    L = S.layer
    t0 = 0.0
    best = (S.shutter("BEST DRIVER", 70, o(0.59) - t0, S.GREEN)
            + f'<div class="photo" style="--d:{o(2.73) - t0:.3f}s"><img src="assets/img/f1_zandvoort.jpg" alt="">'
              f'<span class="tag gold" style="--d:{o(2.73) - t0 + .12:.3f}s">F1</span></div>')
    t1 = o(6.0)
    ohno = f'<div class="redflash"></div>'
    t2 = o(7.70)
    missed = S.notif("!", "NAVIGATION", "MISSED THE EXIT", "BRUH", 70, o(7.83) - t2, S.RED)
    t3 = o(9.20)
    eta = (f'<div class="etabox glass"><small>OH MY GOD</small>'
           + S.flap("30", "37", 90, 70, o(11.19) - t3, 150, S.CREAM, 0.7)
           + f'<span class="tag r" style="--d:{o(12.49) - t3:.3f}s">MINUTES AWAY</span></div>')
    plus = f'<div class="plus7"><span class="tag r" style="--d:{o(10.95) - t3:.3f}s">+7 MINUTES</span></div>'
    t4 = o(13.70)
    pr = (f'<div class="pr">{S.kicker("PUERTO RICO", "THE EXITS", 0, o(13.87) - t4, S.GOLD)}'
          f'<div class="exits"><span class="tag g" style="--d:{o(15.13) - t4:.3f}s">MIAMI</span></div></div>'
          + S.marker_underline(590, 455, 300, o(15.40) - t4, S.GREEN))
    t5 = o(17.0)
    nope = (f'<div class="nobox"><span style="--d:{o(17.13) - t5:.3f}s">{S.ICONS["cross"]}</span>'
            f'<span class="stamp" style="--d:{o(17.31) - t5:.3f}s">DON\'T AGREE</span></div>')
    t6 = o(18.60)
    finale = (f'<div class="finale">{S.kicker("NAH", "MOVING OUT HERE", 0, o(19.73) - t6, S.GREEN)}'
              f'<span class="ok" style="--c2:{o(20.57) - t6:.3f}s">{S.ICONS["check"]}</span></div>'
              + S.confetti(26, 5, [S.GREEN, "#fff", S.GOLD], (100, 240), 800, 200))
    return [
        L("best", t0, o(4.40), best),
        L("ohno-red", o(6.07), o(6.52), ohno),
        L("glitch1", o(6.05), o(6.21), '<div class="glitch"></div>'),
        L("missed", t2, o(9.00), missed),
        L("eta", t3, o(13.60), eta),
        L("plus7", t3, o(12.40), plus),
        L("pr", t4, o(17.00), pr),
        L("nope", t5, o(18.15), nope),
        L("finale", t6, DUR, finale),
    ]


def build() -> str:
    S.prepare_project(CLIP)
    (S.OUT / "assets" / "img" / "f1_zandvoort.jpg").write_bytes((S.ROOT / "assets" / "img" / "f1_zandvoort.jpg").read_bytes())
    ws = S.words(CLIP, EDIT)
    topbar = ('<span style="color:#2BFF6B">Best driver</span><span>vs</span><span style="color:#FF3B3B">the exit</span>')
    return S.page("clip-001", "clip_001 — Missed the exit", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(ws, DUR, HIDE, TONES, CORRECT), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_001/index.html écrit,", DUR, "s,", len(SFX), "sons")
