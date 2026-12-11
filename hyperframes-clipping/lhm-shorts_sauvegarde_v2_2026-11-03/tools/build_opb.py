"""Montage des clips officiels de la campagne « Other People's Business » (podcast MasterClass, EP 5 DJ Drama), version 3.

Les clips du dossier officiel sont déjà verticaux (1080x1920) et montés en multicam : on ne recadre pas. Chaque séquence est
traitée selon ce qui y est dit (analyse et raisons par clip : EDIT_PLAN_OPB.md) :
  - phrase-choc  : ouverture à froid plein écran, accroche dans le ton du brief, puis flou de mouvement vers le début ;
  - question, récit, réaction, conclusion : plein écran, zoom doux sur le mot fort ;
  - énumération, chiffres, processus : la vidéo se réduit en carte (transition 0,6 s, accélération puis décélération) et un
    schéma s'anime au rythme des mots (tools/graphics.py ; illustrations dessinées : le brief n'accepte que le contenu officiel) ;
  - cartouche de nom à la première apparition (David Rogier, DJ Drama), « Other People's Business · EP 5 » en haut,
    « Out now » à la fin ; habillage premium (blanc, un accent rouge), sous-titres sur la poitrine ;
  - détours, répétitions et noms d'autres artistes coupés (35-45 s), silences coupés, gros mots bipés ;
  - bruitages très discrets (choix de l'utilisateur), jamais de musique, pas de B-roll.
Usage : python tools/build_opb.py 8   (ou all)"""
import json
import re
import subprocess
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import shorts as S  # noqa: E402
import house_style  # noqa: E402
import pro  # noqa: E402
import motion_kit as K  # noqa: E402
import build_free as F  # noqa: E402
import graphics as G  # noqa: E402

SOURCE = S.ROOT / "assets" / "source"
FPS = 24                      # cadence des clips officiels : coupes posées sur une image entière, le son ne dérive pas
GAP_S, PAD, SILENCE_DB = 0.45, 0.10, -35
BAR = "Other People's Business · EP 5"
# Visages au milieu de l'image (y ≈ 450-1150), micro et mains en bas : textes en haut, sous-titres sur la poitrine.
BAR_TOP, HOOK_TOP, POP_TOP, CAPTION_TOP, FACE_Y = 190, 290, 270, 1270, 750
HOOK_MIN_S = 2.8
BLEEP_HZ, BLEEP_GAIN = 1000, .12
FADE_S = .012                 # fondue de 12 ms de chaque côté d'une coupe (les coupes au milieu d'une phrase ne claquent pas)
CENSORED = {"shit": "SH*T", "fucking": "F***ING", "fuck": "F***"}
FILLERS = {"um", "uh", "umm", "uhh", "hmm"}     # hésitations : gardées dans le son, absentes des légendes
SFX_ON = True                 # bruitages très discrets (choix de l'utilisateur) ; jamais de musique (le brief l'interdit)
SFX_HOOK, SFX_POP = ("ov_air_swoosh", -40), ("ov_pop_drip", -38)
ACCENT, WHITE, GREY = G.ACCENT, "#F2F2F2", "#BDBDBD"
NAMES = {"david": ("David Rogier", "Founder &amp; CEO, MasterClass"), "drama": ("DJ Drama", "EP 5 · Business of HipHop")}
NAME_S, END_S = 2.6, 2.4
# carte vidéo pendant une explication : échelle, haut, arrondi, durée de chaque transition
CARD_S, CARD_TOP, CARD_R, CARD_T = .55, 690, 36, .6
CARD_TY = CARD_TOP - FACE_Y * (1 - CARD_S)
CARD_INSET = (CARD_TOP, 540 * (1 - CARD_S), 1920 - CARD_TOP - 1920 * CARD_S, 540 * (1 - CARD_S))
# zoom doux sur un mot fort (montée, tenue, retour) ; flou de mouvement à la sortie de l'ouverture à froid
ZOOM, ZOOM_IN, ZOOM_HOLD, ZOOM_OUT = 1.10, .35, .6, .45
MIN_ZOOM_GAP = 1.6
CUT_BLUR, CUT_BUMP, CUT_S = 10, 1.06, .3
STEPS = 16                    # images clés par transition (courbe lissée)
QUIET_DB = -48                # sous ce niveau, une coupe est inaudible


def clip_id(n) -> str:
    """Identifiant d'un clip : « 08 » (source 8) ou « 03b » (deuxième sujet tiré de la source 3)."""
    return f"{n:02d}" if isinstance(n, int) else str(n)


def source_no(n) -> int:
    """Numéro du fichier officiel dont le clip est tiré."""
    return int(re.match(r"\d+", clip_id(n)).group())


def key_of(arg: str):
    """« opb_03b » ou « 03b » → clé de CLIPS (entier pour un sujet unique, texte pour un sujet supplémentaire)."""
    arg = arg.removeprefix("opb_")
    return int(arg) if arg.isdigit() else arg

OPB_CSS = f"""
#band {{ top: 0; height: 1920px; background: radial-gradient(ellipse at 50% 25%, #1d1d21 0%, #0c0c0e 60%, #000 100%); }}
.cam video {{ left: 0; top: 0; width: 1080px; height: 1920px; }}
.win {{ position: absolute; inset: 0; }}
#progress {{ display: none; }}
#topbar {{ top: {BAR_TOP}px; height: 60px; font: 700 31px "UI"; letter-spacing: .32em; text-transform: uppercase; color: #fff;
  -webkit-text-stroke: 0; text-shadow: 0 2px 12px rgba(0,0,0,.75); }}
.hook {{ left: 50px; right: 50px; text-align: center; }}
.hook .a {{ font: 900 62px/1.06 "Black"; color: #fff; -webkit-text-stroke: 0;
  text-shadow: 0 4px 0 rgba(0,0,0,.35), 0 12px 30px rgba(0,0,0,.6); }}
.hook .b {{ margin-top: 12px; font: 800 36px/1.2 "UI"; color: {ACCENT}; letter-spacing: .08em; -webkit-text-stroke: 0;
  text-shadow: 0 3px 14px rgba(0,0,0,.6); }}
.cap .w {{ margin: 0 12px; }}
.cap .w b {{ font: 800 70px/1.1 "UI"; letter-spacing: -.01em; -webkit-text-stroke: 0; opacity: .6;
  text-shadow: 0 3px 0 rgba(0,0,0,.45), 0 10px 28px rgba(0,0,0,.65); }}
.cap .w i, .cap .w.red i, .cap .w.green i, .cap .w.gold i {{ display: none; }}
.cap .w.red b, .cap .w.green b, .cap .w.gold b {{ animation-name: word-accent; }}
@keyframes word-on {{ 0% {{ opacity: .6; transform: translateY(5px); }} 30%, 100% {{ color: #fff; opacity: 1; transform: none; }} }}
@keyframes word-accent {{ 0% {{ opacity: .6; color: {ACCENT}; transform: translateY(5px); }}
  30%, 100% {{ color: {ACCENT}; opacity: 1; transform: none; }} }}
.kt.R {{ color: #fff; -webkit-text-stroke: 0; text-shadow: 0 10px 30px rgba(0,0,0,.6); }}
"""


# ---------------------------------------------------------------------------------------------- schémas par clip
# Chaque fonction reçoit at(phrase, après) → instant monté du premier mot (cherché après l'ouverture à froid par défaut ;
# at.hook_end = fin de l'accroche) et renvoie [(début, fin, HTML)] ; dans le schéma, les instants sont locaux (L).
def ex08(at):
    a1, b1 = at("do they have") - .1, at("all of the above") + 1.0
    def L1(t): return round(t - a1, 3)
    w1 = G.column(G.icon("bill", .05, 130), G.title("Who makes the money?", .1, fs=54),
                  G.chips([("Manager", L1(at("manager")), ACCENT), ("Agent", L1(at("agent's")), ACCENT),
                           ("PR", L1(at("pr person")), ACCENT), ("Label", L1(at("label's")), ACCENT)]),
                  G.title("All of the above", L1(at("all of the above")), "r", fs=52))
    a2, b2 = at("if a hundred") - .1, at("holy") + .5
    def L2(t): return round(t - a2, 3)
    hundred, two = at("hundred bucks"), at("two dollars", at("out of a hundred"))
    w2 = G.side(G.dots(2, L2(hundred), L2(two)),
                G.big("$100", L2(hundred), fs=110) + G.title("the artist sees", L2(at("the artist sees")), fs=44)
                + G.big("$2", L2(two), fs=150))
    return [(a1, b1, w1), (a2, b2, w2)]


def ex07(at):
    a1, b1 = max(at.hook_end + .1, at("contract") - .1), at("because the amount") - .05
    def L1(t): return round(max(t - a1, 0), 3)
    w1 = G.side(G.icon("contract", .05, 160),
                G.steps([("Contract", .1, WHITE, None), ("Renegotiation", L1(at("renegotiation")), ACCENT, None),
                         ("Next contract", L1(at("next contract")), WHITE, None)], inline=True))
    a2 = at("not even") - .1
    first = at("you're cooked", a2)
    b2 = at("you're cooked", first + .1)              # l'écho de David : la carte se rouvre sur sa réaction
    def L2(t): return round(t - a2, 3)
    w2 = G.steps([("Success", L2(at("success")), WHITE, None), ("Next contract", L2(at("next contract", a2)), WHITE, L2(first))],
                 after=G.title("You're cooked", L2(first), "r", fs=70))
    return [(a1, b1, w1), (a2, b2, w2)]


def ex10(at):
    a1, b1 = max(at.hook_end + .1, at("charges") - .3), at("is the business") - .1
    def L1(t): return round(max(t - a1, 0), 3)
    second = at("$250,000", at("another"))
    w1 = G.column(G.icon("mic", .05, 120),
                  G.tags([("Featured", "$250,000", L1(at("$250,000"))), ("+", L1(at("another"))), ("Video", "$250,000", L1(second))]))
    a2, b2 = at("a lot of that") - .1, at("a lot of times") - .1
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.title("The business of features", .1, fs=48),
                  G.chips([("Success", L2(at("success")), ACCENT), ("+", L2(at("what the value"))), ("Value", L2(at("value")), ACCENT)],
                          fs=54))
    return [(a1, b1, w1), (a2, b2, w2)]


def ex05(at):
    a1, b1 = at("they arrested") - .1, at("came in guns") - .1
    def L1(t): return round(t - a1, 3)
    w1 = G.side(G.icon("disc", .05, 170),
                G.title("Arrested under the", .1, fs=48) + G.stamp("RICO Act", L1(at("rico act")))
                + G.title("for bootlegging", L1(at("for bootlegging")), fs=52), gap=50)
    a2, b2 = at("threw me") - .2, at("all for a") - .1
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.chips([("Threw me on the ground", L2(at("threw me")), ACCENT), ("Locked me up", L2(at("locked me up")), ACCENT),
                           ("Took our cars", L2(at("took our cars")), ACCENT), ("Took everything", L2(at("took everything")), ACCENT)],
                          fs=40))
    a3, b3 = at("when they went on a news") - .1, at("we were on the news") - .05
    def L3(t): return round(t - a3, 3)
    found_not = L3(at("did not"))
    w3 = G.column(G.title("Normally we find", .1, fs=50),
                  G.crosses([("Guns", L3(at("guns", a3)), found_not), ("Drugs", L3(at("drugs")), found_not),
                             ("A handgun", L3(at("a handgun")), L3(at("a handgun")) + .3)]),
                  G.title("No nothing", L3(at("no nothing")), "r", fs=58), gap=12)
    return [(a1, b1, w1), (a2, b2, w2), (a3, b3, w3)]


def ex03(at):
    a1, b1 = at("have you seen") - .1, at("for sure artists") - .1
    def L1(t): return round(t - a1, 3)
    w1 = G.column(G.title("Bot farms", L1(at("bot farms")), "r", fs=64), G.phones(16, L1(at("phones")), .07), gap=22)
    a2, b2 = at("you're gonna spend a million") - .2, at("you see what") - .05
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.bars([("Spend a million", 90, ACCENT, L2(at("spend a million"))),
                          ("Profiting tens of millions", 900, WHITE, L2(at("tens of millions"))),
                          ("Spend thousands", 90, ACCENT, L2(at("spend thousands"))),
                          ("Profiting hundreds of thousands", 900, WHITE, L2(at("hundreds of thousands")))]))
    return [(a1, b1, w1), (a2, b2, w2)]


def ex04(at):
    a1, b1 = max(at.hook_end + .1, at("get music") - .1), at("and that was") + .35
    def L1(t): return round(max(t - a1, 0), 3)
    w1 = G.column(G.icon("disc", .05, 120),
                  G.steps([("The streets", L1(at("the streets")), ACCENT, None), ("Everywhere else", L1(at("anywhere else")), WHITE, None)],
                          inline=True))
    a2, b2 = at("weren't") - .4, at("album") + 1.6
    def L2(t): return round(t - a2, 3)
    radio, album = L2(at("radio")), L2(at("album"))
    w2 = G.column(G.title("Not yet on", .1, fs=50),
                  G.crosses([("The radio", radio, radio + .35), ("The album", album, album + .3)]), gap=14)
    return [(a1, b1, w1), (a2, b2, w2)]


def ex02(at):
    a1, b1 = at("there was") - .2, at("listen to this") + 1.0
    def L1(t): return round(max(t - a1, 0), 3)
    hp = round(L1(at("headphones")) - .4, 3)
    s1 = G.scene(G.side(G.icon("arcade", .6, 160),
                        G.steps([("Age 13", .75, WHITE, None), ("After school", 1.15, WHITE, None),
                                 ("The arcade", max(L1(at("arcade")), 1.55), ACCENT, None)], inline=True), gap=50), d=.5, h=hp)
    s2 = G.scene(G.icon("headphones", hp + .1, 130) + G.chips([("You gotta listen to this", L1(at("yo you gotta")), ACCENT)], fs=46),
                 d=hp + .05, gap=22)
    a2, b2 = at("we're gonna") - .2, at("came true") + 1.0
    def L2(t): return round(t - a2, 3)
    came = L2(at("came true"))
    w2 = G.column(G.checks([("Record deal", L2(at("record deal")), came), ("On tour", L2(at("tour")), came + .25)]),
                  G.title("Everything he told me", L2(at("everything")), fs=46), G.title("Came true", came, "r", fs=64), gap=14)
    return [(a1, b1, s1 + s2), (a2, b2, w2)]


# ---- sujets tirés d'un fichier déjà monté ou jamais monté (31 oct.) : un clip par sujet, mêmes règles que ci-dessus
def ex01(at):
    a1 = max(at.hook_end + .1, at("are those intentional") - .3)
    b1 = at("his record sales") + 1.0
    def L1(t): return round(max(t - a1, 0), 3)
    w1 = G.column(G.title("Rap beef", .1, fs=62), G.chips([("Intentional?", L1(at("intentional")), ACCENT)], fs=58), gap=22)
    aware = at("people are quite aware")
    a2, b2 = aware - .3, at("sometimes they just") - .1
    def L2(t): return round(t - a2, 3)
    not_all = L2(at("not all the time"))
    w2 = G.steps([("Rap beef", .15, WHITE, None), ("Good for record sales", L2(at("record sales", aware)), ACCENT, not_all),
                  ("Not all the time", not_all, WHITE, None)])
    return [(a1, b1, w1), (a2, b2, w2)]


def ex06(at):
    a1, b1 = at("so of mine") - .1, at("not of mine") - .1
    def L1(t): return round(t - a1, 3)
    w1 = G.column(G.title("Best mixtape of all time", .1, fs=44), G.title("His picks", .25, "r", fs=38),
                  G.ranking([("1st", "Trap or Die", "His pick", L1(at("trap or die")), ACCENT),
                             ("2nd", "Dedication 2", "Close runner-up", L1(at("dedication")), WHITE)]), gap=12)
    a2, b2 = at("either") - .1, at("so far gone") + 6
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.title("Best mixtape of all time", .1, fs=44), G.title("Not his", .25, "r", fs=38),
                  G.ranking([("1st", "50 Cent Is the Future", "Not his · tied", L2(at("50 cent")), ACCENT),
                             ("1st", "So Far Gone", "Not his · tied", L2(at("so far gone")), WHITE)]), gap=12)
    return [(a1, b1, w1), (a2, b2, w2)]


def ex09(at):
    sure = at("i'm sure")
    getting = at("getting money", sure)
    a2, b2 = getting - .2, at("financial") + .6
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.title("Money from everything", L2(getting), fs=46), G.title("Such a brand", L2(at("such a brand", sure)), "r", fs=76),
                  gap=18)
    return [(a2, b2, w2)]


def ex03a(at):
    seen = at("have you seen")
    a1, b1 = seen - .1, at("pay to have") + .5
    def L1(t): return round(t - a1, 3)
    w1 = G.column(G.title("Bot farms", L1(at("bot farms")), "r", fs=64), G.phones(16, L1(at("phones")), .07), gap=22)
    a2, b2 = at("for sure artists") - .1, at("all the time") + 1.0
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.chips([("Artists", L2(at("artists")), ACCENT), ("Record labels", L2(at("record labels")), ACCENT),
                           ("You name it", L2(at("you name it")), ACCENT)], fs=48), gap=18)
    return [(a1, b1, w1), (a2, b2, w2)]


def ex03b(at):
    a2, b2 = at("you're gonna spend a million") - .2, at("you see what") - .05
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.bars([("Spend a million", 90, ACCENT, L2(at("spend a million"))),
                          ("Profiting tens of millions", 900, WHITE, L2(at("tens of millions"))),
                          ("Spend thousands", 90, ACCENT, L2(at("spend thousands"))),
                          ("Profiting hundreds of thousands", 900, WHITE, L2(at("hundreds of thousands")))]))
    return [(a2, b2, w2)]


def ex05a(at):
    a1, b1 = at("they arrested") - .1, at("came in guns") - .1
    def L1(t): return round(t - a1, 3)
    w1 = G.side(G.icon("disc", .05, 170),
                G.title("Arrested under the", .1, fs=48) + G.stamp("RICO Act", L1(at("rico act")))
                + G.title("for bootlegging", L1(at("for bootlegging")), fs=52), gap=50)
    a2, b2 = at("threw me") - .2, at("all for a") - .1
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.chips([("Threw me on the ground", L2(at("threw me")), ACCENT), ("Locked me up", L2(at("locked me up")), ACCENT),
                           ("Took our cars", L2(at("took our cars")), ACCENT), ("Took everything", L2(at("took everything")), ACCENT)],
                          fs=40))
    return [(a1, b1, w1), (a2, b2, w2)]


def ex05b(at):
    normal = at("normally")
    friday, monday = at("friday night"), at("monday morning")
    a1, b1 = max(at.hook_end + .1, normal - .6), monday + 1.2
    def L1(t): return round(max(t - a1, 0), 3)
    found_not = L1(at("did not"))
    sa = G.scene(G.title("Normally we find", .1, fs=50)
                 + G.crosses([("Guns", L1(at("guns", normal)), found_not), ("Drugs", L1(at("drugs", normal)), found_not),
                              ("A handgun", L1(at("a handgun")), L1(at("a handgun")) + .3)])
                 + G.title("No nothing", L1(at("no nothing")), "r", fs=58), d=.05, h=L1(friday) - .2, gap=12)
    sb = G.scene(G.crosses([("Friday night", L1(friday), L1(friday) + .35)]) + G.title("Monday morning", L1(monday), "r", fs=66),
                 d=L1(friday) - .1, gap=22)
    news = at("we were on the news")
    a2 = news - .15
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.chips([("On the news that night", L2(news), ACCENT),
                           ("In the blue suits and handcuffs", L2(at("in the blue suits")), ACCENT)], fs=44), gap=18)
    return [(a1, b1, sa + sb), (a2, at("handcuffs") + 5, w2)]


def ex10a(at):
    a1, b1 = max(at.hook_end + .1, at("charges") - .3), at("is the business") - .1
    def L1(t): return round(max(t - a1, 0), 3)
    second = at("$250,000", at("another"))
    w1 = G.column(G.icon("mic", .05, 120),
                  G.tags([("Featured", "$250,000", L1(at("$250,000"))), ("+", L1(at("another"))), ("Video", "$250,000", L1(second))]))
    a2, b2 = at("a lot of that") - .1, at("and that record") - .2
    def L2(t): return round(t - a2, 3)
    w2 = G.column(G.title("The business of features", .1, fs=48),
                  G.chips([("Success", L2(at("success")), ACCENT), ("+", L2(at("what the value"))), ("Value", L2(at("value")), ACCENT)],
                          fs=54))
    return [(a1, b1, w1), (a2, b2, w2)]


def ex10b(at):
    a1 = at("the numbers can be") - .5
    def L1(t): return round(max(t - a1, 0), 3)
    w1 = G.column(G.title("The numbers can be", .35, fs=50), G.big("limitless", L1(at("limitless")), fs=130), gap=10)
    return [(a1, at("on the other hand") - .1, w1)]


# cold : phrase-choc reprise en ouverture (temps de la source) ; keep : passages gardés (source, None = tout) ;
# hook : (question, ligne d'accent) ; names : (qui, phrase de sa première apparition, None = dès l'ouverture) ;
# zooms : mots forts des séquences plein écran ; pops : (phrase, texte, style kt, corps) ; fix : erreurs de Whisper.
CLIPS = {
    8: dict(cold=(25.15, 27.45), keep=None,
            hook=("Who really gets paid in hip-hop?", "I never would've guessed this"),
            names=[("drama", None), ("david", "who is it that")],
            zooms=["money", "obviously"], pops=[], explain=ex08,
            tones={"money": "red", "two": "red", "dollars": "red"}),
    7: dict(cold=(11.2, 13.45), keep=None,
            hook=("The contract mistake nobody talks about", "I didn't know it worked like this"),
            names=[("drama", None), ("david", "because the amount")],
            zooms=["everyone"], pops=[], explain=ex07,
            tones={"cooked": "red", "success": "red", "renegotiates": "red"}),
    10: dict(cold=(53.15, 55.05),
             keep=[(0.0, 28.3), (29.1, 32.0), (32.2, 34.2), (37.0, 37.6), (38.4, 39.6), (40.1, 42.5), (53.15, 60.85)],
             hook=("What one feature really costs", "Wait... really?"),
             names=[("drama", None), ("david", "talk to me about")],
             zooms=["features", "most amount", "imagine", "want"], pops=[("can be limitless", "LIMITLESS", "R", 130)],
             explain=ex10, tones={"$250,000": "red", "limitless": "red", "success": "red", "value": "red"}),
    5: dict(cold=None,
            keep=[(0.0, 7.05), (7.55, 8.25), (10.15, 12.05), (12.35, 17.75), (22.35, 23.85), (30.05, 36.65), (41.15, 43.25),
                  (43.3, 50.55), (50.95, 54.45), (66.25, 73.75)],
            hook=("His studio got raided over mixtapes", "Nobody talks about this part"),
            names=[("drama", None)],              # David n'apparaît jamais à l'image dans ce clip
            zooms=["m16s", "helicopters", "bootlegging", "guns drawn", "mixtape", "handcuffs"], pops=[], explain=ex05,
            fix={"raconteering": "RACKETEERING"}, tones={"rico": "red", "mixtapes": "red", "mixtape": "red", "nothing": "red"}),
    3: dict(cold=(44.1, 46.95),
            keep=[(0.0, 11.45), (17.85, 24.25), (27.45, 34.65), (35.55, 37.05), (38.65, 42.35), (44.1, 48.85), (50.15, 55.4)],
            hook=("How streams actually get faked", "I didn't know this was a thing"),
            names=[("drama", None), ("david", "i heard you're able")],
            zooms=["pump", "fake", "all the time", "how much"], pops=[], explain=ex03,
            fix={"eight": "AGE"}, tones={"fake": "red", "million": "red", "millions": "red", "thousands": "red"}),
    4: dict(cold=(26.62, 31.80), keep=[(0.0, 7.30), (8.45, 19.60), (22.08, 23.98), (25.78, 33.75)],
            hook=("You'd never guess how songs got out before the radio", "I never knew this"), hook_fs=48,
            names=[("drama", None)],
            zooms=["fascinated", "curve", "mixtape"], pops=[], explain=ex04,
            tones={"streets": "red", "mixtape": "red", "mixtapes": "red", "radio": "red", "album": "red"}),
    2: dict(cold=(91.58, 95.12),
            keep=[(17.15, 29.55), (33.70, 36.90), (52.90, 57.27), (70.57, 73.28), (75.48, 78.74), (91.58, 95.12), (95.30, 97.85),
                  (102.12, 109.25), (109.58, 110.42)],
            hook=("You'd never guess what he heard at 13", "It became his motivation"), hook_fs=56,
            names=[("drama", None)],
            zooms=["13", "motivation", "dreams", "happen"], pops=[], explain=ex02,
            tones={"13": "red", "arcade": "red", "true": "red", "motivation": "red", "dreams": "red"}),

    # -- sujets supplémentaires : 01, 06, 09 (jamais montés) et un second sujet pour 03, 05, 10 (les versions longues restent
    #    disponibles : à publier à la place des deux courtes, jamais avec) ; snap = coupes dans le creux sonore le plus proche
    1: dict(cold=(37.34, 40.95), snap=True,
            keep=[(0.0, 6.30), (17.50, 20.50), (21.20, 23.60), (33.05, 41.40), (41.90, 43.20), (43.90, 45.50)],
            hook=("Is rap beef planned?", "It's not always what you think"),
            names=[("drama", None), ("david", "when somebody")],
            zooms=["wouldn't disagree", "each other"], pops=[], explain=ex01,
            tones={"beef": "red", "intentional": "red", "sales": "red", "time": "red"}),
    6: dict(cold=None, snap=True, tail=1.1,
            keep=[(0.0, 11.35), (14.60, 20.74), (23.22, 24.50)],
            hook=("Best mixtape of all time?", "The picks might surprise you"),
            names=[("david", None, .9), ("drama", "of mine or")],
            zooms=["both"], pops=[], explain=ex06, fix={"to": "2"},
            tones={"trap": "red", "die": "red", "dedication": "red", "cent": "red", "gone": "red"}),
    9: dict(cold=(42.22, 45.50), snap=True,
            keep=[(13.64, 17.98), (37.38, 41.30), (42.22, 45.50), (52.80, 58.96)],
            hook=("Is everything a star does about money?", "Or is he just having fun?"), hook_fs=52,
            names=[("drama", None), ("david", "but like")],
            zooms=["internet shows"], pops=[("is that money", "IS IT MONEY?", "R", 100), ("having fun", "HAVING FUN", "R", 100)],
            explain=ex09,
            tones={"brand": "red", "money": "red", "fun": "red"}),
    "03a": dict(cold=(23.95, 25.95), snap=True,
                keep=[(0.0, 6.62), (7.16, 11.45), (14.00, 17.18), (17.85, 25.95), (28.00, 34.65)],
                hook=("Streams can be bought?", "Wait... how?"),
                names=[("drama", None), ("david", "i heard you're able")],
                zooms=["definitely pump", "fake streams"], pops=[("numbers lie", "NUMBERS LIE", "R", 110)], explain=ex03a, fix={"eight": "AGE"},
                tones={"fake": "red", "farms": "red", "pay": "red", "labels": "red"}),
    "03b": dict(cold=(44.10, 46.95), snap=True,
                keep=[(35.60, 37.05), (38.65, 42.35), (44.10, 48.85), (50.15, 55.40)],
                hook=("How much does it cost to fake streams?", "Wait... that's the math?"), hook_fs=52,
                names=[("drama", None), ("david", "how much")],
                zooms=["how much"], pops=[("a lot of money", "A LOT OF MONEY", "R", 90)], explain=ex03b,
                tones={"million": "red", "millions": "red", "thousands": "red", "profiting": "red"}),
    "05a": dict(cold=None, snap=True,
                keep=[(0.0, 7.05), (7.55, 8.25), (10.15, 12.05), (12.35, 17.75), (22.35, 23.85), (30.05, 36.65), (41.15, 43.25)],
                hook=("His studio got raided over mixtapes", "Wait... mixtapes?"),
                names=[("drama", None)],
                zooms=["m16s", "bootlegging", "guns drawn", "mixtape"], pops=[], explain=ex05a,
                fix={"raconteering": "RACKETEERING"}, tones={"rico": "red", "mixtapes": "red", "mixtape": "red"}),
    "05b": dict(cold=(51.24, 54.45), snap=True, tail=.45,
                keep=[(43.30, 54.45), (54.54, 56.95), (58.90, 60.55), (61.40, 63.10), (64.00, 74.08)],
                hook=("They found no guns. No drugs.", "But he was on the news that night"), hook_fs=54,
                names=[("drama", None)],
                zooms=["scot-free", "confiscated"], pops=[], explain=ex05b,
                tones={"guns": "red", "drugs": "red", "nothing": "red", "monday": "red", "handcuffs": "red"}),
    "10a": dict(cold=None, snap=True,
                keep=[(0.0, 14.45), (15.45, 23.05), (25.30, 28.35)],
                hook=("Why can one feature cost $250,000?", "Two things set the price"), hook_fs=54,
                names=[("david", None), ("drama", "yeah i mean")],
                zooms=["features"], pops=[], explain=ex10a,
                tones={"$250,000": "red", "success": "red", "value": "red"}),
    "10b": dict(cold=(53.10, 54.98), snap=True,
                keep=[(29.05, 32.00), (32.20, 34.20), (37.00, 37.60), (38.40, 39.60), (40.10, 42.50), (49.25, 50.96), (51.22, 61.25)],
                hook=("The biggest names could charge anything", "So why do they say yes?"), hook_fs=52,
                names=[("drama", None)],
                zooms=["interesting"], pops=[("most amount", "MOST AMOUNT OF MONEY", "R", 76), ("because they want", "THEY WANT TO", "R", 96)],
                explain=ex10b,
                tones={"limitless": "red", "want": "red", "charge": "red"}),
}


# Variantes d'accroche des 4 clips les mieux classés : même montage, autre ouverture à froid et autre accroche.
# En réserve : une variante ne remplace l'originale qu'après 48 h de rétention faible, jamais publiée en plus.
VARIANTS = {
    "08v2": (8, dict(cold=(6.00, 10.80), hook=("Everyone takes a cut", "Guess what the artist keeps"),
                    names=[("david", None), ("drama", "all of the")])),
    "03bv2": ("03b", dict(cold=(38.60, 42.35), hook=("Faking streams isn't cheap", "Here's what it really costs"), hook_fs=None)),
    "10av2": ("10a", dict(cold=(3.20, 8.00), hook=("$250,000 for one feature", "Who decides that price?"), hook_fs=None)),
    "05bv2": ("05b", dict(cold=(71.70, 73.75), hook=("Handcuffs on the evening news", "All over mixtapes"), hook_fs=None)),
}
for _key, (_base, _changes) in VARIANTS.items():
    CLIPS[_key] = {k: v for k, v in {**CLIPS[_base], **_changes}.items() if v is not None}

# ---------------------------------------------------------------------------------------------- coupes et son
def silences(video: Path) -> list:
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af",
                          f"silencedetect=noise={SILENCE_DB}dB:d={GAP_S}", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    starts = [float(x.split("silence_start: ")[1].split()[0]) for x in log.splitlines() if "silence_start" in x]
    ends = [float(x.split("silence_end: ")[1].split()[0]) for x in log.splitlines() if "silence_end" in x]
    return list(zip(starts, ends))


def duration(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def keep_segments(video: Path) -> list:
    """Passages parlés : tout le clip sauf les silences de plus de GAP_S (PAD s gardées de chaque côté)."""
    total, cur, segs = duration(video), 0.0, []
    for s0, s1 in silences(video):
        if s1 - s0 <= GAP_S + 2 * PAD:
            continue
        if s0 + PAD > cur:
            segs.append((cur, s0 + PAD))
        cur = s1 - PAD
    if total > cur:
        segs.append((cur, total))
    return segs


def frame(t: float) -> float:
    return round(round(t * FPS) / FPS, 4)


_ENERGY = {}


def energy(video: Path):
    """Niveau sonore (dB) par pas de 10 ms : sert à poser une coupe dans le creux le plus proche."""
    if video not in _ENERGY:
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(video), "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
                             capture_output=True).stdout
        a = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768
        frames = a[: len(a) // 160 * 160].reshape(-1, 160)
        _ENERGY[video] = 20 * np.log10(np.sqrt((frames ** 2).mean(axis=1)) + 1e-9)
    return _ENERGY[video]


_CUTS = {}


def scene_cuts(video: Path) -> list:
    """Instants (source) des changements de plan du multicam : une étiquette de nom ne doit pas les enjamber."""
    if video not in _CUTS:
        log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-vf", "select='gt(scene,0.25)',showinfo",
                              "-an", "-f", "null", "-"], capture_output=True, text=True, errors="replace").stderr
        _CUTS[video] = [float(x.split("pts_time:")[1].split()[0]) for x in log.splitlines() if "pts_time:" in x]
    return _CUTS[video]


def source_time(t: float, segs: list):
    """Instant de la source qui joue à l'instant monté t (None dans la fin figée)."""
    m = 0.0
    for a, b in segs:
        if t < m + (b - a):
            return a + (t - m)
        m += b - a
    return None


def montage_cuts(src: Path, segs: list) -> list:
    """Changements de plan de la source, en temps monté (une coupe du montage qui change de plan compte aussi)."""
    out, m = [], 0.0
    for a, b in segs:
        out += [round(m + c - a, 2) for c in scene_cuts(src) if a + .05 < c < b - .05]
        m += b - a
        out.append(round(m, 2))
    return sorted(set(out))


def fit_name_tag(src: Path, segs: list, t: float, length: float, dur: float) -> tuple:
    """(début, fin) d'une étiquette de nom demandée à t pour `length` s : elle s'arrête au premier changement de plan, sauf s'il la
    réduirait à moins de 1,2 s."""
    end = min(t + length, dur)
    for c in montage_cuts(src, segs):
        if t + 1.2 <= c < end:
            return t, round(c - .05, 2)
    return t, end


def quiet_point(video: Path, t: float, radius: float = .08) -> float:
    """Instant le plus silencieux à moins de `radius` s de t (une coupe au milieu d'une phrase ne coupe pas une syllabe)."""
    env = energy(video)
    lo, hi = max(int((t - radius) * 100), 0), min(int((t + radius) * 100) + 1, len(env))
    if hi <= lo or env[lo:hi].min() > QUIET_DB:
        return t                                         # pas de vrai creux (parole liée, consonne douce) : la coupe ne bouge pas
    return (lo + int(np.argmin(env[lo:hi]))) / 100 + .005


def segments(n) -> tuple:
    """(ouverture à froid, corps) : passages de la source dans l'ordre du montage, silences retirés, bornes sur une image ;
    avec snap=True, chaque borne intérieure à la parole est ramenée au creux sonore le plus proche."""
    spec, src = CLIPS[n], SOURCE / f"opb_{source_no(n):02d}.mp4"
    spoken = keep_segments(src)

    def within(ranges: list) -> list:
        out = []
        for a, b in ranges:
            for s0, s1 in spoken:
                lo, hi = frame(max(a, s0)), frame(min(b, s1))
                if spec.get("snap"):
                    lo = frame(quiet_point(src, lo)) if lo > .05 else lo
                    hi = frame(quiet_point(src, hi)) if hi < s1 - .05 else hi
                if hi - lo >= .12:
                    out.append((lo, hi))
        return out
    cold_ranges = spec.get("cold")
    if cold_ranges and not isinstance(cold_ranges[0], (tuple, list)):
        cold_ranges = [cold_ranges]                      # une seule plage (début, fin) ou une liste de plages
    cold = within(cold_ranges) if cold_ranges else []
    return cold, within(spec.get("keep") or [(0.0, duration(src))])


def montage_spans(segs: list, t0: float, t1: float) -> list:
    """Toutes les places d'un passage de la source dans le montage (une phrase reprise en ouverture y est deux fois)."""
    out, m = [], 0.0
    for a, b in segs:
        mid = (t0 + t1) / 2
        if a <= mid <= b:
            out.append((round(m + max(t0, a) - a, 3), round(m + min(t1, b) - a, 3)))
        m += b - a
    return out


def montage_words(raw_words: list, segs: list) -> list:
    """Mots en temps monté, dans l'ordre des passages ; « $250 » + « ,000 » recollés (Whisper coupe les nombres).
    Un mot appartient au passage où il commence (Whisper étire la fin d'un mot jusqu'au mot suivant, par-dessus un silence retiré),
    ou au passage qui s'ouvre sur lui quand il commence dans un creux coupé."""
    out, m = [], 0.0
    for a, b in segs:
        for w in raw_words:
            starts_here = a <= w["start"] < b
            cut_front = w["start"] < a and not any(x <= w["start"] < y for x, y in segs)
            overlap = min(w["end"], b) - max(w["start"], a)
            if w["text"].lower().strip(",.?!") in FILLERS or not (starts_here or cut_front):
                continue
            if overlap >= min(.15, .5 * (w["end"] - w["start"])):
                s, e = round(m + max(w["start"], a) - a, 3), round(m + min(w["end"], b) - a, 3)
                if out and w["text"][:1] in ",.-" and len(w["text"]) > 1 and s - out[-1]["end"] < .3:
                    out[-1] = {**out[-1], "text": out[-1]["text"] + w["text"], "end": e}
                else:
                    out.append({"text": w["text"], "start": s, "end": max(e, s + .12)})
        m += b - a
    return out


def profane(text: str) -> bool:
    return text.lower().strip(",.?!") in CENSORED


def cut_video(src: Path, segs: list, bleeps: list, out: Path, tail: float = 0.0) -> None:
    """Passages bout à bout dans l'ordre donné (une ouverture à froid peut précéder le début), gros mots bipés avant découpe ;
    `tail` = secondes de dernière image figée en fin de clip (le dernier élément d'un schéma reste lisible)."""
    gate = "+".join(f"between(t,{a},{b})" for a, b in bleeps) or "0"
    n = len(segs)
    graph = [f"[0:a]volume=0:enable='{gate}'[m]",
             f"aevalsrc='{BLEEP_GAIN}*sin(2*PI*{BLEEP_HZ}*t)*({gate})':s=48000:d={duration(src)},aformat=channel_layouts=stereo[b]",
             f"[m][b]amix=inputs=2:normalize=0:duration=first,asplit={n}" + "".join(f"[a{i}]" for i in range(n)),
             f"[0:v]split={n}" + "".join(f"[v{i}]" for i in range(n))]
    for i, (a, b) in enumerate(segs):
        fade = f"afade=t=in:st=0:d={FADE_S},afade=t=out:st={max(b - a - FADE_S, 0):.4f}:d={FADE_S}"   # pas de claquement aux coupes
        graph += [f"[v{i}]trim=start={a}:end={b},setpts=PTS-STARTPTS[w{i}]",
                  f"[a{i}]atrim=start={a}:end={b},asetpts=PTS-STARTPTS,{fade}[x{i}]"]
    graph.append("".join(f"[w{i}][x{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[v][a]")
    maps = ("[v]", "[a]")
    if tail:
        graph += [f"[v]tpad=stop_mode=clone:stop_duration={tail}[vt]", f"[a]apad=pad_dur={tail}[at]"]
        maps = ("[vt]", "[at]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-filter_complex", ";".join(graph), "-map", maps[0], "-map", maps[1],
                    "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", str(FPS),
                    "-c:a", "aac", "-b:a", "256k", str(out)], check=True)


# ---------------------------------------------------------------------------------------------- fenêtres des cartes
HOLD, MAX_STRETCH, MIN_PLAIN = 1.0, 1.7, 1.2
GX_LEAD = CARD_T + .25        # le schéma commence à s'effacer GX_LEAD s avant la fin de sa fenêtre (avant que la carte ne se rouvre)


def fit_panels(panels: list, dur: float, name: str) -> list:
    """Chaque schéma a des éléments qui apparaissent à des instants précis (--d, --m, et --h des points) : la fenêtre est prolongée
    pour que le dernier reste visible HOLD s avant que le schéma ne s'efface. Une prolongation de plus de MAX_STRETCH s ou un
    passage en plein écran de moins de MIN_PLAIN s entre deux cartes est signalé (il faut alors revoir les phrases d'ancrage)."""
    out = []
    for i, (a, b, html) in enumerate(panels):
        events = [float(x) for x in re.findall(r"--(?:d|m):([0-9.]+)s", html)]
        events += [float(x) for x in re.findall(r'class="dot[^"]*" style="[^"]*--h:([0-9.]+)s', html)]
        marked = re.search(r'data-hold="([0-9.]+)"', html)
        need = a + max(events, default=0.0) + (float(marked.group(1)) if marked else HOLD) + GX_LEAD
        end = min(max(b, need), dur - .05)
        if end - b > MAX_STRETCH:
            print(f"  ! {name} schéma {i + 1} : fenêtre prolongée de {end - b:.1f} s (à revoir)")
        elif end > b + .05:
            print(f"  {name} schéma {i + 1} : fenêtre prolongée de {end - b:.2f} s (dernier élément visible {HOLD:.0f} s)")
        out.append((a, end, html))
    for (a0, b0, _h0), (a1, _b1, _h1) in zip(out, out[1:]):
        if a1 - b0 < MIN_PLAIN:
            print(f"  ! {name} : seulement {a1 - b0:.1f} s en plein écran entre deux cartes")
    return out


# ---------------------------------------------------------------------------------------------- caméra et carte
def ease(x: float) -> float:
    """Accélération puis décélération (cubique) : les transitions démarrent et s'arrêtent sans à-coup."""
    return 4 * x ** 3 if x < .5 else 1 - (-2 * x + 2) ** 3 / 2


def mix_at(t: float, windows: list) -> float:
    for a, b in windows:
        if a <= t <= b:
            return ease(min(1.0, (t - a) / CARD_T, (b - t) / CARD_T))
    return 0.0


def zoom_points(t0: float) -> list:
    rise = [(t0 - ZOOM_IN + ZOOM_IN * k / 6, 1 + (ZOOM - 1) * ease(k / 6)) for k in range(7)]
    fall = [(t0 + ZOOM_HOLD + ZOOM_OUT * k / 6, ZOOM - (ZOOM - 1) * ease(k / 6)) for k in range(7)]
    return rise + fall


def zoom_at(t: float, zooms: list) -> float:
    for z in zooms:
        pts = zoom_points(z)
        for (p0, z0), (p1, z1) in zip(pts, pts[1:]):
            if p0 <= t <= p1:
                return z0 + (z1 - z0) * (t - p0) / max(p1 - p0, 1e-3)
    return 1.0


def bump_at(t: float, cut: float) -> float:
    if cut and cut <= t <= cut + CUT_S:
        return 1 + (CUT_BUMP - 1) * (1 - ease((t - cut) / CUT_S))
    return 1.0


def card_camera(dur: float, zooms: list, windows: list, cut: float) -> tuple:
    """Poussée lente, zooms doux, réduction en carte et petit élan après l'ouverture à froid ; CSS de la fenêtre arrondie."""
    times = {0.0, dur}
    for z in zooms:
        times |= {p for p, _z in zoom_points(z)}
    for a, b in windows:
        times |= {a - .001, b + .001} | {a + CARD_T * k / STEPS for k in range(STEPS + 1)} | {b - CARD_T * k / STEPS for k in range(STEPS + 1)}
    if cut:
        times |= {cut - .001} | {cut + CUT_S * k / 8 for k in range(9)}
    scale, ty, stops = [], [], []
    for t in sorted({round(t, 3) for t in times if 0 <= t <= dur}):
        m = mix_at(t, windows)
        full = (1 + .03 * t / dur) * zoom_at(t, zooms) * bump_at(t, cut)
        scale.append((t, round(full + (CARD_S - full) * m, 4)))
        ty.append((t, round(CARD_TY * m, 1)))
        top, right, bottom, left = (v * m for v in CARD_INSET)
        stops.append(f"{t / dur * 100:.4f}% {{ clip-path: inset({top:.1f}px {right:.1f}px {bottom:.1f}px {left:.1f}px "
                     f"round {CARD_R * m:.1f}px); }}")
    blur = [(round(cut - .1, 3), 0), (round(cut, 3), CUT_BLUR), (round(cut + CUT_S, 3), 0)] if cut else []
    css = f"#win-A {{ animation: win-A {dur}s linear both; }}\n@keyframes win-A {{ {' '.join(stops)} }}\n"
    return S.Camera(origin=(540, FACE_Y), left=0, width=1080, scale=scale, ty=ty, blur=blur), css


def pop_x(text: str, kind: str, fs: int) -> int:
    width = len(text) * fs * (.5 if kind == "R" else .72 * .64)
    return max(40, round((1080 - width) / 2))


# ---------------------------------------------------------------------------------------------- montage
def build(n) -> None:
    spec = CLIPS[n]
    name = f"opb_{clip_id(n)}"
    source = f"opb_{source_no(n):02d}"
    src = SOURCE / f"{source}.mp4"
    raw_words = json.loads((SOURCE / f"{source}_words.json").read_text(encoding="utf-8"))
    cold, main = segments(n)
    segs = cold + main
    tail = spec.get("tail", 0.0)
    dur, cold_dur = round(sum(b - a for a, b in segs) + tail, 3), round(sum(b - a for a, b in cold), 3)
    bleeps = [(round(w["start"] - .03, 3), round(w["end"] + .03, 3)) for w in raw_words if profane(w["text"])]
    cut = S.ROOT / "assets" / "video" / f"{name}_source.mp4"
    cut.parent.mkdir(parents=True, exist_ok=True)
    cut_video(src, segs, bleeps, cut, tail)
    S.prepare_project(name)
    (S.OUT / "assets" / "video" / cut.name).write_bytes(cut.read_bytes())
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(cut), "-vn", "-ac", "2", "-ar", "48000",
                    str(S.OUT / "assets" / "sfx" / "voice.wav")], check=True)
    ws = montage_words(raw_words, segs)
    hook_end = max(HOOK_MIN_S, cold_dur + .4)

    def at(phrase: str, after: float = None) -> float:
        return F.find(ws, phrase, cold_dur - .05 if after is None else after)
    at.hook_end = hook_end
    panels = fit_panels(spec["explain"](at), dur, name)
    windows = [(a, b) for a, b, _h in panels]

    def clear_of_cards(t0: float, t1: float) -> bool:
        return all(t1 < a or t0 > b for a, b in windows)
    zooms, cursor = [], cold_dur
    for word in spec["zooms"]:
        t = F.find(ws, word, cursor)
        cursor = t + .01
        if (not zooms or t - zooms[-1] >= MIN_ZOOM_GAP) and clear_of_cards(t - ZOOM_IN, t + ZOOM_HOLD + ZOOM_OUT) \
                and not cold_dur <= t - ZOOM_IN <= cold_dur + CUT_S:
            zooms.append(t)
    canvas = [house_style.hook(*spec["hook"], 0, hook_end, y=HOOK_TOP, fa=spec.get("hook_fs", 62), fb=36)]
    sfx = [(SFX_HOOK[0], round(cold_dur - .1, 3), SFX_HOOK[1])] if SFX_ON and cold_dur else []
    for who, phrase, *length in spec["names"]:
        start, end = fit_name_tag(src, segs, .25 if phrase is None else at(phrase), length[0] if length else NAME_S, dur)
        canvas.append(G.name_tag(f"nt_{who}", start, end, *NAMES[who]))
    cursor = cold_dur
    for i, (phrase, text, kind, fs) in enumerate(spec["pops"]):
        t = max(F.find(ws, phrase, cursor), hook_end)
        cursor = t
        if clear_of_cards(t - .2, t + 1.8):
            canvas.append(K.kt(f"pop{i}", t - .05, min(t + 1.8, dur), [(text, kind, pop_x(text, kind, fs), POP_TOP, fs, t)],
                               scramble=(0,)))
            if SFX_ON:
                sfx.append((SFX_POP[0], t, SFX_POP[1]))
    for i, (a, b, html) in enumerate(panels):
        canvas.append(G.panel(f"gx{i}", a, b, html, lead=GX_LEAD))
        if SFX_ON:
            sfx.append((SFX_HOOK[0], round(max(a - .05, 0), 3), SFX_HOOK[1]))
    canvas.append(G.end_card("endc", round(dur - END_S, 3), dur, "Other People's Business · EP 5 · <em>Out now</em>"))
    canvas.append(G.sign("sign", 0, dur))
    sfx.sort(key=lambda e: e[1])
    caps = S.captions(ws, dur, [], spec["tones"], {**CENSORED, **spec.get("fix", {})}, top=CAPTION_TOP)
    video = (f'<video id="v0" class="clip" src="assets/video/{cut.name}" muted playsinline data-start="0" '
             f'data-duration="{dur:.3f}" data-media-start="0" data-track-index="0" data-volume="0" style="left:0"></video>')
    voice = (f'<audio id="voice0" src="assets/sfx/voice.wav" data-start="0" data-duration="{dur:.3f}" data-media-start="0" '
             f'data-track-index="3" data-volume="1" data-audio-group="master"></audio>')
    cam, card_css = card_camera(dur, zooms, windows, cold_dur)
    css = (pro.PRO_CSS + f"\n:root {{ --dur-all: {dur}s; }}\n" + house_style.HOUSE_CSS + house_style.topbar_css(BAR)
           + K.MOTION_CSS + G.GX_CSS + G.GX_PREMIUM_CSS + OPB_CSS + card_css)
    html = S.page(name.replace("_", "-"), name, dur, {"A": [video]}, {"A": cam}, [], caps + "\n" + "\n".join(canvas),
                  voice + "\n" + S.sfx_tags(sfx), f"<span>{BAR}</span>", css, windows=True)
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"{name}/index.html écrit, {duration(src):.1f} s → {dur:.1f} s (ouverture {cold_dur:.1f} s), {len(bleeps)} bips, "
          f"{len(zooms)} zooms, {len(panels)} schémas, {len(sfx)} sons")


def dry_run(n) -> None:
    """Texte monté (avec ses instants), fenêtres des schémas et durée, sans rien écrire : à lire avant de rendre un clip."""
    spec = CLIPS[n]
    raw_words = json.loads((SOURCE / f"opb_{source_no(n):02d}_words.json").read_text(encoding="utf-8"))
    cold, main = segments(n)
    segs = cold + main
    tail = spec.get("tail", 0.0)
    dur, cold_dur = round(sum(b - a for a, b in segs) + tail, 3), round(sum(b - a for a, b in cold), 3)
    ws = montage_words(raw_words, segs)
    print(f"== opb_{clip_id(n)} : {dur:.1f} s (ouverture {cold_dur:.1f} s, fin figée {tail:.1f} s)")
    line = []
    for w in ws + [{"text": "", "start": 1e9, "end": 1e9}]:
        if line and w["start"] - line[-1]["end"] > .3:
            print(f"  [{line[0]['start']:5.1f}] " + " ".join(x["text"] for x in line))
            line = []
        line.append(w)

    def at(phrase: str, after: float = None) -> float:
        return F.find(ws, phrase, cold_dur - .05 if after is None else after)
    at.hook_end = max(HOOK_MIN_S, cold_dur + .4)
    panels = fit_panels(spec["explain"](at), dur, f"opb_{clip_id(n)}")
    for i, (a, b, _h) in enumerate(panels):
        print(f"  schéma {i + 1} : {a:.1f} → {b:.1f} s ({b - a:.1f} s)")
    src = SOURCE / f"opb_{source_no(n):02d}.mp4"
    tags = [(who, *fit_name_tag(src, segs, .25 if phrase is None else at(phrase), length[0] if length else NAME_S, dur))
            for who, phrase, *length in spec["names"]]
    print("  étiquettes : " + ", ".join(f"{who} {a:.1f}-{b:.1f}" for who, a, b in tags))
    print("  changements de plan (temps monté) : " + ", ".join(f"{c:.1f}" for c in montage_cuts(src, segs)))
    print(f"  accroche jusqu'à {at.hook_end:.1f} s ; sections : " + ", ".join(f"{a:.1f}-{b:.1f}" for a, b in segs))


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--dry"]
    for key in (list(CLIPS) if args == ["all"] else [key_of(a) for a in args]):
        (dry_run if "--dry" in sys.argv else build)(key)
