"""Lit SUIVI.csv (rempli à la main 48 h après chaque publication) et classe les clips.

    python tools/suivi.py              # classement par part regardée jusqu'au bout, puis vues
    python tools/suivi.py --hooks      # moyenne par type d'accroche (texte de la colonne hook)

Règle 80/20 : refaire ce qui retient le plus longtemps, abandonner le reste. Les lignes sans chiffres sont ignorées."""
import csv
import sys
from collections import defaultdict
from pathlib import Path

FILE = Path(__file__).resolve().parents[1] / "SUIVI.csv"


def num(x: str) -> float:
    try:
        return float(x.replace(",", ".").replace("%", "").strip())
    except ValueError:
        return float("nan")


def rows() -> list:
    with open(FILE, encoding="utf-8-sig") as f:
        return [r for r in csv.DictReader(f) if r["vues_48h"].strip()]


if __name__ == "__main__":
    data = rows()
    if not data:
        print("SUIVI.csv n'a encore aucun chiffre : remplir vues_48h, duree_moyenne_s, pct_regarde_jusqu_au_bout après 48 h.")
        sys.exit(0)
    if "--hooks" in sys.argv:
        groups = defaultdict(list)
        for r in data:
            groups[r["hook"]].append(num(r["pct_regarde_jusqu_au_bout"]))
        for hook, vals in sorted(groups.items(), key=lambda kv: -sum(kv[1]) / len(kv[1])):
            print(f"{sum(vals) / len(vals):5.0f} %  ({len(vals)} posts)  {hook}")
    else:
        for r in sorted(data, key=lambda r: (-num(r["pct_regarde_jusqu_au_bout"]), -num(r["vues_48h"]))):
            print(f"{r['clip']:9s} {r['plateforme']:16s} vues {r['vues_48h']:>8s}  fin {r['pct_regarde_jusqu_au_bout']:>5s} %  durée {r['duree_moyenne_s']:>5s} s  {r['hook']}")
