"""Génère clip_005.html : « At 16 he had two dreams », monté entièrement dans HyperFrames."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VIDEO = "clip_005", "assets/video/clip_005_source.mp4"
EDIT = S.Edit(33.283, [(23.52, 25.56)])          # retire « so I say that to say »
DUR = EDIT.duration
o = EDIT.out
CUT = o(23.52)
SOFA_LEFT, FACE = -260, (430, 300)

SHOTS = [("cam1", 0.0, 5.2, -429), ("cam2", 5.2, 33.283, SOFA_LEFT)]
CAMERAS = {
    "cam1": S.Camera(origin=(540, 180), left=-429, follow=[(t, x) for t, x in S.face_track(CLIP, 0.0, 5.2, -429)],
                     scale=[(0, 1.04), (3.6, 1.10), (5.2, 1.12)]),
    "cam2": S.Camera(origin=FACE, left=SOFA_LEFT,
                     scale=[(5.2, 1.0), *S.punch(5.58, 1.08, 1.0), (6.3, 1.08), (12.3, 1.04),
                            *S.punch(14.32, 1.10, 1.04), *S.punch(14.68, 1.15, 1.10), *S.punch(14.92, 1.20, 1.15),
                            (15.6, 1.20), (16.4, 1.04), *S.punch(17.66, 1.09, 1.04), (18.9, 1.09),
                            *S.punch(19.12, 1.14, 1.09), (20.4, 1.14), (21.0, 1.04), (21.70, 1.10),
                            (CUT - 0.18, 1.10), (CUT - 0.001, 1.55), (CUT, 1.42), (CUT + 0.22, 1.0),
                            (o(30.70), 1.07), *S.punch(o(30.72), 1.16, 1.07), (DUR, 1.18)],
                     blur=[(CUT - 0.18, 0), (CUT - 0.001, 22), (CUT, 20), (CUT + 0.22, 0)],
                     tx=[*S.shake(o(29.62), 14)]),
}
HIDE = [(3.70, 5.06), (5.06, 6.30), (21.70, CUT)]
TONES = {"forget": "red", "every": "green", "single": "green", "day": "green", "dropping": "red", "millionaire": "gold",
         "21": "gold", "21.": "gold", "wouldn't": "red", "nba": "green"}
CORRECT = {"nba": "NBA"}

SFX = [("whoosh_field", 3.66, -30), ("hit_punch_medium", 4.08, -26), ("tink_glass", 4.78, -30),
       ("whoosh_soft", 5.10, -30), ("boom_low", 5.56, -25),
       ("ui_swipe_in", 6.54, -31), ("pop_bubble", 7.32, -29), ("ui_swipe_in", 8.84, -31), ("cash_register", 10.42, -27),
       ("click_tick", 14.32, -28), ("click_tick", 14.68, -28), ("click_tick", 14.92, -27), ("tink_glass", 16.08, -29),
       ("ui_swipe_in", 17.40, -31), ("record_scratch", 18.28, -28), ("hit_punch_medium", 19.10, -27),
       ("boom_low", 21.72, -25), ("cash_register", 21.80, -28), ("chime_two", 22.56, -27),
       ("whoosh_reverse", CUT - 0.30, -29), ("whoosh_field", CUT - 0.02, -30),
       ("ui_swipe_in", o(25.90), -31), ("tink_glass", o(28.84), -29), ("tink_glass", o(30.34), -29),
       ("fall_high", o(31.66), -29), ("chime_two", o(32.76), -27), ("hit_punch_heavy", o(32.76), -27)]

CSS = r"""
.editorial { position: absolute; left: 60px; right: 60px; top: 560px; text-align: left; }
.editorial span { display: inline-block; animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--d) both; margin-right: 18px; }
.editorial .s { font: 700 70px "UI"; }
.editorial .big { font: 700 italic 230px/0.95 "Serif"; color: #F5C451; text-shadow: 0 10px 30px rgba(0,0,0,.6); }
.editorial .b { font: 900 74px "Black"; -webkit-text-stroke: 9px #000; paint-order: stroke fill; }
.sixteen { position: absolute; left: 540px; top: 230px; width: 500px; text-align: center; }
.sixteen .k { display: block; font: 900 66px "Black"; -webkit-text-stroke: 9px #000; paint-order: stroke fill;
  animation: fade-in .2s ease-out .02s both; }
.sixteen .n { display: block; font: 700 italic 400px/0.9 "Serif"; -webkit-text-stroke: 6px rgba(0,0,0,.55); paint-order: stroke fill; color: #F5C451; text-shadow: 0 14px 40px rgba(0,0,0,.65);
  animation: slam .24s cubic-bezier(.2,.9,.3,1.25) .5s both; }
.dreams { position: absolute; left: 600px; top: 80px; width: 450px; }
.dream { position: relative; height: 210px; margin-bottom: 18px; padding: 22px 24px;
  animation: slide-r .32s cubic-bezier(.34,1.56,.64,1) var(--in) both; }
.dream .ico { position: absolute; left: 22px; top: 50px; width: 110px; height: 110px; animation: bounce .5s cubic-bezier(.34,1.56,.64,1) var(--go) both; }
.dream .ico.billico { height: 60px; top: 74px; }
.dream .k { position: absolute; left: 152px; top: 30px; font: 700 26px "UI"; letter-spacing: .14em; color: rgba(255,255,255,.75); }
.dream .t { position: absolute; left: 150px; top: 66px; font: 400 92px/1 "Impact"; animation: pop .18s cubic-bezier(.34,1.56,.64,1) var(--go) both; }
.dream .t.small { font-size: 54px; top: 82px; }
.dream .sub { position: absolute; left: 152px; top: 152px; font: 700 30px "UI"; color: #F5C451; animation: fade-in .2s ease-out var(--sub) both; }
@keyframes bounce { 0% { transform: translateY(-120px) scale(.6); opacity: 0; } 60% { transform: translateY(10px) scale(1.05); opacity: 1; }
  100% { transform: none; opacity: 1; } }
.since { position: absolute; left: 600px; top: 330px; width: 440px; text-align: center; animation: pop .22s cubic-bezier(.34,1.56,.64,1) .02s both; }
.since small { display: block; font: 900 44px "Black"; -webkit-text-stroke: 7px #000; paint-order: stroke fill; }
.since b { display: block; font: 700 italic 300px/0.9 "Serif"; color: #F5C451; -webkit-text-stroke: 6px rgba(0,0,0,.55);
  paint-order: stroke fill; text-shadow: 0 10px 30px rgba(0,0,0,.6); }
.college { position: absolute; left: 620px; top: 90px; width: 420px; padding: 26px 26px 30px; text-align: center;
  animation: slide-r .32s cubic-bezier(.34,1.56,.64,1) .02s both; }
.college .ico { width: 170px; height: 128px; margin: 0 auto; display: block; }
.college .t { position: relative; display: inline-block; margin-top: 14px; font: 900 76px/1.3 "Black"; }
.at21 { position: absolute; left: 720px; top: 480px; }
.at21 .tag { font-size: 120px; }
#millions .labels { top: 690px; }
.ages { position: absolute; left: 650px; top: 60px; width: 390px; height: 640px; }
.ages .rail { position: absolute; left: 70px; top: 60px; width: 10px; height: 520px; background: rgba(255,255,255,.25); border-radius: 5px;
  transform-origin: 50% 0; animation: grow-y .5s cubic-bezier(.16,1,.3,1) .02s both; }
.ages .k { position: absolute; left: 0; top: 0; }
.ages .node { position: absolute; left: 20px; width: 360px; height: 120px; opacity: 0; animation: pop .22s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.ages .node b { position: absolute; left: 0; top: 0; width: 130px; height: 130px; border-radius: 50%; background: #111;
  border: 7px solid #fff; font: 400 80px/116px "Impact"; text-align: center; }
.ages .node .mark { position: absolute; left: 150px; top: 30px; width: 72px; height: 72px; opacity: 0;
  animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--m) both; }
.ages .node.win b { border-color: #F5C451; color: #F5C451; box-shadow: 0 0 40px rgba(245,196,81,.7); }
.ages .node .lab { position: absolute; left: 236px; top: 34px; white-space: nowrap; font: 400 64px/1 "Impact"; color: #F5C451; opacity: 0;
  animation: pop .2s ease-out var(--m) both; }
@keyframes grow-y { from { transform: scaleY(0); } to { transform: scaleY(1); } }
"""


def overlays() -> list:
    L = S.layer
    t_far = 3.70
    editorial = ('<div class="editorial">' + "".join(
        f'<span class="{cls}" style="--d:{t - t_far:.3f}s">{txt}</span>'
        for cls, txt, t in [("s", "HOW", 3.76), ("big", "far", 4.08), ("b", "YOU'VE", 4.30), ("b", "ALREADY", 4.62),
                            ("b", "CAME", 4.78)]) + "</div>")
    sixteen = '<div class="sixteen"><span class="k">WHEN I WAS</span><span class="n">16</span></div>'
    t_d = 6.40
    dreams = ('<div class="dreams">'
              f'<div class="dream glass" style="--in:{6.56 - t_d:.3f}s;--go:{7.32 - t_d:.3f}s">'
              f'<div class="ico">{S.ICONS["ball"]}</div><span class="k">DREAM</span><span class="t">NBA</span></div>'
              f'<div class="dream glass" style="--in:{8.86 - t_d:.3f}s;--go:{10.44 - t_d:.3f}s;--sub:{11.94 - t_d:.3f}s">'
              f'<div class="ico billico">{S.ICONS["bill"]}</div><span class="k">DREAM</span>'
              f'<span class="t small">MILLIONAIRE</span><span class="sub">BEFORE COLLEGE</span></div></div>')
    since = '<div class="since"><small>SINCE THE AGE OF</small><b>16</b></div>'
    t_c = 17.40
    college = (f'<div class="college glass"><div class="ico">{S.ICONS["cap"]}</div>'
               f'<span class="t">COLLEGE<i class="strike" style="--d:{18.28 - t_c:.3f}s"></i></span></div>'
               f'<div class="at21"><span class="tag gold" style="--d:{19.12 - t_c:.3f}s">AT 21</span></div>')
    t_m = 21.70
    millions = ('<img class="bg" src="assets/img/c005_freeze_bg.jpg" alt="">'
                '<div class="paper-a" style="--r:-6deg;left:90px;top:40px;width:900px;height:660px;background:#2BFF6B"></div>'
                '<div class="paper-b" style="--r:3deg;left:150px;top:90px;width:790px;height:600px;background:#F5C451"></div>'
                '<div class="tape" style="left:420px;top:48px;transform:rotate(-4deg)"></div>'
                + S.bills(14, 5, 540, 520) +
                '<img class="cut" src="assets/img/c005_freeze_cut.png" alt="" style="--s:.82">'
                f'<div class="labels"><span class="tag gold" style="--d:{21.76 - t_m:.3f}s">MILLIONAIRE</span>'
                f'<span class="tag g" style="--d:{22.58 - t_m:.3f}s">AT 21</span></div>'
                + S.confetti(26, 9, ["#F5C451", "#2BFF6B", "#fff"], (120, 320), 540, 820) + '<div class="flash"></div>')
    t_a = o(25.90)
    ages = ('<div class="ages"><div class="rail"></div><span class="pill k">MILLIONAIRE AT</span>'
            + "".join(f'<div class="node {cls}" style="top:{top}px;--d:{d - t_a:.3f}s;--m:{m - t_a:.3f}s"><b>{n}</b>'
                      f'<span class="mark">{S.ICONS[icon]}</span>{lab}</div>'
                      for n, top, d, m, icon, cls, lab in [
                          ("19", 90, o(28.84), o(31.66), "cross", "", ""),
                          ("20", 250, o(30.34), o(31.66), "cross", "", ""),
                          ("21", 410, o(32.76), o(32.76), "check", "win", '<span class="lab">AT 21</span>')])
            + "</div>")
    return [
        L("far", t_far, 5.06, editorial),
        L("flash-cut", 5.18, 5.30, "", "flash"),
        L("sixteen", 5.06, 6.30, sixteen),
        L("dreams", t_d, 12.30, dreams),
        L("since", 16.06, 16.90, since),
        L("college", t_c, 20.50, college),
        L("millions", t_m, CUT - 0.17, millions, "freeze"),
        L("flash-m", CUT - 0.20, CUT - 0.08, "", "flash"),
        L("ages", t_a, DUR, ages),
        L("confetti-21", o(32.76), min(o(32.76) + 1.3, DUR), S.confetti(24, 3, ["#F5C451", "#2BFF6B", "#fff"], (90, 220), 740, 520)),
        L("red-20", o(31.66), o(31.66) + 0.45, '<div class="redflash"></div>'),
    ]


def build() -> str:
    S.prepare_project(CLIP)
    S.freeze_assets(S.OUT / VIDEO, 21.80, "c005_freeze", SOFA_LEFT)
    ws = S.words(CLIP, EDIT)
    topbar = S.ICONS["ball"].replace("<svg ", '<svg style="width:44px;height:44px" ', 1) + "<span>At 16 he had two dreams</span>"
    return S.page("clip-005", "clip_005 — Two dreams", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(ws, DUR, HIDE, TONES, CORRECT), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_005/index.html écrit,", DUR, "s,", len(SFX), "sons")
