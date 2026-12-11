"""Cartes du style mixte (Ref 1 + Ref 2), à partir du master a14s. Une ligne : mots dits, effet, texte affiché, caméra, son, raison."""
from pathlib import Path

import yaml

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/cartes")
LOW = 1290
HEADER = 170
OVER_CARD = 1020


def row(phrase, fx=None, texte=None, cam="aucune", i=2, son=None, why="", **extra):
    out = {"phrase": phrase, "camera": cam, "intensite": i, "raison": why}
    if fx:
        out["fx"] = fx
    if texte:
        out["texte"] = texte
    if son:
        out["son"] = son
    out["animation"] = describe(fx, extra)
    out["image_ia"] = fx["image"] if fx and fx.get("image") else "—"
    out.update(extra)
    return out


def describe(fx, extra):
    if extra.get("carte"):
        return "carte en verre, courbe lumineuse qui monte (Ref 2)"
    if extra.get("puces"):
        return "mot chromé et puces en verre (Ref 2)"
    if not fx:
        return "petites capitales et serif italique, mot à mot"
    if fx["type"] == "derriere":
        return f"{fx['mot']} chromé derrière la tête, trait de lumière (Ref 2)" if fx.get("style") == "chrome" else f"{fx['mot']} géant derrière la tête (Ref 1)"
    if fx["type"] == "panneau":
        return "panneau strié, " + ("chemin lumineux de nœud en nœud (Ref 2)" if fx.get("noeuds") else "nuée de points par vagues")
    return {"arc": "mots en arc derrière la tête (Ref 1)", "ruban": "ruban autour de la personne (Ref 1)", "suivi": "cadre de suivi sur le regard (Ref 1)", "chemin": "chemin lumineux autour de la personne (Ref 2)",
            "papier": "monde papier (Ref 1)" + (f", {fx['dessin']}" if fx.get("dessin") else "")}[fx["type"]]


def chrome(mot, **kw):
    return {"type": "derriere", "mot": mot, "style": "chrome", **kw}


def serif(mot, couleur="or"):
    return {"type": "derriere", "mot": mot, "couleur": couleur}


def image(name, extend=0):
    fx = {"type": "papier", "image": name, "repli": name, "decalage": 0, "sans_personne": True, "vide": True}
    return {**fx, "etendre": extend} if extend else fx


def drawing(name, extend):
    return {"type": "papier", "dessin": name, "sans_personne": True, "vide": True, "etendre": extend}


ARC, RIBBON = {"type": "arc"}, {"type": "ruban"}

CARDS = {
    "f01": dict(sujet="WHY TIME IN BUSINESS BUILDS CREDIBILITY", source=[155.05, 202.95], ouverture=[168.80, 171.05],
                retirer=[[158.50, 159.46, "faux départ"], [171.90, 177.70, "chiffre daté : 35 ans"], [193.00, 197.60, "phrase de transition"]],
                cadres=[[155.00, 157.20, "split"]], mots_cles=["credible", "reputation"],
                lignes=[
                    row("because most businesses go out of business", chrome("OUT"), ["cap:because most businesses", "it:go out of business"], "punch", 2, "statement", "la phrase qui fait peur, dès la première seconde"),
                    row("our greatest strength is the time we've been in business", None, ["cap:our greatest strength is", "xl:the time", "cap:we've been in business"], "poussee", 1, "transition", "retour au début du raisonnement, l'hôte à l'écran"),
                    row("look at a business", ARC, None, why="il nous fait regarder : les mots tournent autour de lui"),
                    row("and one of the first things you want to know is", None, ["cap:and one of the first things", "cap:you want to know is"], "poussee", 1, None, "il prépare la question"),
                    row("how long have they been in business", serif("HOW LONG"), ["it:how long have they", "it:been in business"], "punch", 2, None, "la question que tout le monde se pose, en grand"),
                    row("the longer somebody's been in business the more credible they are", None, ["cap:the longer somebody's been in business", "it:the more credible they are"], "poussee", 2, None, "la courbe monte avec le temps, c'est exactement sa phrase",
                        y=OVER_CARD, carte={"titre": "The longer in business", "valeurs": [{"texte": "more credible", "mot": "credible"}]}),
                    row("why", None, ["xl:why"], "punch", 2, None, "la question qui relance"),
                    row("because most businesses go out of business", None, ["cap:because most businesses", "it:go out of business"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("if you pull up to a restaurant and the parking lot's full", drawing("parking_plein", 1), ["cap:if you pull up to a restaurant", "cap:and the parking lot's", "it:full"], son="transition", why="les voitures remplissent les places jusqu'au mot full", y=LOW),
                    row("you walk up and you'll wait in line", None, ["cap:you walk up and", "it:you'll wait in line"], why="la file se forme devant la porte", monde="papier", y=LOW),
                    row("if you pull into a restaurant and the parking lot's empty", drawing("parking_vide", 1), ["cap:if you pull into a restaurant", "cap:and the parking lot's", "it:empty"], son="transition", why="même parking, fenêtres éteintes, une seule voiture entre", y=LOW),
                    row("you pull out", None, ["it:you pull out"], why="la voiture repart sur ses mots", monde="papier", y=LOW, son="humor"),
                    row("you don't even get out of the car because you've seen all you need to see", {"type": "suivi", "zone": "visage", "label": "SEEN", "depart": "seen"}, ["cap:you don't even get out of the car", "cap:because you've seen", "it:all you need to see"], "punch", 2, None, "le cadre se pose sur son regard quand il dit seen"),
                    row("it's reputation years in and years out", chrome("REPUTATION"), ["cap:it's", "it:reputation", "cap:years in and years out"], "poussee", 3, "end", "le mot qui reste, posé par les années",
                        puces=[{"mot": "in", "label": "Years in", "x": 120, "y": 1085, "icone": "calendrier"}, {"mot": "out", "label": "Years out", "x": 600, "y": 1085, "icone": "calendrier"}]),
                ]),
    "f02": dict(sujet="JOHN RESPONDS TO CRITICISM OF LARGE FIRMS", source=[227.55, 308.95], ouverture=[269.35, 270.80], hote=[[227.50, 232.40]],
                retirer=[[230.58, 230.90, "« and like »"], [232.30, 235.50, "« I've recently heard you say it »"], [262.80, 268.70, "adresse d'un autre site"], [270.90, 305.10, "passage long"]], mots_cles=["truth", "fact", "numbers"],
                lignes=[
                    row("we are the opposite of a mill", chrome("MILL"), ["cap:we are the", "it:opposite of a mill"], "punch", 2, "statement", "la réponse la plus nette"),
                    row("what do you say to the people that think you guys are just taking a bunch", None, ["cap:what do you say to the people", "cap:that think you guys are just taking a bunch"], son="transition", why="l'hôte pose la vraie question : c'est elle qui explique le mot mill"),
                    row("things are numbers rather than", None, ["it:things are numbers", "cap:rather than"], "punch", 2, None, "le reproche, repris par John à la fin"),
                    row("what i would say is people say a lot of shit", None, ["cap:what i would say is people say", "it:a lot of shit"], "punch", 2, None, "le ton de John"),
                    row("to make themselves feel better", None, ["cap:to make themselves feel better"], "poussee", 1, None, "la suite de la phrase"),
                    row("you can't listen to that", None, ["it:you can't listen to that"], "punch", 2, None, "sa règle"),
                    row("here's the truth", ARC, None, "poussee", 1, None, "il annonce"),
                    row("our law firm is on a docket 100 to 150 times a week every week", None, ["cap:our law firm is on a docket", "it:100 to 150", "cap:times a week every week"], "poussee", 2, None, "le chiffre dit s'affiche sur sa carte, présenté comme son propos",
                        y=OVER_CARD, carte={"titre": "Times a week", "valeurs": [{"texte": "100", "mot": "100"}, {"texte": "150", "mot": "150"}]}),
                    row("we try more cases", None, ["cap:we try", "it:more cases"], "punch", 2, None, "l'affirmation, sur John"),
                    row("than any other firm in the country", {"type": "panneau", "grille": "hundreds", "etendre": 1}, ["cap:than any other firm", "cap:in the country"], son="transition", why="on quitte le plateau pour voir la masse", y=HEADER),
                    row("by hundreds and hundreds and hundreds of cases", None, ["it:by hundreds and hundreds", "it:and hundreds of cases"], why="une vague de points à chaque hundreds", y=1425),
                    row("our results are gigantic", serif("GIGANTIC"), ["cap:our results are", "xl:gigantic"], "punch", 2, None, "le mot prend tout le haut de l'image"),
                    row("we are the opposite of a mill", None, ["cap:we are the", "it:opposite of a mill"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("the numbers don't lie", None, ["cap:the", "xl:numbers", "cap:don't lie"], "punch", 2, None, "montée finale"),
                    row("and it's not bragging if it's a fact", chrome("FACT"), ["cap:and it's not bragging", "it:if it's a fact"], "punch", 3, "end", "la chute sur le mot le plus fort"),
                ]),
    "f04": dict(sujet="HARD WORK, LUCK AND GRATITUDE", source=[505.30, 555.45], ouverture=[531.10, 532.90], hote=[[511.50, 512.00]],
                retirer=[[539.40, 539.75, "« You know, »"], [511.50, 512.00, "« Okay. »"]], corriger={519.22: "to"}, mots_cles=["lucky"],
                lignes=[
                    row("and all they did was be born", chrome("BORN", vide=True), ["cap:and all they did was", "it:be born"], "aucune", 2, "statement", "le master est noir ici : le mot chromé remplit l'image"),
                    row("here's the lucky part of life", ARC, None, son="transition", why="il annonce l'idée"),
                    row("today in the jungle a sloth will be born", image("paresseux", 1), ["cap:today in the jungle", "it:a sloth will be born"], son="transition", why="il raconte une image", y=LOW),
                    row("a sloth is fucked day one", None, ["cap:a sloth is", "xl:fucked", "cap:day one"], why="le rire", monde="papier", y=LOW, son="humor"),
                    row("they can barely come down", None, ["cap:they can barely", "cap:come down"], "poussee", 1, None, "le paresseux descend dans sa vignette pendant que John parle", vignette={"etendre": 3}),
                    row("they come out of the tree once a day", None, ["cap:they come out of the tree", "it:once a day"], "poussee", 1, None, "retour sur John"),
                    row("just to shit", None, ["xl:just to shit"], "humour", 2, "humor", "la chute de la blague"),
                    row("and can go back up and sleep", None, ["cap:and can go back up", "cap:and sleep"], why="le paresseux remonte"),
                    row("just biologically they're fucked", None, ["cap:just biologically", "it:they're fucked"], "punch", 2, None, "il insiste"),
                    row("a lion is born and he's the king she's the queen", image("lion"), ["cap:a lion is born", "cap:and he's", "it:the king", "cap:she's the queen"], son="transition", why="le contraste avec le paresseux, l'image couvre le noir du master", y=LOW),
                    row("and all they did was be born", chrome("BORN", vide=True), ["cap:and all they did was", "it:be born"], "aucune", 3, "payoff", "le plan d'ouverture revient à l'identique, c'est le rappel"),
                    row("we're born in america instead of north korea", {"type": "panneau", "etendre": 1, "noeuds": [{"mot": "america", "label": "America"}, {"mot": "parents", "label": "Good parents"}]},
                        ["cap:we're born in america", "cap:instead of north korea"], son="transition", why="sa vie en étapes : un chemin de nœud en nœud", y=HEADER),
                    row("we had good parents instead of bad parents", None, ["cap:we had good parents", "cap:instead of bad parents"], why="deuxième étape", y=HEADER),
                    row("we went to good schools instead of bad schools", None, ["cap:we went to", "it:good schools", "cap:instead of bad schools"], "poussee", 2, None, "retour sur John, les deux puces opposent les deux vies", cadre="solo_cu",
                        puces=[{"mot": "good", "label": "Good schools", "x": 110, "y": 1085, "icone": "etoile"}, {"mot": "bad", "label": "Bad schools", "x": 590, "y": 1085, "icone": "dossier"}]),
                    row("it's all these different turns and twists and then you end up here", {"type": "chemin"}, ["cap:it's all these different", "it:turns and twists", "cap:and then you end up here"], "poussee", 2, None, "le chemin lumineux du panneau continue autour de lui et se pose sur lui au mot here"),
                    row("and when you end up here you can't just say hey", None, ["cap:and when you end up here", "it:you can't just say hey"], "poussee", 2, None, "le ton se durcit, l'hôte écoute"),
                    row("it was all me", serif("ME", "rouge"), ["cap:it was all", "xl:me"], "poussee", 3, "riser", "ce qu'on ne peut pas dire"),
                    row("because it wasn't", None, ["it:because it wasn't"], "punch", 3, "end", "la leçon, sur John en plein cadre", plein=True),
                ]),
}

for name, card in CARDS.items():
    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump({"clip": name, "mixte": True, **card}, allow_unicode=True, sort_keys=False, width=170), encoding="utf-8")
print(len(CARDS), "cartes")
