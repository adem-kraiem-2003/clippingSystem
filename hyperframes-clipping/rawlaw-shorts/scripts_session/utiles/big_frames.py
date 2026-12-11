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
                        "-vf", "scale=300:-2", path], check=True)
        tile = Image.open(path).copy()
        ImageDraw.Draw(tile).text((5, 3), f"{at} s", fill=(255, 40, 40))
        tiles.append(tile)
columns = 6
rows = -(-len(tiles) // columns)
height = tiles[0].height
sheet = Image.new("RGB", (columns * 304, rows * (height + 4)), (18, 18, 18))
for i, tile in enumerate(tiles):
    sheet.paste(tile, ((i % columns) * 304, (i // columns) * (height + 4)))
sheet.save(f"{root}/review/{clip}_grand.jpg", quality=86)
print(sheet.size)
