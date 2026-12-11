"""Compare un clip publié en v6 et sa v7 : images de contrôle côte à côte (v6 en haut, v7 en bas) et part de l'image couverte par des feuilles.

    python -X utf8 scripts_session/comparer_clip_v7.py s03 s03v7 "0,2,5,9,12,19,22,27,32"

Lecture seule sur les finals : écrit dans review/v7_<clip>/.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
CELL_W, CELL_H = 270, 480


def frame(video: Path, at: float, out: Path, width: int = CELL_W) -> Image.Image:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{at:.3f}", "-i", str(video), "-frames:v", "1", "-vf", f"scale={width}:-2", str(out)], check=True)
    return Image.open(out).convert("RGB").copy()


def duration_of(video: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)], capture_output=True, text=True).stdout)


def side_by_side(old: str, new: str, times: list) -> Path:
    out_dir = ROOT / "review" / f"v7_{new}"
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = out_dir / "_tmp.png"
    videos = (ROOT / "finals" / f"{old}_master.mp4", ROOT / "finals" / f"{new}_master.mp4")
    sheet = Image.new("RGB", (CELL_W * len(times), CELL_H * 2 + 40), (20, 20, 20))
    draw = ImageDraw.Draw(sheet)
    for k, at in enumerate(times):
        for row, video in enumerate(videos):
            sheet.paste(frame(video, min(at, duration_of(video) - .1), tmp), (k * CELL_W, 20 + row * (CELL_H + 10)))
        draw.text((k * CELL_W + 6, 4), f"{at:.2f} s", fill=(255, 255, 0))
    path = out_dir / f"comparaison_{old}_{new}.png"
    sheet.save(path)
    return path


def sheet_share(clip: str) -> dict:
    """Part de la durée couverte par des feuilles plein cadre (calques `scene…` ou `pg…`), d'après la page du clip."""
    html = (ROOT / "clips" / clip / "index.html").read_text(encoding="utf-8")
    total = float(re.search(r'data-composition-id="[^"]+" data-start="0" data-width="1080" data-height="1920" data-duration="([0-9.]+)"', html).group(1))
    covered = sum(float(d) for d in re.findall(r'id="(?:scene|pg)\d+" class="clip layer" data-start="[0-9.]+" data-duration="([0-9.]+)"', html))
    return {"duree": total, "feuille_s": round(covered, 2), "visage_pct": round(100 * (1 - covered / total), 1)}


if __name__ == "__main__":
    old, new = sys.argv[1], sys.argv[2]
    times = [float(t) for t in sys.argv[3].split(",")]
    print(side_by_side(old, new, times))
    print(json.dumps({"v6": sheet_share(old), "v7": sheet_share(new)}, ensure_ascii=False))
