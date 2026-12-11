"""Cartes des 12 autres clips, version anti-formule. Chaque clip repart de sa carte d'origine (sauvegarde .v3_avant_variete).

Règles appliquées à tous : plus d'étiquette jaune, aucun mot géant en serif doré, au plus 2 lignes en serif, l'emphase passe par `gros`, `brut`
ou `espace` choisis par le sens du mot, puces, cartes de verre et arcs seulement là où la famille les demande."""
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
sys.path[:0] = [str(ROOT / "tools"), "D:/clippingsystem/hyperframes-clipping/lhm-shorts/tools"]
import variete_rl as V

SERIF = ("it", "xl", "vert")
STAMP_Y = 1400
STAMP_FEUTRE_Y = 1330


def load(name: str) -> dict:
    path = ROOT / "cartes" / f"{name}.yaml"
    backup = path.with_name(f"{name}.yaml.v3_avant_variete")
    if not backup.exists():
        shutil.copy(path, backup)
    master = ROOT / "finals" / f"{name}_master.mp4"
    old = ROOT / "finals" / f"{name}_v3_avant_variete.mp4"
    if master.exists() and not old.exists():
        shutil.copy(master, old)
    return yaml.safe_load(backup.read_text(encoding="utf-8"))


def restyle_text(row: dict, index: int, emph: dict) -> None:
    lines = []
    for j, line in enumerate(row.get("texte") or []):
        size, text = line.split(":", 1)
        if size in SERIF:
            size = emph.get(f"{index}:{j}", emph.get(index, "cap"))
        lines.append(f"{size}:{text}")
    if lines:
        row["texte"] = lines


def drop_glass(row: dict, index: int, spec: dict) -> None:
    removed = False
    if index not in spec.get("keep_puces", ()) and row.pop("puces", None) is not None:
        removed = True
    if index not in spec.get("keep_carte", ()) and row.pop("carte", None) is not None:
        removed = True
    if removed and not (row.get("fx") or {}).get("type") in ("papier", "panneau"):
        row.pop("y", None)


def apply_patch(row: dict, patch: dict) -> None:
    for key, value in patch.items():
        if value is None:
            row.pop(key, None)
        else:
            row[key] = value


def build(name: str, spec: dict) -> None:
    card = load(name)
    card.update({"titre": False, "accent": spec["accent"], "transition": spec["transition"], "famille": spec["famille"]})
    for index, row in enumerate(card["lignes"]):
        restyle_text(row, index, spec.get("emph", {}))
        drop_glass(row, index, spec)
        if (row.get("fx") or {}).get("type") == "arc" and index not in spec.get("keep_arc", ()):
            row.pop("fx")
        apply_patch(row, spec.get("rows", {}).get(index, {}))
    for index, row in enumerate(card["lignes"]):
        fx = row.get("fx") or {}
        if fx.get("type") == "derriere" and not fx.get("affiche"):
            ok = fx.get("style") in V.STYLES or (fx.get("style") == "chrome" and index in spec.get("keep_chrome", ()))
            assert ok, f"{name} ligne {index} : mot géant sans style de la grammaire ({fx})"
    (ROOT / "cartes" / f"{name}.yaml").write_text(yaml.safe_dump(card, sort_keys=False, allow_unicode=True, width=200), encoding="utf-8")
    print(f"{name}: carte écrite ({len(card['lignes'])} lignes)")


def stamp(word: str, text: str, style: str, colour: str, y: int = STAMP_Y, hold: float = 0.0, size: int = None) -> dict:
    spec = {"mot": word, "texte": text, "style": style, "couleur": colour, "y": y, "tenir": hold}
    if size:
        spec["taille"] = size
    return {"mot_geant": spec}


GIANT = lambda word, style, **extra: {"fx": {"type": "derriere", "mot": word, "style": style, **extra}}

SPECS = {
    "a14m": dict(accent="vert", transition="poussee", famille=["G", "E"], keep_arc={1}, keep_chrome={14},
                 emph={3: "gros", 9: "espace", 10: "brut", 13: "gros", 17: "gros", "15:3": "vert"},
                 rows={0: GIANT("MONEY", "aplat"), 4: GIANT("HATE", "tampon", couleur="rouge")}),
    "f01": dict(accent="violet", transition="balayage", famille=["T", "A"],
                emph={1: "gros", 4: "it", 6: "gros", 10: "espace"},
                rows={0: {"fx": None, **stamp("out", "OUT OF BUSINESS", "tampon", "rouge")},
                      4: {"fx": None},
                      7: stamp("out", "OUT OF BUSINESS", "tampon", "rouge"),
                      13: GIANT("REPUTATION", "contour")}),
    "f02": dict(accent="cyan", transition="coupe", famille=["E", "B"], keep_carte={7},
                emph={7: "gros", 13: "gros", 5: "it", 8: "it"},
                rows={0: {"fx": None, "cadre": "solo_cu", "fige": {"depuis": "opposite", "mot": "mill", "marque": "aucune", "duree": 1.7},
                           "mot_geant": {"mot": "opposite", "texte": "mill", "style": "barre", "couleur": "rouge", "y": 1380, "tenir": 0.4, "taille": 300,
                                         "barre_sur": "mill"}},
                      6: {"texte": ["espace:here's the truth"]},
                      11: GIANT("GIGANTIC", "aplat"),
                      14: GIANT("FACT", "tampon")}),
    "f03": dict(accent="rose", transition="flash", famille=["G", "A"],
                emph={1: "gros", 4: "it", 5: "gros", 14: "brut"},
                rows={0: GIANT("TURN", "feutre", vide=True),
                      1: {"fx": None},
                      15: GIANT("ULTIMA", "aplat"),
                      17: {"fx": None},
                      18: GIANT("CHANCE", "contour", vide=True),
                      21: {"fx": None, **stamp("would", "go", "feutre", "", 1380, 0.5, 320)}}),
    "f04": None,
    "f06": dict(accent="orange", transition="poussee", famille=["G", "B"], keep_carte={9},
                emph={1: "gros", "3:1": "it", 9: "gros", 16: "brut", 18: "it", 20: "espace"},
                rows={0: GIANT("LUCK", "contour"), 8: GIANT("EVERY DAY", "aplat"), 21: GIANT("PRACTICED", "feutre")}),
    "f07": dict(accent="rouge", transition="balayage", famille=["C", "A"],
                emph={3: "gros", 8: "it", 11: "it"},
                rows={0: {"fx": {"type": "derriere", "mot": "GAME", "vide": True,
                                 "affiche": {"fond": "rouge", "encre": "#111111", "cle": ["game"], "cle_couleur": "creme"}}},
                      6: GIANT("WIN", "contour"), 10: GIANT("YOURSELF", "aplat")}),
    "f08": None,
    "f09": dict(accent="or", transition="iris", famille=["R", "B"], keep_carte={5}, keep_puces={6},
                emph={0: "gros", 5: "gros", 7: "gros", 10: "espace", 12: "it"},
                rows={0: {"fx": None}, 13: GIANT("CERTAINTY", "aplat")}),
    "f10": dict(accent="rose", transition="poussee", famille=["S", "A"],
                emph={4: "gros", 7: "espace", 10: "gros", 13: "it"},
                rows={0: {"fx": {"type": "papier", "dessin": "fourmis_noto", "sans_personne": True, "vide": True, "etendre": 0}, "y": 1290},
                      9: GIANT("BALANCED", "contour"), 10: {"fx": None}}),
    "f11": dict(accent="violet", transition="balayage", famille=["T", "B"], keep_chrome={18},
                emph={6: "espace", 9: "gros", 17: "it"},
                rows={0: {"fx": None, **stamp("hire", "hire", "feutre", "violet", STAMP_FEUTRE_Y, 0.4, 300)}}),
    "f12": None,
    "f13": dict(accent="orange", transition="iris", famille=["S", "F"],
                emph={3: "gros", 8: "gros", 11: "gros", 12: "it", 13: "it"},
                rows={0: {"fx": {"type": "panneau", "dessin": "balance", "etendre": 0}, "y": 1290},
                      4: GIANT("VISION", "aplat")}),
    "f15": dict(accent="lime", transition="coupe", famille=["R", "A"], keep_arc={4},
                emph={0: "gros", 8: "gros", 11: "it", 15: "it"},
                rows={0: {"fx": None}, 14: GIANT("PURPOSE", "contour")}),
    "f16": dict(accent="or", transition="poussee", famille=["C", "A"], keep_chrome={0},
                emph={10: "gros", 15: "gros", "5:2": "it", 17: "it"},
                rows={0: {"fx": {"type": "derriere", "mot": "GOLD", "style": "chrome", "teinte": "or"}}, 8: GIANT("AI", "aplat")}),
}

if __name__ == "__main__":
    wanted = sys.argv[1:] or [name for name, spec in SPECS.items() if spec]
    for name in wanted:
        build(name, SPECS[name])
