from collections.abc import Sequence
from typing import NamedTuple

from clipper.agent_contracts import ClipReview, CriticJudgement, HumorCandidate, Selection
from clipper.agent_runtime import AgentFailure, AgentRuntime, AgentTask
from clipper.agent_text import SYSTEM, normalise, timed_words
from clipper.clip_strategy import bounds_problems, hook_problems
from clipper.config import StrategyConfig
from clipper.editorial import EditorialProfile, claim_violations

AGENT = "critic"
HOOK_QUOTE_WORDS = 8
TASK = """Task: clip critique.
A strategist selected the clip below for editing. Look actively for real problems before it goes to editing: a weak or
late hook, a cut joke or an incomplete payoff, a clip that needs outside context, a wrong start or end, a distorted or
exaggerated claim, a passage with no standalone value, or a rule violation. Do not invent problems.
Editorial rules:
{rules}
Selected clip: {start:.1f} s to {end:.1f} s ({duration:.1f} s), category {category}.
Opening words: "{hook_quote}". On-screen hook: "{hook}". Title: "{title}".
Transcript, lines inside the clip start with ">":
{transcript}
Decide:
- APPROVE: ready for editing.
- REVISE: fixable. Give revised_start and/or revised_end copied from the transcript times, and/or revised_hook
  (English, 8 words at most, faithful, no promise or guarantee).
- REJECT: not worth a clip.
List each concrete problem with its kind and a short English detail."""
PROMPT = f"{SYSTEM}\n{TASK}"


class Critique(NamedTuple):
    approved: list[Selection]
    reviews: list[ClipReview]
    dropped: dict[str, str]


def _transcript(selection: Selection, candidate: HumorCandidate) -> str:
    return "\n".join(f"{'>' if line.end > selection.start and line.start < selection.end else ' '} "
                     f"[{line.start:.1f}-{line.end:.1f}] {line.text}" for line in candidate.transcript)


def critic_problems(judgement: CriticJudgement, selection: Selection, candidate: HumorCandidate,
                    config: StrategyConfig, profile: EditorialProfile) -> list[str]:
    start = judgement.revised_start if judgement.revised_start is not None else selection.start
    end = judgement.revised_end if judgement.revised_end is not None else selection.end
    problems = bounds_problems(start, end, candidate, config) if judgement.decision == "REVISE" else []
    if judgement.revised_hook is not None:
        problems += claim_violations(profile, (judgement.revised_hook,))
    return problems


def critic_task(selection: Selection, candidate: HumorCandidate, config: StrategyConfig, profile: EditorialProfile,
                max_tokens: int) -> AgentTask:
    task = TASK.format(rules="\n".join(f"- {rule}" for rule in profile.selection_rules), start=selection.start,
                       end=selection.end, duration=selection.end - selection.start, category=selection.category,
                       hook_quote=selection.hook_quote, hook=selection.hook, title=selection.title,
                       transcript=_transcript(selection, candidate))
    key = {"selection": selection.model_dump(mode="json", exclude={"selection_id"}),
           "candidate": candidate.model_dump(mode="json"), "profile": profile.model_dump(mode="json")}
    return AgentTask(agent=AGENT, prompt=PROMPT, key=key,
                     messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": task}],
                     output=CriticJudgement,
                     check=lambda judgement: critic_problems(judgement, selection, candidate, config, profile),
                     max_tokens=max_tokens)


def opening_words(start: float, candidate: HumorCandidate) -> str:
    timed = [word for word, moment in timed_words(candidate.transcript) if moment >= start - 0.5]
    return " ".join(timed[:HOOK_QUOTE_WORDS])


def revise(selection: Selection, judgement: CriticJudgement, candidate: HumorCandidate, config: StrategyConfig
           ) -> tuple[Selection, list[str], list[str]]:
    changes, applied = {}, []
    if judgement.revised_start is not None:
        changes["start"] = judgement.revised_start
        changes["hook_quote"] = opening_words(judgement.revised_start, candidate)
        applied.append(f"début {selection.start:.1f} → {judgement.revised_start:.1f} s")
    if judgement.revised_end is not None:
        changes["end"] = judgement.revised_end
        applied.append(f"fin {selection.end:.1f} → {judgement.revised_end:.1f} s")
    if judgement.revised_hook is not None:
        changes["hook"] = judgement.revised_hook
        applied.append(f"accroche « {judgement.revised_hook} »")
    revised = selection.model_copy(update=changes)
    problems = [*bounds_problems(revised.start, revised.end, candidate, config),
                *(hook_problems(revised.hook_quote, revised.start, candidate, config)
                  if normalise(revised.hook_quote) else ["aucun mot au nouveau début"])]
    return revised, applied, problems


def critique(selections: Sequence[Selection], candidates: dict[str, HumorCandidate], runtime: AgentRuntime,
             config: StrategyConfig, profile: EditorialProfile, max_revisions: int, max_tokens: int) -> Critique:
    outcome = Critique([], [], {})
    for selection in selections:
        current, candidate = selection, candidates[selection.candidate_id]
        for round_number in range(1, max_revisions + 2):
            judgement = runtime.ask(critic_task(current, candidate, config, profile, max_tokens))
            if isinstance(judgement, AgentFailure):
                outcome.dropped[selection.selection_id] = "Clip Critic : sortie invalide (" + "; ".join(
                    judgement.errors)[:200] + ")"
                break
            applied: list[str] = []
            if judgement.decision == "REVISE" and round_number <= max_revisions:
                current, applied, problems = revise(current, judgement, candidate, config)
                if problems:
                    outcome.reviews.append(ClipReview(selection_id=selection.selection_id, round=round_number,
                                                      decision=judgement.decision, problems=judgement.problems,
                                                      applied=()))
                    outcome.dropped[selection.selection_id] = "révision inapplicable : " + "; ".join(problems)
                    break
            outcome.reviews.append(ClipReview(selection_id=selection.selection_id, round=round_number,
                                              decision=judgement.decision, problems=judgement.problems,
                                              applied=tuple(applied)))
            if judgement.decision == "APPROVE":
                outcome.approved.append(current)
                break
            if judgement.decision == "REJECT" or round_number > max_revisions:
                outcome.dropped[selection.selection_id] = (
                    f"Clip Critic : {judgement.decision} après {round_number} examen(s) : "
                    + "; ".join(f"{p.kind} ({p.detail})" for p in judgement.problems)[:300])
                break
    return outcome
