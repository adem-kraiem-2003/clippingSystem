"""Planche de vérification des clips LHM rendus : trois images (début, milieu, fin) par clip, avec le nom et la durée.
    python tools/sheet_lhm.py            → review/lhm_finals_sheet.jpg (tous les clips de finals_lhm/)
    python tools/sheet_lhm.py 01a2 01b2  → review/lhm_v2_sheet.jpg (ces clips seulement)"""
import io
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
W, H, PER_ROW, LABEL = 180, 320, 4, 18


def duration(path: Path) -> float:
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                                capture_output=True, text=True).stdout)


def frame(path: Path, t: float) -> Image.Image:
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={W}:{H}",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")


def main() -> None:
    ids = [a.removeprefix("lhm_") for a in sys.argv[1:]]
    files = [ROOT / "finals_lhm" / f"lhm_{i}_master.mp4" for i in ids] if ids else sorted((ROOT / "finals_lhm").glob("lhm_*_master.mp4"))
    rows = (len(files) + PER_ROW - 1) // PER_ROW
    sheet = Image.new("RGB", (W * 3 * PER_ROW, (H + LABEL) * rows), (20, 20, 20))
    for i, f in enumerate(files):
        d = duration(f)
        x0, y0 = (i % PER_ROW) * 3 * W, (i // PER_ROW) * (H + LABEL)
        for j, t in enumerate((1.0, d * .45, d - 1.0)):
            sheet.paste(frame(f, t), (x0 + j * W, y0 + LABEL))
        ImageDraw.Draw(sheet).text((x0 + 4, y0 + 3), f"{f.stem.removesuffix('_master')}  {d:.0f} s", fill=(255, 220, 120))
    out = ROOT / "review" / ("lhm_v2_sheet.jpg" if ids else "lhm_finals_sheet.jpg")
    sheet.save(out, quality=85)
    print(f"{out} ({len(files)} clips)")


if __name__ == "__main__":
    main()
