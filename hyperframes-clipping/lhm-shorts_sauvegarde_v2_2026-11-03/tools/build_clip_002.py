"""Génère clips/clip_002/index.html : « piña colada, 6,5/10, sauter de la falaise », monté entièrement dans HyperFrames."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VIDEO = "clip_002", "assets/video/clip_002_source.mp4"
EDIT = S.Edit(18.477, [(2.60, 3.00), (8.40, 8.65), (14.10, 15.25)])
DUR = EDIT.duration
o = EDIT.out

SHOTS = [("cam1", 0.0, 6.0, -607), ("cam2", 6.0, 18.477, -316)]
BASE = 1.16
CAMERAS = {
    "cam1": S.Camera(origin=(420, 300), left=-607,
                     scale=[(0, 1.10), *S.punch(o(0.52), 1.32, 1.10, 0.4), *S.punch(o(3.06), 1.34, 1.10, 0.4),
                            *S.punch(o(4.40), 1.38, 1.10, 0.5), (o(6.0), 1.14)]),
    "cam2": S.Camera(origin=(420, 300), left=-316,
                     scale=[(o(6.0), BASE), *S.punch(o(6.78), 1.36, BASE, 0.5), *S.punch(o(9.64), 1.34, BASE, 0.4),
                            *S.punch(o(11.70), 1.44, BASE, 0.5), *S.punch(o(13.06), 1.32, BASE, 0.4),
                            *S.punch(o(16.48), 1.40, BASE, 0.5), (o(17.54), BASE), (DUR, 1.30)],
                     tx=S.shake(o(11.70), 14), glitch=[(o(11.68), 0), (o(11.70), 1), (o(11.82), 0)]),
}
HIDE = []
TONES = {"pina": "gold", "coladas": "gold", "smooth": "green", "best": "red", "six": "gold", "half": "gold",
         "jump": "green", "ledge": "green", "puerto": "gold", "rico": "gold", "fuck": "red", "go": "green",
         "faith": "gold", "life's": "green"}
CORRECT = {"fuck": "F***", "pina": "PIÑA"}

SFX = [("boom_low", 0.02, -27), ("pop_bubble", o(0.52), -29), ("chime_two", o(1.20), -30),
       ("ui_swipe_in", o(2.06), -31), ("hit_punch_medium", o(3.06), -27), ("ui_error", o(3.36), -29),
       ("ui_count_a", o(4.40), -30), ("ui_tick_a", o(4.90), -30), ("chime_three", o(5.52), -28),
       ("whoosh_field", o(6.70), -31), ("hit_punch_heavy", o(6.78), -26), ("fall_high", o(7.54), -29),
       ("ui_swipe_in", o(9.64), -31), ("pop_bubble", o(10.18), -29), ("record_scratch", o(11.62), -27),
       ("glitch_zap", o(11.70), -29), ("hit_punch_medium", o(11.72), -27), ("whoosh_soft", o(12.32), -32),
       ("ui_confirm_a", o(13.06), -28), ("rise_power_c", o(15.40), -30), ("hit_punch_heavy", o(16.48), -26),
       ("notification_ding", o(16.50), -29), ("ui_switch", o(17.54), -30), ("chime_two", o(18.10), -29)]

CSS = r"""
.right { position: absolute; left: 560px; top: 70px; width: 490px; }
.right .kicker { left: 0; }
.right .kicker b { font-size: 70px; }
.tags { position: absolute; left: 560px; top: 70px; width: 490px; text-align: center; }
.tags .tag { margin: 6px 4px; font-size: 96px; }
.tags .stamp { position: relative; display: inline-block; margin-top: 30px; font-size: 84px; white-space: nowrap; }
.photo { position: absolute; left: 560px; width: 480px; border-radius: 24px; overflow: hidden;
  border: 6px solid #F5C451; box-shadow: 0 0 50px rgba(245,196,81,.6), 0 18px 44px rgba(0,0,0,.6); background: #000;
  animation: pop .26s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.photo img { width: 100%; height: 100%; object-fit: cover; display: block; }
.score { position: absolute; left: 0; top: 0; }
.fi { position: absolute; left: 560px; top: 90px; width: 490px; text-align: center; }
.fi .stamp { position: relative; display: inline-block; font-size: 120px; }
.finale { position: absolute; left: 560px; top: 70px; width: 490px; }
.finale .kicker { left: 0; }
.finale .kicker b { font-size: 70px; }
.faith { position: absolute; left: 0; right: 0; top: 40px; }
.faith .shutter { font-size: 190px; }
"""


def photo(name: str, top: int, height: int, d: float, position: str = "50% 50%") -> str:
    return (f'<div class="photo" style="top:{top}px;height:{height}px;--d:{d:.3f}s">'
            f'<img src="assets/img/{name}" alt="" style="object-position:{position}"></div>')


def overlays() -> list:
    L = S.layer
    t0 = 0.0
    order = (f'<div class="right">{S.kicker("IF THEY GOT", "PIÑA COLADAS", 0, o(0.52) - t0, S.GREEN)}</div>'
             + photo("pina_colada.jpg", 280, 300, o(0.80) - t0, "30% 50%"))
    t1 = o(2.00)
    smooth = (f'<div class="tags"><span class="tag g" style="--d:{o(2.06) - t1:.3f}s">SMOOTH</span><br>'
              f'<span class="stamp" style="--d:{o(3.06) - t1:.3f}s">NOT THE BEST</span></div>')
    t2 = o(4.30)
    score = S.gauge(6.5, 10, "SIX AND A HALF", 580, 80, 450, o(4.40) - t2, S.GOLD)
    t3 = o(6.60)
    jump = (f'<div class="right">{S.kicker("SOMETIMES YOU GOTTA", "JUMP OFF THE LEDGE", 0, o(6.78) - t3, S.GREEN)}</div>'
            + S.marker_underline(560, 250, 480, o(7.54) - t3, S.GREEN)
            + photo("cliff_jump.jpg", 300, 300, o(7.30) - t3))
    t4 = o(9.55)
    lost = (f'<div class="tags"><span class="tag gold" style="--d:{o(9.64) - t4:.3f}s;font-size:76px">PUERTO RICO</span></div>'
            + photo("puerto_rico.jpg", 150, 230, o(9.80) - t4)
            + S.bubble("DON'T KNOW WHERE I'M AT", 570, 400, 470, 260, o(10.18) - t4, "left", 52))
    t5 = o(11.60)
    fi = f'<div class="fi"><span class="stamp" style="--d:{o(11.70) - t5:.3f}s">F*** IT</span></div>'
    t6 = o(12.20)
    go = f'<div class="right">{S.kicker("GET UP", "AND GO", 0, o(12.32) - t6, S.GREEN)}</div>'
    t7 = o(16.40)
    faith = f'<div class="faith">{S.shutter("FAITH", 0, o(16.48) - t7, S.GOLD)}</div>'
    t8 = o(17.40)
    life_kicker = S.kicker("LIFE'S GONNA", "TAKE YOU", 0, o(17.54) - t8, S.GOLD)
    life = f'<div class="finale">{life_kicker}</div>'
    return [
        L("order", t0, o(2.00), order),
        L("smooth", t1, o(4.30), smooth),
        L("score", t2, o(6.60), score),
        L("jump", t3, o(9.40), jump),
        L("lost", t4, o(11.50), lost),
        L("fi", t5, o(12.20), fi),
        L("fi-red", o(11.70), o(12.15), '<div class="redflash"></div>'),
        L("glitch1", o(11.68), o(11.84), '<div class="glitch"></div>'),
        L("go", t6, o(14.10), go),
        L("faith", t7, o(17.40), faith),
        L("life", t8, DUR, life),
    ]


def build() -> str:
    S.prepare_project(CLIP)
    for name in ("pina_colada", "cliff_jump", "puerto_rico"):
        (S.OUT / "assets" / "img" / f"{name}.jpg").write_bytes((S.ROOT / "assets" / "img" / f"{name}.jpg").read_bytes())
    ws = S.words(CLIP, EDIT)
    topbar = '<span style="color:#F5C451">Six and a half</span><span>&rarr;</span><span style="color:#2BFF6B">jump anyway</span>'
    return S.page("clip-002", "clip_002 — Jump anyway", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(ws, DUR, HIDE, TONES, CORRECT), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_002/index.html écrit,", DUR, "s,", len(SFX), "sons")
