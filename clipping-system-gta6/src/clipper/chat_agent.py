"""Agent `chat` (modèle local Ollama) : qualifie la réaction collective d'un pic de chat, preuves à l'appui.

Détection seulement : l'agent dit ce que le chat exprime, cite des identifiants de messages réels, et ne juge jamais
si le moment ferait un bon clip. Chaque réponse est vérifiée en Python (identifiants présents dans la fenêtre,
réaction collective = plusieurs auteurs distincts) ; seules les réponses valides sont gardées en cache.
"""
from collections.abc import Sequence
from pathlib import Path

from clipper.agent_runtime import AgentFailure, AgentRuntime, AgentTask
from clipper.chat_ingest import ChatError, load_messages
from clipper.chat_models import ChatAssessment, ChatFeatures, ChatJudgement, ChatMessage, ChatWindow
from clipper.gta_config import ChatConfig
from clipper.jsonio import read_json, write_json_atomic

AGENT = "chat"
ASSESSMENTS_FILE = "chat_assessments.json"
NO_REACTION_MAX_SCORE = 0.3
CONTEXT_BEFORE_S = 10.0
CONTEXT_AFTER_S = 5.0
SYSTEM = ("You are one analysis agent in a local video clipping pipeline. You read live chat messages written by "
          "viewers of a video game livestream and answer with one JSON object that follows the given schema. Base "
          "every judgement on the messages shown. Never invent messages, viewers, facts or game events.")
TASK = """Task: chat reaction only.
Describe how the chat reacts in this window: laughing, shocked, hyped, mocking a fail, sympathetic, disagreeing,
asking questions, mixed, or no real reaction.
- Detection only. Never judge whether it would make a good clip and never consider virality.
- Count viewers, not messages: one viewer repeating a message is not a collective reaction.
- collective: true only when several different viewers react the same way.
- evidence_message_ids: copy 1 to 6 ids exactly as shown (c_ followed by six digits), from the messages that best
  show the reaction.
- summary: one short English sentence on what the chat says. Do not describe game events the messages do not state.
- No real reaction: reaction_type "none", collective false, chat_reaction_score at most 0.3.
- chat_reaction_score: how strong and shared the reaction is (0 to 1). confidence: how sure you are (0 to 1)."""
PROMPT = f"{SYSTEM}\n{TASK}"


def shown_messages(window: ChatWindow, messages: dict[str, ChatMessage], limit: int) -> list[ChatMessage]:
    """Un message par auteur d'abord (le premier), puis les suivants, dans l'ordre du temps, jusqu'à la limite."""
    inside = [messages[mid] for mid in window.message_ids if mid in messages]
    first_per_author: dict[str, ChatMessage] = {}
    for message in inside:
        first_per_author.setdefault(message.author, message)
    chosen = list(first_per_author.values())[:limit]
    if len(chosen) < limit:
        taken = {m.id for m in chosen}
        chosen += [m for m in inside if m.id not in taken][:limit - len(chosen)]
    return sorted(chosen, key=lambda m: (m.t, m.id))


def window_block(window: ChatWindow, shown: Sequence[ChatMessage], transcript: Sequence[dict]) -> str:
    reactions = window.reaction_authors
    lines = [f"Chat window from {window.start:.1f} s to {window.end:.1f} s of the video.",
             f"Measured (hints only): {window.unique_authors} different viewers, {window.messages} messages, "
             f"{window.surge:.1f} times the usual number of viewers writing, {window.spam_messages} spam messages.",
             f"Viewers per reaction word list: laugh {reactions.laugh}, shock {reactions.shock}, hype {reactions.hype}, "
             f"fail {reactions.fail}.",
             f"Messages shown ({len(shown)} of {window.messages}), as [id] time viewer: text"]
    lines += [f"[{m.id}] {m.t:.1f} s {m.author}: {m.text}" for m in shown]
    spoken = [s for s in transcript if s["end"] > window.start - CONTEXT_BEFORE_S
              and s["start"] < window.end + CONTEXT_AFTER_S]
    if spoken:
        lines.append("What the streamer said around it (context only):")
        lines += [f"[{s['start']:.1f}-{s['end']:.1f}] {s['text']}" for s in spoken]
    return "\n".join(lines)


def chat_problems(judgement: ChatJudgement, shown: Sequence[ChatMessage]) -> list[str]:
    by_id = {m.id: m for m in shown}
    problems = [f"identifiant {mid} absent des messages montrés" for mid in judgement.evidence_message_ids
                if mid not in by_id]
    authors = {by_id[mid].author for mid in judgement.evidence_message_ids if mid in by_id}
    if judgement.collective and len(authors) < 2:
        problems.append("collective est vrai mais les preuves viennent d'un seul spectateur")
    if judgement.reaction_type == "none" and (judgement.collective
                                               or judgement.chat_reaction_score > NO_REACTION_MAX_SCORE):
        problems.append("reaction_type « none » : collective doit être faux et chat_reaction_score ≤ 0.3")
    return problems


def chat_task(window: ChatWindow, messages: dict[str, ChatMessage], transcript: Sequence[dict],
              config: ChatConfig) -> AgentTask:
    shown = shown_messages(window, messages, config.agent.max_messages)
    block = window_block(window, shown, transcript)
    return AgentTask(agent=AGENT, prompt=PROMPT, key={"block": block},
                     messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": f"{block}\n\n{TASK}"}],
                     output=ChatJudgement, check=lambda judgement: chat_problems(judgement, shown),
                     max_tokens=config.agent.max_tokens)


def assess_chat(project_dir: Path, features: ChatFeatures, runtime: AgentRuntime, config: ChatConfig,
                limit: int | None = None) -> dict:
    """Interroge l'agent sur les pics les plus forts et écrit agents/chat_assessments.json."""
    if not features.available or not features.peaks:
        raise ChatError("aucun pic de chat à qualifier (chat absent ou trop calme)")
    loaded = load_messages(project_dir / "signals") or []
    messages = {m.id: m for m in loaded}
    segments_path = project_dir / "transcript" / "segments.json"
    transcript = read_json(segments_path) if segments_path.is_file() else []
    count = min(limit or config.agent.max_windows, config.agent.max_windows)
    windows = sorted(features.peaks, key=lambda w: (-w.unique_authors, w.start))[:count]
    results = runtime.ask_many([chat_task(w, messages, transcript, config) for w in windows])
    assessments, failures = [], []
    for window, result in zip(windows, results):
        if isinstance(result, AgentFailure):
            failures.append({"window_id": window.window_id, "errors": result.errors})
            continue
        assessments.append(ChatAssessment(assessment_id=f"chat_{len(assessments) + 1:04d}", window_id=window.window_id,
                                          start=window.start, end=window.end, **result.model_dump()))
    document = {"schema_version": 1, "model": runtime.client.model,
                "assessments": [a.model_dump(mode="json") for a in assessments], "failures": failures}
    out_dir = project_dir / "agents"
    out_dir.mkdir(exist_ok=True)
    write_json_atomic(out_dir / ASSESSMENTS_FILE, document)
    return document
