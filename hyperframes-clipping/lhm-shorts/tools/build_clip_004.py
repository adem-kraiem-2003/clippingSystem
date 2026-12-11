"""Génère index.html : le clip 004 (avis sur la cuisine dominicaine) monté entièrement dans HyperFrames.

Tous les instants sont en secondes du clip monté (le silence de 1,95 à 3,60 s du brut est retiré). Les mouvements
de caméra sont des animations CSS sur des enveloppes non datées autour des vidéos ; les éléments graphiques sont des
clips datés dont les délais d'animation sont locaux. Aucune bibliothèque externe n'est chargée."""
import json
import math
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WORDS = Path(r"D:\clipping-system\projects\2026-10-20_spending-9-700-in-72-hours-in-2\clips_raw\clip_004_words.json")
W, H, BAND_TOP, BAND_H = 1080, 1920, 410, 1090
FPS = 30
CUT_FROM, CUT_TO = 1.95, 3.60
DURATION = round(18.977 - (CUT_TO - CUT_FROM), 3)
GREEN, RED, CREAM = "#2BFF6B", "#FF3B3B", "#F3ECD9"
VIDEO = "assets/video/clip_004_source.mp4"
SCALED_W = round(1920 * BAND_H / 1080)

# Plans (temps du clip monté) : début, fin, début dans la source, décalage horizontal, enveloppe de caméra.
SHOTS = [("v1", 0.0, 1.95, 0.0, -429, "cam1"), ("v2", 1.95, 3.75, 3.60, -429, "cam1"),
         ("v3", 3.75, 6.35, 5.40, -236, "cam2"), ("v4", 6.35, DURATION, 8.00, -352, "cam3")]
ORIGINS = {"cam1": (540, 545), "cam2": (540, 244), "cam3": (400, 549)}

# Caméra : (instant, échelle, décalage x, flou, accent couleur, courbe vers l'arrêt suivant).
EASE_OUT, EASE_IN, EASE_IO, LIN = "cubic-bezier(0.16,1,0.3,1)", "cubic-bezier(0.7,0,0.84,0)", "cubic-bezier(0.77,0,0.175,1)", "linear"
CAMERA = {
    "cam1": [(0, 1.00, 0, 0, 0, LIN), (1.949, 1.07, 0, 0, 0, "step-end"), (1.95, 1.12, 0, 0, 0, EASE_OUT),
             (3.75, 1.03, 0, 0, 0, LIN)],
    "cam2": [(0, 1.00, 0, 0, 0, LIN), (3.75, 1.00, 0, 0, 0, LIN), (6.20, 1.06, 0, 0, 0, EASE_IN),
             (6.35, 1.08, -340, 26, 0, LIN)],
    "cam3": [(0, 1.00, 340, 26, 0, LIN), (6.35, 1.00, 340, 26, 0, EASE_OUT), (6.47, 1.00, 0, 0, 0, LIN),
             (6.50, 1.00, 0, 0, 1, EASE_OUT), (6.56, 1.24, -6, 0, 1, LIN), (6.60, 1.24, 4, 0, 0, LIN),
             (8.42, 1.24, 0, 0, 0, EASE_IO), (8.90, 1.00, 0, 0, 0, LIN), (10.06, 1.00, 0, 0, 0, EASE_OUT),
             (10.22, 1.05, 0, 0, 0, LIN), (13.10, 1.05, 0, 0, 0, EASE_OUT), (13.26, 1.10, 0, 0, 0, LIN),
             (16.10, 1.10, 0, 0, 0, LIN), (16.13, 1.14, 16, 0, 0, LIN), (16.17, 1.14, -14, 0, 0, LIN),
             (16.21, 1.14, 10, 0, 0, LIN), (16.25, 1.14, -6, 0, 0, LIN), (16.31, 1.14, 0, 0, 0, LIN),
             (DURATION, 1.15, 0, 0, 0, LIN)],
}

# Groupes de sous-titres : (premier mot, dernier mot) en indices, ton du mot fort.
HIDE = [(0.55, 1.65), (4.10, 5.06)]
TONES = {"wasn't": "red", "not": "red", "three.": "red", "seven.": "green", "six": "green", "gang.": "green",
         "oxtails,": "green"}
CORRECT = {"shit": "SH*T"}

# Sons : (fichier, instant, niveau visé en dB ; plus bas pendant la parole).
MEAN_DB = {"whoosh_field": -11.5, "hit_punch_medium": -17.2, "hit_punch_heavy": -18.0, "fall_phaser": -15.5,
           "fall_high": -11.0, "hit_light": -21.0, "ui_swipe_in": -13.0, "ui_swipe_out": -13.0, "glitch_zap": -12.2,
           "ui_count_a": -21.5, "chime_two": -14.5, "rise_power_c": -14.8, "tink_glass": -21.8, "boom_low": -16.4}
DURATIONS = {"whoosh_field": 0.954, "hit_punch_medium": 0.431, "hit_punch_heavy": 0.649, "fall_phaser": 0.467,
             "fall_high": 0.520, "hit_light": 0.161, "ui_swipe_in": 0.258, "ui_swipe_out": 0.258, "glitch_zap": 1.019,
             "ui_count_a": 1.0, "chime_two": 0.721, "rise_power_c": 0.520, "tink_glass": 0.231, "boom_low": 1.4}
SFX = [("whoosh_field", 0.42, -30), ("hit_punch_medium", 0.68, -25), ("boom_low", 0.95, -27),
       ("fall_phaser", 2.44, -31), ("hit_light", 4.10, -26), ("ui_swipe_in", 4.14, -30), ("tink_glass", 4.42, -29),
       ("ui_swipe_out", 5.00, -31), ("whoosh_field", 6.18, -28), ("glitch_zap", 6.49, -30), ("ui_swipe_in", 9.76, -31),
       ("ui_count_a", 10.06, -33), ("hit_light", 10.38, -27), ("tink_glass", 12.24, -30), ("rise_power_c", 13.02, -31),
       ("chime_two", 13.38, -27), ("tink_glass", 14.02, -30), ("fall_high", 15.82, -30), ("hit_punch_heavy", 16.08, -24)]


def out_time(t: float) -> float:
    return t if t < CUT_FROM else t - (CUT_TO - CUT_FROM)


def pct(t: float) -> str:
    return f"{max(0.0, min(100.0, t / DURATION * 100)):.4f}%"


def camera_css(name: str) -> str:
    stops = []
    for t, scale, tx, blur, glitch, ease in CAMERA[name]:
        flt = (f"blur({blur}px) saturate({1 + 1.4 * glitch:.2f}) contrast({1 + 0.45 * glitch:.2f}) "
               f"hue-rotate({28 * glitch:.0f}deg)")
        stops.append(f"  {pct(t)} {{ transform: translateX({tx}px) scale({scale}); filter: {flt}; "
                     f"animation-timing-function: {ease}; }}")
    ox, oy = ORIGINS[name]
    return (f"#{name} {{ transform-origin: {ox}px {oy}px; animation: {name}-move {DURATION}s linear both; }}\n"
            f"@keyframes {name}-move {{\n" + "\n".join(stops) + "\n}")


def clip(tag: str, cid: str, start: float, end: float, track: int, inner: str = "", cls: str = "", attrs: str = "") -> str:
    return (f'<{tag} id="{cid}" class="clip {cls}" data-start="{start:.3f}" data-duration="{end - start:.3f}" '
            f'data-track-index="{track}"{attrs}>{inner}</{tag}>')


def words():
    data = json.loads(WORDS.read_text(encoding="utf-8"))
    merged = []
    for w in data:
        text = w["word"].strip()
        if text.startswith("'") and merged:
            merged[-1] = {**merged[-1], "text": merged[-1]["text"] + text, "end": out_time(w["end"])}
            continue
        merged.append(dict(text=text, start=out_time(w["start"]), end=out_time(w["end"])))
    return merged


def caption_groups(ws):
    """Deux ou trois mots par groupe ; on coupe sur une fin de phrase, ou sur une virgule quand le groupe a déjà deux mots."""
    groups, current = [], []
    for w in ws:
        if any(a <= w["start"] < b for a, b in HIDE):
            if current:
                groups.append(current)
                current = []
            continue
        current.append(w)
        chars = len(" ".join(x["text"] for x in current))
        if (len(current) == 3 or chars > 13 or w["text"].endswith((".", "?"))
                or (w["text"].endswith(",") and len(current) >= 2)):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    return groups


def captions_html(ws) -> str:
    groups = caption_groups(ws)
    items = []
    for i, g in enumerate(groups):
        start = g[0]["start"]
        nxt = groups[i + 1][0]["start"] if i + 1 < len(groups) else DURATION
        end = min(nxt, g[-1]["end"] + 0.6)
        for a, _ in HIDE:
            if start < a < end:
                end = a
        spans = []
        for w in g:
            text = CORRECT.get(w["text"].strip(".,").lower(), w["text"]).upper()
            tone = TONES.get(w["text"].lower(), "")
            d0, d1 = w["start"] - start, max(w["end"] - start, w["start"] - start + 0.12)
            spans.append(f'<span class="w {tone}" style="--a:{d0:.3f}s;--b:{d1 - d0:.3f}s"><i></i><b>{text}</b></span>')
        items.append(clip("div", f"cap{i:02d}", start, end, 3, " ".join(spans), "cap"))
    return "\n".join(items)


# HyperFrames 0.8.141 n'a pas de limiteur à anticipation (truepeak) : le limiteur suit le niveau, d'où un plafond bas.
MASTER_GAIN_DB, CEILING_DB = 7.5, -2.5
MASTER_CHAIN = {"version": 1, "nodes": [
    {"type": "gain", "id": "m1", "label": "Niveau Shorts", "params": {"gain": MASTER_GAIN_DB}},
    {"type": "limiter", "id": "m2", "label": "Plafond",
     "params": {"limit": CEILING_DB, "attack": 1, "release": 80, "level_out": 0}}]}
MASTER = (f'<hf-audio-group id="master" data-label="Mix final" data-volume="1" '
          f"data-fx-chain='{json.dumps(MASTER_CHAIN)}'></hf-audio-group>")


def sfx_html() -> str:
    tags = [MASTER]
    for i, (name, at, target) in enumerate(SFX):
        volume = 10 ** ((target - MEAN_DB[name]) / 20)
        tags.append(f'<audio id="sfx{i:02d}" src="assets/sfx/{name}.wav" data-start="{at:.3f}" '
                    f'data-duration="{DURATIONS[name]:.3f}" data-track-index="{5 + i % 3}" data-volume="{volume:.3f}" '
                    f'data-audio-group="master"></audio>')
    return "\n".join(tags)


def confetti_html() -> str:
    rnd = random.Random(7)
    parts = []
    for i in range(26):
        angle = rnd.uniform(0, 2 * math.pi)
        dist = rnd.uniform(90, 210)
        dx, dy = math.cos(angle) * dist, math.sin(angle) * dist
        color = [GREEN, "#FFFFFF", GREEN, "#9BFFBE"][i % 4]
        w, h = (rnd.choice([10, 14, 18]), rnd.choice([10, 22, 28]))
        parts.append(f'<s style="--dx:{dx:.0f}px;--dy:{dy:.0f}px;--fall:{rnd.uniform(60, 140):.0f}px;'
                     f'--rot:{rnd.uniform(-300, 300):.0f}deg;--d:{rnd.uniform(0, 0.06):.3f}s;width:{w}px;height:{h}px;'
                     f'background:{color}"></s>')
    return "".join(parts)


def digit_column(final: int) -> str:
    return '<span class="roll"><span class="col">' + "".join(f"<em>{n}</em>" for n in range(final + 1)) + "</span></span>"


FLAG = ('<svg class="flag" viewBox="0 0 30 20"><rect width="30" height="20" fill="#fff"/>'
        '<rect width="12.5" height="8" fill="#002D62"/><rect x="17.5" width="12.5" height="8" fill="#CE1126"/>'
        '<rect y="12" width="12.5" height="8" fill="#CE1126"/><rect x="17.5" y="12" width="12.5" height="8" fill="#002D62"/></svg>')

CSS = r"""
@font-face { font-family: "Black"; src: url("assets/fonts/seguibl.ttf"); font-weight: 900; }
@font-face { font-family: "UI"; src: url("assets/fonts/segoeuib.ttf"); font-weight: 700; }
@font-face { font-family: "Impact"; src: url("assets/fonts/impact.ttf"); font-weight: 400; }
@font-face { font-family: "Hand"; src: url("assets/fonts/segoeprb.ttf"); font-weight: 700; }
* { margin: 0; padding: 0; box-sizing: border-box; }
html, body { width: 1080px; height: 1920px; overflow: hidden; background: #000; }
#root { position: relative; width: 100%; height: 100%; overflow: hidden; background: #000; color: #fff; }
#band { position: absolute; left: 0; top: 410px; width: 1080px; height: 1090px; overflow: hidden; background: #000; }
.cam { position: absolute; inset: 0; }
.cam video { position: absolute; top: 0; height: 1090px; width: __SCALED_W__px; object-fit: cover; }
.vignette { position: absolute; inset: 0; pointer-events: none;
  background: radial-gradient(ellipse at 50% 45%, transparent 55%, rgba(0,0,0,.42) 100%); }
/* Barre du haut et progression */
#topbar { position: absolute; left: 0; right: 0; top: 340px; height: 64px; display: flex; align-items: center;
  justify-content: center; gap: 16px; font: 700 42px "UI"; letter-spacing: .01em; animation: rise .5s cubic-bezier(.16,1,.3,1) both; }
#topbar .flag { width: 54px; height: 36px; border-radius: 4px; box-shadow: 0 2px 8px rgba(0,0,0,.5); }
#progress { position: absolute; left: 0; top: 404px; width: 1080px; height: 6px; background: __GREEN__;
  transform-origin: 0 50%; animation: grow __DUR__s linear both; }
@keyframes grow { from { transform: scaleX(0); } to { transform: scaleX(1); } }
@keyframes rise { from { opacity: 0; transform: translateY(-14px); } to { opacity: 1; transform: none; } }
/* Sous-titres : un mot actif dans une pastille colorée */
.cap { position: absolute; left: 40px; right: 40px; top: 1236px; text-align: center; line-height: 1.12;
  animation: cap-in .16s cubic-bezier(.34,1.56,.64,1) both; }
.cap .w { position: relative; display: inline-block; margin: 0 20px; }
.cap .w b { position: relative; z-index: 1; display: inline-block; font: 900 86px "Black"; color: #fff;
  -webkit-text-stroke: 11px #000; paint-order: stroke fill; text-shadow: 0 7px 0 rgba(0,0,0,.55);
  animation: word-on var(--b) cubic-bezier(.34,1.56,.64,1) var(--a) forwards; }
.cap .w i { display: none; position: absolute; left: -16px; right: -16px; top: 10px; bottom: 0; border-radius: 18px;
  transform: rotate(-2deg) scale(.6); opacity: 0; animation: word-box .2s cubic-bezier(.34,1.56,.64,1) var(--a) both; }
.cap .w.red i, .cap .w.green i { display: block; }
.cap .w.red i { background: __RED__; }
.cap .w.green i { background: __GREEN__; }
.cap .w.red b { animation-name: word-key; }
.cap .w.green b { animation-name: word-dark; }
@keyframes cap-in { from { transform: scale(.72) translateY(26px); opacity: 0; } to { transform: none; opacity: 1; } }
@keyframes word-box { from { transform: rotate(-2deg) scale(.6); opacity: 0; } to { transform: rotate(-2deg) scale(1); opacity: 1; } }
@keyframes word-on { 0% { color: __GREEN__; transform: scale(1.12); } 25%, 99.9% { color: __GREEN__; transform: scale(1); }
  100% { color: #fff; transform: scale(1); } }
@keyframes word-key { 0% { transform: scale(1.14); } 25%, 100% { transform: scale(1); } }
@keyframes word-dark { 0% { transform: scale(1.14); color: #04140a; -webkit-text-stroke-color: transparent; text-shadow: none; }
  25%, 100% { transform: scale(1); color: #04140a; -webkit-text-stroke-color: transparent; text-shadow: none; } }
/* Accroche : REAL OXTAILS */
#slam { position: absolute; left: 0; right: 0; top: 190px; text-align: center; }
#slam b { display: block; font: 400 250px/0.9 "Impact"; letter-spacing: .01em; -webkit-text-stroke: 14px #000;
  paint-order: stroke fill; text-shadow: 0 14px 0 rgba(0,0,0,.6); }
#slam .l1 { color: #fff; animation: slam .2s cubic-bezier(.2,.9,.3,1.25) .06s both, shake .1s steps(3) .26s 1, out .26s ease-in 1.06s forwards; }
#slam .l2 { color: __GREEN__; animation: slam .2s cubic-bezier(.2,.9,.3,1.25) .38s both, shake .1s steps(3) .58s 1, out .26s ease-in 1.04s forwards; }
#slam .ring { position: absolute; left: 50%; top: 190px; width: 160px; height: 160px; margin: -80px 0 0 -80px;
  border: 10px solid __GREEN__; border-radius: 50%; animation: ring .5s cubic-bezier(.16,1,.3,1) .4s both; }
@keyframes slam { from { transform: scale(2.6); filter: blur(10px); opacity: 0; } to { transform: scale(1); filter: blur(0); opacity: 1; } }
@keyframes shake { 0% { transform: translate(9px,-5px); } 33% { transform: translate(-8px,6px); } 66% { transform: translate(5px,3px); } 100% { transform: none; } }
@keyframes out { to { transform: scale(.85); opacity: 0; } }
@keyframes ring { 0% { transform: scale(.3); opacity: 0; } 2% { opacity: 1; } 100% { transform: scale(5.5); opacity: 0; } }
/* Arrêt sur image détouré : A PART OF TRAVELING */
#freeze .bg { position: absolute; inset: 0; width: 100%; height: 100%; animation: dim .14s ease-out both; }
#freeze .paper-g { position: absolute; left: 90px; top: 30px; width: 900px; height: 700px; background: __GREEN__;
  border-radius: 12px; transform: rotate(-6deg); animation: paper-in .2s cubic-bezier(.16,1,.3,1) .04s both; }
#freeze .paper-c { position: absolute; left: 150px; top: 80px; width: 790px; height: 620px; background: __CREAM__;
  transform: rotate(3deg); animation: paper-in2 .22s cubic-bezier(.16,1,.3,1) .08s both;
  box-shadow: 0 18px 40px rgba(0,0,0,.35); }
#freeze .tape { position: absolute; left: 430px; top: 38px; width: 230px; height: 64px; background: rgba(255,240,200,.75);
  transform: rotate(-4deg); animation: pop .16s cubic-bezier(.34,1.56,.64,1) .2s both; }
#freeze .cut { position: absolute; inset: 0; width: 100%; height: 100%; transform-origin: 50% 100%;
  filter: drop-shadow(8px 0 0 #fff) drop-shadow(-8px 0 0 #fff) drop-shadow(0 8px 0 #fff) drop-shadow(0 -8px 0 #fff)
    drop-shadow(0 22px 26px rgba(0,0,0,.55));
  animation: lift .22s cubic-bezier(.34,1.56,.64,1) .02s both; }
#freeze .label { position: absolute; left: 60px; right: 60px; top: 700px; text-align: center; transform: rotate(-3deg); }
#freeze .label span { display: inline-block; font: 400 128px/1 "Impact"; color: #0b0b0b; background: __CREAM__;
  padding: 10px 22px 4px; margin: 6px; box-shadow: 0 10px 0 rgba(0,0,0,.35); animation: pop .16s cubic-bezier(.34,1.56,.64,1) var(--d) both; }
#freeze .label span.hl { background: __GREEN__; }
#freeze .flash, .flash { position: absolute; inset: 0; background: #fff; animation: flash .12s linear both; }
@keyframes dim { from { filter: none; } to { filter: brightness(.42) blur(7px) saturate(.6); } }
@keyframes paper-in { from { transform: rotate(-6deg) translateX(-115%); } to { transform: rotate(-6deg); } }
@keyframes paper-in2 { from { transform: rotate(3deg) translateX(115%); } to { transform: rotate(3deg); } }
@keyframes lift { from { transform: scale(1) rotate(0); } to { transform: scale(.8) rotate(-2.5deg); } }
@keyframes pop { from { transform: scale(.3); opacity: 0; } to { transform: scale(1); opacity: 1; } }
@keyframes flash { from { opacity: .9; } to { opacity: 0; } }
/* Zoom numérique : lignes d'écran */
#glitch { position: absolute; inset: 0; mix-blend-mode: screen;
  background: repeating-linear-gradient(0deg, rgba(255,0,80,.28) 0 3px, transparent 3px 9px),
              repeating-linear-gradient(90deg, rgba(0,255,220,.16) 0 40px, transparent 40px 110px);
  animation: glitch-move .14s steps(4) both; }
@keyframes glitch-move { 0% { transform: translateX(-18px); opacity: 1; } 50% { transform: translateX(14px); } 100% { transform: none; opacity: 0; } }
/* Notes : la carte à droite, opposée au visage */
#card { position: absolute; left: 600px; top: 64px; width: 448px; }
#card .kick, #card .row { background: rgba(10,12,16,.76); border: 2px solid rgba(255,255,255,.16);
  box-shadow: 0 18px 44px rgba(0,0,0,.5); }
#card.shake { }
#card .kick { display: inline-block; font: 700 26px "UI"; letter-spacing: .14em; color: rgba(255,255,255,.8);
  padding: 10px 20px; border-radius: 99px; margin-bottom: 14px; animation: card-in .34s cubic-bezier(.34,1.56,.64,1) .02s both; }
#card .row { position: relative; height: 132px; padding: 18px 26px 0; margin-bottom: 14px; border-radius: 26px; opacity: 0;
  animation: row-in .3s cubic-bezier(.34,1.56,.64,1) var(--in) both; }
@keyframes row-in { from { transform: translateX(110%) rotate(4deg); opacity: 1; } to { transform: none; opacity: 1; } }
#card .lab { font: 700 30px "UI"; letter-spacing: .06em; color: rgba(255,255,255,.86); }
#card .num { position: absolute; right: 26px; top: 10px; display: flex; align-items: baseline; gap: 4px; }
#card .roll { display: inline-block; height: 104px; overflow: hidden; font: 400 104px/104px "Impact"; }
#card .col { display: flex; flex-direction: column; animation: roll .36s cubic-bezier(.16,1,.3,1) var(--go) both; }
#card .col em { font-style: normal; height: 104px; }
#card .ten { font: 400 46px "Impact"; color: rgba(255,255,255,.75); opacity: 0; animation: pop .16s ease-out var(--ten) both; }
#card .bar { position: absolute; left: 26px; right: 26px; bottom: 20px; height: 12px; border-radius: 6px; background: rgba(255,255,255,.12); }
#card .bar i { position: absolute; left: 0; top: 0; bottom: 0; width: var(--w); border-radius: 6px; background: #fff;
  transform-origin: 0 50%; animation: fill .5s cubic-bezier(.16,1,.3,1) var(--go) both; }
#card .g .roll, #card .g .ten { color: __GREEN__; } #card .g .bar i { background: __GREEN__; box-shadow: 0 0 18px __GREEN__; }
#card .r .roll, #card .r .ten { color: __RED__; } #card .r .bar i { background: __RED__; }
#card .g .roll { text-shadow: 0 0 22px rgba(43,255,107,.6); }
@keyframes card-in { from { transform: translateX(120%) rotate(6deg); } to { transform: none; } }
@keyframes roll { from { transform: translateY(0); } to { transform: translateY(calc(-104px * var(--n))); } }
@keyframes fill { from { transform: scaleX(0); } to { transform: scaleX(1); } }
#card-shake { position: absolute; inset: 0; animation: shake .12s steps(3) 6.34s 2; }
/* Confettis et éclair rouge */
#confetti { position: absolute; left: 950px; top: 330px; }
#confetti s { position: absolute; left: 0; top: 0; border-radius: 3px; opacity: 0;
  animation: burst .55s cubic-bezier(.16,1,.3,1) var(--d) both, drop .6s cubic-bezier(.5,0,.75,0) calc(var(--d) + .5s) forwards; }
@keyframes burst { from { transform: translate(0,0) rotate(0); opacity: 1; } to { transform: translate(var(--dx),var(--dy)) rotate(var(--rot)); opacity: 1; } }
@keyframes drop { from { transform: translate(var(--dx),var(--dy)) rotate(var(--rot)); opacity: 1; }
  to { transform: translate(var(--dx),calc(var(--dy) + var(--fall))) rotate(calc(var(--rot) * 1.6)); opacity: 0; } }
#redflash { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 50%, transparent 40%, rgba(255,40,40,.65) 100%);
  animation: red .45s ease-out both; }
@keyframes red { 0% { opacity: 0; } 15% { opacity: 1; } 100% { opacity: 0; } }
"""


def card_html() -> str:
    t0 = 9.76
    rows = [("OVERALL", 6, "", 10.06 - t0, 10.06 - t0, 10.70 - t0),
            ("OXTAIL", 7, "g", 12.24 - t0, 13.10 - t0, 13.30 - t0),
            ("THE OTHER", 3, "r", 14.02 - t0, 15.82 - t0, 16.00 - t0)]
    out = []
    for label, n, cls, at_in, go, ten in rows:
        out.append(f'<div class="row {cls}" style="--in:{at_in:.3f}s;--go:{go:.3f}s;--ten:{ten:.3f}s;--n:{n};--w:{n * 10}%">'
                   f'<div class="lab">{label}</div><div class="num">{digit_column(n)}<span class="ten">/10</span></div>'
                   f'<div class="bar"><i></i></div></div>')
    return f'<div id="card-shake"><div id="card"><div class="kick">DOMINICAN FOOD</div>{"".join(out)}</div></div>'


def build() -> str:
    ws = words()
    cams = {}
    for vid, start, end, media, left, cam in SHOTS:
        cams.setdefault(cam, []).append(
            f'<video id="{vid}" class="clip" src="{VIDEO}" playsinline data-has-audio="true" data-start="{start:.3f}" '
            f'data-duration="{end - start:.3f}" data-media-start="{media:.3f}" data-track-index="0" data-volume="1" '
            f'data-audio-group="master" '
            f'style="left:{left}px"></video>')
    band = "".join(f'<div class="cam" id="{c}">{"".join(v)}</div>' for c, v in cams.items())
    slam = '<div id="slam"><b class="l1">REAL</b><b class="l2">OXTAILS</b><span class="ring"></span></div>'
    freeze = ('<img class="bg" src="assets/img/freeze_bg.jpg" alt=""><div class="paper-g"></div><div class="paper-c"></div>'
              '<div class="tape"></div><img class="cut" src="assets/img/freeze_cut.png" alt="">'
              '<div class="label"><span style="--d:.02s">A PART</span><span style="--d:.18s">OF</span>'
              '<span class="hl" style="--d:.30s">TRAVELING</span></div><div class="flash"></div>')
    overlays = "\n".join([
        clip("div", "hook", 0.55, 1.95, 2, slam),
        clip("div", "freeze", 4.10, 5.06, 2, freeze, attrs=' style="position:absolute;inset:0"'),
        clip("div", "flash-out", 5.04, 5.16, 2, "", "flash"),
        clip("div", "glitch", 6.49, 6.65, 2),
        clip("div", "flash-not", 6.49, 6.57, 2, "", "flash"),
        clip("div", "ratings", 9.76, DURATION, 2, card_html(), attrs=' style="position:absolute;inset:0"'),
        clip("div", "confetti-host", 13.38, 14.70, 2, f'<div id="confetti">{confetti_html()}</div>',
             attrs=' style="position:absolute;inset:0"'),
        clip("div", "redflash", 16.08, 16.55, 2),
    ])
    css = (CSS.replace("__GREEN__", GREEN).replace("__RED__", RED).replace("__CREAM__", CREAM)
           .replace("__DUR__", f"{DURATION}").replace("__SCALED_W__", str(SCALED_W)))
    css += "\n" + "\n".join(camera_css(c) for c in CAMERA)
    return (f'<!doctype html>\n<html lang="en" data-resolution="portrait">\n<head>\n<meta charset="UTF-8" />\n'
            f'<meta name="viewport" content="width={W}, height={H}" />\n<title>clip_004 — Honest review</title>\n'
            f"<style>{css}</style>\n</head>\n<body>\n"
            f'<div id="root" data-composition-id="clip-004" data-start="0" data-width="{W}" data-height="{H}" '
            f'data-duration="{DURATION}" data-no-timeline>\n'
            f'<div id="band">{band}<div class="vignette"></div>\n{overlays}\n</div>\n'
            + clip("div", "topbar", 0, DURATION, 1, f"{FLAG}<span>Honest review: Dominican food</span>") + "\n"
            + clip("div", "progress", 0, DURATION, 1) + "\n"
            + captions_html(ws) + "\n" + sfx_html() + "\n</div>\n</body>\n</html>\n")


if __name__ == "__main__":
    (ROOT / "index.html").write_text(build(), encoding="utf-8")
    print("index.html écrit,", DURATION, "s,", len(SFX), "sons")
