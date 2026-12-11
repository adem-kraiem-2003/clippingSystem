"""Planche des 15 ouvertures, dans l'ordre de publication : un coup d'œil suffit pour voir qu'aucun voisin ne se ressemble."""
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
import yaml
from PIL import Image, ImageDraw, ImageFont

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
sys.path[:0] = [str(ROOT / "tools")]
import check_variete_rl as CV

SCRATCH = Path(sys.argv[1])
ORDER = CV.PUBLICATION_ORDER
MOMENT = {"a14m": 1.2, "f01": 1.8, "f02": 1.1, "f03": 0.8, "f04": 1.2, "f06": 1.0, "f07": 1.2, "f08": 1.6, "f09": 1.5, "f10": 1.2, "f11": 2.0,
          "f12": 0.8, "f13": 3.6, "f15": 1.5, "f16": 1.5}
TILE_W, COLUMNS = 270, 5
FONT = ImageFont.truetype("C:/Windows/Fonts/segoeuib.ttf", 13)

tiles = []
for name in ORDER:
    card = yaml.safe_load((ROOT / "cartes" / f"{name}.yaml").read_text(encoding="utf-8"))
    out = SCRATCH / f"ouv_{name}.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(MOMENT[name]), "-i", str(ROOT / "finals" / f"{name}_master.mp4"), "-frames:v", "1",
                    "-vf", f"scale={TILE_W}:-2", str(out)], check=True)
    image = cv2.imread(str(out))
    label = f"{name} {CV.opening(card)} / {card.get('accent')}"
    bar = Image.new("RGB", (TILE_W, 24), (0, 0, 0))
    ImageDraw.Draw(bar).text((4, 4), label[:46], font=FONT, fill=(255, 224, 0))
    image[:24] = cv2.cvtColor(np.array(bar), cv2.COLOR_RGB2BGR)
    tiles.append(image)

rows = [np.hstack(tiles[i:i + COLUMNS]) for i in range(0, len(tiles), COLUMNS)]
sheet = np.vstack(rows)
target = ROOT / "review" / "ouvertures_lot.jpg"
cv2.imwrite(str(target), sheet, [cv2.IMWRITE_JPEG_QUALITY, 90])
print(target, sheet.shape)
