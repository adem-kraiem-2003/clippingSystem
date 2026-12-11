import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

clip = sys.argv[1]
times = [float(t) for t in sys.argv[2:]]
root = "D:/clippingsystem/hyperframes-clipping/rawlaw-shorts"
tiles = []
with tempfile.TemporaryDirectory() as work:
    for i, at in enumerate(times):
        path = os.path.join(work, f"{i}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(at), "-i", f"{root}/finals/{clip}_master.mp4", "-frames:v", "1",
                        "-vf", "crop=640:520:0:200,scale=320:-2", path], check=True)
        tile = Image.open(path).copy()
        ImageDraw.Draw(tile).text((4, 4), f"{at} s", fill=(255, 230, 0))
        tiles.append(tile)
columns = 5
rows = -(-len(tiles) // columns)
sheet = Image.new("RGB", (columns * 324, rows * 264), (18, 18, 18))
for i, tile in enumerate(tiles):
    sheet.paste(tile, ((i % columns) * 324, (i // columns) * 264))
sheet.save(f"{root}/review/{clip}_logo_check.jpg", quality=85)
