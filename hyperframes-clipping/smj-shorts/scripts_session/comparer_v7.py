"""Compare le clip 2 publié (v6) et le prototype v7 : huit images de contrôle côte à côte, planche dense du prototype et mesures.

    python -X utf8 scripts_session/comparer_v7.py

Lecture seule sur les finals : écrit uniquement dans review/v7_s02/.
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
V6, V7 = ROOT / "finals" / "s02_master.mp4", ROOT / "finals" / "s02v7_master.mp4"
OUT = ROOT / "review" / "v7_s02"
CONTROL_TIMES = [0.0, 2.0, 5.0, 7.5, 12.67, 14.17, 20.0, 26.6]
CELL_W, CELL_H = 270, 480


def frame(video: Path, at: float, width: int = CELL_W) -> Image.Image:
    OUT.mkdir(parents=True, exist_ok=True)
    target = OUT / "_tmp.png"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.3f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={width}:-2", str(target)], check=True)
    return Image.open(target).convert("RGB").copy()


def side_by_side() -> Path:
    sheet = Image.new("RGB", (CELL_W * len(CONTROL_TIMES), CELL_H * 2 + 40), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for k, at in enumerate(CONTROL_TIMES):
        for row, video in enumerate((V6, V7)):
            sheet.paste(frame(video, at), (k * CELL_W, 20 + row * (CELL_H + 10)))
        draw.text((k * CELL_W + 6, 4), f"{at:.2f} s", fill=(255, 255, 0))
    draw.text((6, CELL_H + 22), "", fill=(255, 255, 255))
    path = OUT / "comparaison_v6_v7.png"
    sheet.save(path)
    return path


def dense(video: Path, name: str, step: float = 1.0, columns: int = 9, width: int = 200) -> Path:
    duration = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout)
    times = [k * step for k in range(int(duration / step))]
    cells = [frame(video, at + .5, width) for at in times]
    rows = (len(cells) + columns - 1) // columns
    height = cells[0].height
    sheet = Image.new("RGB", (columns * width, rows * (height + 14)), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for k, cell in enumerate(cells):
        x, y = (k % columns) * width, (k // columns) * (height + 14)
        sheet.paste(cell, (x, y + 14))
        draw.text((x + 4, y + 1), f"{times[k] + .5:.1f}", fill=(255, 255, 0))
    path = OUT / name
    sheet.save(path)
    return path


def face_share() -> dict:
    """Part du temps où une feuille couvre l'image, d'après les calques de chaque page (lecture seule)."""
    import re
    out = {}
    for label, clip in (("v6", "s02"), ("v7", "s02v7")):
        html = (ROOT / "clips" / clip / "index.html").read_text(encoding="utf-8")
        total = float(re.search(r'data-composition-id="[^"]+" data-start="0" data-width="1080" data-height="1920" data-duration="([0-9.]+)"', html).group(1))
        covered = sum(float(d) for d in re.findall(r'id="scene\d+" class="clip layer" data-start="[0-9.]+" data-duration="([0-9.]+)"', html))
        out[label] = {"duree": total, "feuille_s": covered, "visage_pct": round(100 * (1 - covered / total), 1)}
    return out


if __name__ == "__main__":
    print(side_by_side())
    print(dense(V7, "dense_v7.png"))
    print(json.dumps(face_share(), ensure_ascii=False))
