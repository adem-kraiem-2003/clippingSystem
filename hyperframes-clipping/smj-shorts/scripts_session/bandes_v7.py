"""Bandes d'images du bandeau (le haut de l'image) pour juger un mouvement image par image, dans un master.

    python -X utf8 scripts_session/bandes_v7.py finals/s02v7_master.mp4 "pop:1.30:1.62:2" "voyage:2.40:3.10:3" ...

Chaque bande : nom:début:fin:pas (en images). Écrit review/v7_s02/bande_<nom>.png. Lecture seule sur le master.
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "review" / "v7_s02"
FPS = 30
CROP = (0, 120, 1080, 520)          # x, y, largeur, hauteur du bandeau
SCALE = 0.30


def grab(video: Path, at: float) -> Image.Image:
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "_bande.png"
    x, y, w, h = CROP
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.4f}", "-i", str(video), "-frames:v", "1", "-vf",
                    f"crop={w}:{h}:{x}:{y},scale=iw*{SCALE}:ih*{SCALE}", str(target)], check=True)
    return Image.open(target).convert("RGB").copy()


def strip(video: Path, name: str, begin: float, end: float, step: int) -> Path:
    times = [begin + k * step / FPS for k in range(int((end - begin) * FPS / step) + 1)]
    cells = [grab(video, t) for t in times]
    columns = min(len(cells), 4)
    rows = (len(cells) + columns - 1) // columns
    w, h = cells[0].size
    sheet = Image.new("RGB", (columns * w, rows * (h + 12)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for k, (t, cell) in enumerate(zip(times, cells)):
        x, y = (k % columns) * w, (k // columns) * (h + 12)
        sheet.paste(cell, (x, y + 12))
        draw.text((x + 3, y), f"{t:.2f}", fill=(255, 255, 0))
    path = OUT / f"bande_{name}.png"
    sheet.save(path)
    return path


if __name__ == "__main__":
    master = ROOT / sys.argv[1]
    for spec in sys.argv[2:]:
        name, begin, end, step = spec.split(":")
        print(strip(master, name, float(begin), float(end), int(step)))
