"""Mesures déterministes du chat (aucun modèle) : pics de réaction collective, anti-spam, questions auxquelles le
streamer répond, candidats prédictions (sans verdict).

Règles :
- une réaction se compte en **auteurs distincts**, jamais en messages : un spammeur ne pèse qu'un auteur ;
- un pic exige assez d'auteurs distincts et un rapport net à la ligne de base des minutes précédentes ;
- les textes sont lus tels quels, jamais réécrits ; seule leur comparaison au lexique est normalisée.
"""
import bisect
import itertools
import math
import re
import statistics
from collections import Counter, defaultdict
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

from clipper.chat_ingest import ChatError, load_messages
from clipper.chat_models import (
    ChatFeatures,
    ChatMessage,
    ChatQuestion,
    ChatStats,
    ChatWindow,
    DominantReaction,
    PredictionCandidate,
    ReactionCounts,
)
from clipper.gta_config import REACTION_CLASSES, ChatConfig
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import load_project, save_project, with_stage

FEATURES_FILE = "chat_features.json"
MIXED_RATIO = 0.8
MIN_HISTORY_SHARE = 0.2
MIN_QUESTION_WORDS = 3
WORD = re.compile(r"[^\W_]+(?:'[^\W_]+)?", re.UNICODE)
STOPWORDS = frozenset("""
about after again also been before being could does doing done from have just like make more much need only over
really should some than that their them then there these they this those very want what when where which while
will with would your yours you're dont don't cant can't gonna going know think chat stream streamer bro guys
""".split())


def term_pattern(term: str) -> str:
    """Motif d'un terme du lexique, tolérant les lettres répétées (« loool » = « lol », « ooof » = « oof »)."""
    parts = []
    for char, group in itertools.groupby(term.lower()):
        count = len(list(group))
        if char.isspace():
            parts.append(r"\s+")
        elif char.isalnum():
            parts.append(re.escape(char) + ("+" if count == 1 else f"{{{count},}}"))
        else:
            parts.append(re.escape(char * count))
    return "".join(parts)


def lexicon_regex(terms: Iterable[str]) -> re.Pattern[str]:
    patterns = sorted({term_pattern(term) for term in terms if term.strip()}, key=len, reverse=True)
    return re.compile(r"(?<!\w)(?:" + "|".join(patterns) + r")(?!\w)", re.IGNORECASE)


@dataclass(frozen=True)
class Lexicon:
    reactions: dict[str, re.Pattern[str]]
    markers: tuple[re.Pattern[str], ...]
    actions: dict[str, re.Pattern[str]]
    question_words: frozenset[str]

    @classmethod
    def from_config(cls, config: ChatConfig) -> "Lexicon":
        lexicon = config.lexicon
        return cls(reactions={name: lexicon_regex(terms) for name, terms in lexicon.reactions.items() if terms},
                   markers=tuple(re.compile(p, re.IGNORECASE) for p in lexicon.prediction_markers),
                   actions={name: lexicon_regex(terms) for name, terms in lexicon.actions.items() if terms},
                   question_words=frozenset(word.lower() for word in lexicon.question_words))

    def reactions_of(self, text: str) -> set[str]:
        return {name for name, regex in self.reactions.items() if regex.search(text)}

    def actions_of(self, text: str) -> tuple[str, ...]:
        return tuple(sorted(name for name, regex in self.actions.items() if regex.search(text)))


def words_of(text: str) -> list[str]:
    return [word.lower() for word in WORD.findall(text.replace("’", "'"))]


def _stem(word: str) -> str:
    return word[:-1] if len(word) > 4 and word.endswith("s") else word


def content_terms(text: str, question_words: frozenset[str]) -> set[str]:
    return {_stem(w) for w in words_of(text) if len(w) >= 4 and w not in STOPWORDS and w not in question_words}


def is_question(text: str, question_words: frozenset[str]) -> bool:
    """Un « ? » dans une vraie phrase (trois mots au moins : « ??? » seul est de la surprise, pas une question)."""
    return "?" in text and len(words_of(text)) >= MIN_QUESTION_WORDS


# --- Fenêtres ----------------------------------------------------------------------------------------------------

def spam_ids(messages: Sequence[ChatMessage], config: ChatConfig, window_s: float) -> set[str]:
    """Messages en trop d'un même auteur dans une fenêtre, ou répétés à l'identique en peu de temps."""
    spam: set[str] = set()
    per_window: Counter = Counter()
    last_text: dict[str, tuple[str, float]] = {}
    for message in messages:
        window = int(message.t // window_s)
        per_window[(message.author, window)] += 1
        normalised = " ".join(words_of(message.text)) or message.text.strip()
        previous = last_text.get(message.author)
        repeated = previous is not None and previous[0] == normalised and message.t - previous[1] <= config.repeat_window_s
        if per_window[(message.author, window)] > config.max_messages_per_author or repeated:
            spam.add(message.id)
        last_text[message.author] = (normalised, message.t)
    return spam


def _dominant(counts: dict[str, int]) -> DominantReaction:
    ranked = sorted(counts.values(), reverse=True)
    if not ranked or ranked[0] == 0:
        return "none"
    if len(ranked) > 1 and ranked[1] > 0 and ranked[1] >= MIXED_RATIO * ranked[0]:
        return "mixed"
    return max(counts, key=lambda name: counts[name])  # type: ignore[return-value]


@dataclass(frozen=True)
class WindowMeasure:
    index: int
    start: float
    end: float
    messages: tuple[ChatMessage, ...]
    unique_authors: int
    spam: int
    top_author_share: float
    reactions: dict[str, int]
    baseline: float
    surge: float


def measure_windows(messages: Sequence[ChatMessage], duration: float, config: ChatConfig, lexicon: Lexicon,
                    spam: set[str]) -> list[WindowMeasure]:
    window_s = config.window_s
    count = max(1, math.ceil(duration / window_s))
    grouped: dict[int, list[ChatMessage]] = defaultdict(list)
    for message in messages:
        grouped[min(int(message.t // window_s), count - 1)].append(message)
    history = max(1, round(config.baseline_s / window_s))
    authors_per_window = [len({m.author for m in grouped.get(i, [])}) for i in range(count)]
    overall = float(statistics.median(authors_per_window))
    measures = []
    for index in range(count):
        inside = grouped.get(index, [])
        if not inside:
            continue
        authors = Counter(m.author for m in inside)
        reacting: dict[str, set[str]] = {name: set() for name in REACTION_CLASSES}
        for message in inside:
            for name in lexicon.reactions_of(message.text):
                reacting[name].add(message.author)
        previous = authors_per_window[max(0, index - history):index]
        # Début du live : trop peu d'historique, la ligne de base est la médiane de tout le VOD.
        baseline = float(statistics.median(previous)) if len(previous) >= history * MIN_HISTORY_SHARE else overall
        measures.append(WindowMeasure(
            index=index, start=round(index * window_s, 3), end=round(min((index + 1) * window_s, duration), 3),
            messages=tuple(inside), unique_authors=len(authors), spam=sum(m.id in spam for m in inside),
            top_author_share=round(max(authors.values()) / len(inside), 3),
            reactions={name: len(found) for name, found in reacting.items()}, baseline=baseline,
            surge=round(len(authors) / max(baseline, 1.0), 3)))
    return measures


def _merge(group: Sequence[WindowMeasure], number: int, lexicon: Lexicon, spam: set[str]) -> ChatWindow:
    messages = [m for measure in group for m in measure.messages]
    authors = Counter(m.author for m in messages)
    reacting: dict[str, set[str]] = {name: set() for name in REACTION_CLASSES}
    for message in messages:
        for name in lexicon.reactions_of(message.text):
            reacting[name].add(message.author)
    counts = {name: len(found) for name, found in reacting.items()}
    unique = len(authors)
    return ChatWindow(window_id=f"cw_{number:04d}", start=group[0].start, end=group[-1].end, messages=len(messages),
                      unique_authors=unique, spam_messages=sum(m.id in spam for m in messages),
                      top_author_share=round(max(authors.values()) / len(messages), 3),
                      baseline_authors=group[0].baseline, surge=max(measure.surge for measure in group),
                      reaction_authors=ReactionCounts(**counts),
                      convergence=round(max(counts.values()) / unique, 3) if unique else 0.0,
                      dominant_reaction=_dominant(counts), message_ids=tuple(m.id for m in messages))


def find_peaks(measures: Sequence[WindowMeasure], duration: float, config: ChatConfig, lexicon: Lexicon,
               spam: set[str]) -> list[ChatWindow]:
    hot = [m for m in measures if m.unique_authors >= config.min_unique_authors and m.surge >= config.surge_ratio]
    groups: list[list[WindowMeasure]] = []
    for measure in hot:
        if groups and groups[-1][-1].index == measure.index - 1:
            groups[-1].append(measure)
        else:
            groups.append([measure])
    limit = max(1, math.ceil(config.max_peaks_per_hour * duration / 3600))
    strongest = sorted(groups, key=lambda g: (-max(m.unique_authors for m in g), -max(m.surge for m in g),
                                              g[0].start))[:limit]
    ordered = sorted(strongest, key=lambda g: g[0].start)
    return [_merge(group, number, lexicon, spam) for number, group in enumerate(ordered, start=1)]


# --- Questions et prédictions -------------------------------------------------------------------------------------

def answered_questions(messages: Sequence[ChatMessage], words: Sequence[dict] | None, config: ChatConfig,
                       lexicon: Lexicon, spam: set[str]) -> tuple[int, list[ChatQuestion]]:
    questions = [m for m in messages if m.id not in spam and is_question(m.text, lexicon.question_words)]
    if not words:
        return len(questions), []
    spoken = sorted((w["start"], w["id"], _stem(token)) for w in words for token in words_of(w["word"])[:1])
    starts = [start for start, _, _ in spoken]
    answered = []
    for question in questions:
        terms = content_terms(question.text, lexicon.question_words)
        if len(terms) < config.min_shared_terms:
            continue
        first, last = bisect.bisect_right(starts, question.t), bisect.bisect_right(starts, question.t + config.answer_window_s)
        later = [(start, word_id, term) for start, word_id, term in spoken[first:last] if term in terms]
        shared = sorted({term for _, _, term in later})
        if len(shared) >= config.min_shared_terms:
            first = min(later)
            answered.append(ChatQuestion(message_id=question.id, t=question.t, text=question.text,
                                         answered_at=round(first[0], 3), answer_word_id=first[1],
                                         shared_terms=tuple(shared)))
    return len(questions), answered


def prediction_candidates(messages: Sequence[ChatMessage], config: ChatConfig, lexicon: Lexicon,
                          spam: set[str]) -> list[PredictionCandidate]:
    """Messages « il va se crasher » : formule d'anticipation + action GTA. `prior_similar` compte les messages qui
    parlaient déjà de la même action juste avant (une idée répétée en boucle n'est pas une prédiction, R4)."""
    actions_per_message = [lexicon.actions_of(m.text) for m in messages]
    mentions: dict[str, list[tuple[float, int]]] = defaultdict(list)
    for index, (message, actions) in enumerate(zip(messages, actions_per_message)):
        for action in actions:
            mentions[action].append((message.t, index))

    def prior_mentions(t: float, actions: tuple[str, ...]) -> int:
        earlier: set[int] = set()
        for action in actions:
            found = mentions[action]
            low = bisect.bisect_left(found, (t - config.similar_lookback_s, -1))
            high = bisect.bisect_left(found, (t, -1))
            earlier.update(index for _, index in found[low:high])
        return len(earlier)

    candidates = []
    for message, actions in zip(messages, actions_per_message):
        if message.id in spam or not actions:
            continue
        marker = next((match.group(0) for regex in lexicon.markers if (match := regex.search(message.text))), None)
        if not marker:
            continue
        prior = prior_mentions(message.t, actions)
        candidates.append(PredictionCandidate(message_id=message.id, t=message.t, text=message.text, marker=marker,
                                              actions=actions, prior_similar=prior,
                                              horizon_end=round(message.t + config.prediction_horizon_s, 3)))
    return candidates


# --- Entrée ------------------------------------------------------------------------------------------------------

def analyse_messages(messages: Sequence[ChatMessage], duration: float, config: ChatConfig,
                     words: Sequence[dict] | None = None) -> ChatFeatures:
    lexicon = Lexicon.from_config(config)
    ordered = sorted(messages, key=lambda m: (m.t, m.id))
    spam = spam_ids(ordered, config, config.window_s)
    measures = measure_windows(ordered, duration, config, lexicon, spam)
    asked, answered = answered_questions(ordered, words, config, lexicon, spam)
    stats = ChatStats(messages=len(ordered), authors=len({m.author for m in ordered}), spam_messages=len(spam),
                      questions=asked, windows_with_chat=len(measures))
    return ChatFeatures(available=True, window_s=config.window_s, baseline_s=config.baseline_s, stats=stats,
                        peaks=tuple(find_peaks(measures, duration, config, lexicon, spam)),
                        answered_questions=tuple(answered),
                        predictions=tuple(prediction_candidates(ordered, config, lexicon, spam)))


def compute_chat_features(project_dir: Path, config: ChatConfig) -> ChatFeatures:
    """Écrit signals/chat_features.json. Sans chat importé, le document dit « indisponible » et la chaîne continue."""
    project = load_project(project_dir)
    signals_dir = project_dir / "signals"
    signals_dir.mkdir(exist_ok=True)
    messages = load_messages(signals_dir)
    if messages is None:
        features = ChatFeatures(available=False, reason="aucun chat importé (`clipper chat import`)",
                                window_s=config.window_s, baseline_s=config.baseline_s)
    else:
        words_path = project_dir / "transcript" / "words.json"
        words = read_json(words_path) if words_path.is_file() else None
        features = analyse_messages(messages, project.media.duration_s, config, words)
    write_json_atomic(signals_dir / FEATURES_FILE, features.model_dump(mode="json"))
    details = {"available": features.available, "peaks": len(features.peaks),
               "predictions": len(features.predictions)}
    save_project(project_dir, with_stage(project, "chat_features", details))
    return features


def load_features(project_dir: Path) -> ChatFeatures:
    path = project_dir / "signals" / FEATURES_FILE
    if not path.is_file():
        raise ChatError("mesures du chat absentes : lancer d'abord `clipper chat analyze`")
    return ChatFeatures.model_validate(read_json(path))
