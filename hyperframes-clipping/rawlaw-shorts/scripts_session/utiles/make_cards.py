"""Écrit les cartes mot à mot du lot Raw Law. Une ligne : (mots dits, effet, lignes affichées, caméra, son, raison)."""
from pathlib import Path

import yaml

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/cartes")


def row(phrase, fx=None, texte=None, cam="aucune", i=2, son=None, why="", an=None, **extra):
    out = {"phrase": phrase, "camera": cam, "intensite": i, "raison": why}
    if fx:
        out["fx"] = fx
    if texte:
        out["texte"] = texte
    if son:
        out["son"] = son
    out["animation"] = an or describe(fx)
    out["graphique"] = "mot géant derrière le sujet" if fx and fx["type"] == "derriere" else "—"
    out["image_ia"] = f'{fx["image"]}' if fx and fx.get("image") else "—"
    out.update(extra)
    return out


def describe(fx):
    if not fx:
        return "texte animé"
    return {"derriere": f"{fx.get('mot', '')} géant derrière la tête", "arc": "mots en arc qui sortent de derrière la tête",
            "ruban": "ruban qui s'enroule autour de la personne", "suivi": f"cadre de suivi : {fx.get('label', '')}",
            "papier": "monde papier" + (f", image {fx['image']}" if fx.get("image") else ", silhouette")}[fx["type"]]


def big(mot, couleur="or", **kw):
    return {"type": "derriere", "mot": mot, "couleur": couleur, **kw}


def img(name, shift=0, extend=0, vide=False):
    fx = {"type": "papier", "image": name, "decalage": shift, "sans_personne": True}
    if vide:
        fx["vide"] = True
    if extend:
        fx["etendre"] = extend
    return fx


RUBAN, ARC = {"type": "ruban"}, {"type": "arc"}
LOW = 1330

CARDS = {
    "f01": dict(sujet="WHY TIME IN BUSINESS BUILDS CREDIBILITY", source=[155.05, 202.95], ouverture=[168.80, 171.05],
                retirer=[[158.50, 159.46, "faux départ"], [171.90, 177.70, "chiffre daté : 35 ans"], [193.00, 197.60, "phrase de transition"]],
                cadres=[[155.00, 157.20, "split"]], mots_cles=["credible", "full", "empty", "reputation", "strength"],
                lignes=[
                    row("because most businesses go out of business", big("BUSINESS", "rouge"), ["sm:because most", "md:businesses", "xl:go out of business"], "punch", 2, "statement", "la phrase qui fait peur, dès la première seconde"),
                    row("our greatest strength is the time we've been in business", None, ["sm:our greatest strength is", "xl:the time", "md:we've been in business"], "poussee", 1, "transition", "retour au début du raisonnement"),
                    row("the longer somebody's been in business the more credible they are", big("CREDIBLE"), ["sm:the longer somebody's been in business", "md:the more", "xl:credible", "sm:they are"], "poussee", 2, None, "l'idée centrale"),
                    row("why", None, ["xl:why"], "punch", 2, None, "la question qui relance"),
                    row("if you pull up to a restaurant and the parking lot's full", img("parking_plein", 0, 1), ["sm:if you pull up to a restaurant", "md:and the parking lot's", "xl:full"], son="transition", why="il décrit une image : on la montre", y=LOW),
                    row("you walk up and you'll wait in line", None, ["md:you walk up and", "md:you'll wait in line"], why="l'image reste", monde="papier", y=LOW),
                    row("if you pull into a restaurant and the parking lot's empty", img("parking_vide", 0, 1), ["sm:if you pull into a restaurant", "md:and the parking lot's", "xl:empty"], son="transition", why="le contraste fait la chute", y=LOW),
                    row("you pull out", None, ["xl:you pull out"], why="la sentence", monde="papier", y=LOW),
                    row("you don't even get out of the car because you've seen all you need to see", None, None, "punch", 2, None, "retour sur John"),
                    row("it's reputation years in and years out", RUBAN, ["sm:it's", "xl:reputation", "md:years in and years out"], "poussee", 2, "end", "conclusion : le temps s'enroule autour de lui"),
                ]),
    "f02": dict(sujet="JOHN RESPONDS TO CRITICISM OF LARGE FIRMS", source=[232.65, 308.95], ouverture=[269.35, 270.80], hote=[[232.60, 235.30]],
                retirer=[[262.80, 268.70, "adresse d'un autre site"], [270.90, 300.70, "passage long"]],
                mots_cles=["shit", "truth", "opposite", "mill", "gigantic", "fact"],
                lignes=[
                    row("we are the opposite of a mill", big("MILL", "rouge"), ["sm:we are the", "xl:opposite", "md:of a mill"], "punch", 2, "statement", "la réponse la plus nette"),
                    row("i've recently heard you say it so i'd like for you to share what you say", None, None, why="l'hôte pose la question", son="transition"),
                    row("what i would say is people say a lot of shit to make themselves feel better", None, ["sm:what i would say is people say", "xl:a lot of shit", "sm:to make themselves feel better"], "punch", 2, None, "le ton de John"),
                    row("here's the truth", ARC, None, "poussee", 1, None, "il annonce : le texte aussi"),
                    row("our law firm is on a docket 100 to 150 times a week every week", big("150"), ["sm:our law firm is on a docket", "xl:100 to 150", "md:times a week", "sm:every week"], "punch", 2, None, "chiffre dit, présenté comme son propos"),
                    row("we try more cases than any other firm in the country by hundreds and hundreds and hundreds of cases", img("dossiers", 0), ["sm:we try more cases than any other firm in the country", "md:by hundreds and hundreds", "xl:and hundreds", "sm:of cases"], son="transition", why="montrer la masse de dossiers", y=LOW),
                    row("our results are gigantic", None, ["sm:our results are", "xl:gigantic"], "punch", 2, None, "le mot grossit"),
                    row("we are the opposite of a mill", None, ["sm:we are the", "xl:opposite", "md:of a mill"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("but the numbers don't lie", None, ["sm:but the", "xl:numbers", "md:don't lie"], "poussee", 2, None, "montée finale"),
                    row("and it's not bragging if it's a fact", None, ["sm:and it's not bragging", "xl:if it's a fact"], "punch", 3, "end", "la chute"),
                ]),
    "f03": dict(sujet="THE CHANCE MEETING THAT CHANGED HIS LIFE", source=[379.80, 471.60], ouverture=[388.30, 392.10], hote=[[393.70, 394.75]],
                retirer=[[409.70, 413.75, "aparté répété"], [413.76, 421.20, "répétition"], [423.90, 425.45, "hésitation"], [433.85, 434.40, "« You know, »"], [436.45, 440.60, "remarque sur son physique, retirée par prudence"]],
                corriger={427.28: "terry-cloth"}, mots_cles=["everything", "wednesday", "date", "chance", "go", "grandkids", "ultima"],
                lignes=[
                    row("one different turn", None, ["xl:one different turn"], "aucune", 2, "statement", "le mot arrive sur le noir du master, puis John apparaît"),
                    row("changes everything", RUBAN, ["xl:changes everything"], "poussee", 2, None, "la promesse de l'histoire"),
                    row("and what i know is that there were 1,000 left turns 1,000 right turns 1,000 u-turns and", img("chemins", 0, 1, True), ["sm:and what i know is that there were", "md:1,000 left turns", "md:1,000 right turns", "md:1,000 u-turns", "sm:and"], son="transition", why="des chemins qui se séparent, l'image couvre le trou noir", y=1240),
                    row("one turn one different turn", None, ["md:one turn", "xl:one different turn"], why="le chemin en or", monde="papier", y=1240),
                    row("changes everything", None, ["xl:changes everything"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("explain that to me please", None, None, why="l'hôte relance l'histoire"),
                    row("but one day i decided to go to mass on a wednesday just to clear my head", img("eglise", 0, 0, True), ["sm:but one day i decided to go to mass", "xl:on a wednesday", "sm:just to clear my head"], son="transition", why="le jour qui change tout, l'image couvre le trou noir", y=LOW),
                    row("there's this girl in a pair of terry-cloth shorts and a spaghetti top", None, None, "punch", 1, None, "le moment de la rencontre"),
                    row("and i'm like shit", None, ["sm:and i'm like", "xl:shit"], "humour", 2, "humor", "sa réaction, drôle"),
                    row("it turns out her name is ultima", None, ["sm:it turns out her name is", "xl:ultima"], "punch", 2, None, "le nom arrive"),
                    row("and i get a date", big("DATE"), ["sm:and i get", "xl:a date"], "punch", 2, "payoff", "petite victoire"),
                    row("if i don't go by chance to church that day", None, ["sm:if i don't go", "xl:by chance", "sm:to church that day"], "aucune", 3, "riser", "le tournant, en grand sur le noir du master"),
                    row("i don't marry her i don't have my kids i don't have my grandkids", img("famille", 0, 0, True), ["md:i don't marry her", "md:i don't have my kids", "md:i don't have my grandkids"], son="transition", why="tout ce qui n'aurait pas existé", y=LOW),
                    row("she's the one that would always say go", big("GO"), ["sm:she's the one that would always say", "xl:go"], "punch", 3, "end", "la fin touchante"),
                ]),
    "f04": dict(sujet="HARD WORK, LUCK AND GRATITUDE", source=[505.30, 555.45], ouverture=[531.10, 532.90], hote=[[511.50, 512.00]],
                retirer=[[539.40, 539.75, "« You know, »"], [511.50, 512.00, "« Okay. »"]], corriger={519.22: "to"}, mots_cles=["sloth", "lion", "king", "queen", "born", "wasn't", "luck"],
                lignes=[
                    row("and all they did was be born", img("lion", 0, 0, True), ["sm:and all they did was", "xl:be born"], "aucune", 2, "statement", "la chute en premier, sur le noir du master", y=LOW),
                    row("here's the lucky part of life", ARC, None, son="transition", why="il annonce l'idée"),
                    row("today in the jungle a sloth will be born", img("paresseux", 0, 1), ["sm:today in the jungle", "md:a sloth", "xl:will be born"], son="transition", why="il raconte une image", y=LOW),
                    row("a sloth is fucked day one", None, ["md:a sloth is", "xl:fucked", "sm:day one"], why="le rire", monde="papier", y=LOW, son="humor"),
                    row("just biologically they're fucked", None, ["sm:just biologically", "xl:they're fucked"], "humour", 2, None, "retour sur John, il insiste"),
                    row("a lion is born and he's the king she's the queen", img("lion", 0, 1, True), ["md:a lion is born", "md:and he's", "xl:the king", "sm:she's the queen"], son="transition", why="le contraste avec le paresseux", y=LOW),
                    row("and all they did was be born", None, ["sm:and all they did was", "xl:be born"], "aucune", 3, "payoff", "la phrase d'ouverture revient", monde="papier", y=LOW),
                    row("we're born in america instead of north korea", None, ["sm:we're born in", "xl:america", "sm:instead of north korea"], "poussee", 1, None, "passage à nous"),
                    row("it's all these different turns and twists and then you end up here", RUBAN, ["md:it's all these different", "xl:turns and twists", "sm:and then you end up here"], "poussee", 2, None, "le chemin s'enroule"),
                    row("it was all me", big("ME", "rouge"), ["sm:it was all", "xl:me"], "poussee", 3, "riser", "ce qu'on ne peut pas dire"),
                    row("because it wasn't", None, ["xl:because it wasn't"], "punch", 3, "end", "la leçon"),
                ]),
    "f06": dict(sujet="THE BASKETBALL PLAY THAT EXPLAINS PRACTICED LUCK", source=[810.60, 888.75], ouverture=[877.30, 878.45],
                retirer=[[813.55, 816.30, "aparté"], [825.60, 828.00, "« the pass. One time on the way home, »"], [851.10, 851.90, "faux départ"], [834.15, 836.50, "répétition"], [836.90, 842.35, "détail"]],
                corriger={822.26: "Laettner."}, mots_cles=["luck", "pass", "practiced", "buzzer", "yes", "win"],
                lignes=[
                    row("it's not pure luck", big("LUCK", "rouge"), ["sm:it's not", "xl:pure luck"], "punch", 2, "statement", "la thèse en premier"),
                    row("practiced luck goes like this", None, ["md:practiced luck", "sm:goes like this"], son="transition", why="on repart au début"),
                    row("threw the ball the length of the floor hit christian laettner", img("terrain", 0), ["sm:threw the ball", "md:the length of the floor", "xl:hit christian laettner"], son="transition", why="montrer la passe", y=LOW),
                    row("he turns around and beats kentucky at the buzzer", big("BUZZER"), ["sm:he turns around and", "md:beats kentucky", "xl:at the buzzer"], "punch", 2, None, "le grand moment"),
                    row("we practiced it every day in practice", None, ["sm:we practiced it", "xl:every day", "sm:in practice"], "punch", 2, None, "la révélation"),
                    row("kentucky's up by one two seconds left", None, ["md:kentucky's up by one", "xl:two seconds left"], "poussee", 3, "riser", "la tension monte"),
                    row("can you make the pass", ARC, None, why="le dialogue s'accélère"),
                    row("he says yes i can", None, ["sm:he says", "xl:yes i can"], "punch", 2, None, "réponse nette"),
                    row("he says christian can you make the shot", None, None, "poussee", 1, None, "même rythme"),
                    row("yes i can", None, ["xl:yes i can"], "punch", 3, None, "écho"),
                    row("boom boom boom", None, ["xl:boom boom boom"], "punch", 3, "payoff", "le geste"),
                    row("when you see it on tv you're like that's just pure luck", None, None, why="le public se trompe"),
                    row("pure luck's getting hit by lightning", img("eclair", 0), ["sm:pure luck's getting", "xl:hit by lightning"], son="transition", why="il dit l'image", y=LOW),
                    row("this is planned luck and practiced luck that has been practiced over and over again", RUBAN, ["sm:this is planned luck and", "md:practiced luck", "sm:that has been practiced", "xl:over and over again"], "poussee", 3, "end", "la leçon"),
                ]),
    "f07": dict(sujet="HANDLING CRITICISM AND COMPARISON", source=[1110.00, 1163.98], ouverture=[1130.25, 1133.40], hote=[[1110.00, 1121.40], [1136.55, 1136.95], [1138.45, 1138.85], [1142.10, 1143.00]],
                retirer=[[1113.30, 1121.50, "partie de la question"], [1134.00, 1136.95, "« okay so that's number one yeah »"], [1138.45, 1139.70, "« yeah okay »"], [1142.10, 1146.40, "« sure yeah and »"], [1157.00, 1159.15, "faux départ"]],
                mots_cles=["player", "game", "rules", "win", "joy", "yourself"],
                lignes=[
                    row("don't hate the player hate the game", big("GAME", "rouge"), ["sm:don't hate the player", "xl:hate the game"], "punch", 2, "statement", "sa réponse culte"),
                    row("how do you handle the criticism that comes with it", None, None, son="transition", why="l'hôte pose la vraie question"),
                    row("i have a real simple answer to the critics", None, ["sm:i have a real simple answer", "md:to the critics"], "poussee", 2, None, "il prépare sa réponse"),
                    row("don't hate the player hate the game", None, ["md:don't hate the player", "xl:hate the game"], "punch", 3, "payoff", "la réponse revient"),
                    row("this is the fucking rules", ARC, None, "punch", 2, None, "il pose les règles"),
                    row("these are the rules i'm gonna go win", big("WIN"), ["sm:these are the rules", "md:i'm gonna", "xl:go win"], "punch", 2, None, "sa conclusion"),
                    row("and comparison is the thief of joy", img("voleur", 0), ["sm:and comparison is", "xl:the thief of joy"], son="transition", why="une image pour la phrase à retenir", y=LOW),
                    row("you're not mad at me", None, ["md:you're not mad at me"], "poussee", 2, None, "il retourne la critique"),
                    row("you're really mad at yourself because you can't do it", None, ["sm:you're really", "xl:mad at yourself", "sm:because you can't do it"], "punch", 3, "end", "la chute"),
                ]),
    "f08": dict(sujet="THE BANK DRIVE-THROUGH ANALOGY", source=[1280.20, 1338.75], ouverture=[1329.40, 1332.90], hote=[[1303.30, 1305.55], [1315.60, 1316.00]],
                retirer=[[1311.05, 1315.40, "« you'd just be, you know, brr, I mean »"], [1324.05, 1325.20, "répétition"], [1332.90, 1334.05, "« Yeah. And so »"]], mots_cles=["circle", "donuts", "working", "repetition", "return"],
                lignes=[
                    row("i'm never going to do nothing but circle", big("CIRCLE"), ["sm:i'm never going to do", "xl:nothing but circle"], "punch", 2, "statement", "la phrase folle en premier"),
                    row("as long as i know i'm getting x amount of cases for x amount of dollars", None, ["sm:as long as i know i'm getting", "md:x amount of cases", "md:for x amount of dollars"], "poussee", 1, "transition", "la règle de John"),
                    row("if i told you that every time you went into the drive-thru teller and put $100 in the bank", img("guichet", 0, 1), None, son="transition", why="il décrit une scène", y=LOW),
                    row("that the bank would take your $100 and give you $100", None, None, why="montant à confirmer à l'écoute, jamais en grand"),
                    row("how many times would you circle that bank a day to do that", {"type": "ruban"}, ["sm:how many times would you", "xl:circle that bank", "sm:a day to do that"], "poussee", 2, None, "le ruban tourne autour de lui, comme la voiture"),
                    row("yeah repetition", None, None, why="l'hôte comprend"),
                    row("it's like you'd just be doing motherfucking donuts", big("DONUTS"), ["sm:it's like you'd just be doing", "xl:motherfucking donuts"], "humour", 2, "humor", "le rire"),
                    row("so as long as i'm getting that kind of return and i can quantify it", None, None, "poussee", 1, None, "il revient au sérieux"),
                    row("i'm just going to put my 100 in get back to the back of the line", None, ["sm:i'm just going to put my 100 in", "md:get back to the back of the line"], why="la boucle continue"),
                    row("and i'm never going to do nothing but circle", None, ["sm:and i'm never going to do", "xl:nothing but circle"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("it's working and until it stops working i'm going to keep driving through the drive-thru", None, ["sm:it's working and until it stops working", "md:i'm going to keep driving", "xl:through the drive-thru"], "poussee", 2, "end", "la leçon"),
                ]),
    "f09": dict(sujet="WHY MEASURABLE SOCIAL MEDIA ATTRACTS ADVERTISERS", source=[1543.90, 1601.10], ouverture=[1599.70, 1601.10], hote=[[1561.35, 1561.85], [1574.75, 1575.30]],
                retirer=[[1558.60, 1559.40, "faux départ"], [1561.30, 1565.00, "chevauchement"], [1566.55, 1567.40, "répétition"], [1569.45, 1573.30, "phrase confuse"], [1574.75, 1575.30, "« yes »"], [1585.50, 1586.86, "faux départ"], [1599.00, 1599.70, "faux départ"]],
                mots_cles=["quantifiable", "certainty", "empty", "blocked", "dollar"],
                lignes=[
                    row("people want certainty", big("CERTAINTY"), ["sm:people want", "xl:certainty"], "punch", 2, "statement", "la thèse en premier"),
                    row("the thing about social media though that is making advertisers flock to it is it's quantifiable", None, ["sm:the thing about social media though", "sm:that is making advertisers flock to it", "sm:is it's", "xl:quantifiable"], "poussee", 2, "transition", "l'idée"),
                    row("click click click click click", ARC, None, why="il imite les clics"),
                    row("but you can see it with social", None, ["sm:but you can see it", "xl:with social"], "punch", 2, None, "le contraste"),
                    row("it's certainty", None, ["xl:it's certainty"], "punch", 2, None, "le mot revient"),
                    row("if you knew that you were going to pay a dollar and get that jar of m&ms and that's a dollar", img("bocal_plein", 0), ["sm:if you knew that you were going to", "md:pay a dollar", "sm:and get that jar of m&ms", "sm:and that's a dollar"], son="transition", why="il décrit un objet", y=LOW),
                    row("that thing is empty or blocked you can't see what's in them", img("bocal_opaque", 0), ["sm:that thing is", "xl:empty or blocked", "sm:you can't see what's in them"], son="transition", why="le même objet, opaque", y=LOW),
                    row("and i give you a dollar and you open it up and there's no m&ms", None, ["sm:and i give you a dollar and you open it up", "xl:and there's no m&ms"], "punch", 3, "payoff", "la chute"),
                    row("people want certainty", None, ["sm:people want", "xl:certainty"], "punch", 3, "end", "la phrase d'ouverture revient"),
                ]),
    "f10": dict(sujet="WHY JOHN BELIEVES IN A BALANCED MARKETING MIX", source=[1703.15, 1771.95], ouverture=[1729.85, 1733.05],
                retirer=[[1721.70, 1729.80, "redondance"], [1734.00, 1738.45, "redondance"], [1744.50, 1751.15, "redondance"], [1752.05, 1753.25, "répétition"], [1754.45, 1759.10, "liste"]], mots_cles=["sugar", "ants", "balanced", "meal"],
                lignes=[
                    row("you might be the only one or two ants on that sugar cube", big("ANTS"), ["sm:you might be the only", "md:one or two ants", "xl:on that sugar cube"], "punch", 2, "statement", "l'image bizarre qui accroche"),
                    row("i look at radio and social media like sugar", None, ["sm:i look at radio and social media", "xl:like sugar"], son="transition", cam="poussee", i=1, why="on repart au début"),
                    row("think about two sugar cubes", img("sucres", 0, 1), ["sm:think about", "xl:two sugar cubes"], son="transition", why="il dessine l'idée avec des mots", y=LOW),
                    row("okay there's one sugar cube and that's where all the ants are", None, ["sm:okay there's one sugar cube and", "md:that's where all the ants are"], why="l'image reste", monde="papier", y=LOW),
                    row("everybody's looking to get something on social media that sugar cube", None, None, "poussee", 1, None, "retour sur John"),
                    row("the radio there's very few ants", ARC, None, why="le contraste"),
                    row("it might be more advantageous to be over there", None, ["sm:it might be more advantageous", "xl:to be over there"], "poussee", 2, None, "l'idée à contre-courant"),
                    row("and to be on the sugar cube all by yourself", None, ["sm:and to be on the sugar cube", "xl:all by yourself"], "punch", 2, "payoff", "la chute de l'image"),
                    row("it's like a meal", img("repas", 0, 1), ["sm:it's like", "xl:a meal"], son="transition", why="deuxième image", y=LOW),
                    row("meal has to be balanced", None, ["sm:meal has to be", "xl:balanced"], why="l'image reste", monde="papier", y=LOW),
                    row("you don't just want a big t-bone every night", big("T-BONE"), ["sm:you don't just want", "xl:a big t-bone", "sm:every night"], "humour", 2, "humor", "la petite touche drôle"),
                    row("so my balanced meal is radio television social", None, ["sm:so my balanced meal is", "md:radio television social"], "poussee", 2, None, "la conclusion"),
                    row("and i mix it all up and then it all comes together for a great meal", RUBAN, ["sm:and i mix it all up and then", "md:it all comes together", "xl:for a great meal"], "punch", 2, "end", "tout se rassemble autour de lui"),
                ]),
    "f11": dict(sujet="WOULD YOU HIRE YOUR OWN EMPLOYEES AGAIN?", source=[1813.85, 1899.10], ouverture=[1844.05, 1846.10], hote=[[1879.75, 1882.10]],
                retirer=[[1846.75, 1855.85, "salariée nommée et mention de l'événement"], [1859.95, 1861.55, "répétition"], [1872.60, 1874.10, "transition"], [1882.20, 1889.70, "répétitions et salariée nommée"], [1890.40, 1893.45, "répétition"]],
                mots_cles=["fire", "hire", "devastation", "list"],
                lignes=[
                    row("not would you fire them would you hire them", big("HIRE", "rouge"), ["sm:not would you fire them", "xl:would you hire them"], "punch", 2, "statement", "la question qui pique"),
                    row("i'm going to ask everybody to make a list of every employee that works in their firm", img("liste", 0, 1), ["sm:i'm going to ask everybody to", "xl:make a list", "sm:of every employee that works in their firm"], son="transition", why="on voit la liste", y=LOW),
                    row("every employee front desk everybody put their name down", None, ["md:every employee", "sm:front desk everybody", "sm:put their name down"], why="la liste reste", monde="papier", y=LOW),
                    row("and then next to the name you're going to put a yes or a no", None, ["sm:and then next to the name you're going to put", "xl:a yes or a no"], "punch", 2, None, "la règle du jeu"),
                    row("knowing everything you know applied for a job at your firm would you hire them", None, ["sm:knowing everything you know", "md:applied for a job at your firm", "xl:would you hire them"], "poussee", 3, "riser", "la vraie question"),
                    row("yes or no", ARC, None, why="il attend la réponse"),
                    row("not would you fire them would you hire them", None, ["sm:not would you fire them", "xl:would you hire them"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("you're going to get to see it in black and white", None, ["sm:you're going to get to see it", "xl:in black and white"], "punch", 2, None, "l'effet de la liste"),
                    row("i do this every year for myself", None, None, "poussee", 2, None, "ce n'est pas qu'un conseil"),
                    row("are they an a a b or a c", None, ["sm:are they an", "xl:a a b or a c"], "punch", 2, None, "deuxième exercice"),
                    row("the c's got to go and the a's can never go", None, ["md:the c's got to go", "xl:and the a's can never go"], "punch", 3, None, "la règle"),
                    row("if you lose an a it's devastation", big("DEVASTATION", "rouge"), ["sm:if you lose an a", "xl:it's devastation"], "punch", 3, "end", "la chute"),
                ]),
    "f12": dict(sujet="BEING SMART ENOUGH TO HIRE SMARTER PEOPLE", source=[2090.65, 2145.65], ouverture=[2130.60, 2134.95], hote=[[2090.65, 2096.60], [2109.10, 2109.70]],
                retirer=[[2095.40, 2096.60, "« On the, on social? Yeah. »"], [2104.30, 2106.95, "faux départ"], [2109.72, 2110.40, "faux départ"], [2111.50, 2114.80, "répétitions"], [2114.81, 2115.00, "bégaiement"], [2117.70, 2118.45, "faux départ"]],
                mots_cles=["smart", "dangerous", "fuck", "find"],
                lignes=[
                    row("smart enough to go find people who are", big("SMART"), ["sm:smart enough to", "xl:go find people", "md:who are"], "punch", 2, "statement", "sa recette en une phrase"),
                    row("and when did you guys figure out like man this is a real player and we need to jump on this right now", None, None, son="transition", why="l'hôte pose la question"),
                    row("in my book one of the most important things i write is this", img("livre", 0), ["sm:in my book", "md:one of the most important things", "sm:i write is this"], son="transition", why="il cite son livre : on le montre, sans titre", y=LOW),
                    row("i'm not a smart person", None, ["md:i'm not a", "xl:smart person"], "punch", 2, None, "l'aveu"),
                    row("bullshit", None, ["xl:bullshit"], "humour", 2, "humor", "la réaction de l'hôte"),
                    row("a street smart person", ARC, None, why="il se corrige"),
                    row("i'm not smart smart but i'm smart enough to know that i'm not smart", None, ["md:i'm not smart smart", "sm:but i'm", "xl:smart enough", "sm:to know that i'm not smart"], "poussee", 2, None, "la phrase de son livre"),
                    row("and what i'm not smart about and smart enough to go find people who are", None, ["sm:and what i'm not smart about", "sm:and smart enough to", "xl:go find people who are"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("the most dangerous person in the world", big("DANGEROUS", "rouge"), ["sm:the most", "xl:dangerous person", "sm:in the world"], "poussee", 3, "riser", "la montée"),
                    row("is a dumb fuck who thinks they're smart", None, ["sm:is a", "xl:dumb fuck", "sm:who thinks they're smart"], "punch", 3, None, "la chute"),
                    row("i know what i don't know", None, ["xl:i know what i don't know"], "punch", 2, "end", "la fin"),
                ]),
    "f13": dict(sujet="WHAT WOULD GOOGLE DO IF IT WERE A LAW FIRM?", source=[2964.30, 3013.85], ouverture=[3005.95, 3010.95], hote=[[2969.80, 2970.20], [2982.85, 2983.40]],
                retirer=[], mots_cles=["luck", "google", "risk", "disruptor", "nationwide"],
                lignes=[
                    row("with those outsized risks comes outsized luck", big("LUCK"), ["sm:with those outsized risks", "xl:comes outsized luck"], "punch", 2, "statement", "la promesse"),
                    row("listen disruptors take chances", ARC, None, son="transition", why="il pose sa philosophie"),
                    row("i'm a disruptor by heart", None, ["sm:i'm a", "xl:disruptor", "sm:by heart"], "punch", 2, None, "son identité"),
                    row("my big vision was the google law firm", big("GOOGLE"), ["sm:my big vision was", "xl:the google law firm"], "poussee", 2, None, "la grande idée"),
                    row("what would google do if it was a law firm", img("cabinet", 0), ["sm:what would google do", "xl:if it was a law firm"], son="transition", why="une image pour l'idée", y=LOW),
                    row("to have a law firm nationwide it just wasn't done before", None, ["sm:to have a law firm", "xl:nationwide", "sm:it just wasn't done before"], "punch", 2, None, "son affirmation, présentée comme telle"),
                    row("you have to take outsized chances and outsized risk", None, ["sm:you have to take", "md:outsized chances", "xl:and outsized risk"], "poussee", 3, "riser", "la montée"),
                    row("and with those outsized risks comes outsized luck", None, ["sm:and with those outsized risks", "xl:comes outsized luck"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("there is a path to luck", RUBAN, ["sm:there is", "xl:a path to luck"], "poussee", 2, "end", "le ruban dessine le chemin"),
                ]),
    "f15": dict(sujet="MONEY, HOBBIES AND FAMILY", source=[3303.80, 3367.30], ouverture=[3321.50, 3323.60], hote=[[3320.05, 3321.05]],
                retirer=[[3313.85, 3315.70, "« you know, catch and release is like, »"], [3328.40, 3338.65, "noms de projets et répétition"], [3346.45, 3358.45, "projet du jour de l'interview"]],
                mots_cles=["money", "hobby", "family", "life", "shit", "joy"],
                lignes=[
                    row("i hunt money is my hobby", big("MONEY"), ["xl:i hunt money", "sm:is my hobby"], "punch", 2, "statement", "la phrase qui surprend"),
                    row("hunting i never understood hunting", None, ["md:hunting", "sm:i never understood hunting"], son="transition", why="on repart au début"),
                    row("i can smell the fur", None, ["xl:i can smell the fur"], "humour", 2, None, "il joue la scène"),
                    row("why would we eat this shit", ARC, None, "humour", 2, "humor", "le rire"),
                    row("and fishing fun to me is not ripping a fish's eye out of its head and throwing it back in the water", img("poisson", 0), ["md:and fishing", "sm:fun to me is not", "xl:ripping a fish's eye", "sm:out of its head and throwing it back in the water"], son="transition", why="l'image qu'il décrit", y=LOW),
                    row("yeah yeah", None, None, why="l'hôte réagit"),
                    row("so i hunt money is my hobby", None, ["sm:so i", "xl:hunt money", "sm:is my hobby"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
                    row("my hobby is not collecting stamps", None, ["sm:my hobby is not", "xl:collecting stamps"], "humour", 2, None, "le contraste"),
                    row("and then my big joy is i've got these grandchildren", RUBAN, ["sm:and then my", "xl:big joy", "sm:is i've got these grandchildren"], "poussee", 2, None, "le ton change"),
                    row("the purpose of life is providing and being with your family as far as i'm concerned", None, ["sm:the purpose of life is", "md:providing and being with", "xl:your family", "sm:as far as i'm concerned"], "poussee", 3, "end", "la vraie réponse"),
                ]),
    "f16": dict(sujet="AI, OPPORTUNITY AND FOOL'S GOLD", source=[3466.65, 3544.35], ouverture=[3528.15, 3531.25], hote=[[3466.60, 3471.15], [3494.25, 3494.80], [3502.00, 3502.60]],
                retirer=[[3471.10, 3492.70, "fin de question et phrase hésitante"], [3508.90, 3516.50, "plan d'embauche daté"], [3519.40, 3523.60, "phrase incertaine à l'écoute"], [3531.50, 3535.80, "« and what I would tell everybody out there in internet land is »"]],
                corriger={3536.04: "that"}, mots_cles=["gold", "fool's", "youth", "peril"],
                lignes=[
                    row("you can end up with more fool's gold than real gold", big("GOLD"), ["sm:you can end up with more", "xl:fool's gold", "md:than real gold"], "punch", 2, "statement", "l'avertissement en premier"),
                    row("do you think that it's going to become a lot more difficult for new businesses", None, None, son="transition", why="l'hôte pose la question"),
                    row("i never count anybody out", None, ["md:i never count", "xl:anybody out"], "punch", 2, None, "sa réponse"),
                    row("because i think youth and innovation and energy can always trump seniority", big("YOUTH"), ["sm:because i think", "xl:youth", "sm:and innovation and energy", "md:can always trump seniority"], "poussee", 2, None, "l'idée"),
                    row("and ai is an unknown quantity right now", None, ["sm:and ai is an", "xl:unknown quantity", "sm:right now"], "poussee", 1, None, "le doute"),
                    row("it's not going away", ARC, None, "punch", 2, None, "il pose le fait"),
                    row("with that said it can also be this gold rush for ai", img("ruee_or", 0, 1), ["sm:with that said it can also be", "xl:this gold rush", "sm:for ai"], son="transition", why="une image pour l'idée", y=LOW),
                    row("you can end up with more fool's gold than real gold", None, ["sm:you can end up with more", "xl:fool's gold", "md:than real gold"], why="l'image reste", monde="papier", y=LOW),
                    row("all that glitters is not gold", None, ["sm:all that glitters", "xl:is not gold"], "punch", 2, "payoff", "le proverbe"),
                    row("there's a lot of gold that's not gold", None, None, "poussee", 2, None, "il insiste"),
                    row("it's just wood painted yellow", img("bois_peint", 0), ["sm:it's just", "xl:wood painted yellow"], son="end", why="il décrit l'image : on la montre", y=LOW),
                ]),
}

for name, card in CARDS.items():
    data = {"clip": name, **card}
    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False, width=160), encoding="utf-8")
print(len(CARDS), "cartes écrites")
