"""Vérification sémantique des prédictions du chat (révision R4).

Une prédiction n'est `confirmed` que si les cinq contrôles passent :
1. antériorité : le message précède le début de l'événement ;
2. même chose prédite : l'action du message correspond à la catégorie du moment (lexique de la configuration) ;
3. spécificité : la même idée ne tournait pas déjà en boucle juste avant (`prior_similar`) ;
4. confirmation indépendante : revue visuelle des images (moment évalué) ou transcription du streamer, jamais le
   chat ni un agent seul ;
5. fenêtre plausible : l'événement arrive dans l'horizon après le message.
Sinon : `contradicted` (l'événement contraire est attesté), `ambiguous` (événement trouvé, contrôle manquant) ou
`unconfirmed` (rien de correspondant dans l'horizon). Seul `confirmed` peut porter un clip CHAT_PREDICTION.
"""
from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

from clipper.chat_features import lexicon_regex
from clipper.chat_models import ChatFeatures, PredictionCandidate
from clipper.gta_config import GtaConfig
from clipper.gta_moment_intelligence.contracts import GtaMoment
from clipper.jsonio import write_json_atomic

CHECKS_FILE = "prediction_checks.json"
Verdict = Literal["confirmed", "unconfirmed", "contradicted", "ambiguous"]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Check(_Strict):
    passed: bool
    detail: Annotated[str, Field(max_length=300)]


class PredictionEvent(_Strict):
    moment_id: str | None
    event_start: float
    category: str | None
    source: Literal["visual", "transcript"]
    evidence: Annotated[str, Field(max_length=300)]


class PredictionCheck(_Strict):
    message_id: Annotated[str, Field(pattern=r"^c_\d{6}$")]
    t: float
    text: str
    actions: tuple[str, ...]
    verdict: Verdict
    checks: dict[Literal["anteriority", "same_thing", "specificity", "independent", "window"], Check]
    event: PredictionEvent | None


class PredictionChecks(_Strict):
    schema_version: Literal[1] = 1
    available: bool
    reason: str | None = None
    checks: tuple[PredictionCheck, ...] = ()


def _spoken(words: Sequence[dict], start: float, end: float, terms: Sequence[str]) -> tuple[float, str] | None:
    regex = lexicon_regex(terms)
    inside = [w for w in words if start <= w["start"] <= end]
    text, spans, cursor = [], [], 0
    for word in inside:
        token = word["word"].strip()
        spans.append((cursor, word))
        text.append(token)
        cursor += len(token) + 1
    joined = " ".join(text)
    match = regex.search(joined)
    if not match:
        return None
    word = next(w for offset, w in reversed(spans) if offset <= match.start())
    return word["start"], f"{word['id']} « {match.group(0)} »"


def check_prediction(prediction: PredictionCandidate, moments: Sequence[GtaMoment], words: Sequence[dict],
                     config: GtaConfig) -> PredictionCheck:
    selection, lexicon = config.selection, config.chat.lexicon
    categories = {c for action in prediction.actions for c in selection.action_categories.get(action, ())}
    terms = [term for action in prediction.actions for term in lexicon.actions.get(action, ())]
    opposite_terms = [term for action in prediction.actions for other in selection.opposite_actions.get(action, ())
                      for term in lexicon.actions.get(other, ())]
    horizon = prediction.horizon_end
    later = [m for m in moments if prediction.t < m.narrative_context.event_start <= horizon]
    matching = [m for m in later if m.category in categories]
    assessed = [m for m in matching if m.assessor != "none"]
    unwatched = [m for m in later if m.assessor == "none"]  # quelque chose se passe, pas encore regardé
    event = None
    if assessed:
        best = min(assessed, key=lambda m: m.narrative_context.event_start)
        event = PredictionEvent(moment_id=best.moment_id, event_start=best.narrative_context.event_start,
                                category=best.category, source="visual",
                                evidence=f"{best.moment_id} ({best.category}) : {best.description}"[:300])
    said = _spoken(words, prediction.t, horizon + selection.confirmation_after_s, terms) if terms else None
    if event is None and said is not None:
        event = PredictionEvent(moment_id=None, event_start=said[0], category=None, source="transcript",
                                evidence=f"le streamer dit {said[1]}")
    contrary = _spoken(words, prediction.t, horizon + selection.confirmation_after_s, opposite_terms) \
        if opposite_terms else None
    start = event.event_start if event else None
    checks = {
        "anteriority": Check(passed=start is not None and prediction.t < start,
                             detail=f"message à {prediction.t:.1f} s, événement à {start:.1f} s" if start is not None
                             else "aucun événement après le message"),
        "same_thing": Check(passed=event is not None,
                            detail=f"{', '.join(prediction.actions)} ↔ {event.category or 'mot du streamer'}" if event
                            else f"aucun moment de catégorie {', '.join(sorted(categories)) or '?'} ni mot correspondant"),
        "specificity": Check(passed=prediction.prior_similar <= selection.max_prior_similar,
                             detail=f"{prediction.prior_similar} messages sur la même action juste avant "
                                    f"(maximum {selection.max_prior_similar})"),
        "independent": Check(passed=event is not None and (event.source == "visual" or said is not None),
                             detail=event.evidence if event else (
                                 f"{unwatched[0].moment_id} pas encore regardé (/gta-moments)" if unwatched
                                 else "aucune confirmation par les images ni par le streamer")),
        "window": Check(passed=start is not None and start - prediction.t <= config.chat.prediction_horizon_s,
                        detail=f"horizon {config.chat.prediction_horizon_s:.0f} s"),
    }
    if contrary is not None and event is None:
        verdict: Verdict = "contradicted"
        checks["same_thing"] = Check(passed=False, detail=f"le contraire est dit : {contrary[1]}")
    elif all(c.passed for c in checks.values()):
        verdict = "confirmed"
    elif event is not None or unwatched:
        verdict = "ambiguous"
    else:
        verdict = "unconfirmed"
    return PredictionCheck(message_id=prediction.message_id, t=prediction.t, text=prediction.text,
                           actions=prediction.actions, verdict=verdict, checks=checks, event=event)


def check_predictions(project_dir: Path, features: ChatFeatures, moments: Sequence[GtaMoment],
                      words: Sequence[dict], config: GtaConfig) -> PredictionChecks:
    if not features.available:
        result = PredictionChecks(available=False, reason="chat indisponible")
    else:
        result = PredictionChecks(available=True, checks=tuple(check_prediction(p, moments, words, config)
                                                               for p in features.predictions))
    (project_dir / "signals").mkdir(exist_ok=True)
    write_json_atomic(project_dir / "signals" / CHECKS_FILE, result.model_dump(mode="json"))
    return result
