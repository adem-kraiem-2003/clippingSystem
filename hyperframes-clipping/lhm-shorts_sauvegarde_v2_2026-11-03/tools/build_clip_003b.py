"""Génère clips/clip_003b/index.html : autre version du clip 003, style « carnet » (papier, écriture à la main, marqueur)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VARIANT, VIDEO = "clip_003", "clip_003b", "assets/video/clip_003_source.mp4"
EDIT = S.Edit(31.948, [])
DUR = EDIT.duration
LEFT, ORIGIN, BASE = -429, (420, 240), 1.34

SHOTS = [("cam1", 0.0, DUR, LEFT)]
CAMERAS = {
    "cam1": S.Camera(
        origin=ORIGIN, left=LEFT, follow=S.face_track(CLIP, 0.0, DUR, LEFT, step=0.5),
        scale=[(0, 1.18), (1.2, BASE), *S.punch(0.89, 1.50, BASE, 0.5), *S.punch(6.51, 1.46, BASE, 0.4),
               *S.punch(10.75, 1.52, BASE, 0.4), *S.punch(14.05, 1.50, BASE, 0.4), *S.punch(19.90, 1.50, BASE, 0.5),
               *S.punch(25.93, 1.60, BASE, 0.5), *S.punch(30.77, 1.54, BASE, 0.0, 0.1, 0), (DUR, 1.60)],
        tx=[*S.shake(25.93, 14)], glitch=[(25.91, 0), (25.93, 1), (26.05, 0)]),
}
TONES = {"recording": "green", "faceless": "green", "youtube": "red", "views": "green", "money": "red",
         "business": "green", "model": "green", "damn": "red", "dove": "green", "stuck": "red", "school": "green"}

SFX = [("boom_low", 0.02, -28), ("typewriter_keys", 0.80, -30), ("ui_swipe_out", 3.30, -31), ("ui_confirm_a", 3.60, -30),
       ("notification_ding", 6.51, -28), ("hit_soft", 8.93, -27), ("typewriter_keys", 9.30, -31), ("ui_error", 10.75, -29),
       ("pop_bubble", 12.39, -30), ("ui_confirm_a", 12.80, -29), ("pop_bubble", 13.83, -30), ("ui_error", 14.05, -29),
       ("whoosh_soft", 15.30, -32), ("ui_swipe_out", 19.80, -31), ("hit_punch_medium", 20.97, -28),
       ("typewriter_keys", 23.20, -31), ("ui_select_a", 24.63, -30), ("record_scratch", 25.85, -28),
       ("hit_punch_heavy", 25.93, -26), ("pop_bubble", 27.41, -30), ("whoosh_field", 27.10, -32),
       ("rise_power_c", 29.90, -31), ("hit_punch_heavy", 30.77, -27), ("ui_error", 31.17, -29)]

CSS = r"""
#cam1 video { filter: brightness(1.45) contrast(1.1) saturate(.8) sepia(.18); }
.vignette { background: radial-gradient(ellipse at 50% 45%, transparent 50%, rgba(20,8,0,.55) 100%); }
/* sous-titres : surligneur jaune sur écriture serif */
.cap .w b { font: 700 84px "Serif"; -webkit-text-stroke: 10px #000; }
.cap .w.green i { background: #F5E27A; } .cap .w.gold i { background: #FFB86B; } .cap .w.red i { background: #FF5A4F; }
@keyframes word-on { 0% { color: #F5E27A; transform: scale(1.12); } 25%, 99.9% { color: #F5E27A; transform: scale(1); }
  100% { color: #fff; transform: scale(1); } }
#topbar { font: 700 40px "Hand"; }
#progress { background: #F5E27A; }
/* papiers collés */
.note { position: absolute; max-width: 500px; padding: 20px 30px 14px; background: #F6EBC8; color: #1b1b1b; font: 700 62px/1.05 "Hand";
  text-align: center; box-shadow: 0 16px 34px rgba(0,0,0,.5), inset 0 -10px 24px rgba(120,90,20,.12);
  transform: rotate(var(--r)); animation: note-in .34s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.note::before { content: ""; position: absolute; left: 50%; top: -20px; width: 150px; height: 40px; margin-left: -75px;
  background: rgba(255,235,170,.7); transform: rotate(-3deg); }
.note small { display: block; font: 700 30px "Hand"; color: #6b5a30; margin-bottom: 4px; }
.note.red { background: #FFD9D4; } .note.big { font-size: 88px; }
.note .ink { color: #D12B1E; }
@keyframes note-in { from { transform: translateY(-60px) rotate(calc(var(--r) - 12deg)) scale(.6); opacity: 0; }
  to { transform: rotate(var(--r)); opacity: 1; } }
.note svg.capi { width: 110px; display: block; margin: 0 auto 6px; }
.polaroid { position: absolute; padding: 16px 16px 70px; background: #fff; box-shadow: 0 20px 40px rgba(0,0,0,.55);
  transform: rotate(var(--r)); animation: note-in .34s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.polaroid .pic { width: 380px; height: 230px; background: #CC0000; display: flex; align-items: center; justify-content: center; }
.polaroid .pic svg { width: 120px; }
.polaroid b { position: absolute; left: 0; right: 0; bottom: 16px; text-align: center; white-space: nowrap; line-height: 1; font: 700 46px "Hand"; color: #1b1b1b; }
.lined { position: absolute; width: 460px; padding: 24px 34px 22px; background: #FBF6E4 repeating-linear-gradient(transparent 0 70px, #8bb7e8 70px 72px);
  box-shadow: 0 18px 40px rgba(0,0,0,.5); transform: rotate(var(--r)); animation: note-in .34s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.lined .li { position: relative; height: 72px; display: flex; align-items: center; gap: 18px; font: 700 62px "Hand"; color: #1b1b1b; }
.lined .li svg { width: 54px; height: 54px; flex: none; opacity: 0; animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--m) both; }
.lined .li.miss .lbl { position: relative; }
.lined .li.miss .strike { --d: var(--m); height: 9px; }
.twin { position: absolute; left: 500px; top: 70px; width: 540px; height: 420px; }
.twin .note { font-size: 56px; }
.twin .a { left: 0; top: 150px; --r: -5deg; } .twin .b { left: 230px; top: 10px; --r: 4deg; font-size: 84px; }
.dmn { position: absolute; left: 500px; top: 80px; width: 540px; text-align: center; white-space: nowrap; font: 700 150px/1 "Hand"; color: #E8281B;
  -webkit-text-stroke: 12px #000; paint-order: stroke fill; transform: rotate(-7deg); animation: slam .22s cubic-bezier(.2,.9,.3,1.25) var(--d) both; }
"""


def note(text: str, x: int, y: int, d: float, r: int = -3, cls: str = "", small: str = "", extra: str = "") -> str:
    head = f"<small>{small}</small>" if small else ""
    return (f'<div class="note {cls}" style="left:{x}px;top:{y}px;--r:{r}deg;--d:{d:.3f}s">{extra}{head}{text}</div>')


def overlays() -> list:
    L = S.layer
    rec = note("RECORDING CLIPS", 510, 80, 0.89, -3, small="I STARTED")
    t1 = 3.20
    school = note("HIGH SCHOOL", 540, 90, 3.33 - t1, 3, extra=S.ICONS["cap"].replace("<svg ", '<svg class="capi" ', 1))
    t2 = 6.40
    yt = (f'<div class="polaroid" style="left:560px;top:80px;--r:-4deg;--d:{6.51 - t2:.3f}s"><div class="pic">'
          f'<svg viewBox="0 0 120 90"><rect width="120" height="90" rx="22" fill="#fff"/><path d="M48 25l34 20-34 20z" fill="#CC0000"/></svg>'
          f'</div><b>posting clips</b></div>')
    t3 = 8.80
    faceless = (note("FACELESS YOUTUBE", 500, 70, 8.93 - t3, 3, "big")
                + note('<span class="ink">NOT</span> YOUR FACE', 540, 300, 10.75 - t3, -4, "red"))
    t4 = 12.30
    lined = (f'<div class="lined" style="left:540px;top:70px;--r:3deg;--d:0s">'
             f'<div class="li"><span class="lbl">Views</span><span style="--m:{12.80 - t4:.3f}s;display:contents">{S.ICONS["check"]}</span></div>'
             f'<div class="li miss"><span class="lbl">Money<i class="strike" style="--m:{14.05 - t4:.3f}s"></i></span>'
             f'<span style="--m:{14.05 - t4:.3f}s;display:contents">{S.ICONS["cross"]}</span></div></div>')
    t5 = 19.80
    twin = (f'<div class="twin">{note("what I was doing", 0, 150, 19.90 - t5, -5, "", "")}'
            f'{note("THEM", 230, 10, 20.97 - t5, 4, "red big", "HIGHER LEVEL")}</div>')
    t6 = 23.10
    biz = (note("BUSINESS MODEL", 500, 80, 23.29 - t6, -2, "big", "A")
           + S.marker_underline(530, 330, 450, 24.63 - t6, "#E8281B"))
    dmn = f'<div class="dmn" style="--d:0s">DAMN!</div>'
    t8 = 27.30
    dove = note("DOVE IN", 560, 100, 27.41 - t8, 4, "big")
    t9 = 30.60
    stuck = note('<span class="ink">STUCK</span> WITH IT', 510, 80, 30.77 - t9, -3, "big", "YOU'RE")
    return [
        L("rec", 0.0, 3.10, rec),
        L("school", t1, 6.30, school),
        L("yt", t2, 8.70, yt),
        L("faceless", t3, 12.20, faceless),
        L("lined", t4, 15.20, lined),
        L("twin", t5, 22.80, twin),
        L("biz", t6, 25.70, biz),
        L("dmn", 25.93, 27.20, dmn),
        L("dmn-red", 25.93, 26.38, '<div class="redflash"></div>'),
        L("glitch1", 25.91, 26.07, '<div class="glitch"></div>'),
        L("dove", t8, 30.50, dove),
        L("stuck", t9, DUR, stuck),
    ]


def build() -> str:
    S.prepare_project(VARIANT, source=CLIP)
    ws = S.words(CLIP, EDIT)
    topbar = '<span style="color:#F5E27A">Faceless YouTube</span><span>&rarr;</span><span style="color:#fff">business model</span>'
    return S.page("clip-003b", "clip_003b — Notebook", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(ws, DUR, [], TONES, {}), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_003b/index.html écrit,", DUR, "s,", len(SFX), "sons")
