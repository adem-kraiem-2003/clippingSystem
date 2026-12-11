"""Planche de comparaison v1 (01f) / v2 (01f2) aux mêmes paroles (lecture seule, écrit dans review/proto)."""
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

sys.path.insert(0, r"D:\hyperframes-clipping\lhm-shorts\tools")
import build_lhm as B  # noqa: E402
import build_free as F  # noqa: E402

ROOT = Path(r"D:\hyperframes-clipping\lhm-shorts")
MOMENTS = [("ouverture", None), ("« top five percent »", "top five percent"), ("« subhuman »", "subhuman"),
           ("plan large", "regard for people"), ("« one man at the top »", "one man at the top"), ("« giga chad »", "giga chad"),
           ("« truly what she wants »", "truly what she wants"), ("« that top »", "that top"), ("fin", "END")]
W, H = 200, 356


def words(n):
    raw = B.caption_words(n, json.loads((B.SOURCE / "lhm_01_words.json").read_text(encoding="utf-8")))
    cold, main = B.segments(n)
    return B.montage_words(raw, cold + main), sum(b - a for a, b in cold)


def frame(path, t):
    png = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(path), "-frames:v", "1", "-vf", f"scale={W}:{H}",
                          "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True).stdout
    return Image.open(io.BytesIO(png)).convert("RGB")


sheet = Image.new("RGB", (W * len(MOMENTS), (H + 18) * 2 + 18), (18, 18, 18))
draw = ImageDraw.Draw(sheet)
for row, (n, path) in enumerate((("01f", ROOT / "review" / "proto" / "lhm_01f_v1.mp4"), ("01f2", ROOT / "finals_lhm" / "lhm_01f2_master.mp4"))):
    ws, cold = words(n)
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)],
                               capture_output=True, text=True).stdout)
    for col, (label, phrase) in enumerate(MOMENTS):
        t = .6 if phrase is None else (dur - .5 if phrase == "END" else F.find(ws, phrase, cold - .05) + .35)
        y = 18 + row * (H + 18)
        sheet.paste(frame(path, t), (col * W, y + 18))
        draw.text((col * W + 4, y + 3), f"{'v1' if n == '01f' else 'v2'} {label} {t:.1f}s", fill=(255, 220, 120))
sheet.save(ROOT / "review" / "proto" / "comparaison_01f_v1_v2.jpg", quality=88)
print("ok")
