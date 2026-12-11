from clipper.agent_contracts import (
    BusinessAssessment,
    BusinessJudgement,
    HumorCandidate,
    StoryAssessment,
    StoryJudgement,
)
from clipper.agent_runtime import AgentTask
from clipper.agent_text import BLOCK_VERSION, SYSTEM, candidate_block, messages, quote_in_transcript, time_problems

EMPTY_MAX_SCORE = 0.5
BUSINESS_TASK = """Task: business value.
Judge how much practical value this excerpt holds for viewers interested in credit, funding, money, business and
entrepreneurship: useful information, practical advice, a viewer question and its answer, or a strong opinion on
these topics.
- Score only what is actually said. Never invent claims, numbers or promises.
- key_quote: copy 5 to 25 consecutive words exactly as they appear in the transcript (the most valuable line), or ""
  when there is none.
- key_start and key_end: times from the transcript lines around that valuable part, or null.
- topics: the matching topics, or ["none"] alone.
- No business value: business_value_score at most 0.3 and topics ["none"].
- reason: one short English sentence (25 words at most)."""
STORY_TASK = """Task: story and entertainment.
Judge whether this excerpt holds a personal story, a conflict, a revelation, an anecdote, a strong opinion or an
entertaining moment that progresses towards a conclusion.
- arc_start and arc_end: where the story or moment starts and ends, as times from the transcript lines, or null.
- has_conclusion: true only when the excerpt reaches a clear ending, answer or punchline.
- context_dependency: how much a viewer needs from outside this excerpt to follow it (low, medium or high).
- Nothing of the kind: kind "none" and story_score at most 0.3.
- reason: one short English sentence (25 words at most)."""
BUSINESS_PROMPT = f"{SYSTEM}\n{BLOCK_VERSION}\n{BUSINESS_TASK}"
STORY_PROMPT = f"{SYSTEM}\n{BLOCK_VERSION}\n{STORY_TASK}"


def business_problems(judgement: BusinessJudgement, candidate: HumorCandidate, duration: float) -> list[str]:
    problems = time_problems({"key_start": judgement.key_start, "key_end": judgement.key_end}, candidate.start,
                             candidate.end, duration)
    if "none" in judgement.topics and len(judgement.topics) > 1:
        problems.append("topics : « none » ne se combine avec aucun autre sujet")
    if judgement.topics == ("none",) and judgement.business_value_score > EMPTY_MAX_SCORE:
        problems.append(f"aucun sujet business mais business_value_score vaut {judgement.business_value_score:.2f}")
    if judgement.key_quote and not quote_in_transcript(judgement.key_quote, candidate.transcript):
        problems.append(f"key_quote « {judgement.key_quote[:60]} » n'apparaît pas mot pour mot dans la transcription")
    return problems


def story_problems(judgement: StoryJudgement, candidate: HumorCandidate, duration: float) -> list[str]:
    problems = time_problems({"arc_start": judgement.arc_start, "arc_end": judgement.arc_end}, candidate.start,
                             candidate.end, duration)
    if judgement.kind == "none" and judgement.story_score > EMPTY_MAX_SCORE:
        problems.append(f"kind vaut « none » mais story_score vaut {judgement.story_score:.2f}")
    return problems


def _key(candidate: HumorCandidate, duration: float) -> dict:
    return {"candidate": candidate.model_dump(mode="json"), "duration": duration}


def business_task(candidate: HumorCandidate, duration: float, max_tokens: int) -> AgentTask:
    return AgentTask(agent="business", prompt=BUSINESS_PROMPT, key=_key(candidate, duration),
                     messages=messages(candidate_block(candidate), BUSINESS_TASK), output=BusinessJudgement,
                     check=lambda judgement: business_problems(judgement, candidate, duration), max_tokens=max_tokens)


def story_task(candidate: HumorCandidate, duration: float, max_tokens: int) -> AgentTask:
    return AgentTask(agent="story", prompt=STORY_PROMPT, key=_key(candidate, duration),
                     messages=messages(candidate_block(candidate), STORY_TASK), output=StoryJudgement,
                     check=lambda judgement: story_problems(judgement, candidate, duration), max_tokens=max_tokens)


def business_assessment(judgement: BusinessJudgement, candidate: HumorCandidate, number: int) -> BusinessAssessment:
    return BusinessAssessment(assessment_id=f"biz_{number:04d}", candidate_id=candidate.candidate_id,
                              **judgement.model_dump())


def story_assessment(judgement: StoryJudgement, candidate: HumorCandidate, number: int) -> StoryAssessment:
    return StoryAssessment(assessment_id=f"story_{number:04d}", candidate_id=candidate.candidate_id,
                           **judgement.model_dump())
