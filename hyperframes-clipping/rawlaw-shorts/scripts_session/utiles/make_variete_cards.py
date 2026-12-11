"""Cartes des trois prototypes anti-formule (f04 A+C, f08 E+B, f12 D+F). Les anciennes cartes et les anciens masters sont gardés en .v3_avant_variete."""
import shutil
from pathlib import Path

import yaml

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")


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


def save(name: str, card: dict) -> None:
    (ROOT / "cartes" / f"{name}.yaml").write_text(yaml.safe_dump(card, sort_keys=False, allow_unicode=True, width=200), encoding="utf-8")


def row(card: dict, phrase: str, occurrence: int = 0) -> dict:
    found = [r for r in card["lignes"] if r["phrase"] == phrase]
    return found[occurrence]


def retext(r: dict, *lines: str) -> None:
    r["texte"] = list(lines)
    r["animation"] = "sous-titres a14s_v1, emphase en capitales condensées couleur d'accent"


def f04() -> None:
    card = load("f04")
    card.update({"titre": False, "accent": "vert", "transition": "iris", "famille": ["A", "C"], "mots_cles": ["lucky", "sloth", "lion", "born", "schools", "me"]})
    first = row(card, "and all they did was be born", 0)
    first["fx"] = {"type": "derriere", "mot": "BORN", "vide": True, "affiche": {"fond": "vert", "encre": "#111111", "cle": ["born"]}}
    first["animation"] = "affiche plein écran sur aplat vert, chaque mot claque sur son instant (famille C)"
    retext(row(card, "a sloth is fucked day one"), "cap:a sloth is", "gros:fucked", "cap:day one")
    retext(row(card, "they come out of the tree once a day"), "cap:they come out of the tree", "cap:once a day")
    retext(row(card, "just biologically they're fucked"), "cap:just biologically", "gros:they're fucked")
    retext(row(card, "a lion is born and he's the king she's the queen"), "cap:a lion is born", "cap:and he's", "cap:the king", "cap:she's the queen")
    row(card, "a lion is born and he's the king she's the queen")["animation"] = "lion animé Noto, couronne animée Noto qui tombe sur king, tels quels"
    payoff = row(card, "and all they did was be born", 1)
    payoff["fx"] = {"type": "derriere", "mot": "BORN", "vide": True, "affiche": {"fond": "#111111", "encre": "creme", "cle": ["born"]}}
    payoff["animation"] = "l'affiche d'ouverture revient en négatif : la rime visuelle"
    schools = row(card, "we went to good schools instead of bad schools")
    schools.pop("puces", None)
    retext(schools, "cap:we went to", "cap:good schools", "cap:instead of bad schools")
    retext(row(card, "it's all these different turns and twists and then you end up here"), "cap:it's all these different", "cap:turns and twists", "cap:and then you end up here")
    row(card, "it's all these different turns and twists and then you end up here")["animation"] = "chemin lumineux autour de la personne (Ref 2)"
    retext(row(card, "and when you end up here you can't just say hey"), "cap:and when you end up here", "gros:you can't just say hey")
    me = row(card, "it was all me")
    me["fx"] = {"type": "derriere", "mot": "ME", "style": "aplat"}
    me["animation"] = "ME en capitales sur aplat vert derrière la tête"
    save("f04", card)


def f08() -> None:
    card = load("f08")
    card.update({"titre": False, "accent": "cyan", "transition": "coupe", "famille": ["E", "B"], "mots_cles": ["circle", "repetition", "donuts", "working", "return"]})
    first = row(card, "i'm never going to do nothing but circle")
    first.pop("fx", None)
    first["fige"] = {"depuis": "nothing", "mot": "circle", "marque": "cercle", "duree": 1.7}
    retext(first, "cap:i'm never going to do", "cap:nothing but circle")
    first["animation"] = "l'image se fige sur « nothing », cercle au feutre rouge tracé sur John au mot circle (famille E)"
    retext(row(card, "as long as i know i'm getting x amount of cases for x amount of dollars"), "cap:as long as i know i'm getting", "cap:x amount of cases", "cap:for x amount of dollars")
    row(card, "as long as i know i'm getting x amount of cases for x amount of dollars")["animation"] = "carte en verre, courbe lumineuse qui monte (famille B)"
    retext(row(card, "but you could only do it one time per drive-thru"), "cap:but you could only do it", "gros:one time", "cap:per drive-thru")
    retext(row(card, "how many times would you circle that bank a day to do that"), "cap:how many times would you", "cap:circle that bank a day", "cap:to do that")
    row(card, "how many times would you circle that bank a day to do that")["animation"] = "la voiture fait des tours, une pièce par tour"
    retext(row(card, "as long as i'm getting that kind of return and i can quantify it"), "cap:as long as i'm getting", "cap:that kind of return", "cap:and i can quantify it")
    payoff = row(card, "and i'm never going to do nothing but circle")
    payoff["fige"] = {"depuis": "nothing", "mot": "circle", "marque": "souligne", "duree": 1.5}
    payoff["animation"] = "la phrase d'ouverture revient : nouvelle image figée, cette fois soulignée au feutre"
    last = row(card, "it's working and until it stops working i'm going to keep driving through the drive-thru")
    last["fx"] = {"type": "derriere", "mot": "WORKING", "style": "contour"}
    retext(last, "cap:it's working and until it stops working", "cap:i'm going to keep driving", "cap:through the drive-thru")
    last["animation"] = "WORKING en contour cyan derrière la tête"
    save("f08", card)


def f12() -> None:
    card = load("f12")
    card.update({"titre": False, "accent": "rouge", "transition": "flash", "famille": ["D", "F"], "mots_cles": ["smart", "dangerous", "street"]})
    first = row(card, "smart enough to go find people who are", 0)
    first["fx"] = {"type": "derriere", "mot": "SMART", "style": "decoupe"}
    retext(first, "cap:smart enough to", "cap:go find people who are")
    first["animation"] = "SMART en lettres découpées façon coupure de journal, derrière la tête (famille D)"
    retext(row(card, "one of the most important things i write is this"), "cap:one of the most important things", "cap:i write is this")
    retext(row(card, "i'm not a smart person"), "cap:i'm not a", "cap:smart person")
    bull = row(card, "bullshit")
    bull.pop("texte", None)
    bull.update({"cadre": "host", "sans_texte": True, "mot_geant": {"mot": "bullshit", "style": "tampon", "y": 1180, "tenir": .5},
                 "animation": "l'hôte en plein cadre, BULLSHIT tamponné en rouge (famille F)"})
    different = row(card, "i'm a different smart")
    different.pop("puces", None)
    retext(different, "cap:i'm a", "cap:different smart")
    street = row(card, "i'm a street smart person")
    street.pop("puces", None)
    retext(street, "cap:i'm a", "gros:street smart person")
    line = row(card, "i'm not smart smart but i'm smart enough to know that i'm not smart")
    line.pop("carte", None)
    line.pop("y", None)
    retext(line, "cap:i'm not smart smart", "cap:but i'm smart enough", "cap:to know that", "gros:i'm not smart")
    payoff = row(card, "and smart enough to go find people who are")
    payoff.pop("fx", None)
    payoff.pop("y", None)
    retext(payoff, "cap:and smart enough to go find", "gros:people who are")
    danger = row(card, "the most dangerous person in the world")
    danger["fx"] = {"type": "derriere", "mot": "DANGEROUS", "style": "tampon"}
    retext(danger, "cap:the most", "cap:dangerous person in the world")
    danger["animation"] = "DANGEROUS tamponné en rouge derrière la tête"
    retext(row(card, "and we are full of those people"), "cap:and we are", "cap:full of those people")
    save("f12", card)


f04()
f08()
f12()
print("cartes f04, f08, f12 réécrites ; sauvegardes .v3_avant_variete")
