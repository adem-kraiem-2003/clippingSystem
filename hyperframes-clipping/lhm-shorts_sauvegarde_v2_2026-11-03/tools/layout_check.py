"""Contrôle de mise en page : un texte à l'écran (S.ktype) ne doit pas toucher la barre de titre ni la barre de progression.
house_style.kt les replace déjà (fit_above_bar) ; ce contrôle relit la composition finale pour confirmer.

    python tools/layout_check.py                  # les 10 clips finals
    python tools/layout_check.py pro_001b         # un clip

Lit clips/<nom>/index.html, estime l'encre de chaque mot (la boîte de .kt est plus haute que les lettres) et signale ceux dont
l'encre chevauche la zone y = 446 à 522 (texte de la barre de titre à y = 452, progression à y = 514). Renvoie 1 s'il y a des
chevauchements ; check_rules.py appelle layout_problems(html)."""
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from house_style import BAR_ZONE_BOTTOM, BAR_ZONE_TOP, ink_span  # noqa: E402

FINALS = ["pro_001", "pro_001b", "pro_002", "pro_003", "pro_004", "moti_001", "moti_002", "moti_003", "moti_004", "moti_005"]
LAYER = re.compile(r'<div id="([^"]+)" class="clip layer" data-start="([\d.]+)" data-duration="([\d.]+)"[^>]*>(.*?)(?=<div id=|\Z)', re.S)
WORD = re.compile(r'<span class="kt (\w)" style="left:(-?[\d.]+)px;top:(-?[\d.]+)px;--fs:([\d.]+)px;--d:([\d.]+)s;[^"]*">(.*?)</span>', re.S)


def layout_problems(html: str) -> list:
    """Liste de (mot, instant monté où il est entré, haut de l'encre, bas de l'encre) qui chevauchent la zone de la barre de titre."""
    found = []
    for layer in LAYER.finditer(html):
        start = float(layer.group(2))
        for kind, _x, top, fs, delay, raw in WORD.findall(layer.group(4)):
            text = re.sub(r"<[^>]+>", "", raw)
            ink_top, ink_bottom = ink_span(text, kind, float(top), float(fs))
            if ink_top < BAR_ZONE_BOTTOM and ink_bottom > BAR_ZONE_TOP:
                found.append((text, round(start + float(delay) + .6, 2), round(ink_top), round(ink_bottom)))
    return found


CROP_TOP, CROP_HEIGHT, FRAME_WIDTH = 446, 54, 1080
PIXEL_FPS, PIXEL_LEVEL, PIXEL_MIN, PIXEL_SKIP_S, PIXEL_MIN_RUN = 4, 80, 120, 0.8, 2
BREAK_MARGIN_S = 0.3
BREAK = re.compile(r'id="fb-[^"]*"[^>]*data-start="([\d.]+)" data-duration="([\d.]+)"')


def intended_windows(html: str) -> list:
    """Instants où la personne détourée du style Frame Break passe volontairement par-dessus la barre du haut."""
    return [(float(a) - BREAK_MARGIN_S, float(a) + float(d) + BREAK_MARGIN_S) for a, d in BREAK.findall(html)]


def pixel_overlaps(video: Path, ignore: list = ()) -> list:
    """Contrôle sur l'image rendue : la zone du texte de la barre de titre est la même à chaque instant (texte fixe sur fond noir).
    Renvoie les (instant, nombre de pixels différents) où autre chose la recouvre pendant au moins PIXEL_MIN_RUN mesures de suite
    (un mot qui dépasse une image pendant son entrée n'est pas retenu), hors des fenêtres `ignore`, mesurés par rapport à l'image médiane."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vf", f"fps={PIXEL_FPS},crop={FRAME_WIDTH}:{CROP_HEIGHT}:0:{CROP_TOP}",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    frames = np.frombuffer(raw, np.uint8).reshape(-1, CROP_HEIGHT, FRAME_WIDTH)
    differing = (np.abs(frames.astype(np.int16) - np.median(frames, axis=0)) > PIXEL_LEVEL).sum(axis=(1, 2))
    hit = [differing[i] > PIXEL_MIN and i / PIXEL_FPS >= PIXEL_SKIP_S and not any(a <= i / PIXEL_FPS <= b for a, b in ignore)
           for i in range(len(differing))]
    kept, run = [], []
    for i, flagged in enumerate(hit + [False]):
        if flagged:
            run.append(i)
            continue
        if len(run) >= PIXEL_MIN_RUN:
            kept += [(round(j / PIXEL_FPS, 2), int(differing[j])) for j in run]
        run = []
    return kept


if __name__ == "__main__":
    names = sys.argv[1:] or FINALS
    bad = 0
    for n in names:
        problems = layout_problems((ROOT / "clips" / n / "index.html").read_text(encoding="utf-8"))
        bad += len(problems)
        print(f"{n}: {'OK' if not problems else str(len(problems)) + ' chevauchement(s)'}")
        for text, t, a, b in problems:
            print(f"    « {text} » à {t} s : encre y {a} à {b}, zone barre de titre {BAR_ZONE_TOP} à {BAR_ZONE_BOTTOM}")
        masters = sorted((ROOT / "clips" / n / "renders").glob("*_master.mp4"), key=lambda p: p.stat().st_mtime)
        if masters:
            seen = pixel_overlaps(masters[-1], intended_windows((ROOT / "clips" / n / "index.html").read_text(encoding="utf-8")))
            bad += len(seen)
            print(f"    image : {'OK' if not seen else str(len(seen)) + ' instant(s) où la barre de titre est recouverte'} ({masters[-1].name})")
            for at, count in seen[:6]:
                print(f"      à {at} s : {count} pixels différents")
    sys.exit(1 if bad else 0)
