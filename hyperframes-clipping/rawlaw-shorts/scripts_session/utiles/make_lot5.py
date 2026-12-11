"""Cinquième lot au style mixte : f15, f16. Reprend les réglages de coupe des cartes existantes et remplace leurs lignes."""
from pathlib import Path

import yaml

ROOT = Path("D:/clippingsystem/hyperframes-clipping/rawlaw-shorts/cartes")
LOW, HEADER, CHIP_Y = 1290, 170, 1085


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
    "f15": dict(mots_cles=["money", "family", "purpose"], cut=([3328.40, 3338.65], [3325.95, 3338.65]), lignes=[
        row("i hunt money is my hobby", chrome("MONEY"), ["it:i hunt money", "cap:is my hobby"], "punch", 2, "statement", "la phrase qui surprend, en premier", animation="MONEY chromé derrière la tête"),
        row("hunting i never understood hunting", None, ["cap:hunting", "it:i never understood hunting"], "poussee", 1, "transition", "on repart au début"),
        row("i don't even like the taste of venison", None, ["cap:i don't even like the taste of", "it:venison"], "poussee", 1, None, "il déroule"),
        row("i can smell the fur", None, ["it:i can smell the fur"], "humour", 2, None, "il joue la scène"),
        row("like why would we eat this shit", ARC, None, "humour", 2, "humor", "le rire"),
        row("and fishing fun to me is not ripping", None, ["cap:and fishing", "cap:fun to me is not ripping"], "poussee", 1, None, "il prépare l'image"),
        row("a fish's eye out of its head and throwing it back in the water", panel("poisson"), ["cap:a fish's eye out of its head", "it:and throwing it back in the water"], son="transition", why="un poisson vexé : l'œil grossit, il plonge dans l'eau", y=LOW, animation="panneau strié, poisson au bout d'une ligne, il plonge"),
        row("yeah yeah", None, None, why="l'hôte approuve"),
        row("so i hunt money is my hobby", None, ["cap:so", "xl:i hunt money", "cap:is my hobby"], "punch", 3, "payoff", "la phrase d'ouverture revient"),
        row("i hunt businesses", None, ["cap:i hunt", "it:businesses"], "punch", 2, None, "la vraie réponse", puces=[chip("businesses", "Hunt businesses", 110)]),
        row("and then my big joy is", None, ["cap:and then my", "it:big joy is"], "poussee", 1, None, "le ton change"),
        row("i've got these grandchildren that preoccupy", panel("famille"), ["cap:i've got these", "it:grandchildren", "cap:that preoccupy"], why="un grand-parent et trois petits qui arrivent un à un", y=LOW, animation="silhouette du grand-parent, les petits arrivent chacun avec un cœur"),
        row("almost every waking minute of my life", None, ["cap:almost every waking minute", "it:of my life"], "poussee", 2, None, "retour sur John"),
        row("that to me", None, ["cap:that to me"], "poussee", 1, None, "la conclusion approche"),
        row("is the purpose of life", chrome("PURPOSE"), ["cap:is the", "it:purpose of life"], "punch", 3, "riser", "le mot qui reste", animation="PURPOSE chromé derrière la tête"),
        row("the purpose of life is providing and being with your family as far as i'm concerned", None, ["cap:the purpose of life is", "it:providing and being with your family", "cap:as far as i'm concerned"], "poussee", 3, None, "deux puces pour finir",
            puces=[chip("providing", "Providing", 110), chip("family", "With your family", 560)], plein=True),
    ]),
    "f16": dict(mots_cles=["gold", "youth"], lignes=[
        row("you can end up with more fool's gold than real gold", chrome("GOLD"), ["cap:you can end up with more", "it:fool's gold than real gold"], "punch", 2, "statement", "l'avertissement en premier", animation="GOLD chromé derrière la tête"),
        row("do you think that it's going to become a lot more difficult for new businesses", None, None, son="transition", why="l'hôte pose la question"),
        row("i never count anybody out", None, ["cap:i never count", "it:anybody out"], "punch", 2, None, "sa réponse"),
        row("okay", None, None, why="l'hôte acquiesce"),
        row("because i think", None, ["cap:because i think"], "poussee", 1, None, "il va dire pourquoi"),
        row("youth and innovation and energy can always trump seniority", panel("balance_jeunesse"), ["it:youth and innovation and energy", "cap:can always trump", "it:seniority"], "poussee", 2, "transition", "la balance penche du côté de la jeunesse", y=LOW, animation="balance : jeunesse, innovation et énergie contre l'ancienneté"),
        row("i really do", None, ["it:i really do"], "punch", 2, None, "il y croit"),
        row("yeah", None, None, why="l'hôte approuve"),
        row("and ai is an unknown quantity right now", chrome("AI"), ["cap:and ai is an", "it:unknown quantity", "cap:right now"], "poussee", 2, None, "le doute", animation="AI chromé derrière la tête"),
        row("we don't know what it's going to be what it's going to do", None, ["cap:we don't know what it's going to be", "cap:what it's going to do"], "poussee", 1, None, "il admet qu'on ne sait pas"),
        row("but look ai is here", None, ["cap:but look", "it:ai is here"], "punch", 2, None, "il pose le fait"),
        row("it's not going away", ARC, None, why="la phrase tourne autour de lui"),
        row("with that said", None, ["cap:with that said"], "poussee", 1, None, "il prépare la mise en garde"),
        row("it can also be this gold rush for ai", panel("ruee_or"), ["cap:it can also be this", "it:gold rush for ai"], son="transition", why="les silhouettes courent toutes vers le sommet doré", y=LOW, animation="montagne au sommet doré, des silhouettes y courent"),
        row("you can end up with more fool's gold than real gold", None, ["cap:you can end up with more", "it:fool's gold than real gold"], "punch", 3, "payoff", "l'avertissement revient",
            puces=[chip("fool's", "Fool's gold", 110, icon="dossier"), chip("real", "Real gold", 620)]),
        row("all that glitters is not gold", None, ["cap:all that glitters", "xl:is not gold"], "punch", 2, None, "le proverbe"),
        row("there's a lot of gold that's not gold", None, ["cap:there's a lot of", "it:gold that's not gold"], "poussee", 2, None, "il insiste"),
        row("it's just wood painted yellow", panel("lingot_bois"), ["cap:it's just", "it:wood painted yellow"], son="riser", why="un lingot de bois que la peinture jaune recouvre", y=LOW, animation="lingot en bois, la peinture jaune le recouvre, les éclats laissent voir le bois"),
    ]),
}

for name, lot in LOTS.items():
    card = yaml.safe_load((ROOT / f"{name}.yaml").read_text(encoding="utf-8"))
    updated = {**card, "mixte": True, "mots_cles": lot["mots_cles"], "lignes": lot["lignes"]}
    if lot.get("cut"):
        old, new = lot["cut"]
        updated["retirer"] = [new if cut[:2] == old else cut for cut in card["retirer"]]
        updated["retirer"][updated["retirer"].index(new)] = [*new, "phrase sur les timbres, coupée en plein milieu de sa pensée"]
    (ROOT / f"{name}.yaml").write_text(yaml.safe_dump(updated, allow_unicode=True, sort_keys=False, width=170), encoding="utf-8")
print("lot 5 ok")
