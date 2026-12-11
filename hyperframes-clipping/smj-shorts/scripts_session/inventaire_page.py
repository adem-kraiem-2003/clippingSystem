"""Inventaire d'une page de clip : calques graphiques (début, durée), blocs de sous-titres, sons, animations Noto utilisées.

    python -X utf8 scripts_session/inventaire_page.py s02
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def main(clip: str) -> None:
    html = (ROOT / "clips" / clip / "index.html").read_text(encoding="utf-8")
    layers = re.findall(r'<div id="([A-Za-z0-9_]+)" class="clip [^"]*" data-start="([0-9.]+)" data-duration="([0-9.]+)" data-track-index="(\d+)"', html)
    print(f"== {clip} : {len(layers)} calques")
    for cid, start, duration, _track in layers:
        if cid.startswith(("tx", "person")):
            continue
        a, d = float(start), float(duration)
        print(f"  {cid:10s} {a:6.2f} -> {a + d:6.2f}  ({d:.2f} s)")
    captions = [c for c in layers if c[0].startswith("tx")]
    print(f"  {len(captions)} blocs de sous-titres, durée minimale {min(float(c[2]) for c in captions):.2f} s")
    sounds = re.findall(r'<audio id="(sfx[^"]*)" src="([^"]+)" data-start="([0-9.]+)"', html)
    print(f"  {len(sounds)} sons :")
    for cid, src, start in sorted(sounds, key=lambda s: float(s[2])):
        print(f"    {float(start):6.2f}  {Path(src).name}")
    lottie = re.findall(r'"name":"([a-z0-9-]+)","begin":([0-9.]+),"loop":(true|false)', html)
    print(f"  {len(lottie)} animations Noto :")
    for name, begin, loop in lottie:
        print(f"    {float(begin):6.2f}  {name}{' (boucle)' if loop == 'true' else ''}")


if __name__ == "__main__":
    main(sys.argv[1])
