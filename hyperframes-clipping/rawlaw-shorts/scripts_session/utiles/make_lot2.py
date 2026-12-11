"""Deuxième lot au style mixte : f03, f06, f07. Reprend les réglages de coupe des cartes existantes et remplace leurs lignes."""
from pathlib import Path

import yaml

from make_hybrid_cards import ARC, HEADER, LOW, OVER_CARD, chrome, drawing, row, serif

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/cartes")
TOP_CHIP, SECOND_CHIP = 1000, 1085


def panel(name, extend=0):
    return {"type": "panneau", "dessin": name, "etendre": extend}


def chip(mot, label, x, y=SECOND_CHIP, icone="etoile"):
    return {"mot": mot, "label": label, "x": x, "y": y, "icone": icone}


LOTS = {
    "f03": dict(extra_cuts=[[393.00, 393.70, "« Everything. »"], [394.80, 396.20, "« Explain it like this. Okay, »"], [421.20, 422.70, "« five o'clock mass »"],
                            [433.85, 436.45, "reste de la réaction"], [464.60, 465.90, "« And by the way, »"]],
                mots_cles=["wednesday", "ultima", "date", "chance", "go"],
                lignes=[
                    row("one different turn", chrome("TURN", vide=True), ["cap:one different", "it:turn"], "aucune", 2, "statement", "le master est noir ici : le mot chromé porte l'ouverture"),
                    row("changes everything", serif("EVERYTHING"), ["cap:changes", "xl:everything"], "punch", 2, None, "la promesse de l'histoire"),
                    row("and what i know is that there were", None, ["cap:and what i know is", "cap:that there were"], "poussee", 1, None, "il prépare le chiffre"),
                    row("1,000 left turns 1,000 right turns 1,000 u-turns and", panel("branches", 1), ["cap:1,000 left turns", "cap:1,000 right turns", "cap:1,000 u-turns", "cap:and"], why="chaque 1,000 fait pousser ses chemins", y=HEADER, animation="panneau strié, chemins qui se séparent à chaque 1,000"),
                    row("one turn one different turn", None, ["it:one turn", "it:one different turn"], why="un seul chemin s'allume en or", y=1440),
                    row("changes everything", None, ["cap:changes", "xl:everything"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("explain that to me please", None, ["cap:explain that to me please"], why="l'hôte relance l'histoire"),
                    row("i'm in law school", None, ["cap:i'm in", "it:law school"], "punch", 1, None, "le décor"),
                    row("i go to church every sunday", None, ["cap:i go to church", "it:every sunday"], "poussee", 1, None, "sa routine", puces=[chip("every", "Every Sunday", 110, icone="calendrier")]),
                    row("but i'm not a daily mass guy", None, ["cap:but i'm not a", "it:daily mass guy"], "punch", 1, None, "ce qu'il n'est pas", puces=[chip("daily", "Daily Mass", 600, icone="calendrier")]),
                    row("but one day i decided to go to mass on a wednesday just to clear my head", drawing("eglise", 0), ["cap:but one day i decided to go to mass", "it:on a wednesday", "cap:just to clear my head"], why="une seule case de la semaine s'allume, le dessin couvre le noir du master", y=LOW, animation="monde papier, église et semaine, mercredi s'allume"),
                    row("i get in the communion line", None, ["cap:i get in the communion line"], "poussee", 1, None, "retour sur John"),
                    row("and there's this girl", ARC, None, why="les mots tournent autour de lui comme son regard"),
                    row("in a pair of terry-cloth shorts and a spaghetti top", None, ["cap:in a pair of terry-cloth shorts", "cap:and a spaghetti top"], "poussee", 1, None, "il la décrit"),
                    row("and i'm like shit", None, ["cap:and i'm like", "xl:shit"], "humour", 2, "humor", "sa réaction, drôle"),
                    row("and so i go out and get her name and number", None, ["cap:and so i go out and get", "it:her name and number"], "poussee", 1, None, "la suite"),
                    row("it turns out her name is ultima", serif("ULTIMA"), ["cap:it turns out her name is", "xl:ultima"], "punch", 2, None, "son nom, en grand"),
                    row("it turns out she's already graduated law school it turns out she's teaching legal writing at the law school", None, ["cap:it turns out she's already graduated law school", "cap:it turns out she's teaching legal writing", "cap:at the law school"], "poussee", 2, None, "deux puces, une par découverte",
                        y=1190, puces=[chip("graduated", "Graduated law school", 110, TOP_CHIP), chip("teaching", "Teaching legal writing", 110, SECOND_CHIP)]),
                    row("and i get a date", chrome("DATE"), ["cap:and i get", "it:a date"], "punch", 2, "payoff", "petite victoire"),
                    row("if i don't go by chance to church that day", chrome("CHANCE", vide=True), ["cap:if i don't go", "it:by chance", "cap:to church that day"], "aucune", 3, "riser", "le tournant, sur le noir du master"),
                    row("i don't marry her i don't have my kids i don't have my grandkids", {"type": "panneau", "noeuds": [{"mot": "marry", "label": "Marry her"}, {"mot": "kids", "label": "My kids"}, {"mot": "grandkids", "label": "My grandkids"}]},
                        ["cap:i don't marry her", "cap:i don't have my kids", "cap:i don't have my grandkids"], why="toute sa vie, de nœud en nœud", y=HEADER),
                    row("she's been one of the big supporters of me in this whole journey", None, ["cap:she's been one of the", "it:big supporters", "cap:of me in this whole journey"], "poussee", 2, None, "le ton s'adoucit"),
                    row("she's the one that would always say go", serif("GO"), ["cap:she's the one that would always say", "xl:go"], "punch", 3, "end", "la fin touchante", plein=True),
                ]),
    "f06": dict(extra_cuts=[], hote=[], mots_cles=["luck", "practiced"],
                lignes=[
                    row("it's not pure luck", chrome("LUCK"), ["cap:it's not", "it:pure luck"], "punch", 2, "statement", "la thèse en premier"),
                    row("practiced luck goes like this", None, ["it:practiced luck", "cap:goes like this"], son="transition", why="on repart au début"),
                    row("one time grant hill", None, ["cap:one time", "it:grant hill"], "poussee", 1, None, "il pose le personnage"),
                    row("he made the greatest pass of all time in college basketball", None, ["cap:he made the", "it:greatest pass of all time", "cap:in college basketball"], "poussee", 2, None, "la promesse"),
                    row("threw the ball the length of the floor", panel("terrain_passe", 2), ["cap:threw the ball", "cap:the length of the floor"], why="le ballon traverse tout le terrain au rythme de sa phrase", y=HEADER, animation="panneau strié, terrain vu de dessus, le ballon traverse"),
                    row("hit christian laettner", None, ["cap:hit christian laettner"], why="la réception", y=HEADER),
                    row("he turns around and beats kentucky at the buzzer", None, ["cap:he turns around and beats kentucky", "it:at the buzzer"], why="le panier", y=1330),
                    row("i said to grant i said how did that pass come to be", None, ["cap:i said to grant i said", "it:how did that pass", "it:come to be"], "poussee", 2, None, "la vraie question"),
                    row("we practiced it every day in practice", serif("EVERY DAY"), ["cap:we practiced it", "it:every day in practice"], "punch", 2, None, "la révélation"),
                    row("so when it came time kentucky's up by one two seconds left", None, ["cap:so when it came time", "cap:kentucky's up by one", "it:two seconds left"], "poussee", 3, "riser", "la tension monte sur sa carte",
                        y=OVER_CARD, carte={"titre": "Kentucky's up by one", "valeurs": [{"texte": "two seconds left", "mot": "two"}]}),
                    row("they take the ball out under the basket", None, ["cap:they take the ball out", "cap:under the basket"], "poussee", 1, None, "la mise en place"),
                    row("coach k calls timeout", None, ["cap:coach k calls", "it:timeout"], "punch", 2, None, "le temps s'arrête"),
                    row("he says grant", None, ["cap:he says grant"], why="le dialogue s'accélère"),
                    row("can you make the pass", ARC, None, why="la question tourne autour de lui"),
                    row("he says yes i can", None, ["cap:he says", "xl:yes i can"], "punch", 2, None, "réponse nette"),
                    row("he says christian can you make the shot", None, ["cap:he says christian", "it:can you make the shot"], "poussee", 1, None, "même rythme"),
                    row("yes i can", None, ["xl:yes i can"], "punch", 3, None, "écho"),
                    row("then let's go out and win this game", None, ["cap:then let's go out and", "it:win this game"], "poussee", 2, None, "la phrase avant l'action"),
                    row("boom boom boom", panel("terrain_boom"), ["xl:boom boom boom"], why="un coup, un geste : passe, réception, panier", y=1340, animation="terrain, le ballon avance à chaque boom"),
                    row("when you see it on tv you're like that's just pure luck", None, ["cap:when you see it on tv you're like", "it:that's just pure luck"], "poussee", 1, None, "le public se trompe"),
                    row("it's not pure luck", None, ["cap:it's not", "it:pure luck"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("pure luck's getting hit by lightning", panel("foudre"), ["cap:pure luck's getting", "it:hit by lightning"], why="il dit l'image : l'éclair tombe sur le mot", y=1340, animation="panneau strié, éclair et flash sur le mot lightning"),
                    row("this is planned luck and practiced luck that has been practiced over and over again", chrome("PRACTICED"), ["cap:this is planned luck", "it:and practiced luck", "cap:that has been practiced", "it:over and over again"], "poussee", 3, "end", "la leçon", plein=True),
                ]),
    "f07": dict(extra_cuts=[], mots_cles=["rules", "win"],
                lignes=[
                    row("don't hate the player hate the game", chrome("GAME"), ["cap:don't hate the player", "it:hate the game"], "punch", 2, "statement", "sa réponse culte"),
                    row("how do you handle the criticism that comes with it", None, ["cap:how do you handle", "it:the criticism", "cap:that comes with it"], son="transition", why="l'hôte pose la vraie question"),
                    row("as far as the criticism goes i have a real simple answer to the critics", None, ["cap:as far as the criticism goes", "cap:i have a real", "it:simple answer", "cap:to the critics"], "poussee", 2, None, "il prépare sa réponse"),
                    row("don't hate the player hate the game", None, ["cap:don't hate the player", "xl:hate the game"], "punch", 3, "payoff", "la réponse revient"),
                    row("this is the fucking rules", ARC, None, "punch", 2, None, "il pose les règles"),
                    row("these are the rules", None, ["cap:these are", "it:the rules"], "poussee", 2, None, "il répète"),
                    row("i'm gonna go win", serif("WIN"), ["cap:i'm gonna", "xl:go win"], "punch", 3, None, "sa conclusion"),
                    row("a lot of people have this they look at it it's what they can't do or what they won't do", None, ["cap:a lot of people have this", "cap:they look at it it's", "it:what they can't do", "cap:or what they won't do"], "poussee", 2, None, "deux puces pour les deux excuses",
                        y=1160, puces=[chip("can't", "Can't do", 110, 1040, "dossier"), chip("won't", "Won't do", 600, 1040, "dossier")]),
                    row("and comparison is the thief of joy", drawing("voleur", 0), ["cap:and comparison is", "it:the thief of joy"], why="le voleur prend le cœur sur le mot thief", y=LOW, animation="monde papier, le voleur emporte le cœur"),
                    row("you're not mad at me", None, ["cap:you're not", "it:mad at me"], "poussee", 2, None, "il retourne la critique"),
                    row("you're really mad at yourself", chrome("YOURSELF"), ["cap:you're really", "it:mad at yourself"], "punch", 3, None, "la chute"),
                    row("because you can't do it", None, ["it:because you can't do it"], "punch", 3, "end", "la fin", plein=True),
                ]),
}

for name, lot in LOTS.items():
    card = yaml.safe_load((ROOT / f"{name}.yaml").read_text(encoding="utf-8"))
    updated = {**card, "mixte": True, "mots_cles": lot["mots_cles"], "lignes": lot["lignes"], "retirer": [*card["retirer"], *lot["extra_cuts"]]}
    if "hote" in lot:
        updated["hote"] = lot["hote"]
    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump(updated, allow_unicode=True, sort_keys=False, width=170), encoding="utf-8")
print("lot 2 ok")
