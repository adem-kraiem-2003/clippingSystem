"""Classement et doublons. L'ordre sert à trier, ce n'est pas un score éditorial : il n'entre jamais dans `clip_score`
et les six facteurs restent visibles séparément."""
from collections.abc import Sequence

import numpy as np

from clipper.gta_config import MomentsConfig
from clipper.gta_moment_intelligence.contracts import (
    AssessedFactors,
    CandidateWindow,
    GtaMoment,
    NarrativeContext,
    RankingFactors,
    VisualAssessment,
)

UNKNOWN_FACTOR = 0.3
UNKNOWN_CLARITY = 0.5
FAMILY_NAMES = {"motion": "mouvement dans le jeu", "shock": "flash lumineux", "audio": "son fort ou soudain",
                "police": "gyrophares", "cut": "changement de plan"}


def percentile_ranks(values: Sequence[float]) -> list[float]:
    if len(values) < 2:
        return [1.0] * len(values)
    array = np.asarray(values)
    return [round(float((array < v).sum() + 0.5 * ((array == v).sum() - 1)) / (len(array) - 1), 3) for v in array]


def _max_z(window: CandidateWindow) -> float:
    return max((e.z for e in window.evidence if e.z is not None), default=0.0)


def _draft(window: CandidateWindow, assessment: VisualAssessment | None, assessor: str, intensity: float,
           config: MomentsConfig, duration: float) -> dict:
    if assessment is None:
        context = NarrativeContext(setup_start=round(max(0.0, window.start - config.context_before_s), 3),
                                   event_start=window.start, peak_time=window.peak,
                                   resolution_end=round(min(duration, window.end + config.context_after_s), 3))
        factors = AssessedFactors(unexpectedness=round(min(1.0, _max_z(window) / 10), 3),
                                  visual_clarity=UNKNOWN_CLARITY, intensity=intensity,
                                  narrative_completeness=UNKNOWN_FACTOR, standalone_value=UNKNOWN_FACTOR)
        families = ", ".join(FAMILY_NAMES[f] for f in window.families)
        return {"window": window, "category": "unclassified", "assessor": "none", "context": context,
                "factors": factors, "visual_evidence": (),
                "description": f"Signaux concordants ({families}), pic à {window.peak:.1f} s. Pas encore regardé.",
                "interest": round((intensity + factors.unexpectedness) / 2, 3), "visual": UNKNOWN_CLARITY,
                "confidence": round(min(config.unassessed_max_confidence, 0.2 + 0.2 * intensity), 3),
                "format": None, "reason": "Fenêtre retenue par les signaux seuls ; catégorie à confirmer sur les images."}
    context = NarrativeContext(setup_start=assessment.setup_start, event_start=assessment.event_start,
                               peak_time=assessment.peak_time, resolution_end=assessment.resolution_end,
                               before=assessment.before, after=assessment.after)
    return {"window": window, "category": assessment.category, "assessor": assessor, "context": context,
            "factors": assessment.factors, "visual_evidence": assessment.visual_evidence,
            "description": assessment.description, "interest": assessment.gameplay_interest_score,
            "visual": assessment.visual_potential_score, "confidence": assessment.confidence,
            "format": assessment.recommended_clip_format, "reason": assessment.reason}


def _rarity(drafts: list[dict]) -> None:
    seen: dict[str, int] = {}
    for draft in sorted(drafts, key=lambda d: d["context"].peak_time):
        earlier = seen.get(draft["category"], 0)
        seen[draft["category"]] = earlier + 1
        draft["rarity"] = round(0.5 / (1 + earlier) + 0.5 * draft["factors"].intensity, 3)


def _order(draft: dict, config: MomentsConfig) -> float:
    weights = config.ranking_weights.model_dump()
    values = {**draft["factors"].model_dump(), "rarity": draft["rarity"]}
    total = sum(weights.values()) or 1.0
    return sum(weights[name] * values[name] for name in weights) / total


def _bounds(draft: dict) -> tuple[float, float]:
    return draft["context"].setup_start, draft["context"].resolution_end


def _overlap(a: tuple[float, float], b: tuple[float, float]) -> float:
    shared = min(a[1], b[1]) - max(a[0], b[0])
    shorter = min(a[1] - a[0], b[1] - b[0])
    return max(0.0, shared) / shorter if shorter > 0 else 0.0


def _same_moment(kept: dict, other: dict, config: MomentsConfig) -> bool:
    if _overlap(_bounds(kept), _bounds(other)) > config.dedupe_overlap:
        return True
    near = abs(kept["context"].peak_time - other["context"].peak_time) < config.dedupe_peak_gap_s
    if near and kept["category"] == other["category"]:
        return True
    chase_and_crash = {kept["category"], other["category"]} == {"police_chase", "crash_explosion"}
    return chase_and_crash and _overlap(_bounds(kept), _bounds(other)) > 0


def _absorb(kept: dict, other: dict) -> None:
    """Élargit les bornes ; une poursuite qui finit en crash reste une poursuite, avec le crash comme pic."""
    start = min(kept["context"].setup_start, other["context"].setup_start)
    end = max(kept["context"].resolution_end, other["context"].resolution_end)
    peak = kept["context"].peak_time
    if kept["category"] == "crash_explosion" and other["category"] == "police_chase":
        kept["category"], kept["format"] = "police_chase", kept["format"]
    crash = other if other["category"] == "crash_explosion" else kept if kept["category"] == "crash_explosion" else None
    if crash is not None and "police_chase" in (kept["category"], other["category"]):
        peak = crash["context"].peak_time
    event = min(max(kept["context"].event_start, start), peak)
    kept["context"] = kept["context"].model_copy(update={"setup_start": start, "event_start": event,
                                                         "peak_time": peak, "resolution_end": end})
    kept["absorbed"] = kept.get("absorbed", []) + [other["window"].window_id]


def build_moments(judged: Sequence[tuple[CandidateWindow, VisualAssessment | None, str]],
                  all_windows: Sequence[CandidateWindow], config: MomentsConfig, duration: float) -> list[GtaMoment]:
    strengths = [w.strength for w in all_windows]
    ranks = dict(zip((w.window_id for w in all_windows), percentile_ranks(strengths)))
    drafts = [_draft(window, assessment, assessor, ranks.get(window.window_id, 1.0), config, duration)
              for window, assessment, assessor in judged]
    _rarity(drafts)
    ordered = sorted(drafts, key=lambda d: (-_order(d, config), d["context"].peak_time))
    kept: list[dict] = []
    for draft in ordered:
        target = next((k for k in kept if _same_moment(k, draft, config)), None)
        if target is None:
            kept.append(draft)
        else:
            _absorb(target, draft)
    moments = []
    for rank, draft in enumerate(kept, start=1):
        window, context = draft["window"], draft["context"]
        evidence = tuple(e for e in window.evidence)
        moments.append(GtaMoment(
            moment_id=f"gtam_{rank:04d}", window_id=window.window_id, rank=rank, start_time=context.setup_start,
            end_time=context.resolution_end, category=draft["category"], description=draft["description"],
            visual_evidence=draft["visual_evidence"], signal_evidence=evidence,
            gameplay_interest_score=draft["interest"], visual_potential_score=draft["visual"],
            confidence=draft["confidence"],
            ranking_factors=RankingFactors(**draft["factors"].model_dump(), rarity=draft["rarity"]),
            narrative_context=context, recommended_clip_format=draft["format"], reason=draft["reason"],
            assessor=draft["assessor"]))
    return moments
