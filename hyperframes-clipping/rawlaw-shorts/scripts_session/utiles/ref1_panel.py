import os
import subprocess
import tempfile

from PIL import Image, ImageDraw

V = r"C:/Users/Gigabyte/.claude/uploads/dd208aca-2008-4dd9-8fd1-d9ac1f128436/6fdb2f26-Video_by_viashaan.mp4"
OUT = r"D:/clippingsystem/hyperframes-clipping/motion-library/evidence/refs/33_ref1_viashaan/panel_edite.jpg"
times = [0.1, 0.45, 0.75, 1.0, 1.3, 1.55, 1.7, 1.9, 2.2, 2.6, 2.85, 3.0, 3.3, 3.5, 3.75, 4.0, 4.3, 4.6, 5.1, 5.6, 6.0, 6.4, 7.0, 7.4, 7.9, 8.3, 8.7, 9.1]
tiles = []
with tempfile.TemporaryDirectory() as work:
    for i, at in enumerate(times):
        path = os.path.join(work, f"{i}.jpg")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(at), "-i", V, "-frames:v", "1", "-vf", "crop=272:486:372:328", path], check=True)
        tile = Image.open(path).copy().resize((204, 364))
        ImageDraw.Draw(tile).text((4, 3), f"{at}", fill=(255, 230, 0))
        tiles.append(tile)
columns = 9
rows = -(-len(tiles) // columns)
sheet = Image.new("RGB", (columns * 207, rows * 368), (18, 18, 18))
for i, tile in enumerate(tiles):
    sheet.paste(tile, ((i % columns) * 207, (i // columns) * 368))
sheet.save(OUT, quality=88)
print(sheet.size)
