"""Fidélité du texte affiché : chaque mot écrit à l'écran doit venir de ce qui est dit.

Les cartes (B-roll) et les textes portés par les motions (libellés d'items, barres, lignes de titre, annotations…)
affichent des mots que le présentateur prononce au même instant. Le vérificateur tolère ponctuation, casse, pluriels,
fautes de frappe proches et les nombres écrits différemment (« 9,700 » ≡ « nine thousand seven hundred ») ; tout autre
manque est une erreur, sauf « paraphrase » déclaré sur l'entrée (reformulation volontaire → simple avertissement).
"""
import re
from collections.abc import Sequence
from difflib import SequenceMatcher

FUZZY_MIN = 0.84
MIN_IMAGE_S = 1.5
OVERLAY_REUSE_S = 10.0
_TOKEN = re.compile(r"[a-z0-9']+")
_GROUPING = re.compile(r"(?<=\d),(?=\d)")
_NUMBER_VALUES = {
    "zero": 0.0, "one": 1.0, "two": 2.0, "three": 3.0, "four": 4.0, "five": 5.0, "six": 6.0, "seven": 7.0,
    "eight": 8.0, "nine": 9.0, "ten": 10.0, "eleven": 11.0, "twelve": 12.0, "thirteen": 13.0, "fourteen": 14.0,
    "fifteen": 15.0, "sixteen": 16.0, "seventeen": 17.0, "eighteen": 18.0, "nineteen": 19.0,
    "twenty": 20.0, "thirty": 30.0, "forty": 40.0, "fifty": 50.0, "sixty": 60.0, "seventy": 70.0,
    "eighty": 80.0, "ninety": 90.0, "hundred": 100.0, "thousand": 1_000.0, "million": 1_000_000.0,
    "billion": 1_000_000_000.0, "half": 0.5, "double": 2.0, "triple": 3.0,
}

# Champs de texte stricts par gabarit de motion : ce qui est affiché doit venir de la parole. Les champs décoratifs
# (titre de cadre, kickers, sigles, en-tête, coordonnées…) sont exclus par construction.
MOTION_TEXT_FIELDS: dict[str, tuple[str, ...]] = {
    "checklist": ("items.label",),
    "chart_grow": ("bars.label", "bars.text"),
    "headline_wipe": ("lines",),
    "glass_type": ("text",),
    "orbit": ("items.label",),
    "ui_world": ("cards.text",),
    "phone_mockup": ("items.title", "items.text"),
    "paper_cut": ("title", "subtitle"),
    "cover_story": ("headline", "lines.text"),
    "doodle_boil": ("marks.label",),
}


def normalise(text: str) -> list[str]:
    """Mots normalisés : minuscule, séparateurs de milliers fusionnés, possessifs et pluriels allégés."""
    merged = _GROUPING.sub("", text.lower())
    tokens = []
    for token in _TOKEN.findall(merged):
        if token.endswith("'s"):
            token = token[:-2]
        if len(token) > 3 and token.endswith("s") and not token.endswith("ss"):
            token = token[:-1]
        tokens.append(token)
    return tokens


def _number_value(tokens: Sequence[str], start: int) -> tuple[float, int] | None:
    """Valeur d'une suite de nombres écrits en toutes lettres commençant à `start` (ex. nine thousand)."""
    total, current, count, i = 0.0, 0.0, 0, start
    while i < len(tokens) and (value := _NUMBER_VALUES.get(tokens[i])) is not None:
        if value >= 1_000:
            total += (current if current else 1) * value
            current = 0.0
        elif value == 100:
            current = (current if current else 1) * value
        else:
            current += value
        i += 1
        count += 1
    return (total + current, i) if count else None


def _values(tokens: Sequence[str]) -> set[float]:
    """Toutes les valeurs numériques lisibles dans une liste de mots (chiffres et nombres en lettres)."""
    values: set[float] = set()
    for start in range(len(tokens)):
        if tokens[start].isdigit():
            values.add(float(tokens[start]))
        parsed = _number_value(tokens, start)
        if parsed is not None:
            values.add(parsed[0])
    return values


def _close(a: str, b: str) -> bool:
    if a == b:
        return True
    if len(a) < 4 or abs(len(a) - len(b)) > 2:
        return False
    return SequenceMatcher(None, a, b).ratio() >= FUZZY_MIN


def _clear_number_runs(tokens: list[str], spoken_values: set[float]) -> list[str]:
    """Retire les nombres en lettres dont la valeur est dite autrement (chiffres ou toutes lettres)."""
    kept, index = [], 0
    while index < len(tokens):
        parsed = _number_value(tokens, index) if tokens[index] in _NUMBER_VALUES else None
        if parsed is not None and parsed[0] in spoken_values:
            index = parsed[1]
            continue
        kept.append(tokens[index])
        index += 1
    return kept


def check_texts(label: str, texts: Sequence[str], spoken_lines: Sequence[str],
                paraphrase: bool = False) -> tuple[list[str], list[str]]:
    """Vérifie chaque texte affiché contre ce qui est dit exactement à ce moment `(erreurs, avertissements)`."""
    spoken = normalise(" ".join(spoken_lines))
    vocabulary = set(spoken)
    spoken_values = _values(spoken)
    errors, warnings = [], []
    for text in texts:
        written = normalise(text)
        if not written:
            continue
        missing = []
        for token in written:
            if token in vocabulary:
                continue
            if token.isdigit() and float(token) in spoken_values:
                continue
            if len(token) >= 4 and any(_close(token, other) for other in vocabulary):
                continue
            missing.append(token)
        missing = _clear_number_runs(missing, spoken_values)
        if not missing:
            continue
        shown = text if len(text) <= 40 else f"{text[:40]}…"
        message = (f"{label} : texte « {shown} » non fidèle aux mots dits (absents : {', '.join(missing)}) — "
                   f"déclarer « paraphrase » si la reformulation est volontaire")
        (warnings if paraphrase else errors).append(message)
    return errors, warnings


def motion_texts(motion_type: str, params: dict) -> list[str]:
    """Extraits les textes stricts d'un gabarit de motion ; gabarit inconnu ou champ absent → rien à vérifier."""
    texts: list[str] = []
    for field in MOTION_TEXT_FIELDS.get(motion_type, ()):
        head, _, leaf = field.partition(".")
        items = params.get(head)
        if leaf:
            for entry in items or ():
                if isinstance(entry, dict) and isinstance(entry.get(leaf), str) and entry[leaf].strip():
                    texts.append(entry[leaf])
        elif isinstance(items, str) and items.strip():
            texts.append(items)
        elif isinstance(items, list):
            texts.extend(value for value in items if isinstance(value, str) and value.strip())
    return texts
