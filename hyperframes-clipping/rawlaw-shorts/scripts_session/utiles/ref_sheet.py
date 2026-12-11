"""Planche de contact d'une référence : une image toutes les 0,3 s, horodatée, en colonnes de 8."""
import sys
from pathlib import Path

import cv2
import numpy as np

folder = Path(sys.argv[1])
step = float(sys.argv[2]) if len(sys.argv) > 2 else 0.3
columns = int(sys.argv[3]) if len(sys.argv) > 3 else 8
start = int(sys.argv[4]) if len(sys.argv) > 4 else 1
count = int(sys.argv[5]) if len(sys.argv) > 5 else 999
frames = sorted(folder.glob("f[0-9][0-9][0-9].jpg"))[start - 1:start - 1 + count]
tiles = []
for index, path in enumerate(frames, start):
    image = cv2.imread(str(path))
    cv2.putText(image, f"{(index - 1) * step:.1f}", (5, 20), cv2.FONT_HERSHEY_SIMPLEX, .6, (0, 255, 255), 2, cv2.LINE_AA)
    tiles.append(image)
while len(tiles) % columns:
    tiles.append(np.zeros_like(tiles[0]))
sheet = np.vstack([np.hstack(tiles[i:i + columns]) for i in range(0, len(tiles), columns)])
target = folder / f"sheet_{start:03d}.jpg"
cv2.imwrite(str(target), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])
print(target, sheet.shape, len(frames))
