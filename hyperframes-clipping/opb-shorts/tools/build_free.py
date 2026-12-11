"""Les 12 clips de l'interview « From $12 hr To COMPLETE Financial Freedom With YouTube Automation » (Juvon et son élève Gabe),
en écran partagé : l'interview en haut (plan large, Juvon toujours visible), sous-titres au milieu, gameplay CS 1.6 muet en bas.
Usage : python tools/build_free.py 1   (ou 2 … 12, all ; ajouter « sans-gameplay » pour la version plein cadre de NOGP)

Les silences de plus de GAP_S entre deux mots sont coupés (jump cuts) pour raccourcir les clips ; `keep` liste les passages du
clip brut (clips_raw/clip_00X) qu'on garde, avant cette coupe."""
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import moti as M  # noqa: E402
import pro  # noqa: E402
import motion_kit as K  # noqa: E402
import house_style  # noqa: E402

M.PROJECT = Path(r"D:\clipping-system\projects\2026-10-30_from-12-hr-to-complete-financial-freedom")
GAMEPLAY = Path(r"C:\Users\Gigabyte\Downloads\POV markeloff vs. fnatic @ESWC NaVi CS 1.6 Demo.mp4")
GAP_S, PAD, SILENCE_DB = 0.35, 0.10, -35
FILLERS = {"mm", "hmm", "uh", "um", "mm-hmm"}
LEFT = -(S.SCALED_W - S.W) // 2
BAND_H, CAPTION_TOP, GAME_TOP = 600, 1138, 1400
# clés `juvon` (passages où Juvon parle, temps du clip brut) et `spark` (chiffres dits, hauteur 0..1) : motion_kit
WIDE, CLOSE = (.62, .66), (1.0, 1.04)
JUVON_X = 1          # Juvon est à gauche du plan large : x de son visage dans la vidéo à l'échelle 1
SPARK_BOX = (130, 250, 780, 140)   # gauche, haut, largeur, hauteur de la courbe dans le noir au-dessus de la barre de titre
SPLIT_CSS = f"""
#band {{ height: {BAND_H}px; }}
.gp {{ position: absolute; left: 0; top: {GAME_TOP}px; width: 1080px; height: {1920 - GAME_TOP}px; overflow: hidden; }}
.gp video {{ width: 1080px; height: {1920 - GAME_TOP}px; object-fit: cover; }}
.gp::before {{ content: ""; position: absolute; left: 0; right: 0; top: 0; height: 6px; background: #2BFF6B; z-index: 2; }}
"""

CLIPS = {
    1: dict(keep=[(3.7, 40.4), (61.2, 73.4), (76.0, 89.0)], hook=("my mom's struggling at home", "so I got my job"),
            tones={"mom": "gold", "struggling": "red", "target": "gold", "overnight": "red", "commend": "green", "character": "green"},
            bar="He did it for his family"),
    2: dict(keep=[(9.3, 39.5)], hook=("if someone else has done it", "why can't you"),
            tones={"someone": "gold", "preach": "green", "somebody": "gold", "reason": "red"}, bar="Somebody did it. Why not you?"),
    3: dict(keep=[(0.2, 28.0)], hook=("it seems simple", "but it's not easy"),
            tones={"simple": "green", "easy": "red", "overcomplicate": "red", "step": "gold"}, bar="Simple, not easy"),
    4: dict(keep=[(0.0, 31.0), (39.1, 61.2)], hook=("my first nine videos", "they had two views"),
            juvon=[(39.1, 61.2)], spark=[("11", .05), ("10k", .3), ("50k", .55), ("500k", 1.0)],
            tones={"two": "red", "11": "red", "500": "gold", "10k": "gold", "50k": "gold", "500k": "gold", "give": "red", "monetize": "green"},
            bar="From 11 views to 500K"),
    5: dict(keep=[(5.0, 37.0), (51.7, 66.4)], hook=("I'm still working a job", "5k plus"),
            kt=[(13.7, [("5k", "R", 60, 230, 220)])],
            tones={"5k": "gold", "crazy": "green", "life": "green", "job": "gold", "sacrifice": "red", "8k": "gold"},
            bar="$5K with a full-time job"),
    6: dict(keep=[(0.0, 20.2), (24.2, 56.5)], hook=("no doom scrolling", "an hour or two"),
            tones={"hour": "gold", "two": "gold", "5k": "gold", "tiktok": "red", "netflix": "red", "cut": "green", "simple": "green"},
            bar="1 to 2 hours a day"),
    7: dict(keep=[(0.0, 53.6)], hook=("went straight from", "5k to 15k"),
            kt=[(51.6, [("15k", "R", 60, 230, 220)])],
            tones={"sacrifice": "red", "better": "green", "change": "green", "5k": "gold", "15k": "gold", "money": "gold"},
            bar="From $5K to $15K"),
    8: dict(keep=[(0.0, 19.9), (28.6, 51.6)], hook=("took like a nap", "200k views in four hours"),
            kt=[(47.9, [("200k", "R", 60, 230, 220)])],
            tones={"viral": "green", "800k": "gold", "6": "gold", "flop": "red", "200k": "gold", "nap": "green"},
            bar="The video he thought would flop"),
    9: dict(keep=[(0.1, 19.0), (22.8, 46.3)], hook=("make money", "while I sleep"),
            tones={"life": "green", "changing": "green", "boys": "gold", "best": "green", "sleep": "gold", "money": "gold"},
            bar="His life changed"),
    10: dict(keep=[(0.2, 31.0), (47.6, 65.4)], hook=("we're all just", "regular people"),
             tones={"risk": "green", "regular": "gold", "knowledge": "green", "gap": "gold", "apply": "green"},
             bar="It's just a knowledge gap"),
    11: dict(keep=[(0.0, 19.8)], hook=("all the information in the world", "and do nothing with it"),
             tones={"action": "green", "information": "gold", "nothing": "red", "work": "green"}, bar="It's up to you"),
    12: dict(keep=[(15.8, 28.4), (30.9, 37.0), (40.7, 52.7)], hook=("your competition is", "so much smaller than you think"),
             tones={"competition": "gold", "smaller": "green", "bad": "red", "mindset": "green", "win": "green"},
             bar="Most people don't want it that bad"),
}

PRO_CAPTION_TOP = pro.CAPTION_TOP
# Version sans gameplay : bande vidéo de pro.py (y 520, 800 px), donc plan large un peu plus serré ; zooms plus fréquents.
NOGP_WIDE, NOGP_CLOSE = (.76, .80), (1.15, 1.2)
NOGP_FACTOR, NOGP_MIN_SEG = 1.12, .5
NOGP_CLOSE_TY = -150   # gros plan : le visage de Juvon remonte au tiers haut (le zoom part du haut de l'image)
POP_TOP = 200
# pops : (phrase dite, texte affiché, style, corps[, "flash"][, "bills"]) ; bw : (début, fin) en phrases ; punch : mots, dans l'ordre
NOGP = {
    4: dict(pops=[("two views", "2 VIEWS", "L", 170), ("monetize", "MONETIZED", "r", 150, "bills"),
                  ("nine videos", "9 VIDEOS", "R", 150), ("11 views", "11 VIEWS", "R", 150),
                  ("give up", "GIVE UP?", "w", 170, "flash")],
            bw=[("oh man", "traction")],
            punch=["two", "11", "10k", "50k", "500k", "monetize", "nine", "11", "give", "doesn't"]),
}


def silences(raw: str) -> list:
    """Silences mesurés sur le son du clip brut (ffmpeg silencedetect) : [(début, fin)]."""
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(M.PROJECT / "clips_raw" / f"{raw}_source.mp4"), "-af",
                          f"silencedetect=noise={SILENCE_DB}dB:d={GAP_S}", "-f", "null", "-"], capture_output=True, text=True,
                         errors="replace").stderr
    starts = [float(x.split("silence_start: ")[1].split()[0]) for x in log.splitlines() if "silence_start" in x]
    ends = [float(x.split("silence_end: ")[1].split()[0]) for x in log.splitlines() if "silence_end" in x]
    return list(zip(starts, ends))


def jump_cut(raw: str, keep: list) -> list:
    """Segments (début, fin) des passages `keep` sans les silences de plus de GAP_S ; PAD s de souffle gardées de chaque côté.
    Les instants de mots de Whisper se touchent : on mesure le silence sur le son, pas sur la transcription."""
    gaps = [(s0 + PAD, s1 - PAD) for s0, s1 in silences(raw) if s1 - s0 > GAP_S + 2 * PAD]
    segs = []
    for a, b in keep:
        cur = a
        for g0, g1 in gaps:
            if g1 <= cur or g0 >= b:
                continue
            if g0 > cur:
                segs.append((round(cur, 3), round(g0, 3)))
            cur = max(cur, g1)
        if b > cur:
            segs.append((round(cur, 3), round(b, 3)))
    return [(s0, s1) for s0, s1 in segs if s1 - s0 >= .25]


class FreeCut(M.Cut):

    def words(self) -> list:
        """Recolle les morceaux que Whisper sépare (« 6 » + « .5k », « nine » + « -to » + « -five ») et retire les sons d'écoute."""
        out = []
        for w in super().words():
            text = w["text"]
            if out and text[:1] in ".,-" and len(text) > 1 and not text.lower().strip(",.?!-") in FILLERS:
                out[-1] = {**out[-1], "text": out[-1]["text"] + text, "end": w["end"]}
            elif text.lower().strip(",.?!-") not in FILLERS:
                out.append(w)
        return out


def gameplay(n: int, dur: float) -> str:
    """Extrait muet du gameplay recadré (4:3 sans les bandes noires), un départ différent par clip."""
    out = S.ROOT / "assets" / "video" / f"gp_free_{n:03d}.mp4"
    if not out.is_file():
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{90 + (n - 1) * 115:.1f}", "-i", str(GAMEPLAY), "-t", f"{dur + .5:.2f}",
                        "-map", "0:v:0", "-an", "-vf", f"crop=1440:1080:240:0,scale=1080:810,crop=1080:{1920 - GAME_TOP}:0:{(810 - (1920 - GAME_TOP)) // 2},fps=30",
                        "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p", str(out)], check=True)
    (S.OUT / "assets" / "video").mkdir(parents=True, exist_ok=True)
    (S.OUT / "assets" / "video" / out.name).write_bytes(out.read_bytes())
    return (f'<div class="gp"><video id="gp" class="clip" src="assets/video/{out.name}" muted playsinline data-start="0" '
            f'data-duration="{dur:.3f}" data-media-start="0" data-track-index="9" data-volume="0"></video></div>')


def camera(cut: M.Cut, left: int, scale: list) -> S.Camera:
    """Plan large fixe : pas de suivi de visage (deux personnes) ; zoom 0,62 à 0,66, les deux restent dans le cadre."""
    return S.Camera(origin=(540, 0), left=left, scale=scale, follow=[])


def multicam_camera(focus: list, wide: tuple = None, close: tuple = None, factor: float = 1.1, min_seg: float = .8,
                    punches: list = (), close_ty: float = 0.0):
    """Caméra des clips avec la clé `juvon` : zoom alterné à chaque coupe, gros plan sur Juvon quand il parle (K.multicam),
    punch-in sur les instants `punches`."""
    def make(cut: M.Cut, left: int, _scale: list) -> S.Camera:
        scale, follow, ty = K.multicam(cut.starts, cut.dur, wide or WIDE, close or CLOSE, focus, JUVON_X, factor, min_seg, close_ty)
        return S.Camera(origin=(540, 0), left=left, scale=K.add_punches(scale, list(punches)), follow=follow, ty=ty)
    return make


def find(ws: list, phrase: str, after: float = 0.0) -> float:
    """Instant monté du premier mot de `phrase` dite après `after` (mots comparés sans ponctuation ni casse)."""
    want = phrase.lower().split()
    norm = [w["text"].lower().strip(",.?!") for w in ws]
    for k in range(len(ws) - len(want) + 1):
        if ws[k]["start"] >= after and norm[k:k + len(want)] == want:
            return ws[k]["start"]
    raise ValueError(f"« {phrase} » n'est pas dit après {after:.1f} s")


def pop_x(text: str, kind: str, fs: int) -> int:
    """Gauche d'un mot centré au-dessus de la barre de titre (largeur estimée : capitales Black ou serif doré)."""
    width = len(text) * fs * (.5 if kind == "R" else .72 * .64)
    return max(40, round((1080 - width) / 2))


def visual_hooks(c: M.Cut, spec: dict) -> tuple:
    """Accroches visuelles de la version sans gameplay : mots au-dessus de la barre (décodage, séparation, flash au besoin),
    billets, noir et blanc, d'après les phrases dites ; renvoie (calques, sons, instants de punch-in)."""
    ws, canvas, sfx, cursor = c.words(), [], [], 0.0
    for i, (phrase, text, kind, fs, *fx) in enumerate(spec.get("pops", [])):
        t = find(ws, phrase, cursor)
        cursor = t
        end = min(t + 1.7, c.dur)
        canvas.append(K.kt(f"pop{i}", t - .05, end, [(text, kind, pop_x(text, kind, fs), POP_TOP, fs, t)], scramble=(0,), hits=(0,)))
        if "flash" in fx:
            canvas.append(K.flash(f"popfl{i}", t))
            sfx += K.impact_sfx(t)
        else:
            sfx.append(("hit_soft", t, -29))
        if "bills" in fx:
            canvas.append(house_style.canvas_layer(f"bills{i}", t, min(t + 1.8, c.dur), S.bills(14, 5 + i, 540, 900)))
            sfx.append(("cash_register", t + .05, -30))
    for i, (p0, p1) in enumerate(spec.get("bw", [])):
        t0, t1 = find(ws, p0), find(ws, p1)
        canvas.append(M.bw(f"bwq{i}", t0, t1 + .6))
        sfx.append(("whoosh_cinematic", t0, -31))
    punches, cursor = [], 0.0
    for word in spec.get("punch", []):
        cursor = find(ws, word, cursor)
        punches.append(cursor)
        cursor += .01
    return canvas, sfx, punches


def spark_layer(c: M.Cut, points: list) -> tuple:
    """Courbe des chiffres dits : chaque étiquette est trouvée dans les mots du clip, dans l'ordre."""
    ws, found, k = c.words(), [], 0
    for label, height in points:
        while ws[k]["text"].lower().strip(",.?!") != label:
            k += 1
        found.append((label.upper(), height, ws[k]["start"]))
    a, b = found[0][2] - .3, min(found[-1][2] + 2.2, c.dur)
    return K.spark("spark", a, b, found, *SPARK_BOX), found


def build_nogp(n: int) -> None:
    """Version sans gameplay (essai demandé le 30 oct.) : l'interview occupe toute la bande vidéo, sous-titres à leur place
    habituelle, zooms plus nombreux et accroches visuelles de NOGP[n]."""
    spec, extra = CLIPS[n], NOGP[n]
    raw = f"clip_{n:03d}"
    c = FreeCut(raw, [(a, b, a) for a, b in jump_cut(raw, spec["keep"])])
    a = c.am
    canvas = [M.hook(*spec["hook"], 0, 2.8)]
    sfx = [("whoosh_simple", 2.75, -30)]
    if "spark" in spec:
        layer, found = spark_layer(c, spec["spark"])
        canvas.append(layer)
        sfx += [("click_tick", t, -30) for _l, _h, t in found[:-1]] + K.impact_sfx(found[-1][2])
        canvas.append(K.flash("flash0", found[-1][2]))
    hooks, hook_sfx, punches = visual_hooks(c, extra)
    focus = [(a(s0), min(a(s1), c.dur)) for s0, s1 in spec.get("juvon", [])]
    M.camera = multicam_camera(focus, NOGP_WIDE, NOGP_CLOSE, NOGP_FACTOR, NOGP_MIN_SEG, punches, NOGP_CLOSE_TY)
    pro.CAPTION_TOP = PRO_CAPTION_TOP
    sfx = sorted(sfx + hook_sfx, key=lambda e: e[1])
    html = M.build(f"free_{n:03d}", c, LEFT, [(0, 1.0)], [], canvas + hooks, spec["tones"], sfx, spec["bar"], K.MOTION_CSS)
    M.write(html, c, sfx)


def build(n: int) -> None:
    spec = CLIPS[n]
    raw = f"clip_{n:03d}"
    c = FreeCut(raw, [(a, b, a) for a, b in jump_cut(raw, spec["keep"])])
    a = c.am
    scale = [(0, .62), (c.dur, .66)]
    canvas = [M.hook(*spec["hook"], 0, 2.8)]
    sfx = [("whoosh_simple", 2.75, -30)]
    for i, (t, items) in enumerate(spec.get("kt", [])):
        m = a(t)
        canvas.append(M.kt(f"kt{i}", m - .1, min(m + 1.8, c.dur), [(w, k, x, y, fs, m) for w, k, x, y, fs in items]))
        sfx.append(("hit_soft", m, -30))
    if "spark" in spec:
        layer, found = spark_layer(c, spec["spark"])
        canvas.append(layer)
        sfx += [("click_tick", t, -30) for _l, _h, t in found[:-1]] + K.impact_sfx(found[-1][2])
        canvas.append(K.flash("flash0", found[-1][2]))
    M.camera = multicam_camera([(a(s0), min(a(s1), c.dur)) for s0, s1 in spec["juvon"]]) if "juvon" in spec else camera
    pro.CAPTION_TOP = CAPTION_TOP
    name = f"free_{n:03d}"
    sfx = sorted(sfx, key=lambda e: e[1])
    html = M.build(name, c, LEFT, scale, [], canvas + ["__GP__"], spec["tones"], sfx, spec["bar"], SPLIT_CSS + K.MOTION_CSS)
    M.write(html.replace("__GP__", gameplay(n, c.dur)), c, sfx)


if __name__ == "__main__":
    nogp = "sans-gameplay" in sys.argv
    for key in ((NOGP if nogp else CLIPS) if sys.argv[1] == "all" else [int(sys.argv[1])]):
        (build_nogp if nogp else build)(key)
