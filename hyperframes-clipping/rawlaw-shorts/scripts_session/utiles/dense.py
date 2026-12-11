"""Planche dense d'un master : une image toutes les `pas` secondes, pour l'audit."""
import subprocess, sys, tempfile, glob, os
import cv2, numpy as np
clip, step = sys.argv[1], float(sys.argv[2])
width = int(sys.argv[3]) if len(sys.argv) > 3 else 150
cols = int(sys.argv[4]) if len(sys.argv) > 4 else 12
root = "D:/clippingsystem/hyperframes-clipping/rawlaw-shorts"
with tempfile.TemporaryDirectory() as work:
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", f"{root}/finals/{clip}_master.mp4", "-vf", f"fps={1/step},scale={width}:-2", f"{work}/%04d.jpg"], check=True)
    files = sorted(glob.glob(f"{work}/*.jpg"))
    tiles = []
    for i, f in enumerate(files):
        tile = cv2.imread(f)
        cv2.putText(tile, f"{i*step:.1f}", (3, 14), cv2.FONT_HERSHEY_SIMPLEX, .42, (0, 255, 255), 1, cv2.LINE_AA)
        tiles.append(tile)
h, w = tiles[0].shape[:2]
rows = -(-len(tiles) // cols)
sheet = np.full((rows * (h + 3), cols * (w + 3), 3), 20, np.uint8)
for k, tile in enumerate(tiles):
    r, c = divmod(k, cols)
    sheet[r * (h + 3):r * (h + 3) + h, c * (w + 3):c * (w + 3) + w] = tile
cv2.imwrite(f"{root}/review/{clip}_dense.jpg", sheet, [cv2.IMWRITE_JPEG_QUALITY, 86])
print(clip, sheet.shape, len(tiles))
