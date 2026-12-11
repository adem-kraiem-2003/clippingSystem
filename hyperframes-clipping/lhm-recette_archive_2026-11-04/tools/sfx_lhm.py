"""Bruitages légers et professionnels des clips LHM (demande du 2 nov. : « légèrement et professionnellement »).

Règles (skill smart-clipping-motion-design/references/sound-design.md, guides de montage web) :
  - un son par événement visuel (jamais sans raison éditoriale) : transition de l'ouverture à froid, entrée de l'accroche,
    cartouche de nom, mot fort (zoom d'impact), zoom de coupe, carte de fin ;
  - toujours sous la voix : la crête de chaque son est réglée par rapport au niveau de parole du clip, puis ramenée à
    VOICE_MARGIN_DB sous la voix locale (75e centile de la voix sur ± 0,4 s autour du pic) ;
  - des sons courts et propres : grave coupé (il ne trouble pas la voix), aigus adoucis, fondu d'entrée de 3 ms et de sortie ;
  - le pic du son tombe sur l'image de l'événement ; plusieurs variantes d'un même son (hauteur ±8-12 %) tournent pour qu'aucun
    n'arrive deux fois de suite à l'identique ; au plus MAX_IN_WINDOW sons par fenêtre de WINDOW_S secondes ;
  - jamais de musique (la voix d'origine reste seule avec ces touches discrètes).
Appelé par build_lhm.py : plan(...) renvoie les événements (nom du fichier, début, niveau moyen visé) pour shorts.sfx_tags."""
import re
import subprocess
import sys
import zlib
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402

SR = 48000
MIN_PEAK_GAP, SAME_SOUND_GAP, WINDOW_S, MAX_IN_WINDOW = .45, 8.0, 10.0, 3
PAIR_SAFETY_DB = 1.0           # la somme houle + tintement est modélisée à ± 0,5 dB près : un décibel de plus pour tenir les 6 dB mesurés
OUTRO_CLEAR = .6               # aucun son d'événement dans les dernières secondes : la carte de fin (houle + tintement) est seule
VOICE_MARGIN_DB = 6.0         # un son reste au moins 6 dB sous la voix locale (règle du skill)
LOCAL_S = .4                   # fenêtre de voix locale : ± 0,4 s autour du pic du son
FLOOR_DB = -50                 # sous ce niveau (RMS de 100 ms) : silence, pas de parole
VOICED_DB = -45                # pas de 100 ms comptés comme voix pour la voix locale (écarte souffles et bruit de salle)
FILTERS = {                    # (haut-passe Hz, bas-passe Hz) par son de la bibliothèque
    "whoosh_simple": (160, 11000), "ov_air_swoosh": (180, 10000), "ui_swipe_in": (200, 10000), "ui_swipe_out": (200, 10000),
    "whoosh_soft": (160, 10000), "hit_light": (70, 5000), "tink_glass": (500, 9000), "whoosh_reverse": (180, 9000),
}
# rôle -> fichiers (« nom@vitesse » = variante plus grave ou plus aiguë), crête visée par rapport au niveau de parole (dB),
# priorité (0 = gardé en premier), nombre maximal par clip, écart minimal entre deux sons du même rôle (s)
ROLES = {
    "end":        dict(files=["tink_glass"], rel=-3, pri=0),
    "transition": dict(files=["whoosh_simple", "ov_air_swoosh"], rel=0, pri=1),
    "punch":      dict(files=["hit_light", "hit_light@0.88", "hit_light@1.12"], rel=-2, pri=2),
    "hook":       dict(files=["ov_air_swoosh", "whoosh_simple"], rel=-3, pri=3),
    "swell":      dict(files=["whoosh_reverse"], rel=-6, pri=4),
    "tag":        dict(files=["ui_swipe_in"], rel=-6, pri=5, limit=2),
    "jump":       dict(files=["ui_swipe_out", "whoosh_soft", "ui_swipe_out@0.92"], rel=-8, pri=6, limit=3, gap=5.0),
}
_STATS = {}


# ---------------------------------------------------------------------------------------------- sons
def _probe(path: Path) -> tuple:
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=sample_rate:format=duration",
                          "-of", "csv=p=0", str(path)], capture_output=True, text=True).stdout.split()
    rate, dur = out[0].split(",")[0], out[-1].split(",")[-1]
    return int(rate), float(dur)


def _source(base: str) -> Path:
    for folder in (S.ROOT / "assets" / "sfx_web", S.ROOT / "assets" / "sfx", S.SFX_LIBRARY):
        if (folder / f"{base}.wav").is_file():
            return folder / f"{base}.wav"
    raise FileNotFoundError(f"son « {base} » introuvable")


def _samples(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)


def _db(x: float) -> float:
    return 20 * np.log10(max(float(x), 1e-9))


def prepare(sound: str) -> tuple:
    """Fichier traité du son dans le projet du clip (assets/sfx/lhm_<nom>.wav) et ses mesures : (nom sans extension, mesures)."""
    base, _, speed = sound.partition("@")
    rate = float(speed) if speed else 1.0
    stem = f"lhm_{base}" + (f"_{round(rate * 100)}" if speed else "")
    out = S.OUT / "assets" / "sfx" / f"{stem}.wav"
    if not out.is_file():
        src = _source(base)
        src_rate, dur = _probe(src)
        hp, lp = FILTERS[base]
        length = dur / rate
        fade_out = min(.06, length * .3)
        chain = ([f"asetrate={src_rate * rate:.0f}"] if speed else []) + [
            f"aresample={SR}", f"highpass=f={hp}", f"lowpass=f={lp}", "afade=t=in:st=0:d=0.003",
            f"afade=t=out:st={length - fade_out:.4f}:d={fade_out:.4f}"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", ",".join(chain), "-ar", str(SR), "-ac", "2", str(out)],
                       check=True)
    if stem not in _STATS:
        x = _samples(out)
        mono = x.mean(axis=1)
        env = np.sqrt(np.convolve(mono ** 2, np.ones(480) / 480, mode="same"))
        active = mono[env > env.max() / 10]
        spectrum = np.abs(np.fft.rfft(active * np.hanning(len(active))))
        freqs = np.fft.rfftfreq(len(active), 1 / SR)
        _STATS[stem] = dict(dur=len(x) / SR, peak_db=_db(np.abs(x).max()), peak_t=float(np.argmax(env)) / SR,
                            active_db=_db(np.sqrt((active ** 2).mean())),
                            centroid=float((spectrum * freqs).sum() / max(spectrum.sum(), 1e-9)))
    return stem, _STATS[stem]


# ---------------------------------------------------------------------------------------------- voix
def voice_levels(voice: Path) -> np.ndarray:
    """RMS (dB) de la voix par pas de 100 ms."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(voice), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, dtype=np.float32)
    n = len(a) // 1600
    return 20 * np.log10(np.sqrt((a[:n * 1600].reshape(n, 1600) ** 2).mean(axis=1)) + 1e-9)


def speech_level(levels: np.ndarray) -> float:
    return float(np.percentile(levels[levels > FLOOR_DB], 75))


def local_level(levels: np.ndarray, t: float, speech: float) -> float:
    """Voix autour de t : 75e centile des pas de 100 ms voisés (les passages forts sont ceux qui masquent le son)."""
    window = levels[max(int((t - LOCAL_S) * 10), 0):int((t + LOCAL_S) * 10) + 1]
    window = window[window > VOICED_DB]
    return float(np.percentile(window, 75)) if len(window) else speech


# ---------------------------------------------------------------------------------------------- plan
def pair_active_db(pair: list) -> float:
    """Niveau (dB) du mélange réel de la houle et du tintement, mesuré comme qa_sfx_lhm : somme des deux sons à leurs gains et à
    leurs places, puis RMS de la partie active (à moins de 20 dB du maximum) dans la fenêtre de chacun ; le plus fort des deux."""
    t0 = min(r["start"] for r in pair)
    buf = np.zeros(int((max(r["start"] + r["st"]["dur"] for r in pair) - t0 + .2) * SR))
    for r in pair:
        x = _samples(S.OUT / "assets" / "sfx" / f"{r['stem']}.wav").mean(axis=1) * 10 ** (r["gain"] / 20)
        a = int((r["start"] - t0) * SR)
        buf[a:a + len(x)] += x
    worst = -200.0
    for r in pair:
        a = int((r["start"] - t0) * SR)
        seg = buf[a:a + int((r["st"]["dur"] + .05) * SR)]
        env = np.sqrt(np.convolve(seg ** 2, np.ones(480) / 480, mode="same"))
        worst = max(worst, _db(np.sqrt((seg[env > env.max() / 10] ** 2).mean())))
    return worst


def _crowded(times: list) -> bool:
    times = sorted(times)
    return any(times[i + MAX_IN_WINDOW] - times[i] < WINDOW_S for i in range(len(times) - MAX_IN_WINDOW))


def choose(accepted: list, role: str, t: float):
    """Premier fichier du rôle qui n'est pas déjà passé dans les SAME_SOUND_GAP dernières ou prochaines secondes."""
    for sound in ROLES[role]["files"]:
        if all(not (a["sound"] == sound and abs(a["t"] - t) < SAME_SOUND_GAP) for a in accepted):
            return sound
    return None


def select(candidates: list, dur: float) -> list:
    """Événements gardés (priorité d'abord) : écart minimal, au plus MAX_IN_WINDOW par fenêtre, limites par rôle, rotation."""
    accepted = []
    for role, t in sorted(candidates, key=lambda c: (ROLES[c[0]]["pri"], c[1])):
        spec = ROLES[role]
        same_role = [a for a in accepted if a["role"] == role]
        if not 0 <= t <= dur - .2 or len(same_role) >= spec.get("limit", 99):
            continue
        if role != "swell" and any(abs(t - a["t"]) < MIN_PEAK_GAP for a in accepted):
            continue
        if any(abs(t - a["t"]) < spec.get("gap", 0) for a in same_role):
            continue
        if role != "swell" and _crowded([a["t"] for a in accepted if a["role"] != "swell"] + [t]):
            continue
        sound = choose(accepted, role, t)
        if sound:
            accepted.append(dict(role=role, t=t, sound=sound))
    return sorted(accepted, key=lambda a: a["t"])


def plan(clip: str, dur: float, cold_dur: float, hook_end: float, tags: list, punches: list, jumps: list, end_at: float,
         voice: Path) -> list:
    """Événements [(fichier, début, niveau moyen visé en dB)] pour shorts.sfx_tags ; écrit review/sfx/<clip>.txt.
    hook_end = fin de l'accroche (pas de son de cartouche avant : la transition ou l'accroche occupe déjà ce moment) ;
    tags = débuts des cartouches de nom ; punches = instants des zooms d'impact ; jumps = instants des zooms de coupe
    (le cadre se resserre à une coupe sur deux : indices pairs) ; end_at = début de la carte de fin."""
    candidates = [("transition", cold_dur)] if cold_dur else [("hook", .3)]
    candidates += [("tag", s + .05) for s in tags if s >= hook_end] + [("punch", t - .07) for t in punches]
    candidates += [("jump", c) for k, c in enumerate(jumps) if k % 2 == 0]
    candidates.append(("end", end_at))
    candidates = [c for c in candidates if c[0] == "end" or c[1] < end_at - OUTRO_CLEAR]     # la carte de fin a son seul son
    events = select(candidates, dur)
    if any(e["role"] == "end" for e in events):
        events.append(dict(role="swell", t=end_at, sound="whoosh_reverse"))        # la houle inversée culmine sur la carte de fin
    (S.OUT / "assets" / "sfx" / "_levels.json").unlink(missing_ok=True)
    levels = voice_levels(voice)
    speech = speech_level(levels)
    prepared = {e["sound"]: prepare(e["sound"]) for e in events}
    means = S.sfx_levels(sorted(stem for stem, _s in prepared.values()))
    out, lines = [], [f"{clip} : niveau de parole {speech:.1f} dB (RMS 100 ms, 75e centile), {len(events)} sons"]
    rows = []
    for e in sorted(events, key=lambda e: e["t"]):
        stem, st = prepared[e["sound"]]
        local = local_level(levels, e["t"], speech)
        gain = min(speech + ROLES[e["role"]]["rel"] - st["peak_db"], local - VOICE_MARGIN_DB - st["active_db"], 0.0)
        rows.append(dict(e=e, stem=stem, st=st, local=local, gain=gain, start=max(e["t"] - st["peak_t"], 0.0)))
    pair = [r for r in rows if r["e"]["role"] in ("end", "swell")]
    if len(pair) == 2:        # la houle et le tintement culminent ensemble : leurs niveaux s'additionnent, on les règle ensemble
        deficit = pair_active_db(pair) - (pair[0]["local"] - VOICE_MARGIN_DB - PAIR_SAFETY_DB)
        for r in pair:
            r["gain"] -= max(deficit, 0.0)
        for r in pair:
            r["margin"] = pair[0]["local"] - pair_active_db(pair)   # affichée : 7 dB visés, 6 exigés
    for r in rows:
        e, st = r["e"], r["st"]
        if r["start"] + st["dur"] > dur:
            continue
        out.append((r["stem"], round(r["start"], 3), round(means[r["stem"]]["mean_db"] + r["gain"], 2)))
        margin = r.get("margin", r["local"] - (st["active_db"] + r["gain"]))
        lines.append(f"  {r['start']:6.2f} s  pic {e['t']:6.2f} s  {e['role']:10s} {e['sound']:17s} gain {r['gain']:+6.1f} dB  "
                     f"marge sous la voix {margin:5.1f} dB  (voix locale {r['local']:.1f} dB, "
                     f"centre spectral {st['centroid']:.0f} Hz)")
    report = S.ROOT / "review" / "sfx"
    report.mkdir(parents=True, exist_ok=True)
    (report / f"{clip}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return sorted(out, key=lambda e: e[1])


# ---------------------------------------------------------------------------------------------- version 2 (prototype 01f2)
# Sons choisis d'après la carte des moments (beats_lhm), plus jamais sur les coupes. Chaque recette part d'un son de la
# bibliothèque, sans téléchargement : (fichier source, haut-passe, bas-passe, durée gardée en s ou None).
RECIPES = {
    "smooth_whoosh": ("whoosh_soft", 160, 10000, None), "air_whoosh": ("ov_air_swoosh", 180, 10000, None),
    "sub_hit": ("boom_low", 30, 220, .7), "soft_impact": ("hit_light", 70, 5000, None),
    "reveal_impact": ("hit_punch_medium", 60, 6000, None), "short_riser": ("rise_power_c", 150, 9000, None),
    "soft_pop": ("ov_pop_drip", 250, 9000, None), "comic_pop": ("pop_bubble", 200, 9000, None),
    "scratch": ("record_scratch", 120, 9000, .35), "end_tink": ("tink_glass", 500, 9000, None),
    "end_chime": ("chime_two", 300, 9000, None),
    "fah": ("fah_1", 120, 10000, 1.25),      # mème « faah » (Myinstants, licence inconnue : assets/sfx_web/LICENSES.md)
}
# rôle -> recettes en rotation, crête visée sous la crête locale de la voix (dB), priorité, nombre maximal
ROLES_V2 = {
    "transition": (["smooth_whoosh", "air_whoosh"], 12, 0, 1),
    "statement": (["sub_hit"], 8, 1, 2),
    "payoff": (["soft_impact", "reveal_impact"], 11, 1, 2),
    "riser": (["short_riser"], 14, 2, 1),      # choisie après la chute qu'elle annonce (paire autorisée)
    "humor": (["comic_pop", "scratch"], 10, 2, 1),
    "end": (["end_tink", "end_chime", "soft_pop"], 13, 3, 1),
    "tag": (["soft_pop"], 16, 4, 1),
    "fah": (["fah"], 6, 1, 1),                  # après une phrase « shock », dans la vraie pause qui suit (demande du 3 nov.)
}
MAX_SOUNDS_V2, GAP_V2 = 6, 2.0
END_SOUNDS = ["end_tink", "end_chime", "soft_pop", None]      # fin du clip selon son nom (une fin sur quatre est muette) : plus de signature unique
FAH_CLEAR_S = .6                # partie forte du « faah » : elle doit tomber entièrement dans une pause sans voix
PHRASE_S = 2.5                  # voix de référence d'un son posé dans une pause : la phrase qui précède
SHORT_TERM_S = .3               # fenêtre du niveau d'un son tenu (sustained_db)


def sustained_db(mono: np.ndarray) -> float:
    """Niveau (dB) d'un son tenu : RMS le plus fort sur une fenêtre glissante de SHORT_TERM_S s. La moyenne sur toute la durée
    sous-estime de 5 à 6 dB la partie forte d'un son qui décroît, comme le « faah » : la marge sous la voix serait fausse."""
    win = min(int(SHORT_TERM_S * SR), len(mono))
    total = np.concatenate([[0.0], np.cumsum(mono.astype(np.float64) ** 2)])
    power = (total[win:] - total[:-win]) / win
    return float(10 * np.log10(power[::SR // 20].max() + 1e-18))


def prepare_recipe(name: str) -> tuple:
    """Fichier traité d'une recette dans le projet du clip (assets/sfx/lhm2_<recette>.wav) et ses mesures."""
    base, hp, lp, keep = RECIPES[name]
    stem = f"lhm2_{name}"
    out = S.OUT / "assets" / "sfx" / f"{stem}.wav"
    if not out.is_file():
        src = _source(base)
        _rate, dur = _probe(src)
        length = min(dur, keep) if keep else dur
        fade_out = min(.25 if keep else .06, length * .4)
        chain = [f"atrim=0:{length:.3f}", f"aresample={SR}", f"highpass=f={hp}", f"lowpass=f={lp}", "afade=t=in:st=0:d=0.003",
                 f"afade=t=out:st={length - fade_out:.4f}:d={fade_out:.4f}"]
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-af", ",".join(chain), "-ar", str(SR), "-ac", "2", str(out)],
                       check=True)
    if stem not in _STATS:
        x = _samples(out)
        mono = x.mean(axis=1)
        env = np.sqrt(np.convolve(mono ** 2, np.ones(480) / 480, mode="same"))
        active = mono[env > env.max() / 10]
        _STATS[stem] = dict(dur=len(x) / SR, peak_db=_db(np.abs(x).max()), peak_t=float(np.argmax(env)) / SR,
                            active_db=_db(np.sqrt((active ** 2).mean())), loud_db=sustained_db(mono), centroid=0.0)
    return stem, _STATS[stem]


def voice_peaks(voice: Path) -> np.ndarray:
    """Crête (dB) de la voix par pas de 100 ms."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(voice), "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = np.abs(np.frombuffer(raw, dtype=np.float32))
    n = len(a) // 1600
    return 20 * np.log10(a[:n * 1600].reshape(n, 1600).max(axis=1) + 1e-9)


def phrase_window(t: float) -> tuple:
    return max(int((t - PHRASE_S) * 10), 0), int(t * 10) + 1


def phrase_level(levels: np.ndarray, t: float, speech: float) -> float:
    """Voix de la phrase qui précède t (75e centile des pas de 100 ms voisés sur PHRASE_S s) : un son posé dans une pause n'a
    plus de voix à ± 0,4 s, la fenêtre locale ne contient alors que la fin d'un mot et la marge de 6 dB le rendrait inaudible."""
    a, b = phrase_window(t)
    window = levels[a:b][levels[a:b] > VOICED_DB]
    return float(np.percentile(window, 75)) if len(window) else speech


def pause_start(levels: np.ndarray, t: float):
    """Début (s) de la première pause de FAH_CLEAR_S s sans voix qui commence entre t - 0,3 et t + 0,5 s (les instants de
    Whisper sont décalés de 0,2 à 0,4 s) ; None si la phrase est suivie de parole."""
    steps = round(FAH_CLEAR_S * 10)
    for k in range(max(int((t - .3) * 10), 0), int((t + .5) * 10) + 1):
        quiet = levels[k:k + steps]
        if len(quiet) == steps and (quiet < VOICED_DB).all():
            return k / 10 + .05
    return None


def plan_v2(clip: str, dur: float, candidates: list, voice: Path) -> list:
    """candidates = [(rôle, instant du pic)] proposés par build_lhm d'après les moments ; renvoie les événements pour sfx_tags
    et écrit review/sfx/<clip>.txt (même format que plan, lu par qa_sfx_lhm)."""
    chosen, used = [], set()
    for role, t in sorted(candidates, key=lambda c: (ROLES_V2[c[0]][2], c[1])):
        files, _off, _pri, limit = ROLES_V2[role]
        if role == "end":
            pick = END_SOUNDS[zlib.crc32(re.sub(r"3$", "2", clip).encode()) % len(END_SOUNDS)]   # une version 3 garde le son de fin de sa version 2
            if pick is None:
                continue
            files = [pick]
        if not 0 <= t <= dur - .2 or sum(1 for c in chosen if c["role"] == role) >= limit or len(chosen) >= MAX_SOUNDS_V2:
            continue
        pair = role == "riser" and any(c["role"] in ("statement", "payoff") and 0 < c["t"] - t < .2 for c in chosen)
        if not pair and any(abs(t - c["t"]) < GAP_V2 for c in chosen):
            continue
        sound = next((f for f in files if f not in used), None)
        if sound:
            used.add(sound)
            chosen.append(dict(role=role, t=t, sound=sound))
    (S.OUT / "assets" / "sfx" / "_levels.json").unlink(missing_ok=True)
    levels, peaks = voice_levels(voice), voice_peaks(voice)
    speech = speech_level(levels)
    voiced_peaks = peaks[levels > FLOOR_DB]
    peak_ref = float(np.percentile(voiced_peaks, 75))
    prepared = {c["sound"]: prepare_recipe(c["sound"]) for c in chosen}
    means = S.sfx_levels(sorted(stem for stem, _s in prepared.values()))
    out, lines = [], [f"{clip} : niveau de parole {speech:.1f} dB, crête de parole {peak_ref:.1f} dB, {len(chosen)} sons (v2)"]
    for c in sorted(chosen, key=lambda c: c["t"]):
        stem, st = prepared[c["sound"]]
        t, in_pause = c["t"], c["role"] == "fah"
        if in_pause:
            pause = pause_start(levels, t)
            if pause is None:
                lines.append(f"  faah sauté à {t:.2f} s : pas de pause de {FAH_CLEAR_S:.1f} s sans voix après la phrase")
                continue
            t = pause + st["peak_t"]
        a, b = phrase_window(t) if in_pause else (max(int((t - .6) * 10), 0), int((t + .6) * 10) + 1)
        window, lw = peaks[a:b], levels[a:b]
        local_peak = float(window[lw > VOICED_DB].max()) if (lw > VOICED_DB).any() else peak_ref
        local = phrase_level(levels, t, speech) if in_pause else local_level(levels, t, speech)
        level = st["loud_db"] if in_pause else st["active_db"]
        gain = min(local_peak - ROLES_V2[c["role"]][1] - st["peak_db"], local - VOICE_MARGIN_DB - level, 0.0)
        start = max(t - st["peak_t"], 0.0)
        if start + st["dur"] > dur:
            continue
        out.append((stem, round(start, 3), round(means[stem]["mean_db"] + gain, 2)))
        lines.append(f"  {start:6.2f} s  pic {t:6.2f} s  {c['role']:10s} {c['sound']:17s} gain {gain:+6.1f} dB  "
                     f"marge sous la voix {local - (level + gain):5.1f} dB  "
                     f"({'voix de la phrase' if in_pause else 'voix locale'} {local:.1f} dB, crête locale {local_peak:.1f} dB)")
    report = S.ROOT / "review" / "sfx"
    report.mkdir(parents=True, exist_ok=True)
    (report / f"{clip}.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    return sorted(out, key=lambda e: e[1])
