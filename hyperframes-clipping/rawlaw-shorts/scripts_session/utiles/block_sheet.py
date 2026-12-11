"""Planche : une image au milieu de chaque bloc du clip, pour relire le montage."""
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

clip = sys.argv[1]
root = "D:/clippingsystem/hyperframes-clipping/rawlaw-shorts"
data = json.load(open(f"{root}/clips/{clip}/events.json", encoding="utf-8"))
blocks = [f for f in data["frames"] if f["end"] - f["t"] >= .2]
tiles = []
with tempfile.TemporaryDirectory() as work:
    for i, block in enumerate(blocks):
        at = (block["t"] + block["end"]) / 2
        path = os.path.join(work, f"{i}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at:.2f}", "-i", f"{root}/finals/{clip}_master.mp4", "-frames:v", "1",
                        "-vf", "scale=160:-2", path], check=True)
        tile = Image.open(path).copy()
        ImageDraw.Draw(tile).text((3, 2), f"{at:.1f} {block['layout']}", fill=(255, 230, 0))
        tiles.append(tile)
columns = 10
rows = -(-len(tiles) // columns)
sheet = Image.new("RGB", (columns * 164, rows * (tiles[0].height + 4)), (18, 18, 18))
for i, tile in enumerate(tiles):
    sheet.paste(tile, ((i % columns) * 164, (i // columns) * (tiles[0].height + 4)))
target = f"{root}/review/{clip}_blocs.jpg"
sheet.save(target, quality=85)
print(target, sheet.size)
