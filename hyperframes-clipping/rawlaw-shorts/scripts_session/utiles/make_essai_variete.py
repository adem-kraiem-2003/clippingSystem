"""Essai des traitements variés : cinq mots géants, une affiche plein écran, une image figée annotée, avant tout clip."""
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
sys.path[:0] = [str(ROOT / "tools"), "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import json
import variete_rl as V
import hybrid_rl as H
import fx_rl as X

clip = ROOT / "clips" / "_essai_lottie"
V.install(clip)
(clip / "assets" / "img").mkdir(parents=True, exist_ok=True)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "3.0", "-i", str(ROOT / "clips" / "f08" / "assets" / "video" / "base.mp4"), "-frames:v", "1", "-q:v", "3",
                str(clip / "assets" / "img" / "fige_essai.jpg")], check=True)
faces = json.loads((ROOT / "clips" / "f08" / "faces.json").read_text(encoding="utf-8"))
head = min(faces, key=lambda f: abs(f["t"] - 3.0))
shutil.copy(ROOT / "clips" / "f08" / "assets" / "video" / "base.mp4", clip / "assets" / "base_essai.mp4")
SEG = 3.0
layers = [f'<video id="base" class="clip" src="assets/base_essai.mp4" muted playsinline data-start="0" data-duration="{7 * SEG:.3f}" data-media-start="0" data-track-index="0" data-volume="0"></video>']
fake_head = {"x": 640, "y": 760, "w": 300, "h": 360}
for k, style in enumerate(V.STYLES):
    layers.append(V.giant(f"g{k}", "devastation" if k % 2 else "smart", style, k * SEG, (k + 1) * SEG, 10 + k, X.Z_TEXT, fake_head, "#E5392F"))
words = [("and", 15.2), ("all", 15.4), ("they", 15.6), ("did", 15.8), ("was", 16.0), ("be", 16.3), ("born", 16.6)]
layers.append(V.poster("poster", words, 15.0, 18.0, 20, "#2FA866", "#111111", {"born"}))
layers.append(V.freeze("freeze", "assets/img/fige_essai.jpg", 18.0, 21.0, 21, head, 19.0, "cercle"))
TOTAL = 7 * SEG
page = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>essai variété</title>
<style>
:root {{ --accent: #E5392F; }}
html, body {{ margin: 0; padding: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#base {{ position: absolute; inset: 0; width: 1080px; height: 1920px; object-fit: cover; }}
.layer {{ position: absolute; inset: 0; }}
{V.VARIETE_CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="rl-essai" data-start="0" data-width="1080" data-height="1920" data-duration="{TOTAL:.3f}" data-no-timeline>
{chr(10).join(layers)}
</div>
</body>
</html>
"""
(clip / "index.html").write_text(page, encoding="utf-8")
print("essai variété écrit", len(page) // 1024, "Ko")
