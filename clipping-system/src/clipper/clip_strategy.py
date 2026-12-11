from collections.abc import Sequence
from typing import NamedTuple

from clipper.agent_contracts import (
    CandidateMap,
    HumorCandidate,
    MapEntry,
    Selection,
    StrategyCriteria,
    StrategyJudgement,
)
from clipper.agent_runtime import AgentTask
from clipper.agent_text import BLOCK_VERSION, SYSTEM, candidate_block, messages, quote_time
from clipper.config import StrategyConfig
from clipper.editorial import EditorialProfile, claim_violations, context_too_high

AGENT = "strategy"
TASK = """Task: clip strategy.
You are the editorial decision maker for short vertical clips (Shorts, Reels, TikTok). Decide whether this excerpt
holds one excellent standalone clip, and exactly where it starts and ends.
Editorial profile "{title}". Priorities: {priorities}.
Rules:
{rules}
Detection results from the analysis agents (hints only: a high humor score alone never makes a good clip, a low humor
score never rules out a valuable clip):
{findings}
Answer:
- start and end: times copied from the transcript lines. Open on the strongest line, end after the payoff or the
  conclusion. Length between {min_s:g} and {max_s:g} seconds.
- hook_quote: the first 4 to 12 words of the clip, copied exactly from the transcript line where the clip starts.
- criteria from 0 to 1: hook (strength of the first 1-2 seconds), standalone (understandable without the rest of the
  stream), value (information or entertainment), payoff (setup and payoff both inside the clip), pacing (few dead or
  useless passages).
- context_needed: outside context a viewer needs (none, low, medium or high).
- select: true only for a clip you would publish.
- hook: on-screen hook in English, 8 words at most, faithful to what is said, with no promise or guarantee.
- title: short English title, faithful, with no promise or guarantee.
- topic and reason: one short sentence each, in French."""
PROMPT = f"{SYSTEM}\n{BLOCK_VERSION}\n{TASK}"


class StrategyChoice(NamedTuple):
    selections: list[Selection]
    rejections: dict[str, str]


def clip_score(criteria: StrategyCriteria, config: StrategyConfig) -> float:
    weights = config.criteria_weights
    total = sum(weights[name] * getattr(criteria, name) for name in weights)
    return round(total / sum(weights.values()), 3)


def _findings(entry: MapEntry, candidate_map: CandidateMap) -> str:
    events = {e.event_id: e for e in candidate_map.humor_events}
    business = {b.assessment_id: b for b in candidate_map.business}
    story = {s.assessment_id: s for s in candidate_map.story}
    lines = []
    if entry.humor_event_id:
        event = events[entry.humor_event_id]
        lines.append(f"- humor: {'funny' if event.is_humorous else 'not funny'}, score {event.humor_score:.2f}, "
                     f"type {event.humor_type}, setup {event.structure.setup_start}, payoff "
                     f"{event.structure.payoff_start}-{event.structure.payoff_end}, reaction end "
                     f"{event.structure.reaction_end}. {event.reason}")
    if entry.business_id:
        value = business[entry.business_id]
        lines.append(f"- business: score {value.business_value_score:.2f}, topics {', '.join(value.topics)}, "
                     f"key line \"{value.key_quote}\". {value.reason}")
    if entry.story_id:
        arc = story[entry.story_id]
        lines.append(f"- story: score {arc.story_score:.2f}, {arc.kind}, arc {arc.arc_start}-{arc.arc_end}, "
                     f"conclusion {'yes' if arc.has_conclusion else 'no'}, context {arc.context_dependency}. {arc.reason}")
    if entry.suggested_span:
        lines.append(f"- suggested span from the agents: {entry.suggested_span.start:.1f}-{entry.suggested_span.end:.1f}")
    return "\n".join(lines) or "- none"


def bounds_problems(start: float, end: float, candidate: HumorCandidate, config: StrategyConfig) -> list[str]:
    tolerance, problems = config.bounds_tolerance_s, []
    if not candidate.start - tolerance <= start < end <= candidate.end + tolerance:
        problems.append(f"bornes {start:.1f}-{end:.1f} s hors de l'extrait ({candidate.start:.1f}-{candidate.end:.1f} s)")
    if not config.min_clip_s <= end - start <= config.max_clip_s:
        problems.append(f"durée {end - start:.1f} s hors de {config.min_clip_s:g} à {config.max_clip_s:g} s")
    return problems


def hook_problems(quote: str, start: float, candidate: HumorCandidate, config: StrategyConfig) -> list[str]:
    moment = quote_time(quote, candidate.transcript)
    if moment is None:
        return [f"hook_quote « {quote[:60]} » n'apparaît pas mot pour mot dans la transcription"]
    if not start - config.bounds_tolerance_s <= moment <= start + config.hook_max_s + config.bounds_tolerance_s:
        return [f"hook_quote commence vers {moment:.1f} s, pas au début du clip ({start:.1f} s)"]
    return []


def strategy_problems(judgement: StrategyJudgement, candidate: HumorCandidate, config: StrategyConfig,
                      profile: EditorialProfile) -> list[str]:
    return [*bounds_problems(judgement.start, judgement.end, candidate, config),
            *hook_problems(judgement.hook_quote, judgement.start, candidate, config),
            *claim_violations(profile, (judgement.hook, judgement.title))]


def strategy_task(entry: MapEntry, candidate: HumorCandidate, candidate_map: CandidateMap, config: StrategyConfig,
                  profile: EditorialProfile, max_tokens: int) -> AgentTask:
    task = TASK.format(title=profile.title, priorities=", ".join(profile.priorities),
                       rules="\n".join(f"- {rule}" for rule in profile.selection_rules),
                       findings=_findings(entry, candidate_map), min_s=config.min_clip_s, max_s=config.max_clip_s)
    key = {"candidate": candidate.model_dump(mode="json"), "findings": _findings(entry, candidate_map),
           "profile": profile.model_dump(mode="json"), "limits": [config.min_clip_s, config.max_clip_s,
                                                                  config.hook_max_s, config.bounds_tolerance_s]}
    return AgentTask(agent=AGENT, prompt=PROMPT, key=key, messages=messages(candidate_block(candidate), task),
                     output=StrategyJudgement,
                     check=lambda judgement: strategy_problems(judgement, candidate, config, profile),
                     max_tokens=max_tokens)


def _overlap(a: Selection, b: Selection) -> float:
    shorter = min(a.end - a.start, b.end - b.start)
    return max(0.0, min(a.end, b.end) - max(a.start, b.start)) / shorter if shorter > 0 else 0.0


def choose(judged: Sequence[tuple[MapEntry, StrategyJudgement]], config: StrategyConfig,
           profile: EditorialProfile) -> StrategyChoice:
    rejections: dict[str, str] = {}
    eligible = []
    for entry, judgement in judged:
        score = clip_score(judgement.criteria, config)
        if not judgement.select:
            rejections[entry.candidate_id] = f"le Clip Strategist ne le publierait pas (clip_score {score:.2f})"
        elif score < config.min_clip_score:
            rejections[entry.candidate_id] = f"clip_score {score:.2f} sous le seuil {config.min_clip_score:.2f}"
        elif context_too_high(profile, judgement.context_needed):
            rejections[entry.candidate_id] = (f"contexte nécessaire « {judgement.context_needed} » au-delà de "
                                              f"« {profile.blocking.max_context_needed} »")
        else:
            eligible.append(Selection(
                selection_id="sel_0000", candidate_id=entry.candidate_id, start=judgement.start, end=judgement.end,
                category=judgement.category, hook_quote=judgement.hook_quote, criteria=judgement.criteria,
                context_needed=judgement.context_needed, clip_score=score, llm_select=judgement.select,
                hook=judgement.hook, title=judgement.title, topic=judgement.topic, reason=judgement.reason,
                detection=entry.scores))
    kept: list[Selection] = []
    for selection in sorted(eligible, key=lambda s: -s.clip_score):
        twin = next((k for k in kept if _overlap(k, selection) > config.max_overlap), None)
        if twin is not None:
            rejections[selection.candidate_id] = f"redondant avec {twin.candidate_id} (meilleur clip_score)"
        elif len(kept) >= config.max_clips:
            rejections[selection.candidate_id] = f"au-delà de max_clips ({config.max_clips})"
        else:
            kept.append(selection)
    ordered = sorted(kept, key=lambda s: s.start)
    return StrategyChoice([s.model_copy(update={"selection_id": f"sel_{i:04d}"}) for i, s in enumerate(ordered, 1)],
                          rejections)
