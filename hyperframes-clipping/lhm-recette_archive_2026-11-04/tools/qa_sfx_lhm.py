"""Contrôle du mixage réel des bruitages d'un clip LHM : l'audio du rendu (avant mastering) est comparé à la voix seule ; la
différence est la couche de bruitages telle qu'elle est vraiment dans la vidéo.
    python tools/qa_sfx_lhm.py 01a          un clip (détail de chaque son)
    python tools/qa_sfx_lhm.py all          tous les clips : résumé et liste de ceux à refaire
Lit clips/lhm_<id>/renders/lhm_<id>_v1.mp4, clips/lhm_<id>/assets/sfx/voice.wav et review/sfx/lhm_<id>.txt (écrit par
sfx_lhm.plan). Pour chaque son : niveau réel, marge sous la voix locale, position du pic ; puis bruit hors bruitages.
Règle vérifiée : chaque son reste à au moins MARGIN_DB sous la voix locale, définie comme dans sfx_lhm.local_level (skill
sound-design : 6 dB, tolérance 0,5 dB)."""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sfx_lhm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SR = 48000
MARGIN_DB, TOLERANCE_DB, NOISE_LIMIT_DB = 6.0, .5, -62.0
END_S, OUTRO_CLEAR = 2.4, .6          # carte de fin (build_lhm.END_S) et zone où seuls la houle et le tintement ont un son
LINE = re.compile(r"^\s+(?P<start>[\d.]+) s\s+pic\s+(?P<t>[\d.]+) s\s+(?P<role>\w+)\s+(?P<sound>\S+)\s+gain\s+(?P<gain>[-+\d.]+) dB")


def load(path: Path) -> np.ndarray:
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)


def db(x: float) -> float:
    return 20 * np.log10(max(float(x), 1e-9))


def align(render: np.ndarray, voice: np.ndarray) -> int:
    """Décalage (échantillons) du rendu par rapport à la voix : corrélation des 10 premières secondes, ± 0,25 s."""
    n = min(len(render), len(voice), 10 * SR)
    a, b = render[:n].mean(axis=1), voice[:n].mean(axis=1)
    size = 1 << (2 * n - 1).bit_length()
    corr = np.fft.irfft(np.fft.rfft(a, size) * np.conj(np.fft.rfft(b, size)), size)
    lags = np.concatenate([np.arange(0, SR // 4), np.arange(-SR // 4, 0)])
    window = np.concatenate([corr[:SR // 4], corr[-SR // 4:]])
    return int(lags[int(np.argmax(window))])


def sfx_duration(clip: Path, sound: str) -> float:
    base, _, speed = sound.partition("@")
    stem = f"lhm2_{sound}" if sound in sfx_lhm.RECIPES else f"lhm_{base}" + (f"_{round(float(speed) * 100)}" if speed else "")
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                          str(clip / "assets" / "sfx" / f"{stem}.wav")], capture_output=True, text=True).stdout
    return float(out.strip())


def measure(clip_id: str) -> dict:
    """Mesures du mixage réel : lignes de détail, marge minimale, bruit hors bruitages, sons placés dans la zone de la carte de fin."""
    clip = ROOT / "clips" / f"lhm_{clip_id}"
    render = load(clip / "renders" / f"lhm_{clip_id}_v1.mp4")
    voice = load(clip / "assets" / "sfx" / "voice.wav")
    lag = align(render, voice)
    render = render[lag:] if lag > 0 else np.pad(render, ((-lag, 0), (0, 0)))
    n = min(len(render), len(voice))
    render, voice = render[:n], voice[:n]
    gain = float((render * voice).sum() / max((voice * voice).sum(), 1e-12))
    residual = (render - gain * voice).mean(axis=1)
    levels = sfx_lhm.voice_levels(clip / "assets" / "sfx" / "voice.wav")
    speech = sfx_lhm.speech_level(levels)
    lines = [f"lhm_{clip_id} : décalage {lag / SR * 1000:+.0f} ms, gain de la voix dans le rendu {db(gain):+.2f} dB"]
    events = [m.groupdict() for m in (LINE.match(line) for line in (ROOT / "review" / "sfx" / f"lhm_{clip_id}.txt")
                                      .read_text(encoding="utf-8").splitlines()) if m]
    mask = np.ones(n, dtype=bool)
    worst, late, clash = 99.0, [], []
    card = re.search(r'id="endc"[^>]*data-start="([\d.]+)"', (clip / "index.html").read_text(encoding="utf-8"))
    end_card = float(card.group(1)) if card else n / SR - END_S          # début réel de la carte de fin
    for e in events:
        start, peak_t = float(e["start"]), float(e["t"])
        length = sfx_duration(clip, e["sound"])
        a, b = int(start * SR), min(int((start + length + .05) * SR), n)
        mask[max(a - int(.05 * SR), 0):b + int(.05 * SR)] = False
        seg = residual[a:b]
        env = np.sqrt(np.convolve(seg ** 2, np.ones(480) / 480, mode="same"))
        active = seg[env > env.max() / 10]
        in_pause = e["role"] == "fah"
        active_db, peak_db = db(np.sqrt((active ** 2).mean())), db(np.abs(seg).max())
        if in_pause:
            active_db = sfx_lhm.sustained_db(seg)      # son tenu : sa partie forte (300 ms), pas la moyenne de toute sa durée
        found_t = start + float(np.argmax(env)) / SR
        local = sfx_lhm.phrase_level(levels, found_t, speech) if in_pause else sfx_lhm.local_level(levels, found_t, speech)
        margin = local - active_db
        worst = min(worst, margin)
        if in_pause and (levels[int(start * 10):int((start + sfx_lhm.FAH_CLEAR_S) * 10)] > sfx_lhm.VOICED_DB).any():
            clash.append(f"faah à {start:.2f} s")
        if e["role"] not in ("end", "swell") and peak_t >= end_card - OUTRO_CLEAR:
            late.append(f"{e['role']} à {peak_t:.2f} s")
        lines.append(f"  {start:6.2f} s  {e['role']:10s} {e['sound']:17s} niveau réel {active_db:6.1f} dB (crête {peak_db:6.1f})  "
                     f"voix locale {local:6.1f} dB  marge {margin:5.1f} dB  pic à {found_t:6.2f} s (visé {peak_t:6.2f} s)")
    floor = db(np.sqrt((residual[mask] ** 2).mean())) if mask.any() else float("nan")
    return dict(lines=lines, worst=worst, floor=floor, count=len(events), late=late, clash=clash,
                ok=worst >= MARGIN_DB - TOLERANCE_DB and floor <= NOISE_LIMIT_DB and not late and not clash)


def main(args: list) -> int:
    ids = sorted(p.stem.removeprefix("lhm_") for p in (ROOT / "review" / "sfx").glob("lhm_*.txt")) if args == ["all"] else args
    redo = []
    for clip_id in ids:
        r = measure(clip_id)
        if args != ["all"]:
            print(chr(10).join(r["lines"]))
        print(f"  lhm_{clip_id} : {r['count']} sons, marge minimale {r['worst']:.1f} dB, bruit hors bruitages {r['floor']:.1f} dB"
              + (f", dans la zone de fin : {', '.join(r['late'])}" if r["late"] else "")
              + (f", sur la voix : {', '.join(r['clash'])}" if r["clash"] else "") + ("  → ok" if r["ok"] else "  → À REFAIRE"))
        if not r["ok"]:
            redo.append(clip_id)
    if args == ["all"]:
        print("à refaire : " + (" ".join(redo) if redo else "aucun"))
    return 1 if redo else 0


if __name__ == "__main__":
    sys.exit(main([a.removeprefix("lhm_") for a in sys.argv[1:]]))
