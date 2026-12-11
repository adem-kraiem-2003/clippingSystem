"""Contrôle anti-formule du lot, lu dans les cartes (règle du 8 nov. 2026).

    python -X utf8 tools/check_variete_rl.py            # tout le lot, dans l'ordre de publication
    python -X utf8 tools/check_variete_rl.py f04 f08     # quelques clips seulement (les voisins sont pris dans cette liste)

Règles : deux clips voisins n'ouvrent jamais pareil ; mot chromé dans au plus 1 clip sur 3 et une fois par clip ; au plus 2 lignes en
serif italique par clip ; plus d'étiquette jaune ; une couleur d'accent et une transition déclarées. Code de sortie 1 si une règle casse."""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
PUBLICATION_ORDER = ["a14m", "f01", "f02", "f03", "f04", "f06", "f07", "f08", "f09", "f10", "f11", "f12", "f13", "f15", "f16"]
SERIF_SIZES = ("it", "xl", "vert")
MAX_SERIF_LINES = 2
MAX_CHROME_SHARE = 1 / 3


def opening(card: dict) -> str:
    """Type d'ouverture : ce que l'œil voit dans la première ligne de la carte."""
    first = card["lignes"][0]
    fx = first.get("fx") or {}
    if first.get("fige"):
        return "image figée"
    if fx.get("affiche"):
        return "phrase plein écran"
    if fx.get("type") == "derriere":
        return "mot chromé" if fx.get("style") == "chrome" else "mot derrière la tête"
    if fx.get("type") in ("papier", "panneau"):
        return "scène dessinée"
    if first.get("mot_geant"):
        return "mot posé sur l'image"
    if fx.get("type") == "arc":
        return "mots en arc"
    return "caméra seule"


def opening_style(card: dict) -> str:
    first = card["lignes"][0]
    fx = first.get("fx") or {}
    return (fx.get("style") or (first.get("mot_geant") or {}).get("style") or (first.get("fige") or {}).get("marque") or fx.get("dessin") or "-")


def chrome_count(card: dict) -> int:
    return sum(1 for r in card["lignes"] if (r.get("fx") or {}).get("style") == "chrome")


def serif_lines(card: dict) -> int:
    shown = [r for r in card["lignes"] if not r.get("sans_texte") and not (r.get("fx") or {}).get("affiche")]
    return sum(1 for r in shown for line in r.get("texte") or [] if line.split(":", 1)[0] in SERIF_SIZES)


def yellow_label(card: dict) -> bool:
    return bool(card.get("mixte") and card.get("sujet") and card.get("titre") is not False)


def main(names: list) -> int:
    cards = [(name, yaml.safe_load((ROOT / "cartes" / f"{name}.yaml").read_text(encoding="utf-8"))) for name in names]
    faults = []
    print(f"{'clip':5s} {'ouverture':24s} {'style':10s} {'chrome':>6s} {'serif':>5s} {'étiquette':>9s}  {'accent':8s} {'transition':10s} familles")
    for name, card in cards:
        chrome, serif, label = chrome_count(card), serif_lines(card), yellow_label(card)
        print(f"{name:5s} {opening(card):24s} {opening_style(card):10s} {chrome:6d} {serif:5d} {'oui' if label else 'non':>9s}  {card.get('accent', '-'):8s} "
              f"{card.get('transition', '-'):10s} {'+'.join(card.get('famille', [])) or '-'}")
        if chrome > 1:
            faults.append(f"{name} : {chrome} mots chromés (1 au plus)")
        if serif > MAX_SERIF_LINES:
            faults.append(f"{name} : {serif} lignes en serif italique ({MAX_SERIF_LINES} au plus)")
        if label:
            faults.append(f"{name} : étiquette jaune encore présente")
        if not card.get("accent") or not card.get("transition"):
            faults.append(f"{name} : couleur d'accent ou transition non déclarée")
    for (left, a), (right, b) in zip(cards, cards[1:]):
        if opening(a) == opening(b):
            faults.append(f"{left} et {right} ouvrent pareil ({opening(a)})")
        if a.get("accent") and a.get("accent") == b.get("accent"):
            faults.append(f"{left} et {right} ont la même couleur d'accent ({a['accent']})")
        if a.get("transition") and a.get("transition") == b.get("transition"):
            faults.append(f"{left} et {right} ont la même transition ({a['transition']})")
    with_chrome = sum(1 for _n, c in cards if chrome_count(c))
    if with_chrome > max(1, int(len(cards) * MAX_CHROME_SHARE)):
        faults.append(f"mot chromé dans {with_chrome} clips sur {len(cards)} (1 sur 3 au plus)")
    print()
    print("règles cassées :" if faults else "aucune règle cassée")
    for fault in faults:
        print(" -", fault)
    return 1 if faults else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:] or PUBLICATION_ORDER))
