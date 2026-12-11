"""Montage des clips de la campagne « Let Him Mansplain » (ClipLaunch), adapté de build_opb.py.

Sources : épisodes 16:9 recadrés en vertical par tools/reframe_lhm.py (assets/source/lhm_NN.mp4, minutage d'origine).
Méthode reprise d'OPB (en-tête d'origine) :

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
Usage : python tools/build_lhm.py 01a   (ou all ; --dry pour relire le texte monté sans rendre)"""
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
import sfx_lhm  # noqa: E402
import beats_lhm as BT  # noqa: E402
import camera_lhm as CAM  # noqa: E402

SOURCE = S.ROOT / "assets" / "source"
FPS = 24000 / 1001            # cadence des épisodes : coupes posées sur une image entière, le son ne dérive pas
GAP_S, PAD, SILENCE_DB = 0.45, 0.16, -42   # plus prudent qu'OPB : les fins de phrase douces de l'émission étaient mangées
FAH_ROOM = .9                 # pause gardée après une phrase « shock » : la place du « faah » (sfx_lhm.FAH_CLEAR_S + marges)
BAR = "Let Him Mansplain"
# Visages au milieu de l'image (y ≈ 450-1150), micro et mains en bas : textes en haut, sous-titres sur la poitrine.
BAR_TOP, HOOK_TOP, POP_TOP, CAPTION_TOP, FACE_Y = 120, 900, 900, 1200, 520
HOOK_MIN_S = 2.8
BLEEP_HZ, BLEEP_GAIN = 1000, .12
FADE_S = .012                 # fondue de 12 ms de chaque côté d'une coupe (les coupes au milieu d'une phrase ne claquent pas)
CENSORED = {"shit": "SH*T", "fucking": "F***ING", "fuck": "F***"}
FILLERS = {"um", "uh", "umm", "uhh", "hmm"}     # hésitations : gardées dans le son, absentes des légendes
SFX_ON = True                 # bruitages très discrets ; pas de musique, le son d'origine reste seul
SFX_HOOK, SFX_POP = ("ov_air_swoosh", -40), ("ov_pop_drip", -38)
ACCENT, WHITE, GREY = "#FF8FB4", "#F2F2F2", "#BDBDBD"      # rose du logo LHM
NAMES = {"lily": ("Lily Kate", "Host · Let Him Mansplain"), "james": ("James", "23 · Dallas, Texas")}
NAME_S, END_S = 2.6, 2.4
# carte vidéo pendant une explication : échelle, haut, arrondi, durée de chaque transition
CARD_S, CARD_TOP, CARD_R, CARD_T = .55, 690, 36, .6
CARD_TY = CARD_TOP - FACE_Y * (1 - CARD_S)
CARD_INSET = (CARD_TOP, 540 * (1 - CARD_S), 1920 - CARD_TOP - 1920 * CARD_S, 540 * (1 - CARD_S))
# zoom doux sur un mot fort (montée, tenue, retour) ; flou de mouvement à la sortie de l'ouverture à froid
# Psychologie du zoom (2 nov., recherche web + skills smart-clipping-motion-design / hyperframes-keyframes) : chaque mouvement a un
# sens et un rythme.
#   - coupe d'hésitation ou de silence : saut sec (JUMP_ZOOM) qui alterne, il cache la coupe et ne « dit » rien ;
#   - mot fort (la vérité qui claque, la chute) : attaque très rapide (ZOOM_IN) puis retour lent (ZOOM_OUT) = choc puis détente ;
#     jamais dans la seconde d'une coupe (deux mouvements empilés), au plus un toutes les MIN_ZOOM_GAP s ;
#   - fin du clip : poussée lente (PUSH_S, PUSH_TO) vers la phrase finale = intimité et tension qui montent ;
#   - jamais pendant l'accroche (HOOK_MIN_S), plafond MAX_SCALE pour ne pas pixelliser.
ZOOM, ZOOM_IN, ZOOM_HOLD, ZOOM_OUT = 1.10, .14, .5, .6
MIN_ZOOM_GAP, ZOOM_CLEAR = 2.4, .8
PUSH_S, PUSH_TO, MAX_SCALE = 6.0, 1.05, 1.22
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
    """« lhm_01a » ou « 01a » → clé de CLIPS."""
    return arg.removeprefix("lhm_")

# Typographie « marque LHM » (choix de l'utilisateur, 2 nov.) : comme les clips officiels de la page, serif italique grasse en
# minuscules, 1 à 2 mots à la fois ; mot fort en rose du logo ; accroche dans la même serif, deuxième ligne en pastille rose.
CAP_FONT, PILL = '"Serif"', "#F2508B"   # « Serif » = Georgia gras italique (assets/fonts, déclarée dans shorts.py)
# graphisme de chiffres de la version 2 : police, couleurs et ombre des sous-titres, juste au-dessus d'eux (y 1030, après
# l'accroche : la zone des cartouches de nom en y 1440 reste libre), apparition des mots
V2_TAIL = 1.4             # version 2 : dernière image tenue 1,4 s, la carte de fin arrive après la dernière phrase
LHM_V2_CSS = f"""
.lhm-duo {{ position: absolute; left: 0; right: 0; top: 1030px; display: flex; justify-content: center; gap: 80px; }}
.lhm-duo .n {{ font: italic 700 84px/1 "Serif"; color: #fff; letter-spacing: -.01em; opacity: 0;
  text-shadow: 0 3px 0 rgba(0,0,0,.55), 0 0 6px rgba(0,0,0,.7), 0 0 22px rgba(0,0,0,.85), 0 10px 40px rgba(0,0,0,.6);
  animation: lhm-word .25s ease-out var(--d) both; }}
.lhm-duo .n.acc {{ color: {ACCENT}; }}
"""

LHM_CSS = f"""
.nt {{ top: 1440px; }}
.cap .w.red b, .cap .w.green b, .cap .w.gold b {{ color: {ACCENT}; animation-name: lhm-word; }}
@keyframes lhm-word {{ from {{ opacity: 0; transform: translateY(8px) scale(.96); }} to {{ opacity: 1; transform: none; }} }}
.cap .w {{ margin: 0 10px; }}
.cap .w b {{ font: italic 700 96px/1.05 {CAP_FONT}; letter-spacing: -.01em; text-transform: none; -webkit-text-stroke: 0;
  opacity: 1; color: #fff; animation: lhm-word .18s ease-out var(--a) both;
  text-shadow: 0 3px 0 rgba(0,0,0,.55), 0 0 6px rgba(0,0,0,.7), 0 0 22px rgba(0,0,0,.85), 0 10px 40px rgba(0,0,0,.6); }}
.hook .a {{ font: italic 700 74px/1.04 {CAP_FONT}; text-transform: none; letter-spacing: -.01em;
  text-shadow: 0 4px 0 rgba(0,0,0,.3), 0 12px 36px rgba(0,0,0,.75); }}
.hook .b {{ display: inline-block; margin-top: 18px; padding: 8px 26px; border-radius: 999px; background: {PILL};
  font: 900 30px/1.2 "Black"; color: #fff; letter-spacing: .06em; text-transform: uppercase; text-shadow: none; }}
.kt.R {{ font: italic 700 var(--fs)/.95 {CAP_FONT}; text-transform: lowercase; letter-spacing: -.01em; color: {ACCENT};
  text-shadow: 0 6px 30px rgba(0,0,0,.7); }}
.endc span em {{ color: {ACCENT}; font-style: normal; }}
"""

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


# ---------------------------------------------------------------------------------------------- clips
# Plages en secondes de l'épisode (assets/source/lhm_NN.mp4, même minutage que l'original 16:9) ; coupes dans le creux sonore
# le plus proche ; plan, raisons et moments écartés : CLIP_PLAN_LHM.md.
def no_panels(at):
    return []


CLIPS = {
    "01a": dict(cold=(1643.95, 1646.60), keep=[(1640.95, 1675.0)],
                hook=("Solution or just listen?", "Decide right now"),
                names=[("james", None), ("lily", "bingo")],
                zooms=["hold on", "solution", "better"], pops=[("be better", "BE BETTER", "R", 120)],
                tones={"solution": "red", "listen": "red", "better.": "red", "decide": "red"}),
    "01b": dict(cold=(2389.05, 2391.80), keep=[(2362.40, 2391.80)],
                hook=("Write down the man you want", "Then flip the page"),
                names=[("lily", None)],
                zooms=["flip", "never look", "be"], pops=[("flip it over", "FLIP IT OVER", "R", 110)],
                tones={"man": "red", "woman": "red", "flip": "red", "choose": "red"}),
    "01c": dict(cold=(2730.45, 2734.40), keep=[(2719.10, 2752.60)],
                hook=("The gas station test", "What small things reveal"),
                names=[("james", None), ("lily", "it's almost instinctual")],
                zooms=["alpha", "without you asking", "small things"], pops=[],
                tones={"gas": "red", "station": "red", "asking,": "red", "small": "red", "tell": "red"}),
    "01d": dict(cold=None, keep=[(0.0, 28.55), (28.65, 58.30)],
                hook=("Why are so many women single?", "His answer: a lack of respect"),
                names=[("lily", None), ("james", "i would say in")],
                zooms=["blatant", "ghost", "immediately"], pops=[("lack of respect", "LACK OF RESPECT", "R", 96)],
                tones={"respect.": "red", "ghost": "red", "ghosting": "red", "immediately": "red"}),
    "01e": dict(cold=(1004.85, 1007.55), keep=[(996.90, 1041.50)],
                hook=("\"You'll never find a woman like me\"", "Copy and paste"), hook_fs=52,
                names=[("lily", None)],
                zooms=["unique", "copy", "deserve"], pops=[("copy and paste", "COPY &amp; PASTE", "R", 110)],
                tones={"unique": "red", "copy": "red", "paste": "red", "deserve": "red"}),
    "01f": dict(cold=(184.70, 187.80), keep=[(180.00, 205.60), (213.30, 241.30)],
                hook=("The top 5% vs the other 95%", "Lily Kate's theory"),
                names=[("lily", None), ("james", "it's very true")],
                zooms=["subhuman", "world war z", "very well"], pops=[("top five percent", "TOP 5%", "R", 130)],
                tones={"five": "red", "percent": "red", "95": "red", "subhuman": "red", "5%.": "red"}),
    # Version 2 du montage (prototype de l'audit du 2 nov., AUDIT_QUALITE_LHM.md) : coupes posées dans les silences au mot près,
    # ouverture à froid qui ne revient que 40 s plus tard, accroche faite de paroles prononcées, digression du restaurant
    # raccourcie (moins de plan large), caméra et sons pilotés par les moments (beats), un graphisme sur les chiffres dits.
    "01f2": dict(v2=True, snap=False, cold=(220.17, 222.44),
                 keep=[(180.45, 187.96), (192.70, 193.30), (194.50, 199.10), (214.00, 242.10)],
                 skip_words=[192.78],                     # « know » : Whisper le place 0,4 s trop tôt, il n'est pas dans le son
                 hook=("The top 5% of men", "The other 95%"),
                 names=[("lily", None), ("james", None)], zooms=[], pops=[],
                 beats=[("subhuman", "statement", 3), ("no regard", "statement", 1), ("one man at the top", "payoff", 2),
                        ("giga chad", "humor", 1), ("truly what she wants", "emotion", 2), ("that top", "payoff", 3)],
                 duo=[("top 5%", "top five percent", True), ("bottom 95%", "bottom 95", False)], duo_until="women",
                 tones={"five": "red", "percent": "red", "95": "red", "subhuman": "red", "5%.": "red"}),
    # Prototype 2 (3 nov.) : version 2 de 01e et premier « faah ». Pas d'ouverture à froid (elle revenait 7,4 s plus tard) :
    # le clip part de « every woman thinks she is so unbelievably unique » ; l'accroche annonce la pique, dite à 15 s, suivie
    # d'une vraie pause de 0,82 s sur la réaction de James ; fin avant « But ».
    "01e2": dict(v2=True, snap=False, keep=[(997.62, 1041.55)],
                 hook=("\"I'll find exactly you\"", "Copy and paste"), hook_fs=52,
                 names=[("lily", None)], zooms=[], pops=[],
                 beats=[("unbelievably unique", "statement", 2), ("never going to find another woman", "humor", 1),
                        ("copy and paste", "shock", 3), ("plastic model", "statement", 2),
                        ("i deserve a guy like that", "payoff", 3)],
                 tones={"unique": "red", "copy": "red", "paste": "red", "deserve": "red"}),
    # Déploiement de la version 2 (3 nov., après validation des prototypes 01f2 et 01e2) : une clé « <id>2 » par clip, la
    # version 1 reste reproductible. Règles : coupes dans de vrais creux (snap="gap"), ouverture à froid seulement si c'est une
    # phrase complète de 4 s au plus qui ne revient pas avant 8 s, accroche faite de paroles prononcées (mots contigus du clip),
    # moments annotés dans l'ordre où ils sont dits, un graphisme seulement sur des chiffres dits, « faah » (shock) très rare.
    "01a2": dict(v2=True, snap="gap", keep=[(1640.76, 1674.77)],
                 hook=("Do you need a solution to this problem?", "Need me to listen to you"), hook_fs=52,
                 names=[("james", None), ("lily", None)], zooms=[], pops=[],
                 beats=[("hold on", "statement", 2), ("you need a solution", "statement", 2),
                        ("don't tell me you need a solution", "statement", 2), ("decide right now", "statement", 3),
                        ("require you to be better", "payoff", 3)],
                 tones={"solution": "red", "listen": "red", "better.": "red", "decide": "red"}),
    "01b2": dict(v2=True, snap="gap", cold=(2390.33, 2392.24), keep=[(2364.14, 2392.24)],
                 hook=("Write down the type of man that you want", "Flip it over"), hook_fs=50,
                 names=[("lily", None)], zooms=[], pops=[],
                 beats=[("write down the type of man", "statement", 2), ("his coffee order", "humor", 1),
                        ("flip it over", "statement", 3), ("never look at that back piece of paper again", "statement", 2),
                        ("what type of woman are you going to be", "payoff", 3)],
                 tones={"man": "red", "woman": "red", "flip": "red", "choose": "red"}),
    "01c2": dict(v2=True, snap="gap", keep=[(2722.96, 2752.52)],       # pas d'ouverture à froid : la question reviendrait 7 s après
                 hook=("I'm giving away alpha", "But maybe it'll help somebody"), hook_fs=56,
                 names=[("james", None), ("lily", None)], zooms=[], pops=[],
                 beats=[("giving away alpha", "humor", 1), ("without you asking", "statement", 2),
                        ("almost instinctual to think of him", "statement", 2), ("big tell", "statement", 3),
                        ("what they're about in the small things", "payoff", 3)],
                 tones={"gas": "red", "station": "red", "asking,": "red", "small": "red", "tell": "red"}),
    "01d2": dict(v2=True, snap="gap", keep=[(0.0, 57.96)],
                 hook=("Why are so many women single?", "A blatant lack of respect"),
                 names=[("lily", None), ("james", None)], zooms=[], pops=[],
                 beats=[("blatant lack of respect", "shock", 3), ("lack of self-awareness", "statement", 2),
                        ("lack of communication", "statement", 2), ("does she ghost", "humor", 1),
                        ("respond immediately", "payoff", 2)],
                 tones={"respect.": "red", "ghost": "red", "ghosting": "red", "immediately": "red"}),
    "01g2": dict(v2=True, snap="gap", keep=[(1900.60, 1949.50)],
                 hook=("Does the amount of money she makes matter to him?", "Because it matters to her"), hook_fs=46,
                 names=[("lily", None), ("james", None)], zooms=[], pops=[],
                 beats=[("she will not date someone who makes less than her", "statement", 3),
                        ("make 130 000 a year", "humor", 2), ("a dude doesn't marry a woman", "payoff", 3),
                        ("have their cake and eat it too", "humor", 2), ("not how it works", "statement", 2)],
                 duo=[("130,000 a year", "130", True)], duo_until="contribute",
                 tones={"money": "red", "130": "red", "marry": "red", "cake": "red"}),
    "01h2": dict(v2=True, snap="gap", keep=[(1310.65, 1358.75)],
                 skip_words=[1309.08],                    # « in » : Whisper l'étire sur la pause, il n'est pas dans le son
                 hook=("Country dancing and dating", "Allowed to lead"),
                 names=[("lily", None), ("james", None)], zooms=[], pops=[],
                 beats=[("allowed to lead", "statement", 3), ("no matter how feminist someone gets", "statement", 2),
                        ("get on his knee", "humor", 2), ("still that men lead", "payoff", 3),
                        ("set the pace of the relationship", "statement", 2)],
                 tones={"lead": "red", "lead.": "red", "country": "red", "dancing": "red", "pace": "red"}),
    "01i2": dict(v2=True, snap="gap", cold=(436.22, 439.19),
                 keep=[(419.96, 439.19), (493.25, 500.98), (508.86, 524.97, "se"), (533.30, 542.10, "s")],
                 skip_words=[524.88], fix={"ready": "ready for marriage"},   # « marriage » : Whisper le place après la coupe
                 hook=("It took a man going to war", "To make that happen"), hook_fs=56,
                 names=[("james", None), ("lily", None)], zooms=[], pops=[],
                 beats=[("women in my generation forget", "statement", 2), ("it took a man going to war", "payoff", 2),
                        ("brutal warrior chaos season", "payoff", 3), ("very small window of men", "statement", 2),
                        ("85 % attrition rate", "statement", 3), ("15 % conversion rate", "payoff", 2)],
                 duo=[("85%", "85", False), ("15%", "15", True)], duo_until="rate",
                 tones={"war": "red", "chaos": "red", "easy.": "red", "85": "red", "15": "red"}),
    "01j2": dict(v2=True, snap="gap", cold=(611.75, 615.48), keep=[(594.76, 642.16, "s")],
                 hook=("We just see their highlights", "Terrible bed head"),
                 names=[("james", None), ("lily", None)], zooms=[], pops=[],
                 beats=[("beautiful romance", "statement", 1), ("terrible bed head", "humor", 2),
                        ("we just see their highlights", "statement", 3), ("low lights of their own relationship", "payoff", 2),
                        ("why don't i have that", "payoff", 3)],
                 tones={"highlights": "red", "forgave": "red", "chose": "red", "lights": "red"}),
    "01k12": dict(v2=True, snap="gap", cold=(2538.44, 2541.93),
                  keep=[(2446.89, 2455.64), (2457.66, 2467.83), (2490.56, 2499.55), (2501.66, 2512.92), (2527.11, 2545.27)],
                  hook=("Lily Kate says women should be useless and would find a husband", "No."), hook_fs=46,
                  names=[("lily", None)], zooms=[], pops=[],
                  beats=[("dating advice women give other women", "statement", 2), ("very feminist and self-centered", "statement", 2),
                         ("more useless", "payoff", 2), ("be respectful be kind be pretty", "statement", 2),
                         ("not scriptural", "statement", 3), ("not the most horrible advice", "payoff", 2),
                         ("highly intellectual people understand what i'm saying", "payoff", 3)],
                  tones={"useless": "red", "basics": "red", "scriptural": "red", "no.": "red"}),
    "01k22": dict(v2=True, snap="gap", cold=(2661.30, 2665.11),
                  keep=[(2546.95, 2556.15), (2577.08, 2593.72), (2607.97, 2624.90), (2657.19, 2666.80)],
                  hook=("The useless woman theory", "Might be decent dating advice"),
                  names=[("lily", None)], zooms=[], pops=[],
                  beats=[("women are relational", "statement", 2), ("women expect reciprocation", "statement", 2),
                         ("premeditated resentment", "payoff", 3), ("like the moon reflecting", "statement", 2), ("might be decent dating advice", "payoff", 3)],
                  tones={"reciprocation": "red", "resentment": "red", "expectations": "red", "useless": "red"}),
    "01l2": dict(v2=True, snap="gap", cold=(1221.40, 1225.45), keep=[(1200.23, 1242.00)],
                 hook=("Does his passion match the level of execution?", "Look at actions"), hook_fs=50,
                 names=[("james", None), ("lily", None)], zooms=[], pops=[],
                 beats=[("if passion is met with execution", "statement", 2), ("probably probably not", "payoff", 2),
                        ("look at actions", "payoff", 2), ("not going to get anywhere", "payoff", 3)],
                 tones={"passion": "red", "execution": "red", "execution,": "red", "actions": "red"}),
    "01m2": dict(v2=True, snap="gap", cold=(1430.48, 1433.25), keep=[(1391.38, 1433.25)],
                 hook=("They don't know the word ineffable", "The term brain rot"), hook_fs=52,
                 names=[("james", None), ("lily", None)], zooms=[], pops=[],
                 beats=[("i think they're self-centered", "statement", 2), ("art of conversation", "statement", 2),
                        ("tiktok brain", "humor", 2), ("the term brain rot", "payoff", 3)],
                 tones={"self-centered": "red", "self-centered.": "red", "conversation": "red", "ineffable,": "red", "rot.": "red"}),
    "01n2": dict(v2=True, snap="gap", cold=(114.05, 115.68, "se"), keep=[(95.44, 115.68, "e")],
                 hook=("Dating is now fast fashion", "Here today, gone the next"),
                 names=[("james", None), ("lily", None)], zooms=[], pops=[],
                 beats=[("here today gone the next", "statement", 2), ("private equity's", "statement", 1),
                        ("cheap in cheap out", "humor", 2), ("fast fashion type of thing", "payoff", 2),
                        ("dating is now fast fashion", "payoff", 3)],
                 tones={"fast": "red", "fashion.": "red", "turnover": "red", "cheap": "red"}),
    "01o2": dict(v2=True, snap="gap", keep=[(2947.30, 2962.30)], skip_words=[2962.35],     # « but » : début d'une autre phrase
                 hook=("Fight radical feminism with radical femininity", "I should be a rapper"), hook_fs=48,
                 names=[("lily", None), ("james", None)], zooms=[], pops=[],
                 beats=[("can't be feminist and feminine at the same time", "statement", 2),
                        ("fight radical feminism with radical femininity", "statement", 3),
                        ("inspire masculinity out of men", "statement", 2), ("i should be a rapper", "humor", 3)],
                 tones={"feminist": "red", "feminine": "red", "femininity": "red", "rapper": "red"}),
    "01p2": dict(v2=True, snap="gap", keep=[(1762.60, 1786.80)],
                 hook=("It's all therapy speak", "Then not do anything"),
                 names=[("lily", None), ("james", None)], zooms=[], pops=[],
                 beats=[("ariana grande came out with a new album", "humor", 1), ("all therapy speak", "statement", 2),
                        ("so emotional", "statement", 2), ("so impractical", "statement", 3), ("not do anything", "payoff", 3)],
                 tones={"therapy": "red", "speak": "red", "emotional": "red", "anything": "red"}),
    "01q2": dict(v2=True, snap="gap", keep=[(1801.72, 1829.97)], fix={"about": "about it"},    # « it » : étiré par Whisper hors du passage
                 hook=("Do you approach dating like a business?", "So many ghostings"), hook_fs=52,
                 names=[("lily", None), ("james", None)], zooms=[], pops=[],
                 beats=[("do you approach dating like a business", "statement", 2),
                        ("i would say at this point i probably do", "payoff", 2), ("so many ghostings", "statement", 2),
                        ("let's just get practical about", "statement", 2), ("you can't systematize love", "payoff", 3)],
                 tones={"business": "red", "ghostings": "red", "practical": "red", "love": "red"}),
    "01r2": dict(v2=True, snap="gap", cold=(3096.25, 3101.00),
                 keep=[(3065.21, 3091.80), (3094.94, 3103.65)],
                 hook=("To marry a guy like Charlie", "You have to be like Erica"),
                 names=[("lily", None)], zooms=[], pops=[],
                 beats=[("charlie didn't marry erica", "statement", 2), ("sweetest kindest", "emotion", 2),
                        ("unbelievably feminine", "emotion", 2), ("the world hates that", "statement", 2),
                        ("everybody feels it", "payoff", 2), ("you have to be like erica", "payoff", 2)],
                 tones={"feminine": "red", "graceful": "red", "elegant": "red", "erica": "red"}),
    "01g": dict(cold=(1935.75, 1938.05), keep=[(1899.60, 1949.20)],
                hook=("Does her salary matter to him?", "His honest answer"),
                names=[("lily", None), ("james", "no i mean uh")],
                zooms=["130", "dude", "cake"], pops=[("130", "$130K", "R", 130)],
                tones={"money": "red", "130": "red", "marry": "red", "cake": "red"}),
    "01h": dict(cold=(1313.20, 1316.40), keep=[(1308.55, 1358.60)],
                hook=("Only two places men still lead", "Country dancing and dating"),
                names=[("lily", None), ("james", "see, that's")],
                zooms=["country", "knee", "lead"], pops=[],
                tones={"lead": "red", "lead.": "red", "country": "red", "dancing": "red", "pace": "red"}),
    "01i": dict(cold=(436.05, 439.10), keep=[(419.70, 439.00), (493.20, 500.30), (508.85, 525.40), (533.60, 542.10)],
                hook=("Nobody sees the hard part", "What it took to build that life"),
                names=[("james", None), ("lily", "because no woman")],
                zooms=["war", "chaos", "85"], pops=[("85", "85%", "R", 140)],
                tones={"war": "red", "chaos": "red", "easy.": "red", "85": "red", "15": "red"}),
    "01j": dict(cold=(611.75, 615.25), keep=[(595.05, 641.50)],
                hook=("You only see their highlights", "Not the bed head"),
                names=[("james", None), ("lily", "so what i hear")],
                zooms=["70", "highlights", "why don't"], pops=[],
                tones={"highlights": "red", "forgave": "red", "chose": "red", "lights": "red"}),
    "01k1": dict(cold=(2538.20, 2541.90),
                 keep=[(2445.70, 2454.95), (2464.40, 2467.45), (2490.15, 2500.40), (2501.85, 2508.95), (2527.10, 2544.60)],
                 hook=("The \"useless woman\" theory", "Part 1"),
                 names=[("lily", None)],
                 zooms=["useless", "scriptural", "horrible"], pops=[],
                 tones={"useless": "red", "basics": "red", "scriptural": "red", "no.": "red"}),
    "01k2": dict(cold=(2589.65, 2592.95),
                 keep=[(2545.50, 2556.15), (2576.15, 2593.10), (2608.90, 2619.75), (2657.45, 2666.90)],
                 hook=("Why the \"useless woman\" theory might work", "Part 2"), hook_fs=50,
                 names=[("lily", None)],
                 zooms=["reciprocation", "resentment", "decent"], pops=[],
                 tones={"reciprocation": "red", "resentment": "red", "expectations": "red", "useless": "red"}),
    "01l": dict(cold=(1221.85, 1226.00), keep=[(1199.50, 1239.60)],
                hook=("Will he actually make it?", "Passion vs execution"),
                names=[("james", None), ("lily", "which women")],
                zooms=["execution", "actions", "anywhere"], pops=[],
                tones={"passion": "red", "execution": "red", "execution,": "red", "actions": "red"}),
    "01m": dict(cold=(1430.45, 1433.30), keep=[(1390.85, 1397.40), (1403.45, 1433.30)],
                hook=("Can she hold a conversation?", "His honest answer"),
                names=[("james", None), ("lily", "meaning they")],
                zooms=["self", "tiktok", "brain rot"], pops=[("brain rot", "BRAIN ROT", "R", 130)],
                tones={"self": "red", "-centered.": "red", "conversation": "red", "ineffable,": "red", "rot.": "red"}),
    "01n": dict(cold=None, keep=[(94.25, 115.90)],
                hook=("Dating is now fast fashion", "Here today, gone the next"),
                names=[("james", None)],
                zooms=["cheap", "fast fashion"], pops=[("fast fashion.", "FAST FASHION", "R", 120)],
                tones={"fast": "red", "fashion.": "red", "turnover": "red", "cheap": "red"}),
    "01o": dict(cold=None, keep=[(2945.95, 2961.00)],
                hook=("Radical feminism vs radical femininity", "Bars"), hook_fs=50,
                names=[("lily", None)],
                zooms=["radical", "rapper"], pops=[],
                tones={"feminist": "red", "feminine": "red", "femininity": "red", "rapper": "red"}),
    "01p": dict(cold=None, keep=[(1759.60, 1787.00)],
                hook=("Therapy speak is everywhere", "Talking about it, doing nothing"),
                names=[("lily", None)],
                zooms=["therapy speak", "anything"], pops=[],
                tones={"therapy": "red", "speak": "red", "emotional": "red", "anything": "red"}),
    "01q": dict(cold=None, keep=[(1801.45, 1829.90)],
                hook=("Do you date like a business?", "After so many ghostings"),
                names=[("lily", None), ("james", "interesting question")],
                zooms=["business", "ghostings", "systematize"], pops=[],
                tones={"business": "red", "ghostings": "red", "practical": "red", "love": "red"}),
    "01r": dict(cold=(3096.50, 3100.80), keep=[(3064.40, 3091.60), (3094.05, 3103.70)],
                hook=("Marry a man like Charlie?", "Lily Kate says: be like Erica"),
                names=[("lily", None)],
                zooms=["feminine", "erica"], pops=[],
                tones={"feminine": "red", "graceful": "red", "elegant": "red", "erica": "red"}),
}
V2_SILENCE_DB = -55           # versions 2 « creux » : seuil RMS des pauses (rms_silences)
for _spec in CLIPS.values():
    _spec.setdefault("explain", no_panels)
    _spec.setdefault("snap", True)
    if _spec["snap"] == "gap":
        _spec.setdefault("silence_db", V2_SILENCE_DB)
# Version 3 (3 nov.) : mêmes fiches que la version 2, mais instants de l'alignement forcé (tools/align_lhm.py) pour les sous-titres,
# les hésitations et les coupes. Les retouches de mots (skip_words, fix) et les bornes exactes de la version 2 ne servent plus ;
# V3_OVERRIDES garde ce que le mot aligné ne peut pas décider seul.
V3_OVERRIDES = {
    "01d": dict(keep=[(0.0, 58.30, "e")]),
    "01f": dict(cold=(220.27, 222.44, "s"),
                keep=[(180.45, 187.96, "e"), (192.93, 193.46, "se"), (194.98, 199.10, "s"), (214.00, 242.10, "e")],
                word_fix={184.66: "100%", 241.28: (241.28, 242.02)}),
    "01g": dict(keep=[(1900.60, 1949.50, "e")],
                word_fix={1910.88: "100%", 1942.90: "100%",
                          1948.86: (1948.86, 1948.98), 1949.32: (1948.98, 1949.14), 1949.62: (1949.14, 1949.42)}),
    "01i": dict(keep=[(419.96, 439.19), (493.25, 500.98), (508.86, 525.50, "s"), (533.28, 542.10, "s")]),
    "01j": dict(cold=(611.96, 615.48, "s")),
    "01k1": dict(keep=[(2446.89, 2455.64), (2458.04, 2467.83, "s"), (2490.56, 2499.55), (2501.66, 2512.92), (2527.11, 2545.27)]),
    "01k2": dict(keep=[(2546.95, 2556.15), (2577.08, 2582.08, "e"), (2583.60, 2593.72, "s"), (2607.97, 2624.90), (2657.19, 2666.80)]),
    "01l": dict(cold=(1221.93, 1226.74, "se"), word_fix={1215.84: "own"}),
    "01m": dict(word_add=[{"text": t, "start": a, "end": b} for t, a, b in
                          [("have", 1393.24, 1393.38), ("nothing", 1393.38, 1393.62), ("to", 1393.62, 1393.70),
                           ("say", 1393.70, 1393.82), ("or", 1393.90, 1393.98)]]),
    "01n": dict(cold=(114.05, 115.92, "e"), keep=[(95.44, 115.92, "e")],
                word_fix={111.84: None, 111.96: (111.84, 112.02)}),
    "01o": dict(keep=[(2947.30, 2962.30, "e")]),
    "01q": dict(word_fix={1824.60: "that"}),
}


def plain_ranges(ranges):
    """Plages sans drapeau : une seule (début, fin) ou une liste de plages."""
    if ranges and not isinstance(ranges[0], (tuple, list)):
        return tuple(ranges[:2])
    return [tuple(r[:2]) for r in ranges] if ranges else ranges


for _key in [k for k, v in CLIPS.items() if v.get("v2")]:
    _spec = {k: v for k, v in CLIPS[_key].items() if k not in ("skip_words", "fix")}
    CLIPS[_key[:-1] + "3"] = {**_spec, "aligned": True, "snap": "word", "silence_db": V2_SILENCE_DB,
                              "keep": plain_ranges(_spec["keep"]), "cold": plain_ranges(_spec.get("cold")),
                              **V3_OVERRIDES.get(_key[:-1], {})}


# ---------------------------------------------------------------------------------------------- coupes et son
def silences(video: Path, db: float = SILENCE_DB) -> list:
    """Silences de l'épisode, analysés une fois (52 min) et gardés dans review/<épisode>_silences.json. Un seuil autre que
    SILENCE_DB passe par rms_silences."""
    if db != SILENCE_DB:
        return rms_silences(video, db)
    cache = S.ROOT / "review" / f"{video.stem}_silences.json"
    if cache.exists() and cache.stat().st_mtime > video.stat().st_mtime:
        return [tuple(s) for s in json.loads(cache.read_text(encoding="utf-8"))]
    log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(video), "-af",
                          f"silencedetect=noise={SILENCE_DB}dB:d={GAP_S}", "-f", "null", "-"],
                         capture_output=True, text=True, errors="replace").stderr
    starts = [float(x.split("silence_start: ")[1].split()[0]) for x in log.splitlines() if "silence_start" in x]
    ends = [float(x.split("silence_end: ")[1].split()[0]) for x in log.splitlines() if "silence_end" in x]
    cache.write_text(json.dumps(list(zip(starts, ends))), encoding="utf-8")
    return list(zip(starts, ends))


def rms_silences(video: Path, db: float) -> list:
    """Silences d'après l'énergie RMS par pas de 10 ms sous `db` pendant GAP_S s au moins. silencedetect juge les crêtes
    d'échantillons : il rate des pauses réelles (bruit ponctuel) et déclare silence la fin traînante des mots d'une voix douce
    (James), que cette mesure garde."""
    quiet = energy(video) < db
    out, k = [], 0
    while k < len(quiet):
        if not quiet[k]:
            k += 1
            continue
        j = k
        while j < len(quiet) and quiet[j]:
            j += 1
        if (j - k) / 100 >= GAP_S:
            out.append((k / 100, j / 100))
        k = j
    return out


def duration(video: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video)],
                         capture_output=True, text=True).stdout
    return float(out.strip())


def word_free(gaps: list, words: list) -> list:
    """Silences privés de ce que couvre un mot aligné : une fin de mot très douce n'est plus prise pour du silence."""
    out = []
    for s0, s1 in gaps:
        cur = s0
        for w in words:
            if w["start"] < s1 and w["end"] > cur and not w.get("interpolated"):
                if w["start"] - cur >= GAP_S:
                    out.append((cur, w["start"]))
                cur = max(cur, w["end"])
        if s1 - cur >= GAP_S:
            out.append((cur, s1))
    return out


def keep_segments(video: Path, protect: tuple = (), db: float = SILENCE_DB, words: list = None) -> list:
    """Passages parlés : tout le clip sauf les silences de plus de GAP_S (PAD s gardées de chaque côté). Une pause qui suit
    une fin de phrase de `protect` (± Whisper) garde FAH_ROOM s au lieu de PAD : c'est la vraie pause où tombe le « faah »."""
    total, cur, segs = duration(video), 0.0, []
    for s0, s1 in (word_free(silences(video, db), words) if words else silences(video, db)):
        hold = FAH_ROOM if any(-.15 <= s0 - p <= .5 for p in protect) else PAD
        if s1 - s0 <= GAP_S + 2 * PAD or s1 - s0 <= hold + PAD:
            continue
        if s0 + hold > cur:
            segs.append((cur, s0 + hold))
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
    """Instants (source) des changements de plan, repris de review/<épisode>_crops.json (tools/reframe_lhm.py)."""
    if video not in _CUTS:
        plan = json.loads((S.ROOT / "review" / f"{video.stem}_crops.json").read_text(encoding="utf-8"))
        _CUTS[video] = [a for a, _b, _x in plan[1:]]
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


POPS_ON = False
MIN_TAG_SHOT = 1.5           # une étiquette de nom ne se pose que sur un plan d'au moins 1,5 s


def source_words(n) -> list:
    """Mots de l'épisode du clip : instants de Whisper, ou de l'alignement forcé (tools/align_lhm.py) si aligned=True."""
    name = f"lhm_{source_no(n):02d}_words{'_aligned' if CLIPS[n].get('aligned') else ''}.json"
    return json.loads((SOURCE / name).read_text(encoding="utf-8"))


def fixed_word(word: dict, fix):
    """Mot corrigé d'après `word_fix` : un texte le remplace, (début, fin) le déplace, None le retire (absent du son)."""
    if fix is None:
        return None
    return {**word, "text": fix} if isinstance(fix, str) else {**word, "start": fix[0], "end": fix[1]}


def caption_words(n, raw: list) -> list:
    """Mots de la source pour les sous-titres de la version 2 : un mot que Whisper fait commencer avant un silence détecté
    et finir après (« no » à 196,38 s alors qu'il est dit à 197,22 s) commence à la fin du silence ; les mots de
    `skip_words` (instant de début Whisper) sont retirés. Le son n'est pas touché. Version 3 : les mots alignés, sauf ceux de
    `word_fix` (voir fixed_word), plus ceux de `word_add` : mots dits que Whisper n'a pas transcrits."""
    spec = CLIPS[n]
    if not spec.get("v2"):
        return raw
    if spec.get("aligned"):
        fixes = spec.get("word_fix", {})
        kept = [fixed_word(w, fixes[round(w["start"], 2)]) if round(w["start"], 2) in fixes else w for w in raw]
        return sorted([w for w in kept if w] + spec.get("word_add", []), key=lambda w: w["start"])
    skip = {round(s, 2) for s in spec.get("skip_words", [])}
    gaps = silences(SOURCE / f"lhm_{source_no(n):02d}.mp4", spec.get("silence_db", SILENCE_DB))
    out = []
    for w in raw:
        if round(w["start"], 2) in skip:
            continue
        straddled = [s1 for s0, s1 in gaps if s0 - .6 < w["start"] < s1 - .05 and w["end"] > s1 + .05]
        out.append({**w, "start": round(straddled[-1], 3)} if straddled else w)
    return out


def head_track(n, segs: list):
    """Position de la tête (x, haut, largeur) en temps monté, d'après review/lhm_NN_heads.json (tools/heads_lhm.py, 2 images/s)."""
    path = S.ROOT / "review" / f"lhm_{source_no(n):02d}_heads.json"
    if not path.exists():
        return lambda t: None
    samples = {round(p[0] * 2): p for p in json.loads(path.read_text(encoding="utf-8"))}

    def at(t: float):
        src_t = source_time(min(max(t, 0.0), sum(b - a for a, b in segs) - .01), segs)
        sample = samples.get(round(src_t * 2)) if src_t is not None else None
        return tuple(sample[1:]) if sample and sample[1] is not None else None
    return at


def freeze_flashes(video: Path, flashes: list) -> None:
    """Remplace les images d'un flash (plan de moins de FLASH_S s) par la dernière image du plan précédent (ou la première du
    suivant au début du clip) : la voix continue, l'image ne saute plus."""
    if not flashes:
        return
    graph, label = [], "0:v"
    for i, (a, b, _who) in enumerate(flashes):
        first, last = round(a * FPS), max(round(b * FPS) - 1, round(a * FPS))
        replace = first - 1 if first > 0 else last + 1
        graph.append(f"[{label}]split=2[m{i}][r{i}];[m{i}][r{i}]freezeframes=first={first}:last={last}:replace={replace}[f{i}]")
        label = f"f{i}"
    tmp = video.with_name(video.stem + "_nf.mp4")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-filter_complex", ";".join(graph), "-map", f"[{label}]",
                    "-map", "0:a", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "copy",
                    str(tmp)], check=True)
    tmp.replace(video)


def sfx_candidates(cold_dur: float, hook_end: float, beats: list, tags: list, end_at: float) -> list:
    """Sons proposés d'après les moments (version 2) : jamais sur les coupes ; sur la transition de l'ouverture à froid, une
    affirmation forte, une chute (avec une courte montée si elle est de niveau 3), un moment drôle marqué, un « faah » après
    une phrase « shock », un cartouche et la carte de fin. sfx_lhm.plan_v2 garde au plus 6 sons espacés de 2 s."""
    out = [("transition", cold_dur if cold_dur else .3)]
    for bt in beats:
        if bt.kind == "statement" and bt.intensity >= 3:
            out.append(("statement", bt.tw - .02))
        elif bt.kind == "payoff" and bt.intensity >= 2:
            out.append(("payoff", bt.tw - .02))
            if bt.intensity >= 3:
                out.append(("riser", bt.tw - .06))
        elif bt.kind == "humor" and bt.intensity >= 2:
            out.append(("humor", bt.tw))
        elif bt.kind == "shock":
            out.append(("fah", bt.t1 + .08))
    out += [("tag", s + .05) for s in tags if s >= hook_end]
    out.append(("end", end_at))
    return out


def duo_layer(spec: dict, ws: list, after: float, hook_end: float, end_at: float) -> str:
    """Deux chiffres dits à voix haute, chacun posé quand il est prononcé (même police et mêmes couleurs que les sous-titres),
    au-dessus des sous-titres, jamais pendant l'accroche ni pendant la carte de fin."""
    times = [max(F.find(ws, said, after), hook_end + .1) for _label, said, _acc in spec["duo"]]
    end = min(F.find(ws, spec["duo_until"], times[-1]) + .9, end_at - .1)
    spans = "".join(f'<span class="n{" acc" if acc else ""}" style="--d:{t - times[0] + .1:.2f}s">{label}</span>'
                    for (label, _said, acc), t in zip(spec["duo"], times))
    return house_style.canvas_layer("duo", round(times[0] - .1, 3), round(end, 3), f'<div class="lhm-duo">{spans}</div>')


def screen_shots(n, segs: list) -> list:
    """Plans du montage (début, fin, qui) en temps monté, d'après review/lhm_NN_shots.json (tools/shots_lhm.py)."""
    shots = json.loads((S.ROOT / "review" / f"lhm_{source_no(n):02d}_shots.json").read_text(encoding="utf-8"))
    out, m = [], 0.0
    for a, b in segs:
        for s0, s1, _x, person in shots:
            lo, hi = max(a, s0), min(b, s1)
            if hi - lo > .05:
                if out and out[-1][2] == person and abs(out[-1][1] - (m + lo - a)) < .05:
                    out[-1] = (out[-1][0], round(m + hi - a, 3), person)
                else:
                    out.append((round(m + lo - a, 3), round(m + hi - a, 3), person))
        m += b - a
    return out


def name_tags(n, segs: list, dur: float) -> list:
    """(qui, début, fin) : chaque personne nommée l'est sur son premier plan d'au moins MIN_TAG_SHOT s, le temps de ce plan,
    jamais sous la carte de fin (END_S dernières secondes)."""
    out, last = [], dur - END_S - .1
    for who, *_rest in CLIPS[n]["names"]:
        shot = next(((a, b) for a, b, p in screen_shots(n, segs)
                     if p == who and min(b, last) - a >= MIN_TAG_SHOT), None)
        if shot:
            a, b = shot
            out.append((who, round(a + .15, 3), round(min(b - .05, a + .15 + NAME_S, last), 3)))
    return out


def quiet_point(video: Path, t: float, radius: float = .08) -> float:
    """Instant le plus silencieux à moins de `radius` s de t (une coupe au milieu d'une phrase ne coupe pas une syllabe)."""
    env = energy(video)
    lo, hi = max(int((t - radius) * 100), 0), min(int((t + radius) * 100) + 1, len(env))
    if hi <= lo or env[lo:hi].min() > QUIET_DB:
        return t                                         # pas de vrai creux (parole liée, consonne douce) : la coupe ne bouge pas
    return (lo + int(np.argmin(env[lo:hi]))) / 100 + .005


REPEATABLE = {"and", "the", "a", "i", "i'm", "it's", "that", "that's", "to", "so", "but", "we", "you", "they", "with", "when", "as",
              "if", "is", "of", "in", "like", "just", "because", "my", "he", "she", "what", "this", "there", "have", "was"}
FILLER_PAD, REPEAT_GAP = .03, .6
MIN_WORD_RANGE_S = .15       # version 3 : une plage plus courte ne s'étend pas jusqu'au mot voisin
_FILLER_CUTS = {}


def filler_cuts(src: Path, aligned: bool = False) -> list:
    """Passages (source) à retirer : « um », « uh » et le premier mot d'une répétition immédiate (« and and », « I I »)."""
    if (src, aligned) not in _FILLER_CUTS:
        words = json.loads((SOURCE / f"{src.stem}_words{'_aligned' if aligned else ''}.json").read_text(encoding="utf-8"))
        norm = [w["text"].lower().strip(",.?!") for w in words]
        cuts = []
        for i, w in enumerate(words):
            if norm[i] in FILLERS:
                cuts.append((w["start"] - FILLER_PAD, w["end"] + FILLER_PAD))
            elif i + 1 < len(words) and norm[i] == norm[i + 1] and norm[i] in REPEATABLE and words[i + 1]["start"] - w["end"] < REPEAT_GAP:
                cuts.append((w["start"] - FILLER_PAD, words[i + 1]["start"] - FILLER_PAD))
        _FILLER_CUTS[(src, aligned)] = cuts
    return _FILLER_CUTS[(src, aligned)]


def shock_ends(n) -> list:
    """Fins (temps de la source) des phrases « shock » de CLIPS[n], cherchées dans ses plages `keep`."""
    shocks = [b for b in CLIPS[n].get("beats", []) if b[1] == "shock"]
    if not shocks:
        return []
    raw = caption_words(n, source_words(n))
    inside = [w for a, b, *_flags in CLIPS[n]["keep"] for w in raw if a <= w["start"] < b]
    return [bt.t1 for bt in BT.resolve(shocks, inside, -1.0, F.find)]


GAP_REL_DB, GAP_ABS_DB, GAP_MIN_S, GAP_RADIUS, GAP_LEAD = 22, -45, .08, .6, .10
WORD_LEAD = .10


def gap_point(video: Path, t: float, side: str) -> float:
    """Coupe dans le vrai creux sonore le plus proche de t (jusqu'à GAP_RADIUS s) : creux = niveau d'au moins GAP_REL_DB dB sous la
    parole locale (et sous GAP_ABS_DB) pendant GAP_MIN_S s. Début : GAP_LEAD s avant la reprise de la voix ; fin : GAP_LEAD s après
    son arrêt. Sans creux, t est gardé (le contrôle des bords le signalera)."""
    env = energy(video)
    first, last = max(int((t - GAP_RADIUS) * 100), 0), min(int((t + GAP_RADIUS) * 100), len(env))
    local = float(np.percentile(env[max(int((t - 1.5) * 100), 0):int((t + 1.5) * 100)], 75))
    quiet = env[first:last] < min(local - GAP_REL_DB, GAP_ABS_DB)
    runs, k = [], 0
    while k < len(quiet):
        if not quiet[k]:
            k += 1
            continue
        j = k
        while j < len(quiet) and quiet[j]:
            j += 1
        if j - k >= round(GAP_MIN_S * 100):
            runs.append(((first + k) / 100, (first + j) / 100))
        k = j
    if not runs:
        return t
    r0, r1 = min(runs, key=lambda r: 0.0 if r[0] <= t <= r[1] else min(abs(r[0] - t), abs(r[1] - t)))
    return max(r0, r1 - GAP_LEAD) if side == "start" else min(r1, r0 + GAP_LEAD)


def word_point(words: list, t: float, side: str) -> float:
    """Coupe entre deux mots alignés, près de t : devant le mot qui commence le plus près de t, ou derrière celui qui y finit,
    au plus WORD_LEAD s du mot et jamais au-delà du milieu de l'intervalle."""
    solid = [w for w in words if not w.get("interpolated")]
    if side == "start":
        k = min(range(len(solid)), key=lambda i: abs(solid[i]["start"] - t))
        before = solid[k - 1]["end"] if k else 0.0
        return max(solid[k]["start"] - WORD_LEAD, (before + solid[k]["start"]) / 2)
    k = min(range(len(solid)), key=lambda i: abs(solid[i]["end"] - t))
    after = solid[k + 1]["start"] if k + 1 < len(solid) else solid[k]["end"] + 2 * WORD_LEAD
    return min(solid[k]["end"] + WORD_LEAD, (after + solid[k]["end"]) / 2)


def clear_of_neighbours(words: list, f0: float, f1: float, cut_a: float, cut_b: float) -> tuple:
    """Bornes d'une hésitation retirée (f0, f1), ramenées pour ne pas mordre le mot aligné d'avant ni celui d'après."""
    solid = [w for w in words if not w.get("interpolated")]
    before = [w["end"] for w in solid if w["end"] <= f0 + FILLER_PAD + .02]
    after = [w["start"] for w in solid if w["start"] >= f1 - FILLER_PAD - .02]
    return max(cut_a, before[-1]) if before else cut_a, min(cut_b, after[0]) if after else cut_b


def segments(n) -> tuple:
    """(ouverture à froid, corps) : passages de la source dans l'ordre du montage, silences retirés, bornes sur une image ;
    avec snap=True, chaque borne intérieure à la parole est ramenée au creux sonore le plus proche (à ± 80 ms) ; avec
    snap="gap" (version 2), au vrai creux le plus proche (gap_point), jusqu'à 0,6 s de l'instant donné ; avec snap="word"
    (version 3), entre deux mots alignés (word_point)."""
    spec, src = CLIPS[n], SOURCE / f"lhm_{source_no(n):02d}.mp4"
    words = source_words(n) if spec.get("aligned") else None
    spoken = keep_segments(src, tuple(shock_ends(n)), spec.get("silence_db", SILENCE_DB), words)
    mode = spec.get("snap")

    def within(ranges: list) -> list:
        out = []
        for a, b, *flags in ranges:
            exact = flags[0] if flags else ""          # « s » : début exact, « e » : fin exacte (pas de recherche de creux)
            for s0, s1 in spoken:
                if mode == "word" and min(b, s1) - max(a, s0) < MIN_WORD_RANGE_S:
                    continue
                lo, hi = frame(max(a, s0)), frame(min(b, s1))
                if mode == "word":
                    if "s" not in exact and lo > .05 and a > s0 + .02:
                        lo = max(frame(word_point(words, lo, "start")), frame(s0))
                    if "e" not in exact and hi < s1 - .05 and b < s1 - .02:
                        hi = min(frame(word_point(words, hi, "end")), frame(s1))
                elif mode == "gap":
                    if "s" not in exact and lo > .05 and a > s0 + .02:
                        lo = max(frame(gap_point(src, lo, "start")), frame(s0))
                    if "e" not in exact and hi < s1 - .05 and b < s1 - .02:
                        hi = min(frame(gap_point(src, hi, "end")), frame(s1))
                elif mode:
                    lo = frame(quiet_point(src, lo)) if lo > .05 else lo
                    hi = frame(quiet_point(src, hi)) if hi < s1 - .05 else hi
                pieces, cur = [], lo
                for f0, f1 in filler_cuts(src, spec.get("aligned", False)):
                    if f1 <= cur or f0 >= hi:
                        continue
                    cut_a, cut_b = quiet_point(src, max(f0, lo)), quiet_point(src, min(f1, hi))
                    if words:
                        cut_a, cut_b = clear_of_neighbours(words, f0, f1, cut_a, cut_b)
                    cut_a, cut_b = frame(cut_a), frame(cut_b)
                    if cut_a - cur >= .12:
                        pieces.append((cur, cut_a))
                    cur = max(cur, cut_b)
                pieces.append((cur, hi))
                out += [(a2, b2) for a2, b2 in pieces if b2 - a2 >= .12]
        return out
    cold_ranges = spec.get("cold")
    if cold_ranges and not isinstance(cold_ranges[0], (tuple, list)):
        cold_ranges = [cold_ranges]                      # une seule plage (début, fin[, drapeaux]) ou une liste de plages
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


PROPER = {"i", "i'm", "i've", "i'll", "i'd", "lily", "kate", "james", "charlie", "erica", "christ", "god", "jesus", "instagram",
          "tiktok", "jerusalem", "elon", "musk", "ariana", "grande", "dallas", "texas", "proverbs", "pax", "romana", "z"}


def caption_text(word: str, corrections: dict) -> str:
    """Mot affiché comme dans les clips officiels : minuscules (noms propres et « I » gardés), sans point ni virgule."""
    key = word.strip(".,?!").lower()
    if key in corrections:
        return corrections[key]
    shown = word.rstrip(".,").lower()
    return shown[:1].upper() + shown[1:] if key in PROPER else shown


def lhm_captions(ws: list, dur: float, tones: dict, corrections: dict, top: int) -> str:
    """Sous-titres de 1 à 2 mots (14 caractères au plus), coupés aux fins de phrase ; style dans LHM_CSS."""
    groups, current = [], []
    for w in ws:
        if current and len(" ".join(x["text"] for x in current + [w])) > 14:
            groups.append(current)
            current = []
        current.append(w)
        if len(current) == 2 or w["text"].endswith((".", "?", "!", ",")):
            groups.append(current)
            current = []
    if current:
        groups.append(current)
    items = []
    for i, g in enumerate(groups):
        start = g[0]["start"]
        nxt = groups[i + 1][0]["start"] if i + 1 < len(groups) else dur
        end = min(nxt, g[-1]["end"] + .5, dur)
        spans = [f'<span class="w {tones.get(w["text"].lower(), tones.get(w["text"].strip(".,?!").lower(), ""))}" '
                 f'style="--a:{w["start"] - start:.3f}s;--b:{max(w["end"] - w["start"], .12):.3f}s"><i></i>'
                 f'<b>{caption_text(w["text"], corrections)}</b></span>' for w in g]
        items.append(S.clip_tag("div", f"cap{i:02d}", start, end, 3, " ".join(spans), "cap", f' style="top:{top}px"'))
    return "\n".join(items)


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
    rise = [(t0 - ZOOM_IN + ZOOM_IN * k / 6, 1 + (ZOOM - 1) * (1 - (1 - k / 6) ** 3)) for k in range(7)]   # attaque : part vite, freine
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


JUMP_ZOOM, JUMP_MIN_GAP = 1.07, 1.0


def jump_cuts(segs: list, cold_count: int) -> list:
    """Instants montés des coupes du corps du clip (un morceau de source en saute un autre) : à chacune le cadre alterne
    entre le plan normal et un plan resserré, ce qui masque le saut de l'image. Coupes à moins de JUMP_MIN_GAP s : ignorées."""
    out, m = [], 0.0
    for k, (a, b) in enumerate(segs):
        m += b - a
        if k + 1 > cold_count and k + 1 < len(segs) and segs[k + 1][0] - b > .03:
            if not out or m - out[-1] >= JUMP_MIN_GAP:
                out.append(round(m, 3))
    return out


def push_at(t: float, dur: float) -> float:
    """Poussée lente sur les PUSH_S dernières secondes (courbe douce) : le cadre se resserre vers la phrase finale."""
    x = (t - (dur - PUSH_S)) / PUSH_S
    return 1.0 if x <= 0 else 1 + (PUSH_TO - 1) * ease(min(x, 1.0))


def jump_at(t: float, jumps: list) -> float:
    return JUMP_ZOOM if sum(1 for c in jumps if c <= t) % 2 else 1.0


def card_camera(dur: float, zooms: list, windows: list, cut: float, jumps: list = ()) -> tuple:
    """Poussée lente, zooms doux, réduction en carte et petit élan après l'ouverture à froid ; CSS de la fenêtre arrondie."""
    times = {0.0, dur} | {dur - PUSH_S + PUSH_S * k / 12 for k in range(13)}
    for c in jumps:
        times |= {c - .001, c}
    for z in zooms:
        times |= {p for p, _z in zoom_points(z)}
    for a, b in windows:
        times |= {a - .001, b + .001} | {a + CARD_T * k / STEPS for k in range(STEPS + 1)} | {b - CARD_T * k / STEPS for k in range(STEPS + 1)}
    if cut:
        times |= {cut - .001} | {cut + CUT_S * k / 8 for k in range(9)}
    scale, ty, stops = [], [], []
    for t in sorted({round(t, 3) for t in times if 0 <= t <= dur}):
        m = mix_at(t, windows)
        full = min((1 + .03 * t / dur) * zoom_at(t, zooms) * bump_at(t, cut) * jump_at(t, jumps) * push_at(t, dur), MAX_SCALE)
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
    name = f"lhm_{clip_id(n)}"
    source = f"lhm_{source_no(n):02d}"
    src = SOURCE / f"{source}.mp4"
    raw_words = caption_words(n, source_words(n))
    cold, main = segments(n)
    segs = cold + main
    tail = spec.get("tail", V2_TAIL if spec.get("v2") else 0.0)
    dur, cold_dur = round(sum(b - a for a, b in segs) + tail, 3), round(sum(b - a for a, b in cold), 3)
    bleeps = [(round(w["start"] - .03, 3), round(w["end"] + .03, 3)) for w in raw_words if profane(w["text"])]
    cut = S.ROOT / "assets" / "video" / f"{name}_source.mp4"
    cut.parent.mkdir(parents=True, exist_ok=True)
    cut_video(src, segs, bleeps, cut, tail)
    v2 = spec.get("v2", False)
    shots = screen_shots(n, segs)
    if v2:
        freeze_flashes(cut, BT.flashes(shots))
        for problem in BT.edges(raw_words, segs, lambda t: float(energy(src)[min(int(t * 100), len(energy(src)) - 1)])):
            print(f"  ! bord : {problem}")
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
    jumps = jump_cuts(segs, len(cold))
    zooms, cursor = [], cold_dur
    for word in spec["zooms"]:
        try:
            t = F.find(ws, word, cursor)
        except ValueError:
            print(f"  ! zoom « {word} » : mot absent du montage, ignoré")
            continue
        cursor = t + .01
        if (not zooms or t - zooms[-1] >= MIN_ZOOM_GAP) and clear_of_cards(t - ZOOM_IN, t + ZOOM_HOLD + ZOOM_OUT) \
                and t >= hook_end and all(abs(t - c) > ZOOM_CLEAR for c in jumps) \
                and not cold_dur <= t - ZOOM_IN <= cold_dur + CUT_S:
            zooms.append(t)
    canvas = [house_style.hook(*spec["hook"], 0, hook_end, y=HOOK_TOP, fa=spec.get("hook_fs", 62), fb=36)]
    tags = name_tags(n, segs, dur)
    for who, start, end in tags:
        canvas.append(G.name_tag(f"nt_{who}", start, end, *NAMES[who]))
    cursor = cold_dur
    # pas de mot géant décodé : en serif il affiche des caractères parasites et répète le sous-titre (le rose suffit)
    for i, (phrase, text, kind, fs) in enumerate(spec["pops"] if POPS_ON else []):
        t = max(F.find(ws, phrase, cursor), hook_end)
        cursor = t
        if clear_of_cards(t - .2, t + 1.8):
            canvas.append(K.kt(f"pop{i}", t - .05, min(t + 1.8, dur), [(text, kind, pop_x(text, kind, fs), POP_TOP, fs, t)],
                               scramble=(0,)))
    for i, (a, b, html) in enumerate(panels):
        canvas.append(G.panel(f"gx{i}", a, b, html, lead=GX_LEAD))
    end_at = round(max(ws[-1]["end"] - .1, dur - END_S), 3) if v2 else round(dur - END_S, 3)
    canvas.append(G.end_card("endc", end_at, dur, "Full episode on <em>@lethimmansplain</em>"))
    if v2:
        beats = BT.resolve(spec["beats"], ws, cold_dur - .05, F.find)
        if spec.get("duo"):
            canvas.append(duo_layer(spec, ws, cold_dur - .05, hook_end, end_at))
        sfx = sfx_lhm.plan_v2(name, dur, sfx_candidates(cold_dur, hook_end, beats, [s for _w, s, _e in tags], end_at),
                              S.OUT / "assets" / "sfx" / "voice.wav") if SFX_ON else []
    else:
        sfx = sfx_lhm.plan(name, dur, cold_dur, hook_end, [s for _w, s, _e in tags], zooms, jumps, round(dur - END_S, 3),
                           S.OUT / "assets" / "sfx" / "voice.wav") if SFX_ON else []
    caps = lhm_captions(ws, dur, spec["tones"], {**CENSORED, **spec.get("fix", {})}, CAPTION_TOP)
    video = (f'<video id="v0" class="clip" src="assets/video/{cut.name}" muted playsinline data-start="0" '
             f'data-duration="{dur:.3f}" data-media-start="0" data-track-index="0" data-volume="0" style="left:0"></video>')
    voice = (f'<audio id="voice0" src="assets/sfx/voice.wav" data-start="0" data-duration="{dur:.3f}" data-media-start="0" '
             f'data-track-index="3" data-volume="1" data-audio-group="master"></audio>')
    cam, card_css = card_camera(dur, zooms, windows, cold_dur, jumps)
    if v2:
        cam, log = CAM.camera(dur, cold_dur, shots, jumps, beats, BT.reactions(shots), head_track(n, segs))
        print("\n".join(log))
    css = (pro.PRO_CSS + f"\n:root {{ --dur-all: {dur}s; }}\n" + house_style.HOUSE_CSS + house_style.topbar_css(BAR)
           + K.MOTION_CSS + G.GX_CSS + G.GX_PREMIUM_CSS + OPB_CSS + card_css + LHM_CSS
           + (LHM_V2_CSS if v2 else "")).replace(G.ACCENT, ACCENT)
    html = S.page(name.replace("_", "-"), name, dur, {"A": [video]}, {"A": cam}, [], caps + "\n" + "\n".join(canvas),
                  voice + "\n" + S.sfx_tags(sfx), f"<span>{BAR}</span>", css, windows=True)
    (S.OUT / "index.html").write_text(html, encoding="utf-8")
    print(f"  {len(jumps)} zooms de coupe")
    print(f"{name}/index.html écrit, {duration(src):.1f} s → {dur:.1f} s (ouverture {cold_dur:.1f} s), {len(bleeps)} bips, "
          f"{len(zooms)} zooms, {len(panels)} schémas, {len(sfx)} sons")


def dry_run(n) -> None:
    """Texte monté (avec ses instants), fenêtres des schémas et durée, sans rien écrire : à lire avant de rendre un clip."""
    spec = CLIPS[n]
    raw_words = caption_words(n, source_words(n))
    cold, main = segments(n)
    segs = cold + main
    tail = spec.get("tail", 0.0)
    dur, cold_dur = round(sum(b - a for a, b in segs) + tail, 3), round(sum(b - a for a, b in cold), 3)
    ws = montage_words(raw_words, segs)
    print(f"== lhm_{clip_id(n)} : {dur:.1f} s (ouverture {cold_dur:.1f} s, fin figée {tail:.1f} s)")
    line = []
    for w in ws + [{"text": "", "start": 1e9, "end": 1e9}]:
        if line and w["start"] - line[-1]["end"] > .3:
            print(f"  [{line[0]['start']:5.1f}] " + " ".join(x["text"] for x in line))
            line = []
        line.append(w)

    def at(phrase: str, after: float = None) -> float:
        return F.find(ws, phrase, cold_dur - .05 if after is None else after)
    at.hook_end = max(HOOK_MIN_S, cold_dur + .4)
    panels = fit_panels(spec["explain"](at), dur, f"lhm_{clip_id(n)}")
    for i, (a, b, _h) in enumerate(panels):
        print(f"  schéma {i + 1} : {a:.1f} → {b:.1f} s ({b - a:.1f} s)")
    src = SOURCE / f"lhm_{source_no(n):02d}.mp4"
    tags = name_tags(n, segs, dur)
    print("  plans : " + ", ".join(f"{p} {a:.1f}-{b:.1f}" for a, b, p in screen_shots(n, segs)))
    print("  étiquettes : " + ", ".join(f"{who} {a:.1f}-{b:.1f}" for who, a, b in tags))
    print("  changements de plan (temps monté) : " + ", ".join(f"{c:.1f}" for c in montage_cuts(src, segs)))
    print(f"  accroche jusqu'à {at.hook_end:.1f} s ; sections : " + ", ".join(f"{a:.1f}-{b:.1f}" for a, b in segs))


def heads_ranges(keys: list) -> None:
    """Plages de l'épisode utilisées par les clips (± 1 s) pour tools/heads_lhm.py : review/heads_ranges.json."""
    ranges = sorted((max(a - 1, 0), b + 1) for k in keys for a, b in sum(segments(k), []))
    merged = []
    for a, b in ranges:
        if merged and a <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], b)
        else:
            merged.append([a, b])
    (S.ROOT / "review" / "heads_ranges.json").write_text(json.dumps(merged), encoding="utf-8")
    print(f"{len(merged)} plages, {sum(b - a for a, b in merged):.0f} s d'épisode")


if __name__ == "__main__":
    if "--heads" in sys.argv:
        heads_ranges([key_of(a) for a in sys.argv[1:] if a != "--heads"])
        sys.exit(0)
    args = [a for a in sys.argv[1:] if a != "--dry"]
    for key in (list(CLIPS) if args == ["all"] else [key_of(a) for a in args]):
        (dry_run if "--dry" in sys.argv else build)(key)
