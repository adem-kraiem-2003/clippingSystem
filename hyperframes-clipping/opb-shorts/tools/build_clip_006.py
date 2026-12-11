"""Génère clips/clip_006/index.html : « Get rich quick keeps you broke », monté entièrement dans HyperFrames."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

CLIP, VIDEO = "clip_006", "assets/video/clip_006_source.mp4"
EDIT = S.Edit(49.132, [])
DUR = EDIT.duration
LEFT, ORIGIN, BASE = -429, (420, 253), 1.30
FREEZE_AT, FREEZE_T = 47.0, 47.90

SHOTS = [("cam1", 0.0, DUR, LEFT)]
CAMERAS = {
    "cam1": S.Camera(
        origin=ORIGIN, left=LEFT, follow=S.face_track(CLIP, 0.4, DUR, LEFT, step=0.5),
        scale=[(0, 1.15), (2.7, BASE), *S.punch(10.44, 1.40, BASE, 0.9, 0.06, 0.4), *S.punch(13.50, 1.42, BASE, 0.6),
               *S.punch(15.68, 1.36, BASE, 0.5), *S.punch(24.94, 1.44, BASE, 0.7, 0.06, 0.4),
               *S.punch(31.84, 1.40, BASE, 0.5), *S.punch(35.86, 1.38, BASE, 0.5), *S.punch(45.26, 1.36, BASE, 0.4),
               (46.2, BASE), (FREEZE_T, 1.48), (DUR, 1.50)],
        tx=[*S.shake(13.50, 14), *S.shake(31.84, 16)],
        glitch=[(13.48, 0), (13.50, 1), (13.62, 0)]),
}
HIDE = [(0.0, 2.76), (FREEZE_T, DUR)]
TONES = {"gratification": "gold", "overnight": "red", "broke": "red", "forever": "red", "fail": "red",
         "thousand": "gold", "luck": "gold", "works": "green", "hard": "red", "sacrifice": "gold", "gold": "gold",
         "real": "red"}
CORRECT = {"goal": "GOLD."}

SFX = [("boom_low", 0.02, -24), ("hit_punch_medium", 0.30, -26), ("tink_glass", 2.26, -30),
       ("ui_swipe_in", 3.20, -31), ("ui_swipe_in", 4.64, -31), ("record_scratch", 4.96, -28),
       ("ui_swipe_in", 5.60, -31), ("click_tick", 7.88, -30), ("click_tick", 8.14, -30), ("click_tick", 8.36, -29),
       ("pop_bubble", 8.92, -30), ("pop_bubble", 9.10, -30), ("pop_bubble", 9.28, -30), ("hit_punch_heavy", 10.42, -25),
       ("glitch_zap", 13.48, -29), ("fall_high", 13.52, -29),
       ("ui_swipe_in", 14.62, -31), ("rise_power_c", 15.66, -30), ("hit_punch_medium", 16.78, -27),
       ("tink_glass", 17.80, -30), ("whoosh_field", 23.40, -31), ("chime_two", 23.66, -27), ("tink_glass", 24.94, -29),
       *[("click_tick", t, -29) for t in (29.06, 29.42, 29.70, 29.94, 30.04, 30.26, 30.46, 30.74)],
       ("fall_high", 31.84, -28), ("hit_punch_medium", 31.86, -28), ("tink_glass", 33.86, -29), ("chime_two", 35.86, -27),
       ("tink_glass", 38.98, -30), ("tink_glass", 43.04, -30), ("tink_glass", 44.28, -30), ("tink_glass", 45.26, -29),
       ("whoosh_reverse", FREEZE_T - 0.30, -29), ("hit_light", FREEZE_T, -27), ("ui_swipe_in", FREEZE_T + 0.04, -30),
       ("boom_low", 48.24, -24), ("hit_punch_heavy", 48.26, -26)]

CSS = r"""
.hook { position: absolute; left: 0; right: 0; top: 540px; text-align: center; }
.hook .slam-word { font-size: 200px; }
.hook .g2 { font-size: 132px; color: #F5C451; }
.hook small { display: block; margin-top: 18px; font: 900 62px "Black"; -webkit-text-stroke: 8px #000; paint-order: stroke fill;
  animation: pop .2s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.stack { position: absolute; left: 600px; top: 90px; width: 450px; text-align: right; }
.stack .tag { display: inline-block; position: relative; margin: 8px 0; font-size: 92px; }
.stack .row { display: block; }
.hour { position: absolute; left: 760px; top: 70px; width: 170px; height: 255px; animation: pop .24s cubic-bezier(.34,1.56,.64,1) .02s both; }
.hour svg { width: 100%; height: 100%; }
.hour .sand { position: absolute; inset: 0; }
.hour .sand.top { animation: sand-top 2.6s linear .2s both; }
.hour .sand.bot { animation: sand-bot 2.6s linear .2s both; }
@keyframes sand-top { from { clip-path: inset(0 0 0 0); } to { clip-path: inset(42% 0 0 0); } }
@keyframes sand-bot { from { clip-path: inset(88% 0 0 0); } to { clip-path: inset(66% 0 0 0); } }
.longtime { position: absolute; left: 540px; top: 350px; width: 520px; text-align: center; }
.longtime .tag { font-size: 70px; white-space: nowrap; }
.rich { position: absolute; left: 590px; top: 70px; width: 460px; text-align: center; }
.rich .tag { margin: 6px 4px; font-size: 96px; }
.rich .stamp { left: 30px; top: 330px; font-size: 96px; white-space: nowrap; }
.bars { position: absolute; left: 600px; top: 80px; width: 450px; padding: 26px 28px 30px; }
.bars .lab { font: 700 34px "UI"; letter-spacing: .08em; margin: 10px 0 10px; }
.bars .track { position: relative; height: 54px; border-radius: 14px; background: rgba(255,255,255,.1); overflow: hidden; }
.bars .fillbar { position: absolute; left: 0; top: 0; bottom: 0; border-radius: 14px; transform-origin: 0 50%;
  animation: fill .7s cubic-bezier(.16,1,.3,1) var(--go) both; }
.bars .x1000 { position: absolute; left: 600px; top: 470px; width: 450px; text-align: center; }
.bars-x { position: absolute; left: 590px; top: 470px; width: 470px; text-align: center; }
.bars-x .tag { font-size: 84px; }
.pyrite { position: absolute; left: 600px; top: 90px; width: 440px; height: 330px; border-radius: 26px; overflow: hidden;
  border: 6px solid #F5C451; box-shadow: 0 0 60px rgba(245,196,81,.75), 0 20px 50px rgba(0,0,0,.6);
  animation: pop .26s cubic-bezier(.34,1.56,.64,1) .02s both; }
.pyrite img { width: 100%; height: 100%; object-fit: cover; }
.fools { position: absolute; left: 570px; top: 440px; width: 500px; text-align: center; }
.luck { position: absolute; left: 640px; top: 140px; }
.luck .tag { font-size: 140px; }
.thisgrid { position: absolute; left: 610px; top: 70px; width: 440px; display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
.thisgrid .cell { position: relative; height: 104px; display: flex; align-items: center; justify-content: center;
  font: 400 70px/1 "Impact"; background: #F3ECD9; color: #0b0b0b; border-radius: 12px; box-shadow: 0 8px 0 rgba(0,0,0,.35);
  animation: pop .14s cubic-bezier(.34,1.56,.64,1) var(--d) both, dimout .3s ease-out var(--off) forwards; }
.thisgrid .cell .x { position: absolute; right: -14px; top: -14px; width: 52px; height: 52px; opacity: 0;
  animation: pop .16s cubic-bezier(.34,1.56,.64,1) var(--xd) both; }
.thisgrid .cell.keep { animation: pop .14s cubic-bezier(.34,1.56,.64,1) var(--d) both, keepit .3s cubic-bezier(.34,1.56,.64,1) var(--k) forwards; }
.thisgrid .cell.keep .ok { position: absolute; right: -14px; top: -14px; width: 56px; height: 56px; opacity: 0;
  animation: pop .18s cubic-bezier(.34,1.56,.64,1) var(--k) both; }
@keyframes dimout { to { opacity: .12; transform: scale(.9); } }
@keyframes keepit { to { background: #2BFF6B; transform: scale(1.18); } }
.friend { position: absolute; left: 600px; top: 160px; width: 460px; text-align: center; }
.friend .tag { font-size: 100px; }
.checks { position: absolute; left: 600px; top: 80px; width: 450px; }
.checks .row { position: relative; height: 120px; margin-bottom: 16px; padding: 0 26px; display: flex; align-items: center; gap: 22px;
  font: 400 72px/1 "Impact"; animation: slide-r .3s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
.checks .row svg { width: 64px; height: 64px; flex: none; }
#final .labels { top: 690px; }
#final .stamp { left: 180px; top: 700px; font-size: 128px; }
"""


def hourglass_markup() -> str:
    """Le sable est animé par un habillage HTML (clip-path) : les animations de tracés SVG ignorent la timeline du rendu."""
    import re
    icon = S.ICONS["hourglass"]
    sands = re.findall(r'<path class="sand-(?:top|bot)"[^>]*/>', icon)
    frame = icon
    for path in sands:
        frame = frame.replace(path, "")
    wrap = lambda cls, path: f'<div class="sand {cls}"><svg viewBox="0 0 80 120">{path}</svg></div>'
    return frame + wrap("top", sands[0]) + wrap("bot", sands[1])


def overlays() -> list:
    L = S.layer
    hook = ('<div class="hook"><b class="slam-word" style="--d:0s">DELAYED</b>'
            '<b class="slam-word g2" style="--d:.28s">GRATIFICATION</b>'
            '<small style="--d:2.14s">IS YOUR BEST FRIEND</small></div>')
    t1 = 3.10
    overnight = (f'<div class="stack"><span class="row"><span class="tag g" style="--d:{3.22 - t1:.3f}s">SUCCESS</span></span>'
                 f'<span class="row"><span class="tag" style="--d:{4.66 - t1:.3f}s">OVERNIGHT'
                 f'<i class="strike" style="--d:{4.96 - t1:.3f}s"></i></span></span></div>')
    t2 = 5.50
    hourglass = (f'<div class="hour">{hourglass_markup()}</div>'
                 f'<div class="longtime"><span class="tag gold" style="--d:{7.64 - t2:.3f}s">A VERY LONG TIME</span></div>')
    t3 = 8.80
    rich = (f'<div class="rich"><span class="tag" style="--d:{8.92 - t3:.3f}s">GET</span>'
            f'<span class="tag g" style="--d:{9.10 - t3:.3f}s">RICH</span><span class="tag" style="--d:{9.28 - t3:.3f}s">QUICK</span>'
            f'<span class="stamp" style="--d:{10.44 - t3:.3f}s">NOT REAL</span></div>')
    t4 = 14.60
    bars = (f'<div class="bars glass"><div class="lab">FAIL</div><div class="track"><i class="fillbar" '
            f'style="--go:{15.68 - t4:.3f}s;width:100%;background:#FF3B3B"></i></div>'
            f'<div class="lab" style="margin-top:26px">SUCCEED</div><div class="track"><i class="fillbar" '
            f'style="--go:{17.80 - t4:.3f}s;width:6%;background:#2BFF6B"></i></div></div>'
            f'<div class="bars-x"><span class="tag gold" style="--d:{16.78 - t4:.3f}s">A THOUSAND TIMES</span></div>')
    t5 = 23.50
    pyrite = (f'<div class="pyrite"><img src="assets/img/pyrite.jpg" alt=""></div>'
              f'<div class="fools"><span class="tag gold" style="--d:{23.66 - t5:.3f}s">FOOL\'S GOLD</span></div>')
    t6 = 24.80
    luck = f'<div class="luck"><span class="tag gold" style="--d:{24.94 - t6:.3f}s">LUCK</span></div>'
    t7 = 28.90
    thises = [29.06, 29.42, 29.70, 29.94, 30.04, 30.26, 30.46, 30.74]
    keep = 5
    cells = []
    for i, t in enumerate(thises):
        if i == keep:
            cells.append(f'<div class="cell keep" style="--d:{t - t7:.3f}s;--k:{33.86 - t7:.3f}s">THIS'
                         f'<span class="ok">{S.ICONS["check"]}</span></div>')
        else:
            cells.append(f'<div class="cell" style="--d:{t - t7:.3f}s;--xd:{31.84 - t7 + i * 0.03:.3f}s;--off:{33.40 - t7:.3f}s">'
                         f'THIS<span class="x">{S.ICONS["cross"]}</span></div>')
    grid = f'<div class="thisgrid">{"".join(cells)}</div>'
    t8 = 38.90
    friend = f'<div class="friend"><span class="tag gold" style="--d:{38.98 - t8:.3f}s">BEST FRIEND</span></div>'
    t9 = 42.90
    checks = ('<div class="checks">' + "".join(
        f'<div class="row glass" style="--d:{t - t9:.3f}s">{S.ICONS["check"]}{label}</div>'
        for label, t in [("NOT EASY", 43.04), ("HARD", 44.28), ("SACRIFICE", 45.26)]) + "</div>")
    tf = FREEZE_T
    final = ('<img class="bg" src="assets/img/c006_freeze_bg.jpg" alt="">'
             '<div class="paper-a" style="--r:-6deg;left:90px;top:40px;width:900px;height:660px;background:#FF3B3B"></div>'
             '<div class="paper-b" style="--r:3deg;left:150px;top:90px;width:790px;height:600px;background:#F3ECD9"></div>'
             '<div class="tape" style="left:420px;top:48px;transform:rotate(-4deg)"></div>'
             '<img class="cut" src="assets/img/c006_freeze_cut.png" alt="" style="--s:.86">'
             f'<span class="stamp" style="--d:{48.26 - tf:.3f}s">BROKE FOREVER</span><div class="flash"></div>')
    return [
        L("hook", 0.0, 2.76, hook),
        L("overnight", t1, 5.15, overnight),
        L("hourglass", t2, 8.62, hourglass),
        L("rich", t3, 12.40, rich),
        L("broke-red", 13.50, 13.96, '<div class="redflash"></div>'),
        L("glitch", 13.48, 13.64, '<div class="glitch"></div>'),
        L("bars", t4, 19.30, bars),
        L("pyrite", t5, 24.45, pyrite),
        L("luck", t6, 26.40, luck),
        L("thisgrid", t7, 35.20, grid),
        L("works", 35.86, 37.10, S.confetti(22, 4, ["#2BFF6B", "#fff"], (90, 220), 800, 260)),
        L("red-didnt", 31.84, 32.30, '<div class="redflash"></div>'),
        L("friend", t8, 41.90, friend),
        L("checks", t9, 46.10, checks),
        L("final", tf, DUR, final, "freeze"),
    ]


def freeze_center() -> tuple:
    data = json.loads((S.SOURCE_PROJECT / "edit" / "analysis" / f"{CLIP}.tracking.json").read_text(encoding="utf-8"))
    near = min((s for s in data["samples"] if s["faces"]), key=lambda s: abs(s["t"] - FREEZE_AT))
    x, y, w, h = near["faces"][0][:4]
    left = int(min(max(540 - (x + w / 2) * S.SCALED_W, -(S.SCALED_W - S.W)), 0))
    return left, (540, int((y + h / 2) * S.BAND_H))


def build() -> str:
    S.prepare_project(CLIP)
    (S.OUT / "assets" / "img" / "pyrite.jpg").write_bytes((S.ROOT / "assets" / "img" / "pyrite.jpg").read_bytes())
    left, center = freeze_center()
    if not (S.OUT / "assets" / "img" / "c006_freeze_cut.png").is_file():
        S.freeze_assets(S.OUT / VIDEO, FREEZE_AT, "c006_freeze", left, zoom=1.35, center=(center[0], center[1] + 300))
    ws = S.words(CLIP, EDIT)
    topbar = S.ICONS["bill"].replace("<svg ", '<svg style="width:60px;height:30px" ', 1) + "<span>Get rich quick keeps you broke</span>"
    return S.page("clip-006", "clip_006 — Get rich quick", DUR, S.video_tags(VIDEO, SHOTS, EDIT), CAMERAS, overlays(),
                  S.captions(ws, DUR, HIDE, TONES, CORRECT), S.sfx_tags(SFX), topbar, CSS)


if __name__ == "__main__":
    html = build()
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print("clips/clip_006/index.html écrit,", DUR, "s,", len(SFX), "sons")
