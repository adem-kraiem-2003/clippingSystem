"""Part du plan large (hôte visible) et texte de chaque moment candidat."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
shots = json.loads((ROOT / "review/shots.json").read_text())
words = json.loads((ROOT / "source/words_aligned.json").read_text(encoding="utf-8"))
SOLO = 1
C = [("01",154,197),("02",202,309),("03",379,472),("04",487,562),("05",763,808),("06",806,890),("07",1119,1167),("07b",1168,1262),
("08",1279,1340),("09",1533,1604),("10",1698,1771),("11",1809,1893),("12",2097,2146),("12b",2233,2305),("13",2970,3014),("14",3117,3153),
("15",3320,3367),("16",3505,3546),("circus",2319,2432),("sloth",505,556),("realtor",1486,1522),("bike",3050,3072),("beach",3370,3412),("41",2274,2296)]
for name,a,b in C:
    two = sum(max(0,min(b,s["end"])-max(a,s["start"])) for s in shots if s["group"]!=SOLO)
    n = sum(1 for s in shots if s["end"]>a and s["start"]<b)
    t = " ".join(w["text"] for w in words if a<=w["start"]<b)
    print(f"{name:7} {a}-{b} {b-a}s large={two/(b-a):.0%} plans={n} | {t[:70]} ... {t[-60:]}")
