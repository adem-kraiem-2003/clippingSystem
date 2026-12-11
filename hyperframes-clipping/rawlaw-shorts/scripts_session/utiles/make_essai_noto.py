"""Essai des scènes Noto : six segments de 4 s, chacun sur son vrai fond, avec des instants de mots simulés."""
import shutil
import sys
from pathlib import Path

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
sys.path[:0] = [str(ROOT / "tools"), "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import drawings_rl as D
import fx_rl as X
import hybrid_rl as H
import lottie_rl as LT
import noto_rl as N

clip = ROOT / "clips" / "_essai_lottie"
clip.mkdir(parents=True, exist_ok=True)
for name in ("hyperframes.json", "package.json", "meta.json"):
    shutil.copy(ROOT / "clips" / "f04" / name, clip / name)
LT.install(clip)
LT.reset()
SEG = 4.0
plan = [("paresseux_noto", "paper", {}), ("lion_noto", "paper", {"king": 1.6}), ("poisson_noto", "panel", {}), ("famille_noto", "panel", {"grandchildren": .6}),
        ("fourmis_noto", "paper", {}), ("foudre_noto", "panel", {"lightning": 1.2})]
layers, keyframes, track = [], "", 1
for k, (name, world, words) in enumerate(plan):
    start, end = k * SEG, (k + 1) * SEG

    def at(word, start=start, words=words):
        return start + words.get(word, 1.0)

    def every(word, start=start):
        return [start + 1.0]
    if world == "paper":
        layers.append(X.layer(f"bg{k}", start, end, track, X.Z_PAPER, f'<div class="paperbg" style="--paper:{X.CREAM}"></div>'))
    else:
        layers.append(H.ribbed(f"bg{k}", start, end, track))
    track += 1
    drawn, frames = D.SCENES[name](f"s{k}", start, end, track, at, every)
    layers += drawn
    keyframes += frames
    track += 1
vign_start = 6 * SEG
layers.append(X.layer("bgv", vign_start, vign_start + SEG, track, X.Z_PAPER, '<div class="paperbg" style="background:#3a4048"></div>'))
card, _ = N.sloth_card("vcard", vign_start, vign_start + SEG, track + 1)
layers.append(card)
TOTAL = 7 * SEG
page = f"""<!doctype html>
<html lang="en" data-resolution="portrait">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<title>essai noto</title>
<style>
html, body {{ margin: 0; padding: 0; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
#root {{ position: relative; width: 1080px; height: 1920px; overflow: hidden; background: #000; }}
.layer {{ position: absolute; inset: 0; }}
{X.FX_CSS}{H.HYBRID_CSS}{D.DRAW_CSS}{keyframes}
</style>
</head>
<body>
<div id="root" data-composition-id="rl-essai" data-start="0" data-width="1080" data-height="1920" data-duration="{TOTAL:.3f}" data-no-timeline>
{chr(10).join(layers)}
</div>
{LT.script(TOTAL)}
</body>
</html>
"""
(clip / "index.html").write_text(page, encoding="utf-8")
print("essai écrit :", len(page) // 1024, "Ko ; animations :", LT.used(), "; instances :", len(LT._items))
