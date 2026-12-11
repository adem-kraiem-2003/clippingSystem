from collections.abc import Sequence
from typing import NamedTuple

from clipper.agent_contracts import Selection
from clipper.agent_text import normalise
from clipper.config import PlanConfig, StrategyConfig
from clipper.editorial import EditorialProfile, claim_violations, context_too_high
from clipper.plan import Clip, ClipPlan, Gap, validate_plan

CONTEXT_LABELS = {"none": "aucun", "low": "faible", "medium": "moyen", "high": "important"}
UNVERIFIED = ("originalité : pas le montage d'un autre clipper ni un contenu recyclé",
              "droits d'utilisation de la source", "fidélité du sens au-delà des citations exactes (jugée par le "
                                                   "Clip Critic, pas prouvée)")
MAX_QUALITY, LEAD_IN_S = 10, 0.5


class Verification(NamedTuple):
    plan: ClipPlan
    kept: dict[str, str]
    excluded: dict[str, list[str]]
    warnings: list[str]


def locate(quote: str, words: Sequence[dict], start: float, end: float) -> float | None:
    target = normalise(quote).replace(" ", "")
    text, offsets = "", {}
    for word in words:
        if start - LEAD_IN_S <= word["start"] < end:
            offsets[len(text)] = word["start"]
            text += normalise(word["word"]).replace(" ", "")
    position = text.find(target) if target else -1
    while position >= 0 and position not in offsets:
        position = text.find(target, position + 1)
    return offsets[position] if position >= 0 else None


def _reason(selection: Selection) -> str:
    c, d = selection.criteria, selection.detection

    def score(value: float | None) -> str:
        return f"{value:.2f}" if value is not None else "-"
    return (f"{selection.reason} | clip_score {selection.clip_score:.2f} (accroche {c.hook:.2f}, autonomie "
            f"{c.standalone:.2f}, valeur {c.value:.2f}, chute {c.payoff:.2f}, rythme {c.pacing:.2f}) | détection : "
            f"humour {score(d.humor_score)}, business {score(d.business_value_score)}, histoire "
            f"{score(d.story_score)}, chaleur {score(d.hot_zone_score)} | {selection.selection_id}")


def to_clip(selection: Selection, clip_id: str) -> Clip:
    quality = max(1, min(MAX_QUALITY, round(selection.clip_score * MAX_QUALITY)))
    return Clip(id=clip_id, start=round(selection.start, 3), end=round(selection.end, 3), hook=selection.hook,
                topic=selection.topic, reason=_reason(selection),
                context_needed=CONTEXT_LABELS[selection.context_needed], estimated_quality=quality,
                title=selection.title, caption=selection.title, text_overlay=selection.hook)


def _blocking(selection: Selection, profile: EditorialProfile) -> list[str]:
    problems = claim_violations(profile, (selection.hook, selection.title))
    if context_too_high(profile, selection.context_needed):
        problems.append(f"contexte nécessaire « {selection.context_needed} » au-delà de "
                        f"« {profile.blocking.max_context_needed} »")
    return problems


def _plan(selections: Sequence[Selection], source: str, words: Sequence[dict], gaps: Sequence[Gap],
          duration: float, config: PlanConfig) -> tuple[ClipPlan, list]:
    clips = tuple(to_clip(s, f"clip_{i:03d}") for i, s in enumerate(selections, start=1))
    return validate_plan(ClipPlan(source=source, clips=clips), words, gaps, duration, config)


def verify(selections: Sequence[Selection], source: str, words: Sequence[dict], gaps: Sequence[Gap], duration: float,
           plan_config: PlanConfig, strategy: StrategyConfig, profile: EditorialProfile) -> Verification:
    excluded: dict[str, list[str]] = {}
    survivors = []
    for selection in sorted(selections, key=lambda s: s.start):
        problems = _blocking(selection, profile)
        if problems:
            excluded[selection.selection_id] = problems
        else:
            survivors.append(selection)
    checked, issues = _plan(survivors, source, words, gaps, duration, plan_config)
    errors = {i.clip_id for i in issues if i.level == "error"}
    passing = []
    for selection, clip in zip(survivors, checked.clips):
        if clip.id in errors:
            excluded[selection.selection_id] = [i.message for i in issues if i.clip_id == clip.id and i.level == "error"]
            continue
        moment = locate(selection.hook_quote, words, clip.snapped.start, clip.snapped.end)
        if moment is None:
            excluded[selection.selection_id] = [f"citation d'ouverture « {selection.hook_quote[:50]} » introuvable "
                                                "dans les mots du clip"]
        elif moment - clip.snapped.start > strategy.hook_max_s:
            excluded[selection.selection_id] = [f"accroche tardive : la citation d'ouverture commence "
                                                f"{moment - clip.snapped.start:.1f} s après le début (maximum "
                                                f"{strategy.hook_max_s:g} s)"]
        else:
            passing.append(selection)
    final, issues = _plan(passing, source, words, gaps, duration, plan_config)
    kept = {clip.id: selection.selection_id for clip, selection in zip(final.clips, passing)}
    return Verification(final, kept, excluded, [f"{i.clip_id} : {i.message}" for i in issues])
