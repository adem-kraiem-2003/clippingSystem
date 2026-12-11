from clipper.agent_contracts import HumorCandidate, HumorEvent, HumorJudgement, HumorStructure
from clipper.agent_runtime import AgentTask
from clipper.agent_text import BLOCK_VERSION, SYSTEM, candidate_block, messages, time_problems

AGENT = "humor"
NOT_FUNNY_MAX_SCORE = 0.5
TASK = """Task: humor detection only.
Decide whether this excerpt contains a funny moment: a punchline, irony, sarcasm, absurdity, a reaction, an anticlimax,
a contrast, an unexpected reveal or teasing.
- Detection only. Say where the humor is and how strong it is. Never judge whether it would make a good clip and never
  consider virality or audience numbers.
- Read the whole excerpt: the setup often starts before the trigger passage.
- A missing laugh or missing "haha" does not mean it is not funny, and laughter alone does not prove it is funny.
- setup_start, payoff_start, payoff_end, reaction_end: copy times shown in the transcript lines; use null when a
  boundary is unknown.
- Nothing funny: is_humorous false, humor_type "none", humor_score at most 0.3.
- humor_score: how funny the moment is (0 to 1). confidence: how sure you are (0 to 1).
- reason: one short English sentence (25 words at most)."""
PROMPT = f"{SYSTEM}\n{BLOCK_VERSION}\n{TASK}"


def humor_problems(judgement: HumorJudgement, candidate: HumorCandidate, duration: float) -> list[str]:
    times = {"setup_start": judgement.setup_start, "payoff_start": judgement.payoff_start,
             "payoff_end": judgement.payoff_end, "reaction_end": judgement.reaction_end}
    problems = time_problems(times, candidate.start, candidate.end, duration)
    if judgement.is_humorous and judgement.humor_type == "none":
        problems.append("is_humorous est vrai mais humor_type vaut « none »")
    if judgement.is_humorous and judgement.payoff_start is None:
        problems.append("un moment drôle exige payoff_start")
    if not judgement.is_humorous and judgement.humor_type != "none":
        problems.append("is_humorous est faux : humor_type doit valoir « none »")
    if not judgement.is_humorous and judgement.humor_score > NOT_FUNNY_MAX_SCORE:
        problems.append(f"is_humorous est faux mais humor_score vaut {judgement.humor_score:.2f}")
    return problems


def humor_task(candidate: HumorCandidate, duration: float, max_tokens: int) -> AgentTask:
    return AgentTask(agent=AGENT, prompt=PROMPT, key={"candidate": candidate.model_dump(mode="json"),
                                                      "duration": duration},
                     messages=messages(candidate_block(candidate), TASK), output=HumorJudgement,
                     check=lambda judgement: humor_problems(judgement, candidate, duration), max_tokens=max_tokens)


def humor_event(judgement: HumorJudgement, candidate: HumorCandidate, number: int) -> HumorEvent:
    structure = HumorStructure(setup_start=judgement.setup_start, payoff_start=judgement.payoff_start,
                               payoff_end=judgement.payoff_end, reaction_end=judgement.reaction_end)
    return HumorEvent(event_id=f"humor_{number:04d}", candidate_id=candidate.candidate_id,
                      is_humorous=judgement.is_humorous, humor_score=judgement.humor_score,
                      confidence=judgement.confidence, humor_type=judgement.humor_type, structure=structure,
                      reason=judgement.reason)
