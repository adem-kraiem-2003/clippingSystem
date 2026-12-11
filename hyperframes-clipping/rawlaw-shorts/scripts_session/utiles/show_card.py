"""Vue compacte d'une carte : une ligne par phrase, avec ses effets et ses lignes de texte."""
import json
import sys
from pathlib import Path

import yaml

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
EXTRA = ("cadre", "plein", "puces", "carte", "vignette", "bulle", "y", "monde", "sans_texte", "camera", "son")

for name in sys.argv[1:]:
    path = ROOT / "cartes" / f"{name}.yaml"
    backup = path.with_name(f"{name}.yaml.v3_avant_variete")
    card = yaml.safe_load((backup if backup.exists() else path).read_text(encoding="utf-8"))
    print(f"=== {name} · {card.get('sujet')} · source {card['source']} · clés {card.get('mots_cles')} · hôte {card.get('hote')}")
    for key in ("cartouches", "tenir", "cadres"):
        if key in card:
            print("   ", key, json.dumps(card[key], ensure_ascii=False)[:200])
    for i, row in enumerate(card["lignes"]):
        fx = json.dumps(row.get("fx"), ensure_ascii=False) if row.get("fx") else ""
        extras = {k: (v if not isinstance(v, (list, dict)) else "…") for k, v in row.items() if k in EXTRA and v not in (None, False, "aucune")}
        print(f"{i:2d} {row['phrase'][:70]!r} {extras} {fx}")
        for line in row.get("texte") or []:
            print("      ", line)
