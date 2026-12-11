"""Planches temporelles : 8 images réparties dans chaque maquette, une ligne par motion. Lecture seule sur les sources."""
import glob
import json
import os
import subprocess
import sys
import tempfile

from PIL import Image, ImageDraw

SOURCE = sys.argv[1]
TARGET = sys.argv[2]
FRAMES, WIDTH, LABEL_H = 8, 176, 20


def duration(path: str) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", path],
                         capture_output=True, text=True).stdout
    return float(json.loads(out)["format"]["duration"])


def strip(path: str, work: str) -> Image.Image:
    total = duration(path)
    tiles = []
    for i in range(FRAMES):
        frame = os.path.join(work, f"f{i}.jpg")
        at = total * (i + .5) / FRAMES
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{at:.3f}", "-i", path, "-frames:v", "1",
                        "-vf", f"scale={WIDTH}:-2", frame], check=True)
        tiles.append(Image.open(frame).copy())
    row = Image.new("RGB", (FRAMES * (WIDTH + 4), tiles[0].height + LABEL_H), (18, 18, 18))
    ImageDraw.Draw(row).text((4, 4), f"{os.path.basename(path)[:-4]}  ({total:.1f} s)", fill=(255, 220, 0))
    for i, tile in enumerate(tiles):
        row.paste(tile, (i * (WIDTH + 4), LABEL_H))
    return row


def main() -> None:
    files = sorted(glob.glob(os.path.join(SOURCE, "[01][0-9]_*.mp4")))
    with tempfile.TemporaryDirectory() as work:
        rows = [strip(f, work) for f in files]
    for k, chunk in enumerate((rows[:5], rows[5:9], rows[9:]), 1):
        sheet = Image.new("RGB", (chunk[0].width, sum(r.height for r in chunk)), (18, 18, 18))
        y = 0
        for row in chunk:
            sheet.paste(row, (0, y))
            y += row.height
        sheet.save(os.path.join(TARGET, f"strips_motions_{k}.jpg"), quality=82)
        print(k, sheet.size)


if __name__ == "__main__":
    main()
