"""Planche d'images de lhm_01e2 (master) aux instants clés ; lecture seule, écrit review/proto/planche_01e2.jpg."""
import io
import subprocess
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(r"D:\hyperframes-clipping\lhm-shorts")
SRC = ROOT / "finals_lhm" / "lhm_01e2_master.mp4"
MOMENTS = [(.6, "accroche"), (2.3, "nom"), (7.6, "reaction James"), (9.9, "humour"), (13.6, "avant le choc"), (14.7, "« paste »"),
           (15.25, "faah"), (15.8, "James"), (16.9, "reprise"), (23.0, "plan large"), (27.5, "plan large 2"), (33.0, "Lily MCU"),
           (36.9, "James"), (39.3, "chute"), (40.9, "fin de phrase"), (42.4, "carte de fin")]
W, H, COLS = 200, 356, 8
rows = (len(MOMENTS) + COLS - 1) // COLS
sheet = Image.new("RGB", (W * COLS, (H + 16) * rows), (18, 18, 18))
draw = ImageDraw.Draw(sheet)
for i, (t, label) in enumerate(MOMENTS):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(SRC), "-frames:v", "1", "-vf", f"scale={W}:{H}",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    x, y = (i % COLS) * W, (i // COLS) * (H + 16)
    sheet.paste(Image.open(io.BytesIO(png)).convert("RGB"), (x, y + 16))
    draw.text((x + 4, y + 2), f"{t:.1f}s {label}", fill=(255, 220, 120))
out = ROOT / "review" / "proto" / "planche_01e2.jpg"
sheet.save(out, quality=88)
print(out)
