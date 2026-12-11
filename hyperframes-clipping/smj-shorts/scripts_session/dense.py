"""Planche dense d'une vidéo : une image toutes les `pas` secondes, pour regarder un rendu sans le lire.

    python -X utf8 scripts_session/dense.py finals/u01_master.mp4 0.5 [largeur 180] [colonnes 10] [début] [fin]
"""
import glob
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
video, step = Path(sys.argv[1]), float(sys.argv[2])
width = int(sys.argv[3]) if len(sys.argv) > 3 else 180
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 10
start = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
end = float(sys.argv[6]) if len(sys.argv) > 6 else None
span = ["-ss", f"{start:.3f}"] + (["-t", f"{end - start:.3f}"] if end else [])
with tempfile.TemporaryDirectory() as work:
    subprocess.run(["ffmpeg", "-y", "-v", "error", *span, "-i", str(video), "-vf", f"fps={1 / step},scale={width}:-2", f"{work}/%04d.jpg"], check=True)
    tiles = []
    for i, name in enumerate(sorted(glob.glob(f"{work}/*.jpg"))):
        tile = cv2.imread(name)
        cv2.putText(tile, f"{start + i * step:.2f}", (3, 16), cv2.FONT_HERSHEY_SIMPLEX, .5, (0, 255, 255), 1, cv2.LINE_AA)
        tiles.append(tile)
height, wide = tiles[0].shape[:2]
rows = -(-len(tiles) // cols)
sheet = np.full((rows * (height + 3), cols * (wide + 3), 3), 20, np.uint8)
for k, tile in enumerate(tiles):
    r, c = divmod(k, cols)
    sheet[r * (height + 3):r * (height + 3) + height, c * (wide + 3):c * (wide + 3) + wide] = tile
suffix = f"_{start:.0f}-{end:.0f}" if end else ""
target = ROOT / "review" / f"{video.stem}_dense{suffix}.jpg"
cv2.imwrite(str(target), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(target, sheet.shape, len(tiles))
