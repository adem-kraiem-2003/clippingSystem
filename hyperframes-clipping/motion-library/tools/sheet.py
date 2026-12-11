"""Planche chronologique d'un dossier d'images capturées : une image tous les `pas` fichiers, horodatée.

    python -X utf8 tools/sheet.py <dossier> <images_par_seconde> [pas] [colonnes] [largeur]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw


def main() -> None:
    folder, fps = Path(sys.argv[1]), float(sys.argv[2])
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    columns = int(sys.argv[4]) if len(sys.argv) > 4 else 14
    width = int(sys.argv[5]) if len(sys.argv) > 5 else 130
    paths = sorted(folder.glob("f*.jpg"))[::step]
    first = Image.open(paths[0])
    height = int(first.height * width / first.width)
    rows = -(-len(paths) // columns)
    sheet = Image.new("RGB", (columns * (width + 3), rows * (height + 3)), (15, 15, 15))
    for i, path in enumerate(paths):
        tile = Image.open(path).convert("RGB").resize((width, height))
        ImageDraw.Draw(tile).text((3, 2), f"{int(path.stem[1:]) / fps:.1f}", fill=(255, 225, 0))
        sheet.paste(tile, ((i % columns) * (width + 3), (i // columns) * (height + 3)))
    sheet.save(folder / "sheet.jpg", quality=80)
    print(folder.name, sheet.size)


if __name__ == "__main__":
    main()
