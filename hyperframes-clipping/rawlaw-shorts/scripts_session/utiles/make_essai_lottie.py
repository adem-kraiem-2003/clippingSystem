"""Mini-composition d'essai : le lecteur intermédiaire décale-t-il bien le début de chaque animation ?"""
import shutil
import sys
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
sys.path[:0] = [str(ROOT / "tools"), "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import lottie_rl as LT

clip = ROOT / "clips" / "_essai_lottie"
clip.mkdir(parents=True, exist_ok=True)
for name in ("hyperframes.json", "package.json", "meta.json"):
    shutil.copy(ROOT / "clips" / "f04" / name, clip / name)
LT.install(clip)
LT.reset()
TOTAL = 6.0
sloth = LT.box("a", "sloth", 1.0, 540, 700, 820)                    # zéro à t = 1,0 s, boucle
crown = LT.box("b", "crown", 3.0, 540, 1380, 520, loop=False)       # zéro à t = 3,0 s, une seule fois
lion = LT.box("c", "lion", 4.5, 300, 1380, 420, loop=True, speed=1.0, flip=True)
layers = [LT.scene_layer("a", 1.0, TOTAL, 1, sloth), LT.scene_layer("b", 3.0, TOTAL, 2, crown), LT.scene_layer("c", 4.5, TOTAL, 3, lion)]
label = "".join(f'<div class="clip layer" data-start="{t}" data-duration="0.5" data-track-index="{10 + k}" style="z-index:50"><div style="position:absolute;left:30px;top:30px;font:700 60px sans-serif;color:#111">t = {t}</div></div>'
                for k, t in enumerate((0.5, 1.0, 2.0, 3.0, 4.5, 5.5)))
page = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>essai lottie</title>
<style>
html, body {{ margin: 0; padding: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #EFE8DA; }}
.layer {{ position: absolute; inset: 0; }}
</style>
</head>
<body>
<div id="root" data-composition-id="rl-essai" data-start="0" data-width="1080" data-height="1920" data-duration="{TOTAL:.3f}" data-no-timeline>
{chr(10).join(layers)}
{label}
</div>
{LT.script(TOTAL)}
</body>
</html>
"""
(clip / "index.html").write_text(page, encoding="utf-8")
print("essai écrit :", len(page) // 1024, "Ko ; animations :", LT.used())
