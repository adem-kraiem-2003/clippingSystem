"""Troisième lot au style mixte : f08, f09, f10."""
from pathlib import Path

import yaml

from make_hybrid_cards import ARC, HEADER, LOW, OVER_CARD, chrome, drawing, row, serif

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/cartes")
CHIP_Y = 1085


def panel(name, extend=0):
    return {"type": "panneau", "dessin": name, "etendre": extend}


def chip(mot, label, x, y=CHIP_Y, icone="etoile"):
    return {"mot": mot, "label": label, "x": x, "y": y, "icone": icone}


LOTS = {
    "f08": dict(extra_cuts=[], mots_cles=["circle", "repetition", "donuts"],
                lignes=[
                    row("i'm never going to do nothing but circle", chrome("CIRCLE"), ["cap:i'm never going to do", "it:nothing but circle"], "punch", 2, "statement", "la phrase folle en premier"),
                    row("it's like this", None, ["cap:it's like this"], son="transition", why="on repart au début"),
                    row("as long as i know i'm getting x amount of cases for x amount of dollars", None, ["cap:as long as i know i'm getting", "it:x amount of cases", "cap:for x amount of dollars"], "poussee", 2, None, "la règle de John, la courbe la montre",
                        y=OVER_CARD, carte={"titre": "X amount of cases", "valeurs": [{"texte": "X amount of dollars", "mot": "dollars"}]}),
                    row("i look at it like this", None, ["cap:i look at it like this"], "punch", 1, None, "il annonce l'image"),
                    row("if i told you that every time you went into the drive-thru teller and put $100 in the bank", drawing("banque_depot", 0), ["cap:if i told you that every time you went", "cap:into the drive-thru teller", "cap:and put $100 in the bank"], why="la voiture arrive au guichet sur ses mots", y=LOW, animation="monde papier, banque vue de dessus, la voiture arrive au guichet"),
                    row("that the bank would take your $100 and give you $100", None, None, why="montant à confirmer à l'écoute, jamais en grand"),
                    row("but you could only do it one time per drive-thru", None, ["cap:but you could only do it", "it:one time", "cap:per drive-thru"], "punch", 2, None, "la règle du jeu"),
                    row("how many times would you circle that bank a day to do that", drawing("banque_boucle", 0), ["cap:how many times would you", "it:circle that bank a day", "cap:to do that"], why="la voiture tourne de plus en plus vite", y=LOW, animation="la voiture fait des tours, une pièce par tour"),
                    row("it's like you'd just be doing motherfucking donuts", drawing("donuts", 0), ["cap:it's like you'd just be doing", "it:motherfucking donuts"], son="humor", why="la voiture tourne sur elle-même, traces de pneus", y=LOW, animation="traces de pneus et voiture qui tourne"),
                    row("as long as i'm getting that kind of return and i can quantify it", None, ["cap:as long as i'm getting", "it:that kind of return", "cap:and i can quantify it"], "poussee", 2, None, "il revient au sérieux"),
                    row("i'm going to stay in that drive-through teller and i'm just going to stay there", None, ["cap:i'm going to stay in that drive-through teller", "cap:and i'm just going to stay there"], "poussee", 1, None, "il insiste"),
                    row("i'm just going to put my 100 in get back to the back of the line", {"type": "panneau", "noeuds": [{"mot": "put", "label": "Put my 100 in"}, {"mot": "back", "label": "Back of the line"}]}, ["cap:i'm just going to put my 100 in", "cap:get back to the back of the line"], son="transition", why="la boucle, de nœud en nœud", y=HEADER),
                    row("and i'm never going to do nothing but circle", None, ["cap:and i'm never going to do", "it:nothing but circle"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("it's working and until it stops working i'm going to keep driving through the drive-thru", serif("WORKING"), ["cap:it's working and until it stops working", "cap:i'm going to keep driving", "it:through the drive-thru"], "poussee", 3, "end", "la leçon", plein=True),
                ]),
    "f09": dict(extra_cuts=[], mots_cles=["quantifiable", "social"],
                lignes=[
                    row("people want certainty", chrome("CERTAINTY"), ["cap:people want", "it:certainty"], "punch", 2, "statement", "la thèse en premier"),
                    row("the thing about social media though that is making advertisers flock to it is it's quantifiable", None, ["cap:the thing about social media though", "cap:that is making advertisers flock to it", "it:is it's quantifiable"], "poussee", 2, "transition", "l'idée"),
                    row("there's clicks click click click click click", panel("clics", 1), ["cap:there's clicks", "it:click click click click click"], why="chaque click monte une barre", y=HEADER, animation="panneau strié, curseur, une onde et une barre par click"),
                    row("they can click and then move", None, ["cap:they can click and then move"], why="le curseur finit sa course", y=HEADER),
                    row("and then i can see that they came here and we got them the return on the money", None, ["cap:and then i can see that they came here", "cap:and we got them", "it:the return on the money"], "poussee", 2, None, "il mesure : la courbe monte",
                        y=OVER_CARD, carte={"titre": "The return", "valeurs": [{"texte": "on the money", "mot": "money"}]}),
                    row("you can't see it with tv", None, ["cap:you can't see it", "it:with tv"], "punch", 2, None, "le contraste", puces=[chip("tv", "TV", 130, icone="dossier")]),
                    row("but you can see it with social", None, ["cap:but you can see it", "it:with social"], "punch", 2, None, "l'autre côté", puces=[chip("social", "Social", 620, icone="etoile")]),
                    row("it's certainty", None, ["xl:it's certainty"], "punch", 2, None, "le mot revient"),
                    row("it's certainty if you knew that you were going to pay a dollar and get that jar of m&ms and that's a dollar", drawing("bocal", 0), ["cap:it's certainty if you knew", "cap:that you were going to pay a dollar", "it:and get that jar of m&ms", "cap:and that's a dollar"], why="il décrit un objet : le bocal se remplit au mot jar", y=1200, animation="monde papier, bocal qui se remplit, sans aucune marque"),
                    row("if that thing is empty or blocked you can't see what's in them", drawing("bocal_bloque", 0), ["cap:if that thing is", "it:empty or blocked", "cap:you can't see what's in them"], why="le même bocal se couvre de noir", y=1200, animation="le bocal se couvre de noir"),
                    row("so give you the jar and you don't know how many m&ms are on it", None, ["cap:so give you the jar", "cap:and you don't know how many m&ms are on it"], "poussee", 2, None, "retour sur John"),
                    row("and i give you a dollar and you open it up and there's no m&ms or you don't like that", drawing("bocal_vide", 0), ["cap:and i give you a dollar and you open it up", "it:and there's no m&ms", "cap:or you don't like that"], why="le couvercle part, le bocal est vide", y=1200, animation="le couvercle part, le bocal est vide"),
                    row("people want certainty", chrome("CERTAINTY"), ["cap:people want", "it:certainty"], "punch", 3, "end", "la phrase d'ouverture revient", plein=True),
                ]),
    "f10": dict(extra_cuts=[], hote=[], mots_cles=["sugar", "balanced"],
                lignes=[
                    row("you might be the only one or two ants on that sugar cube", chrome("ANTS"), ["cap:you might be the only", "cap:one or two ants", "it:on that sugar cube"], "punch", 2, "statement", "l'image bizarre qui accroche"),
                    row("i look at radio and social media like sugar", None, ["cap:i look at radio and social media", "it:like sugar"], "poussee", 1, "transition", "on repart au début"),
                    row("think about two sugar cubes", drawing("sucres", 1), ["cap:think about", "it:two sugar cubes"], why="il dessine l'idée avec des mots", y=1290, animation="monde papier, deux cubes de sucre"),
                    row("okay there's one sugar cube and that's where all the ants are and they're crawling up and they're crawling over each other", None, ["cap:okay there's one sugar cube", "it:and that's where all the ants are", "cap:and they're crawling up", "cap:and they're crawling over each other"], why="la foule arrive sur le premier cube", monde="papier", y=1290),
                    row("everybody's looking to get something on social media that sugar cube", None, ["cap:everybody's looking to get something", "it:on social media", "cap:that sugar cube"], "poussee", 1, None, "retour sur John", puces=[chip("social", "Social media", 130, icone="etoile")]),
                    row("the radio there's very few ants", ARC, None, why="le contraste tourne autour de lui"),
                    row("you might be the only one or two ants on that sugar cube", drawing("sucre_seul", 0), ["cap:you might be the only", "it:one or two ants", "cap:on that sugar cube"], why="le cube tranquille, deux fourmis seulement", y=1290, animation="le cube en grand, deux fourmis"),
                    row("it might be more advantageous to be over there and to be on the sugar cube all by yourself", None, ["cap:it might be more advantageous", "cap:to be over there and to be on the sugar cube", "it:all by yourself"], "poussee", 2, None, "l'idée à contre-courant"),
                    row("it's like a meal", None, ["cap:it's like", "it:a meal"], "punch", 2, None, "deuxième image"),
                    row("meal has to be balanced", chrome("BALANCED"), ["cap:meal has to be", "it:balanced"], "punch", 2, None, "le mot clé"),
                    row("you don't just want a big t-bone every night because it's not a balanced meal", serif("T-BONE"), ["cap:you don't just want", "it:a big t-bone", "cap:every night because it's not a balanced meal"], "humour", 2, "humor", "la petite touche drôle"),
                    row("so my balanced meal is radio television social", panel("assiette", 1), ["cap:so my balanced meal is", "cap:radio television social"], son="transition", why="une part par média", y=HEADER, animation="panneau strié, assiette en trois parts, chacune sur son mot"),
                    row("and i mix it all up and then it all comes together", None, ["cap:and i mix it all up and then", "cap:it all comes together"], why="tout tourne", y=1320),
                    row("for a great meal", None, ["it:for a great meal"], "punch", 3, "end", "la fin, sur John", plein=True),
                ]),
}

for name, lot in LOTS.items():
    card = yaml.safe_load((ROOT / f"{name}.yaml").read_text(encoding="utf-8"))
    updated = {**card, "mixte": True, "mots_cles": lot["mots_cles"], "lignes": lot["lignes"], "retirer": [*card["retirer"], *lot["extra_cuts"]]}
    if "hote" in lot:
        updated["hote"] = lot["hote"]
    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump(updated, allow_unicode=True, sort_keys=False, width=170), encoding="utf-8")
print("lot 3 ok")
