"""Agent `reaction` (modèle local Ollama) : qualifie la réaction du streamer autour d'un indice vocal.

Détection seulement (aucun `clip_score`). Il ne voit pas l'image : il ne juge que la transcription et les indices
vocaux, et doit le dire quand l'indice n'est que sonore. Indépendant du module gta_moment_intelligence.
"""
from collections.abc import Sequence
from pathlib import Path

from clipper.agent_contracts import TranscriptLine
from clipper.agent_runtime import AgentFailure, AgentRuntime, AgentTask
from clipper.agent_text import quote_in_transcript, time_problems, transcript_lines
from clipper.gta_config import ReactionConfig
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import ProjectError
from clipper.reaction_models import ReactionAssessment, ReactionJudgement
from clipper.reaction_signals import ReactionCue, ReactionCues

AGENT = "reaction"
ASSESSMENTS_FILE = "reaction_assessments.json"
NO_REACTION_MAX_SCORE = 0.3
SYSTEM = ("You are one analysis agent in a local video clipping pipeline for video game livestreams. You read a "
          "timestamped transcript of the streamer and voice hints, and answer with one JSON object that follows the "
          "given schema. You cannot see the video. Never invent words, facts, game events or timestamps.")
TASK = """Task: streamer reaction only.
Say how the streamer reacts around the hint: laughing, surprised, frustrated, scared, excited, a sudden change of
emotion, or no real reaction.
- Detection only. Never judge whether it would make a good clip.
- You cannot see the game: describe the reaction, not what happens on screen. When the only hint is the voice
  (loudness, markers), say so in reason.
- evidence_quote: copy a few consecutive words exactly as written in the transcript.
- reaction_start, reaction_end: copy times shown in the transcript lines; null when unknown.
- No real reaction: reaction_type "none", streamer_reaction_score at most 0.3.
- streamer_reaction_score: how strong and genuine the reaction is (0 to 1). confidence: how sure you are (0 to 1).
- reason: one short English sentence (25 words at most)."""
PROMPT = f"{SYSTEM}\n{TASK}"


def excerpt(cue: ReactionCue, segments: Sequence[dict], context_s: float) -> tuple[TranscriptLine, ...]:
    return tuple(TranscriptLine(start=s["start"], end=s["end"], text=s["text"]) for s in segments
                 if s["end"] > cue.start - context_s and s["start"] < cue.end + context_s)


def cue_block(cue: ReactionCue, lines: Sequence[TranscriptLine]) -> str:
    markers = ", ".join(f'"{m}"' for m in cue.markers) or "none"
    return (f"Voice hint from {cue.start:.1f} s to {cue.end:.1f} s (loudest word at {cue.peak:.1f} s).\n"
            f"Hints only, never proof: {cue.loud_words} words louder than usual (up to {cue.energy_z:.1f} deviations), "
            f"{cue.words_per_s:.1f} words per second, reaction words: {markers}.\n"
            f"Transcript, one line per segment as [start-end] text, in seconds:\n{transcript_lines(lines)}")


def reaction_problems(judgement: ReactionJudgement, lines: Sequence[TranscriptLine], duration: float) -> list[str]:
    low, high = lines[0].start, lines[-1].end
    problems = time_problems({"reaction_start": judgement.reaction_start, "reaction_end": judgement.reaction_end},
                             low, high, duration)
    if judgement.reaction_type != "none" and not quote_in_transcript(judgement.evidence_quote, lines):
        problems.append(f"evidence_quote absent de la transcription : « {judgement.evidence_quote} »")
    if judgement.reaction_type == "none" and judgement.streamer_reaction_score > NO_REACTION_MAX_SCORE:
        problems.append("reaction_type « none » : streamer_reaction_score doit rester ≤ 0.3")
    return problems


def reaction_task(cue: ReactionCue, lines: Sequence[TranscriptLine], duration: float, config: ReactionConfig
                  ) -> AgentTask:
    block = cue_block(cue, lines)
    return AgentTask(agent=AGENT, prompt=PROMPT, key={"block": block, "duration": duration},
                     messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"{block}\n\n{TASK}"}],
                     output=ReactionJudgement, check=lambda j: reaction_problems(j, lines, duration),
                     max_tokens=config.agent.max_tokens)


def assess_reactions(project_dir: Path, cues: ReactionCues, runtime: AgentRuntime, config: ReactionConfig,
                     duration: float, limit: int | None = None) -> dict:
    if not cues.available or not cues.cues:
        raise ProjectError("aucun indice de réaction à qualifier (`clipper gta reactions` sans --agent d'abord)")
    segments = read_json(project_dir / "transcript" / "segments.json")
    chosen = sorted(cues.cues, key=lambda c: (-c.energy_z, c.start))[:min(limit or config.agent.max_cues,
                                                                         config.agent.max_cues)]
    chosen = [c for c in chosen if excerpt(c, segments, config.context_s)]
    results = runtime.ask_many([reaction_task(c, excerpt(c, segments, config.context_s), duration, config)
                                for c in chosen])
    assessments, failures = [], []
    for cue, result in zip(chosen, results):
        if isinstance(result, AgentFailure):
            failures.append({"cue_id": cue.cue_id, "errors": result.errors})
            continue
        assessments.append(ReactionAssessment(assessment_id=f"react_{len(assessments) + 1:04d}", cue_id=cue.cue_id,
                                              **result.model_dump()))
    document = {"schema_version": 1, "model": runtime.client.model,
                "assessments": [a.model_dump(mode="json") for a in assessments], "failures": failures}
    (project_dir / "agents").mkdir(exist_ok=True)
    write_json_atomic(project_dir / "agents" / ASSESSMENTS_FILE, document)
    return document
