"""Planche de contrôle d'un clip v7 (dix images du master).

    python -X utf8 scripts_session/planche_v7.py s10v7 "0.1,2,4,..."
"""
import subprocess
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

if __name__ == "__main__":
    clip, times = sys.argv[1], [float(t) for t in sys.argv[2].split(",")]
    out_dir = ROOT / "review" / f"v7_{clip}"
    out_dir.mkdir(parents=True, exist_ok=True)
    ims = []
    for i, t in enumerate(times):
        frame = out_dir / f"f{i}.png"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", str(ROOT / "finals" / f"{clip}_master.mp4"), "-frames:v", "1", "-vf", "scale=270:-2", str(frame)], check=True)
        ims.append(Image.open(frame).convert("RGB"))
    cols = 5
    rows = (len(ims) + cols - 1) // cols
    sheet = Image.new("RGB", (270 * cols, ims[0].height * rows))
    for i, im in enumerate(ims):
        sheet.paste(im, ((i % cols) * 270, (i // cols) * im.height))
    path = out_dir / f"planche_{clip}.png"
    sheet.save(path)
    print(path)
