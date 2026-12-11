"""Index du B-roll de Juvon (assets/broll_index.json) : recherche par mots-clés.

    python tools/broll_index.py car money            # plans qui illustrent « car » ou « money », Juvon visible d'abord
    python tools/broll_index.py --all hotel          # inclut les fichiers pas encore téléchargés
    python tools/broll_index.py --list               # tout l'index

Dans un montage : moti.broll_id("new_car", début, fin) pose le plan choisi (source, instant et drapeau juvon viennent de l'index)."""
import json
import sys
from pathlib import Path

INDEX_FILE = Path(__file__).resolve().parents[1] / "assets" / "broll_index.json"
RANK = {"yes": 0, "partial": 1, "no": 2}


def load() -> dict:
    return json.loads(INDEX_FILE.read_text(encoding="utf-8"))


def get(entry_id: str) -> dict:
    for e in load()["broll"]:
        if e["id"] == entry_id:
            return e
    raise KeyError(f"plan inconnu dans l'index : {entry_id}")


def find(words: list, downloaded_only: bool = True) -> list:
    """Plans classés par nombre de mots-clés en commun, puis Juvon visible (yes avant partial avant no)."""
    wanted = [w.lower() for w in words]
    scored = []
    for e in load()["broll"]:
        if downloaded_only and not e.get("telecharge"):
            continue
        hits = sum(1 for k in e["keywords"] for w in wanted if w in k.lower() or k.lower() in w)
        if hits:
            scored.append((-hits, RANK[e["juvon"]], e["id"], e))
    return [x[3] for x in sorted(scored, key=lambda x: x[:3])]


def show(entries: list) -> None:
    for e in entries:
        where = f"{e['source']} {e['t0']:g}-{e['t1']:g} s" if e.get("telecharge") else f"{e['source']} (non téléchargé, {e.get('taille_mo', '?')} Mo)"
        print(f"{e['id']:26s} juvon={e['juvon']:8s} {where:40s} {e['what']}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if "--list" in args:
        show(load()["broll"])
    else:
        show(find([a for a in args if not a.startswith("--")], downloaded_only="--all" not in args))
