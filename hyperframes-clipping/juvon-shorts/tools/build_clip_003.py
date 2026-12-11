"""Génère clips/clip_003/index.html : « YouTube sans visage, vues sans argent, modèle d'affaires », monté dans HyperFrames."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VIDEO = "clip_003", "assets/video/clip_003_source.mp4"
EDIT = S.Edit(31.948, [])
DUR = EDIT.duration
LEFT, ORIGIN, BASE = -429, (420, 240), 1.38
o = EDIT.out

SHOTS = [("cam1", 0.0, DUR, LEFT)]
CAMERAS = {
    "cam1": S.Camera(
        origin=ORIGIN, left=LEFT, follow=S.face_track(CLIP, 0.0, DUR, LEFT, step=0.5),
        scale=[(0, 1.20), (1.2, BASE), *S.punch(0.89, 1.56, BASE, 0.4), *S.punch(8.93, 1.58, BASE, 0.4),
               *S.punch(12.39, 1.54, BASE, 0.4), *S.punch(20.97, 1.56, BASE, 0.5), *S.punch(23.29, 1.56, BASE, 0.4),
               *S.punch(25.93, 1.62, BASE, 0.5), *S.punch(30.77, 1.56, BASE, 0.0, 0.1, 0), (DUR, 1.64)],
        tx=[*S.shake(25.93, 16)],
        glitch=[(25.91, 0), (25.93, 1), (26.05, 0)]),
}
HIDE = []
TONES = {"recording": "gold", "faceless": "gold", "youtube": "red", "views": "green", "money": "red",
         "business": "green", "model": "green", "damn": "red", "dove": "green", "stuck": "red", "school": "gold"}
CORRECT = {}

SFX = [("boom_low", 0.02, -27), ("pop_bubble", 0.89, -29), ("chime_two", 1.40, -30), ("ui_swipe_in", 3.33, -31),
       ("ui_confirm_a", 3.60, -29), ("notification_ding", 6.51, -27), ("ui_tick_a", 7.13, -30),
       ("hit_punch_heavy", 8.93, -26), ("ui_swipe_in", 9.47, -31), ("ui_error", 10.75, -28),
       ("pop_bubble", 12.39, -29), ("ui_confirm_a", 12.80, -28), ("pop_bubble", 13.83, -29), ("ui_error", 14.05, -28),
       ("whoosh_field", 15.30, -31), ("ui_swipe_in", 19.90, -31), ("hit_punch_medium", 20.97, -27),
       ("whoosh_soft", 22.10, -32), ("hit_punch_heavy", 23.29, -26), ("ui_select_a", 24.63, -29),
       ("record_scratch", 25.85, -27), ("glitch_zap", 25.93, -29), ("hit_punch_medium", 25.95, -27),
       ("ui_switch", 26.41, -30), ("whoosh_field", 27.10, -31), ("pop_bubble", 27.41, -29), ("rise_power_c", 29.90, -30),
       ("hit_punch_heavy", 30.77, -26), ("ui_error", 31.17, -28)]

CSS = r"""
.right { position: absolute; left: 560px; top: 70px; width: 490px; }
.right .kicker { left: 0; }
.right .kicker b { font-size: 66px; }
.tags { position: absolute; left: 550px; top: 70px; width: 500px; text-align: center; }
.tags .tag { margin: 6px 4px; font-size: 84px; white-space: nowrap; }
.tags .stamp { position: relative; display: inline-block; margin-top: 34px; font-size: 80px; white-space: nowrap; }
.cap-icon { width: 130px; margin: 0 auto 14px; animation: pop .22s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.cap-icon svg { width: 100%; }
.todo .row { font-size: 66px; }
.versus-wrap .versus { left: 560px; right: 30px; }
.finale { position: absolute; left: 560px; top: 70px; width: 490px; }
.finale .kicker { left: 0; }
.finale .kicker b { font-size: 70px; }
.damn { position: absolute; left: 0; right: 0; top: 40px; }
.damn .shutter { font-size: 190px; }
#cam1 video { filter: brightness(1.6) contrast(1.06) saturate(1.1); }
"""


def overlays() -> list:
    L = S.layer
    t0 = 0.0
    rec = f'<div class="right">{S.kicker("I STARTED", "RECORDING CLIPS", 0, 0.89 - t0, S.GREEN)}</div>'
    t1 = 3.20
    school = (f'<div class="tags"><div class="cap-icon" style="--d:{3.33 - t1:.3f}s">{S.ICONS["cap"]}</div>'
              f'<span class="tag gold" style="--d:{3.57 - t1:.3f}s">HIGH SCHOOL</span></div>')
    t2 = 6.40
    yt = S.notif("&#9654;", "YOUTUBE", "POSTING CLIPS", "PUTTING CLIPS TOGETHER", 80, 6.51 - t2, S.RED)
    t3 = 8.80
    faceless = (f'<div class="tags"><span class="tag gold" style="--d:{8.93 - t3:.3f}s">FACELESS</span><br>'
                f'<span class="tag" style="--d:{9.47 - t3:.3f}s;font-size:70px">YOUTUBE</span><br>'
                f'<span class="stamp" style="--d:{10.75 - t3:.3f}s">NOT YOUR FACE</span></div>')
    t4 = 12.30
    todo = S.todo([("VIEWS", 12.39 - t4, 12.80 - t4, True), ("MONEY", 13.83 - t4, 14.05 - t4, False)], 540, 70, 510)
    t5 = 19.80
    higher = S.versus(("ME", "DOING", S.GOLD), ("THEM", "HIGHER LEVEL", S.GREEN), 70, 19.90 - t5)
    t6 = 23.10
    biz = (f'<div class="right">{S.kicker("A", "BUSINESS MODEL", 0, 23.29 - t6, S.GREEN)}</div>'
           + S.marker_underline(560, 245, 480, 24.63 - t6, S.GREEN))
    damn = f'<div class="damn">{S.shutter("DAMN", 0, 25.93 - 25.85, S.RED)}</div>'
    t8 = 27.30
    dove = f'<div class="tags"><span class="tag g" style="--d:{27.41 - t8:.3f}s">DOVE IN</span></div>'
    t9 = 30.60
    stuck_kicker = S.kicker("YOU'RE", "STUCK WITH IT", 0, 30.77 - t9, S.RED)
    stuck = f'<div class="finale">{stuck_kicker}</div>'
    return [
        L("rec", t0, 3.10, rec),
        L("school", t1, 6.30, school),
        L("yt", t2, 8.70, yt),
        L("faceless", t3, 12.20, faceless),
        L("todo", t4, 15.20, todo),
        L("versus", t5, 22.80, f'<div class="versus-wrap">{higher}</div>'),
        L("biz", t6, 25.70, biz),
        L("damn", 25.85, 27.20, damn),
        L("damn-red", 25.93, 26.38, '<div class="redflash"></div>'),
        L("glitch1", 25.91, 26.07, '<div class="glitch"></div>'),
        L("dove", t8, 30.50, dove),
        L("stuck", t9, DUR, stuck),
    ]


def build() -> str:
    S.prepare_project(CLIP)
    ws = S.words(CLIP, EDIT)
    topbar = '<span style="color:#F5C451">Faceless YouTube</span><span>&rarr;</span><span style="color:#2BFF6B">business model</span>'
    return S.page("clip-003", "clip_003 — Faceless YouTube", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(ws, DUR, HIDE, TONES, CORRECT), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_003/index.html écrit,", DUR, "s,", len(SFX), "sons")
