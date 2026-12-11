"""Style « podcast clipping » pour l'interview Juvon x Gabe (essai du 30 oct. sur free_004) : la caméra se recadre sur celui
qui parle, petit zoom exponentiel sur les mots forts, presque pas de texte en haut (barre de titre seule, pas d'accroche ni
de mots ajoutés).
  - Juvon parle : plein écran 9:16 sur lui ;
  - Gabe parle : écran partagé, Gabe en haut, Juvon en bas qui écoute (règle de la campagne : Juvon à l'écran 75 % du
    temps ; un plein cadre sur Gabe le ferait tomber vers 44 % sur ce clip).
Le passage d'une disposition à l'autre est une coupe nette, comme une émission à plusieurs caméras.
Usage : python tools/build_podcast.py 4   (ou all)"""
import json
import math
import statistics
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import moti as M  # noqa: E402
import pro  # noqa: E402
import soft  # noqa: E402
import house_style  # noqa: E402
import build_free as F  # noqa: E402
import motion_kit as K  # noqa: E402

SRC_W, SRC_H = 1920, 1080
PX = S.SCALED_W / SRC_W            # pixel source → pixel de la vidéo à l'échelle 1 (hauteur BAND_H)
LEFT = F.LEFT
FACES = {"juvon": (440, 360), "gabe": (1530, 380)}   # centre du visage dans la source 1920x1080, si le suivi le perd
TRACK_STEP, TRACK_WINDOW = .5, 1.0    # le cadre suit le visage : un point toutes les 0,5 s, médiane sur ± 1 s (pas de tremblement)
TOP_END, BOTTOM_START = 890, 1030  # écran partagé : fenêtre du haut 0-890, bande noire des sous-titres, fenêtre du bas 1030-1920
FULL_S, SPLIT_S, LISTEN_S = 1.8, 1.45, 1.5   # échelles : plein écran 9:16 (couvre 1920 px), haut, Juvon qui écoute en bas
FULL_FACE_Y, SPLIT_FACE_Y, LISTEN_FACE_Y = 640, 480, 380
BAR_TOP = 190                      # barre de titre remontée : à y 438 elle passait sur le visage de Gabe
ZOOM, ZOOM_IN, ZOOM_HOLD, ZOOM_OUT = 1.14, .3, .8, .08   # zoom exponentiel : montée, tenue, retour sec
CAPTION_TOP = 910                  # sous-titres dans la bande noire de l'écran partagé, sur la poitrine en plein écran
# cartes d'images qui expliquent (assets/explain_img, Wikimedia Commons) : (mot dit, fichier, (x, y, largeur, hauteur)).
# En haut à gauche : le visage de celui qui parle est au centre, la carte ne le couvre pas.
CARD_WIDE = (40, 290, 400, 130)
CARD_SQUARE = (40, 290, 300, 300)
CARD_PHOTO = (40, 290, 420, 315)
CARD_SECONDS = 2.4
# sons Openverse / Freesound CC0 (assets/sfx_web/LICENSES.md) : changement de voix, zoom, carte
SFX_SWITCH, SFX_ZOOM, SFX_CARD = "ov_swipe_whoosh", "ov_air_swoosh", "ov_pop_drip"
PODCAST_CSS = f"""
#band {{ top: 0; height: 1920px; }}
.win {{ position: absolute; inset: 0; }}
#topbar {{ top: {BAR_TOP}px; }}
#progress {{ top: {BAR_TOP + 76}px; }}
.vignette {{ background: radial-gradient(ellipse at 50% 40%, transparent 60%, rgba(0,0,0,.35) 100%); }}
"""
# turns : (qui parle, phrase où il commence) ; la première phrase est None. Proposés par tools/speakers.py (mouvement autour
# des visages), corrigés au sens des phrases. zooms : mots dits, dans l'ordre. cards : (mot dit, image, cadre).
PODCAST = {
    1: dict(turns=[("gabe", None), ("juvon", "the fact that you")],
            zooms=["struggling", "target", "overnight", "college", "character", "commend"],
            cards=[("target", "target_store.jpg", CARD_PHOTO)]),
    2: dict(turns=[("gabe", None), ("juvon", "and i love that")], zooms=["someone", "apply", "preach", "somebody", "reason"]),
    3: dict(turns=[("gabe", None), ("juvon", "i feel like a lot")], zooms=["youtube", "easy", "step", "overcomplicate"],
            cards=[("youtube", "youtube.png", CARD_WIDE)]),
    4: dict(turns=[("gabe", None), ("juvon", "say you posted")],
            zooms=["two", "11", "10k", "50k", "500k", "monetize", "nine", "11", "give", "doesn't"],
            cards=[("you two", "youtube.png", CARD_WIDE)]),
    5: dict(turns=[("juvon", None), ("gabe", "was that it"), ("juvon", "what would you say"), ("gabe", "definitely can")],
            zooms=["5k", "crazy", "life-changing", "job", "8k", "sacrifice"]),
    6: dict(turns=[("gabe", None), ("juvon", "so pretty much"), ("gabe", "yeah i know")],
            zooms=["locked", "hour", "5k", "tiktok", "netflix", "party", "youtube", "unnecessary"],
            cards=[("tiktok", "tiktok.png", CARD_SQUARE), ("netflix", "netflix.png", CARD_WIDE), ("youtube", "youtube.png", CARD_WIDE)]),
    7: dict(turns=[("juvon", None), ("gabe", "15k 15k"), ("juvon", "my god")],
            zooms=["commend", "change", "sacrifice", "5k", "15k", "god"]),
    8: dict(turns=[("gabe", None), ("juvon", "so that video"), ("gabe", "was like that")],
            zooms=["viral", "800k", "6.5k", "$6,500", "flop", "nap", "200k"]),
    9: dict(turns=[("gabe", None), ("juvon", "it's funny"), ("gabe", "yeah make money")],
            zooms=["changing", "boys", "best", "sleep", "live"]),
    10: dict(turns=[("gabe", None), ("juvon", "and that's that's")], zooms=["risk", "regular", "changing", "knowledge", "gap", "apply"]),
    11: dict(turns=[("juvon", None)], zooms=["action", "information", "nothing", "work"]),
    12: dict(turns=[("juvon", None), ("gabe", "a lot of people actually"), ("juvon", "mindset")],
             zooms=["competition", "smaller", "bad", "succeed", "mindset", "win"]),
}


def tracker(raw: str):
    """Position du visage de chaque personne dans le clip brut, d'après le suivi de clipper (edit/analysis/<clip>.tracking.json :
    visages [x, y, l, h, score] normalisés, coin haut gauche) ; Juvon = visage de gauche, Gabe = visage de droite."""
    samples = json.loads((M.PROJECT / "edit" / "analysis" / f"{raw}.tracking.json").read_text(encoding="utf-8"))["samples"]

    def at(who: str, t: float) -> tuple:
        left = who == "juvon"
        near = [(x + w / 2) * SRC_W for smp in samples if abs(smp["t"] - t) <= TRACK_WINDOW
                for x, y, w, h, _sc in smp["faces"] if ((x + w / 2) < .5) == left]
        ys = [(y + h / 2) * SRC_H for smp in samples if abs(smp["t"] - t) <= TRACK_WINDOW
              for x, y, w, h, _sc in smp["faces"] if ((x + w / 2) < .5) == left]
        return (statistics.median(near), statistics.median(ys)) if near else FACES[who]
    return at


def frame(face: tuple, s: float, top: float, face_y: float, z: float = 1.0) -> tuple:
    """(échelle, tx, ty) qui posent le visage `face` (pixels source) au centre horizontal, à face_y px sous `top` ; z zoome autour."""
    fx, fy = face
    x, y = LEFT + fx * PX, fy * PX * S.BAND_H / S.SCALED_W * SRC_W / SRC_H
    sc = s * z
    return sc, 540 - 540 - sc * (x - 540), top + face_y - sc * y


def shots(c: M.Cut, turns: list) -> list:
    """Plans montés [(début, fin, qui parle)] : chaque tour commence au premier mot de sa phrase."""
    ws, starts = c.words(), []
    for who, phrase in turns:
        starts.append((0.0 if phrase is None else F.find(ws, phrase, starts[-1][0] if starts else 0.0), who))
    return [(t0, (starts[k + 1][0] if k + 1 < len(starts) else c.dur), who) for k, (t0, who) in enumerate(starts)]


def zoom_curve(t: float) -> list:
    """Facteurs de zoom autour d'un mot dit à t : montée exponentielle en ZOOM_IN s, tenue, retour sec."""
    pts = [(t - ZOOM_IN + ZOOM_IN * k / 6, 1 + (ZOOM - 1) * (math.exp(4 * k / 6) - 1) / (math.exp(4) - 1)) for k in range(7)]
    return pts + [(t + ZOOM_HOLD, ZOOM), (t + ZOOM_HOLD + ZOOM_OUT, 1.0)]


def camera_points(plan: list, zooms: list, cam: str, c: M.Cut, face_at) -> tuple:
    """Points (échelle, tx, ty) d'une caméra : A = celui qui parle (plein écran ou haut), B = Juvon en bas pendant le partage."""
    scale, tx, ty = [], [], []

    def put(t, s, x, y):
        scale.append((round(t, 3), round(s, 4)))
        tx.append((round(t, 3), round(x, 1)))
        ty.append((round(t, 3), round(y, 1)))
    for m0, m1, who in plan:
        split = who == "gabe"
        if cam == "B":
            target, s, top, fy = "juvon", LISTEN_S, BOTTOM_START, LISTEN_FACE_Y
        else:
            target, s, top, fy = (who, SPLIT_S, 0, SPLIT_FACE_Y) if split else (who, FULL_S, 0, FULL_FACE_Y)
        own = [t for t in zooms if m0 <= t < m1] if cam == "A" else []
        steps = [m0 + TRACK_STEP * k for k in range(int((m1 - m0) / TRACK_STEP) + 1)]
        times = sorted({m0, m1 - .002, *steps, *[p for t in own for p, _z in zoom_curve(t) if m0 <= p < m1]})
        for t in times:
            z = 1.0
            for w in own:
                for (p0, z0), (p1, z1) in zip(zoom_curve(w), zoom_curve(w)[1:]):
                    if p0 <= t <= p1:
                        z = z0 + (z1 - z0) * (t - p0) / max(p1 - p0, 1e-3)
            put(t, *frame(face_at(target, raw_time(c, t)), s, top, fy, z))
    return scale, tx, ty


def raw_time(c: M.Cut, t: float) -> float:
    """Instant monté → instant du clip brut montré à l'image (segment qui contient t)."""
    for m0, m1, p in c.pics:
        if m0 <= t <= m1:
            return p + t - m0
    return c.pics[-1][2] + t - c.pics[-1][0]


def windows_css(plan: list, dur: float) -> str:
    """Fenêtres des deux caméras dans le temps : A plein écran ou haut, B bas ou cachée (coupes nettes)."""
    def keyframes(name, shapes):
        stops = []
        for (m0, m1, who), shape in zip(plan, shapes):
            stops += [f"{m0 / dur * 100:.4f}% {{ clip-path: {shape}; }}", f"{max(m1 - .002, m0) / dur * 100:.4f}% {{ clip-path: {shape}; }}"]
        return f"#win-{name} {{ animation: win-{name} {dur}s linear both; }}\n@keyframes win-{name} {{ {' '.join(stops)} }}"
    top = f"inset(0 0 {1920 - TOP_END}px 0)"
    bottom = f"inset({BOTTOM_START}px 0 0 0)"
    a = [top if who == "gabe" else "inset(0)" for _m0, _m1, who in plan]
    b = [bottom if who == "gabe" else "inset(1920px 0 0 0)" for _m0, _m1, who in plan]
    return keyframes("A", a) + "\n" + keyframes("B", b)


def build(n: int) -> None:
    spec, extra = F.CLIPS[n], PODCAST[n]
    raw = f"clip_{n:03d}"
    c = F.FreeCut(raw, [(a, b, a) for a, b in F.jump_cut(raw, spec["keep"])])
    plan = shots(c, extra["turns"])
    face_at = tracker(raw)
    ws, zooms, cursor = c.words(), [], 0.0
    for word in extra["zooms"]:
        cursor = F.find(ws, word, cursor)
        zooms.append(cursor)
        cursor += .01
    name = f"free_{n:03d}"
    soft.CANCUN_PROJECT = M.PROJECT
    soft.use_cancun()
    censored = soft.bleep_source(c.raw, name, soft.bleep_spans(c.raw))
    S.prepare_project(name)
    shutil.copy2(censored, S.OUT / "assets" / "video" / censored.name)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(censored), "-vn", "-ac", "2", "-ar", "48000",
                    str(S.OUT / "assets" / "sfx" / "voice.wav")], check=True)
    caps = S.captions(c.words(), c.dur, [], spec["tones"], soft.PROFANITY, top=CAPTION_TOP)
    cards, cursor = [], 0.0
    for i, (phrase, image, (x, y, w, h)) in enumerate(extra.get("cards", [])):
        cursor = F.find(ws, phrase, cursor)
        cards.append(K.card(f"card{i}", cursor - .05, min(cursor + CARD_SECONDS, c.dur), image, x, y, w, h, cursor,
                            photo=image.endswith(".jpg")))
    video = c.video(f"assets/video/{censored.name}", LEFT)
    cams = {"A": [video], "B": [video.replace('id="v', 'id="w')]}
    cameras = {}
    for cam in cams:
        scale, tx, ty = camera_points(plan, zooms, cam, c, face_at)
        cameras[cam] = S.Camera(origin=(540, 0), left=LEFT, scale=scale, tx=tx, ty=ty)
    sfx = sorted([(SFX_SWITCH, m0 - .03, -31) for m0, _m1, _w in plan[1:]] + [(SFX_ZOOM, t - ZOOM_IN, -33) for t in zooms]
                 + [(SFX_CARD, F.find(ws, ph), -29) for ph, _i, _b in extra.get("cards", [])],
                 key=lambda e: e[1])
    css = (pro.PRO_CSS + f"\n:root {{ --dur-all: {c.dur}s; }}\n" + house_style.HOUSE_CSS + house_style.topbar_css(spec["bar"])
           + PODCAST_CSS + K.MOTION_CSS + windows_css(plan, c.dur))
    html = S.page(name.replace("_", "-"), name, c.dur, cams, cameras, [], caps + "\n" + "\n".join(cards) + "\n" + house_style.tag(c.dur),
                  c.voice() + "\n" + S.sfx_tags(sfx), f"<span>{spec['bar']}</span>", css, windows=True)
    M.write(html, c, sfx)


if __name__ == "__main__":
    for key in (PODCAST if sys.argv[1] == "all" else [int(sys.argv[1])]):
        build(key)
