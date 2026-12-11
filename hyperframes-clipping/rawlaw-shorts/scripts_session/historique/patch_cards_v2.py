"""Cartes de la version 2 : f01, f02, f04 corrigées, et le premier clip repris au style mixte sous le nom a14m."""
import re
import shutil
from pathlib import Path

import yaml

SCRATCH = Path(__file__).parent
ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts")
path = SCRATCH / "make_hybrid_cards.py"
text = path.read_text(encoding="utf-8")

PAIRS = [
    # f01 : plus de longs passages à petit texte seul
    ('''                    row("and one of the first things you want to know is how long have they been in business", None, ["cap:and one of the first things you want to know is", "it:how long have they", "it:been in business"], "poussee", 2, None, "la question que tout le monde se pose"),
''', '''                    row("and one of the first things you want to know is", None, ["cap:and one of the first things", "cap:you want to know is"], "poussee", 1, None, "il prépare la question"),
                    row("how long have they been in business", serif("HOW LONG"), ["it:how long have they", "it:been in business"], "punch", 2, None, "la question que tout le monde se pose, en grand"),
'''),
    ('''                    row("you don't even get out of the car because you've seen all you need to see", None, ["cap:you don't even get out of the car", "cap:because you've seen", "it:all you need to see"], "punch", 2, None, "retour sur John"),
''', '''                    row("you don't even get out of the car because you've seen all you need to see", {"type": "suivi", "zone": "visage", "label": "SEEN", "depart": "seen"}, ["cap:you don't even get out of the car", "cap:because you've seen", "it:all you need to see"], "punch", 2, None, "le cadre se pose sur son regard quand il dit seen"),
'''),
    # f02 : la vraie question de l'hôte donne le contexte, et « numbers » prépare la chute
    ('source=[232.65, 308.95], ouverture=[269.35, 270.80], hote=[[232.60, 235.30]],', 'source=[227.55, 308.95], ouverture=[269.35, 270.80], hote=[[227.50, 232.40]],'),
    ('''retirer=[[262.80, 268.70, "adresse d'un autre site"], [270.90, 305.10, "passage long"]], mots_cles=["truth", "fact"],
''', '''retirer=[[230.58, 230.90, "« and like »"], [232.30, 235.50, "« I've recently heard you say it »"], [262.80, 268.70, "adresse d'un autre site"], [270.90, 305.10, "passage long"]], mots_cles=["truth", "fact", "numbers"],
'''),
    ('''                    row("i've recently heard you say it so i'd like for you to share what you say", None, None, why="l'hôte pose la question", son="transition"),
''', '''                    row("what do you say to the people that think you guys are just taking a bunch", None, ["cap:what do you say to the people", "cap:that think you guys are just taking a bunch"], son="transition", why="l'hôte pose la vraie question : c'est elle qui explique le mot mill"),
                    row("things are numbers rather than", None, ["it:things are numbers", "cap:rather than"], "punch", 2, None, "le reproche, repris par John à la fin"),
'''),
    # f04 : le paresseux reste à l'écran en vignette, le chemin lumineux remplace le ruban
    ('''                    row("they come out of the tree once a day", None, ["cap:they come out of the tree", "it:once a day"], "poussee", 1, None, "retour sur John"),
                    row("just to shit", None, ["xl:just to shit"], "humour", 2, "humor", "la chute de la blague"),
''', '''                    row("they can barely come down", None, ["cap:they can barely", "cap:come down"], "poussee", 1, None, "le paresseux descend dans sa vignette pendant que John parle", vignette={"etendre": 3}),
                    row("they come out of the tree once a day", None, ["cap:they come out of the tree", "it:once a day"], "poussee", 1, None, "retour sur John"),
                    row("just to shit", None, ["xl:just to shit"], "humour", 2, "humor", "la chute de la blague"),
                    row("and can go back up and sleep", None, ["cap:and can go back up", "cap:and sleep"], why="le paresseux remonte"),
'''),
    ('''row("it's all these different turns and twists and then you end up here", RIBBON, ["cap:it's all these different", "it:turns and twists", "cap:and then you end up here"], "poussee", 2, None, "le ruban tourne autour de lui comme le chemin qu'il décrit"),
''', '''row("it's all these different turns and twists and then you end up here", {"type": "chemin"}, ["cap:it's all these different", "it:turns and twists", "cap:and then you end up here"], "poussee", 2, None, "le chemin lumineux du panneau continue autour de lui et se pose sur lui au mot here"),
'''),
]
for old, new in PAIRS:
    if old not in text:
        raise SystemExit(f"introuvable : {old[:90]}")
    text = text.replace(old, new)
text = text.replace('''        return "panneau strié, " + ("chemin''', '''        return "panneau strié, " + ("chemin''')
text = text.replace('''    return {"arc": "mots en arc derrière la tête (Ref 1)", "ruban": "ruban autour de la personne (Ref 1)",''',
                    '''    return {"arc": "mots en arc derrière la tête (Ref 1)", "ruban": "ruban autour de la personne (Ref 1)", "suivi": "cadre de suivi sur le regard (Ref 1)", "chemin": "chemin lumineux autour de la personne (Ref 2)",''')
path.write_text(text, encoding="utf-8")

card = yaml.safe_load((ROOT / "cartes/a14s.yaml").read_text(encoding="utf-8"))
lines = {line["phrase"]: line for line in card["lignes"]}
first = card["lignes"][0]
card = {**card, "clip": "a14m", "mixte": True}
card.pop("cartouches", None)


def texts(line: dict, new: list) -> None:
    line["texte"] = new


updated = []
seen_money = 0
for line in card["lignes"]:
    line = dict(line)
    phrase = line["phrase"]
    if phrase == "money makes the skin thick and green":
        seen_money += 1
        if seen_money == 1:
            line["fx"] = {"type": "derriere", "mot": "MONEY", "style": "chrome", "teinte": "or"}
            line["texte"] = ["cap:money makes the skin", "it:thick and green"]
            line["animation"] = "MONEY en or chromé derrière la tête, fond assombri"
            line.pop("son", None)
        else:
            line["fx"] = {"type": "papier", "vert": True}
            line["texte"] = ["cap:money makes the skin", "xl:thick", "cap:and", "vert:green"]
            line["animation"] = "balayage vers le papier, la silhouette se remplit de vert du bas vers le haut, jusqu'au mot green"
            line["graphique"] = "silhouette qui se remplit"
            line.pop("son", None)
    elif phrase == "see nobody knows about this stuff":
        line.pop("son", None)
    elif phrase == "everyone sees the tip of the iceberg":
        line["fx"] = {"type": "papier", "image": "iceberg", "decalage": 130, "revele": True, "revele_sur": "iceberg", "sans_personne": True}
        line["texte"] = ["cap:everyone sees", "xl:the tip", "cap:of the iceberg"]
        line["y"] = 440
        line["animation"] = "balayage vers l'image seule, la masse cachée se dévoile au mot iceberg, sans silhouette devant"
        line.pop("son", None)
    elif phrase == "listen the hate that comes":
        line["texte"] = ["cap:listen, the", "xl:hate", "cap:that comes"]
    elif phrase == "they're dissecting your double chin":
        line["texte"] = ["cap:they're dissecting", "it:your double chin"]
    elif phrase == "your fat face":
        line["texte"] = ["it:your fat face"]
    elif phrase == "your big head":
        line["texte"] = ["it:your big head"]
    elif phrase == "people that get to be behind a screen":
        line["texte"] = ["cap:people that get to be", "it:behind", "cap:a screen"]
        line["y"] = 1290
        line.pop("son", None)
    elif phrase == "and anonymous":
        line["texte"] = ["cap:and", "it:anonymous"]
        line["y"] = 1290
    elif phrase == "they can be very mean":
        line["texte"] = ["cap:they can be very", "xl:mean"]
    elif phrase == "and over the years":
        continue
    elif phrase == "i've developed a very thick skin":
        line = {"phrase": "and over the years i've developed a very thick skin", "role": "affirmation", "camera": "poussee", "intensite": 2,
                "texte": ["cap:and over the years", "cap:i've developed a very", "it:thick skin"], "y": 1020,
                "carte": {"titre": "Over the years", "valeurs": [{"texte": "a very thick skin", "mot": "thick"}]},
                "animation": "carte en verre, la courbe monte avec les années jusqu'à thick skin", "graphique": "carte en verre", "image_ia": "non",
                "raison": "le ruban brun n'expliquait rien, la courbe dit exactement sa phrase"}
    elif phrase == "and i'll tell you what makes the skin thicker":
        line["texte"] = ["cap:and i'll tell you", "cap:what makes the skin", "xl:thicker"]
    elif phrase == "money":
        line["fx"] = {"type": "derriere", "mot": "MONEY", "style": "chrome", "teinte": "or", "eclair": True}
        line["son"] = "payoff"
    elif phrase == "like an alligator":
        line["texte"] = ["cap:like an", "xl:alligator"]
    updated.append(line)
card["lignes"] = updated
(ROOT / "cartes/a14m.yaml").write_text(yaml.safe_dump(card, allow_unicode=True, sort_keys=False, width=170), encoding="utf-8")
target = ROOT / "assets/ia/a14m"
target.mkdir(parents=True, exist_ok=True)
for image in (ROOT / "assets/ia/a14s").glob("*.jpg"):
    shutil.copy(image, target / image.name)
print("cartes v2 ok")
