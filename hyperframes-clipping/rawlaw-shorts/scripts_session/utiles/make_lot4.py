"""Quatrième lot au style mixte : f11, f12, f13. Reprend les réglages de coupe des cartes existantes et remplace leurs lignes."""
from pathlib import Path

import yaml

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/cartes")
LOW, HEADER, OVER_CARD, CHIP_Y = 1290, 170, 1020, 1085


def row(phrase, fx=None, texte=None, cam="aucune", i=2, son=None, why="", animation="petites capitales et serif italique", **extra):
    out = {"phrase": phrase, "camera": cam, "intensite": i, "raison": why}
    if fx:
        out["fx"] = fx
    if texte:
        out["texte"] = texte
    if son:
        out["son"] = son
    out["animation"] = animation
    out["image_ia"] = "—"
    out.update(extra)
    return out


def chrome(word, **kw):
    return {"type": "derriere", "mot": word, "style": "chrome", **kw}


def panel(name, extend=0):
    return {"type": "panneau", "dessin": name, "etendre": extend}


def chip(word, label, x, y=CHIP_Y, icon="etoile"):
    return {"mot": word, "label": label, "x": x, "y": y, "icone": icon}


ARC = {"type": "arc"}

LOTS = {
    "f11": dict(mots_cles=["hire", "devastation"], lignes=[
        row("not would you fire them would you hire them", chrome("HIRE"), ["cap:not would you fire them", "it:would you hire them"], "punch", 2, "statement", "la question qui pique, en premier", animation="HIRE chromé derrière la tête"),
        row("i'm going to ask everybody to", None, ["cap:i'm going to ask everybody to"], "poussee", 1, "transition", "on repart au début"),
        row("make a list of every employee that works in their firm", panel("liste_noms", 1), ["it:make a list", "cap:of every employee that works in their firm"], son="transition", why="la liste se remplit de noms", y=LOW, animation="panneau strié, presse-papiers, les lignes se remplissent"),
        row("every employee front desk", None, ["cap:every employee front desk"], why="la liste continue", y=LOW),
        row("everybody put their name down", None, ["it:everybody", "cap:put their name down"], "punch", 1, None, "retour sur John"),
        row("and then next to the name you're going to put a yes or a no", panel("liste_marques"), ["cap:and then next to the name", "cap:you're going to put", "it:a yes or a no"], why="un oui puis un non tombent sur la liste", y=LOW, animation="la liste reçoit un oui et un non"),
        row("and the question is this", None, ["it:and the question is this"], "punch", 1, None, "il pose la question"),
        row("what would you do if that person knowing everything you know applied for a job at your firm", None, ["cap:what would you do if that person", "cap:knowing everything you know", "it:applied for a job at your firm"], "poussee", 2, None, "la mise en situation"),
        row("would you hire them yes or no", ARC, None, why="la question tourne autour de lui"),
        row("not would you fire them would you hire them", None, ["cap:not would you fire them", "xl:would you hire them"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
        row("and then what you're going to do as a lawyer you're going to look at that list", None, ["cap:and then what you're going to do", "cap:as a lawyer", "it:you're going to look at that list"], "poussee", 1, None, "ce qu'on fait de la liste"),
        row("and if there's a lot of", None, ["cap:and if there's a lot of"], "poussee", 2, None, "la montée avant l'image"),
        row("no's and a few yes's you're going to get to see it in black and white", panel("liste_bilan"), ["it:no's and a few yes's", "cap:you're going to get to see it", "it:in black and white"], "poussee", 3, "riser", "beaucoup de non, peu de oui, puis la liste passe en noir et blanc", y=LOW, animation="la liste se remplit de non et passe en noir et blanc"),
        row("i do this every year for myself", None, ["cap:i do this every year", "it:for myself"], "punch", 2, None, "ce n'est pas qu'un conseil"),
        row("same names", None, ["cap:same names"], "poussee", 1, None, "les mêmes noms"),
        row("are they an a a b or a c", panel("notes_debut"), ["cap:are they", "it:an a a b or a c"], why="trois cartes, une par lettre", y=LOW, animation="trois cartes A, B, C arrivent chacune sur sa lettre"),
        row("got it you're talking about player level right", None, None, why="l'hôte reprend, il est à l'écran", cadre="host"),
        row("the c's got to go and the a's can never go", panel("notes_choix"), ["cap:the c's got to go", "it:and the a's can never go"], son="transition", why="le C part, le A reste sous cadenas", y=LOW, animation="la carte C tombe, un halo et un cadenas sur le A"),
        row("if you lose an a it's devastation", chrome("DEVASTATION", teinte="rouge"), ["cap:if you lose an a", "it:it's devastation"], "poussee", 3, None, "la chute", plein=True, animation="DEVASTATION chromé rouge derrière la tête"),
    ]),
    "f12": dict(mots_cles=["smart", "dangerous"], lignes=[
        row("smart enough to go find people who are", chrome("SMART"), ["cap:smart enough to", "it:go find people who are"], "punch", 2, "statement", "sa recette en une phrase", animation="SMART chromé derrière la tête"),
        row("and when did you guys figure out like man this is a real player and we need to jump on this right now", None, None, son="transition", why="l'hôte pose la question"),
        row("well listen", None, ["cap:well listen"], "poussee", 1, None, "il va chercher dans son livre"),
        row("in my book", panel("livre", 1), ["cap:in my book"], why="le livre s'ouvre", y=LOW, animation="panneau strié, livre ouvert sans titre"),
        row("one of the most important things i write is this", None, ["cap:one of the most important things", "it:i write is this"], why="le surligneur balaie la ligne", y=LOW),
        row("i'm not a smart person", None, ["cap:i'm not a", "it:smart person"], "punch", 2, None, "l'aveu"),
        row("bullshit", None, ["xl:bullshit"], "humour", 2, "humor", "la réaction de l'hôte"),
        row("i'm a different smart", None, ["cap:i'm a", "it:different smart"], "poussee", 1, None, "il se corrige", puces=[chip("different", "Different smart", 110)]),
        row("i'm a street smart person", None, ["cap:i'm a", "it:street smart person"], "punch", 2, None, "la deuxième définition", puces=[chip("street", "Street smart", 600)]),
        row("the line goes like this", ARC, None, why="il va citer sa phrase"),
        row("i'm not smart smart but i'm smart enough to know that i'm not smart", None, ["cap:i'm not smart smart", "cap:but i'm smart enough", "it:to know that i'm not smart"], "poussee", 2, None, "sa phrase de livre, sur sa carte",
            y=OVER_CARD, carte={"titre": "Not smart", "valeurs": [{"texte": "smart enough to know", "mot": "know"}]}),
        row("and what i'm not smart about", None, ["cap:and what i'm not smart about"], "poussee", 1, None, "retour sur John en plan serré"),
        row("and smart enough to go find people who are", {"type": "panneau", "etendre": 0, "noeuds": [{"mot": "enough", "label": "Smart enough"}, {"mot": "find", "label": "Go find"}, {"mot": "people", "label": "People who are"}]},
            ["cap:and smart enough", "it:to go find people who are"], "punch", 3, "payoff", "le chemin en trois étapes", y=HEADER),
        row("the most dangerous person in the world", chrome("DANGEROUS", teinte="rouge"), ["cap:the most", "it:dangerous person in the world"], "poussee", 3, "riser", "la montée", animation="DANGEROUS chromé rouge derrière la tête"),
        row("is a dumb fuck who thinks they're smart", None, ["cap:is a", "xl:dumb fuck", "cap:who thinks they're smart"], "punch", 3, None, "la chute"),
        row("and we are full of those people", None, ["cap:and we are", "it:full of those people"], "poussee", 2, None, "il élargit"),
        row("i know what i don't know", None, ["it:i know what i don't know"], "punch", 3, None, "la fin", plein=True),
    ]),
    "f13": dict(mots_cles=["luck", "vision", "nationwide"], lignes=[
        row("with those outsized risks comes outsized luck", chrome("LUCK"), ["cap:with those outsized risks", "it:comes outsized luck"], "punch", 2, "statement", "la promesse en premier", animation="LUCK chromé derrière la tête"),
        row("listen disruptors take chances", ARC, None, son="transition", why="il pose sa philosophie"),
        row("i'm a disruptor by heart", None, ["cap:i'm a", "it:disruptor by heart"], "punch", 2, None, "son identité"),
        row("i'm a disruptor", None, ["it:i'm a disruptor"], "punch", 2, None, "il insiste"),
        row("my big vision was the google law firm", chrome("VISION"), ["cap:my big", "it:vision was the google law firm"], "poussee", 2, None, "la grande idée", animation="VISION chromé derrière la tête"),
        row("what would google do if it was a law firm", panel("recherche", 1), ["cap:what would google do", "it:if it was a law firm"], son="transition", why="sa question se tape dans une barre de recherche", y=LOW, animation="barre de recherche, sa phrase se tape mot à mot"),
        row("that's my big vision", None, ["it:that's my big vision"], why="les résultats arrivent", y=LOW),
        row("to do that is a disrupting event because to have a law firm", None, ["cap:to do that is a disrupting event", "cap:because to have a law firm"], "poussee", 1, None, "il prépare le mot"),
        row("nationwide", panel("reseau", 1), ["xl:nationwide"], "punch", 2, None, "les points s'allument à travers le pays", y=LOW, animation="un siège et des points qui s'allument de proche en proche"),
        row("it just wasn't done before", None, ["it:it just wasn't done before"], why="son affirmation, présentée comme telle", y=LOW),
        row("and if you're going to be a disruptor", None, ["cap:and if you're going to be", "it:a disruptor"], "poussee", 1, None, "le raisonnement"),
        row("you have to take outsized chances and outsized risk", None, ["cap:you have to take", "it:outsized chances", "cap:and outsized risk"], "poussee", 2, None, "deux puces pour les deux prises de risque",
            puces=[chip("chances", "Outsized chances", 110), chip("risk", "Outsized risk", 620, icon="dossier")]),
        row("and with those outsized risks comes outsized luck", panel("balance"), ["cap:and with those outsized risks", "it:comes outsized luck"], "poussee", 3, "payoff", "le risque pèse, puis la chance remet la balance à niveau", y=LOW, animation="balance : le risque pèse, la chance arrive"),
        row("there is a path to luck", {"type": "chemin", "arrive": "luck"}, ["cap:there is", "it:a path to luck"], "poussee", 3, None, "le chemin lumineux se pose sur lui au mot luck", plein=True, animation="chemin lumineux autour de la personne"),
    ]),
}

for name, lot in LOTS.items():
    card = yaml.safe_load((ROOT / f"{name}.yaml").read_text(encoding="utf-8"))
    updated = {**card, "mixte": True, "mots_cles": lot["mots_cles"], "lignes": lot["lignes"]}
    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump(updated, allow_unicode=True, sort_keys=False, width=170), encoding="utf-8")
print("lot 4 ok")
