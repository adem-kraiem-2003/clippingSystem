"""Carte mot à mot : chaque ligne est retrouvée dans les mots du montage, et une vue lisible est écrite à côté du YAML."""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
COLUMNS = (("Temps", "temps"), ("Mots dits", "phrase"), ("Rôle", "role"), ("Animation explicative", "animation"),
           ("Motion graphique", "graphique"), ("Image IA", "image_ia"), ("Caméra", "camera"), ("Son", "son"), ("Pourquoi", "raison"))


def token(text: str) -> str:
    return re.sub(r"[^a-z0-9']", "", text.lower().replace("’", "'"))


def load(name: str) -> dict:
    card = yaml.safe_load((ROOT / "cartes" / f"{name}.yaml").read_text(encoding="utf-8"))
    card.setdefault("hote", [])
    card.setdefault("mots_cles", [])
    return card


def locate(phrase: str, words: list, cursor: int) -> tuple:
    """Indices du premier et du dernier mot de la phrase, à partir de `cursor`."""
    wanted = [token(t) for t in phrase.split()]
    tokens = [token(w["text"]) for w in words]
    for i in range(cursor, len(tokens) - len(wanted) + 1):
        if tokens[i:i + len(wanted)] == wanted:
            return i, i + len(wanted) - 1
    raise ValueError(f"« {phrase} » absent du montage après le mot {cursor} : la carte doit citer des mots réellement dits")


def resolve(card: dict, words: list) -> list:
    """Lignes de la carte en temps monté. Chaque phrase est cherchée après la précédente."""
    rows, cursor = [], 0
    for line in card["lignes"]:
        first, last = locate(line["phrase"], words, cursor)
        if first > cursor:
            rows.append(plain_row(words, cursor, first - 1))
        rows.append({**line, "t0": words[first]["start"], "t1": words[last]["end"], "first": first, "last": last})
        cursor = last + 1
    if cursor < len(words):
        rows.append(plain_row(words, cursor, len(words) - 1))
    return rows


def plain_row(words: list, first: int, last: int) -> dict:
    """Mots sans ligne dans la carte : ils restent affichés, en texte simple."""
    phrase = " ".join(w["text"] for w in words[first:last + 1])
    return {"phrase": phrase, "role": "texte", "camera": "aucune", "t0": words[first]["start"], "t1": words[last]["end"],
            "first": first, "last": last}


def cell(row: dict, key: str) -> str:
    if key == "temps":
        return f"{row['t0']:.1f} s"
    value = row.get(key)
    return "—" if value in (None, False, "aucune") else str(value)


def write_view(name: str, card: dict, rows: list, duration: float) -> Path:
    head = [f"# Carte mot à mot : {card['clip']}", "", f"{card['sujet']}, {duration:.1f} s après montage.", "",
            "| " + " | ".join(title for title, _key in COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    body = ["| " + " | ".join(cell(row, key) for _title, key in COLUMNS) + " |" for row in rows]
    target = ROOT / "cartes" / f"{name}.md"
    target.write_text("\n".join(head + body) + "\n", encoding="utf-8")
    return target
