"""Carte des moments d'un clip LHM (version 2 du montage) : ce qui se passe dans la conversation, en temps monté.

  - moments annotés dans CLIPS (« beats ») : (phrase dite, nature, intensité 1-3), nature parmi
    « statement » (affirmation forte), « payoff » (chute, révélation), « emotion », « humor », « shock » (phrase choquante
    ou folle suivie d'une vraie pause : le « faah », au plus un par clip et pas dans tous) ;
    chaque phrase est retrouvée dans les mots montés, avec le début et la fin de la phrase qui la contient ;
  - réactions : plan court de la personne qui écoute, entre deux plans de celle qui parle ;
  - flashs : plans de moins de FLASH_S secondes laissés par une coupe ;
  - bords : début et fin de chaque morceau de source (mot coupé, début du mot suivant).
Aucune décision de rendu ici : camera_lhm.py, sfx_lhm.py et build_lhm.py s'en servent."""
from dataclasses import dataclass

GAP_S = .45             # silence qui sépare deux phrases
MAX_BACK, MAX_FORWARD = 4.0, 3.5
FLASH_S = .35
REACTION_MAX_S = 2.5
SPEECH_DB = -45          # au-dessus : on coupe dans de la parole


@dataclass
class Beat:
    kind: str
    intensity: int
    phrase: str
    t0: float           # début de la phrase qui contient le moment
    tw: float           # premier mot du moment
    t1: float           # fin de la phrase


def _ends_sentence(text: str) -> bool:
    return text.rstrip().endswith((".", "?", "!"))


def resolve(spec: list, ws: list, after: float, find) -> list:
    """Moments annotés → Beat en temps monté (find = build_free.find : premier passage de la phrase après `after`)."""
    out = []
    for phrase, kind, intensity in spec:
        tw = find(ws, phrase, after)
        k = next(i for i, w in enumerate(ws) if abs(w["start"] - tw) < 1e-6)
        k0 = k
        while k0 > 0 and not _ends_sentence(ws[k0 - 1]["text"]) and ws[k0]["start"] - ws[k0 - 1]["end"] < GAP_S \
                and tw - ws[k0 - 1]["start"] <= MAX_BACK:
            k0 -= 1
        k1 = k
        while k1 < len(ws) - 1 and not _ends_sentence(ws[k1]["text"]) and ws[k1 + 1]["start"] - ws[k1]["end"] < GAP_S \
                and ws[k1 + 1]["end"] - tw <= MAX_FORWARD:
            k1 += 1
        out.append(Beat(kind, intensity, phrase, ws[k0]["start"], tw, ws[k1]["end"]))
        after = tw + .01
    return out


def reactions(shots: list) -> list:
    """Plans de réaction (début, fin, qui) : plan court d'une personne entre deux plans de l'autre."""
    out = []
    for prev, cur, nxt in zip(shots, shots[1:], shots[2:]):
        if cur[2] not in ("wide", prev[2]) and prev[2] == nxt[2] != "wide" and cur[1] - cur[0] <= REACTION_MAX_S:
            out.append(cur)
    return out


def flashes(shots: list) -> list:
    """Plans de moins de FLASH_S s (début, fin, qui) : une image d'un autre plan glissée entre deux coupes."""
    return [s for s in shots if s[1] - s[0] < FLASH_S]


def edges(raw: list, segs: list, level=None) -> list:
    """Problèmes aux bords des morceaux de source : mot coupé à la fin, mot commencé avant la coupe. Les instants de Whisper
    sont souvent décalés de 0,2 à 0,4 s : avec `level(t)` (niveau sonore en dB), un bord n'est signalé que si le son est
    encore de la parole à la coupe (au-dessus de SPEECH_DB)."""
    problems = []
    for a, b in segs:
        inside = [w for w in raw if a <= w["start"] < b]
        if not inside:
            continue
        last, first = inside[-1], inside[0]
        if last["end"] > b + .05 and (level is None or level(b) > SPEECH_DB):
            problems.append(f"{b:.2f} : « {last['text']} » coupé ({last['end'] - b:.2f} s perdus)")
        before = [w for w in raw if w["end"] <= a + .02 and w["end"] > a - .3]
        if first["start"] < a - .05 and not before and (level is None or level(a) > SPEECH_DB):
            problems.append(f"{a:.2f} : « {first['text']} » commencé avant la coupe")
    return problems
