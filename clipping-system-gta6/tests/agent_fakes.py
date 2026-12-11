import json
from collections.abc import Callable
from typing import Any

from clipper.agent_contracts import HumorCandidate
from clipper.llm import LlmError, LlmReply

AGENT_MARKERS = {"Task: humor detection": "humor", "Task: business value": "business",
                 "Task: story and entertainment": "story", "Task: clip strategy": "strategy",
                 "Task: clip critique": "critic", "Task: chat reaction": "chat",
                 "Task: streamer reaction": "reaction"}


def agent_of(messages: list[dict[str, str]]) -> str:
    first_user = next(m["content"] for m in messages if m["role"] == "user")
    return next(agent for marker, agent in AGENT_MARKERS.items() if marker in first_user)


class FakeClient:
    """Client LLM scripté : `script(agent, messages, attempt)` renvoie le texte de la réponse."""

    def __init__(self, script: Callable[[str, list[dict[str, str]], int], Any], fail_after: int | None = None,
                 model: str = "fake-model") -> None:
        self.model = model
        self.script = script
        self.fail_after = fail_after
        self.calls: list[str] = []

    def chat(self, messages: list[dict[str, str]], schema: dict, max_tokens: int) -> LlmReply:
        if self.fail_after is not None and len(self.calls) >= self.fail_after:
            raise LlmError("Ollama injoignable (simulé)")
        agent = agent_of(messages)
        attempt = sum(m["role"] == "assistant" for m in messages)
        self.calls.append(agent)
        reply = self.script(agent, messages, attempt)
        return LlmReply(reply if isinstance(reply, str) else json.dumps(reply), 100, 20, 0.01)


def humor_reply(candidate: HumorCandidate, funny: bool = True, score: float = 0.8) -> dict:
    first, last = candidate.transcript[0], candidate.transcript[-1]
    return {"is_humorous": funny, "humor_score": score if funny else 0.1, "confidence": 0.8,
            "humor_type": "punchline" if funny else "none", "setup_start": first.start if funny else None,
            "payoff_start": last.start if funny else None, "payoff_end": last.end if funny else None,
            "reaction_end": None, "reason": "test"}


def business_reply(candidate: HumorCandidate, score: float = 0.8, quote: str | None = None) -> dict:
    words = " ".join(candidate.transcript[0].text.split()[:6]) if quote is None else quote
    return {"business_value_score": score, "confidence": 0.8, "topics": ["credit"] if score > 0.3 else ["none"],
            "key_start": candidate.transcript[0].start, "key_end": candidate.transcript[0].end, "key_quote": words,
            "reason": "test"}


def story_reply(candidate: HumorCandidate, score: float = 0.2) -> dict:
    return {"story_score": score, "confidence": 0.7, "kind": "anecdote" if score > 0.3 else "none",
            "arc_start": None, "arc_end": None, "has_conclusion": score > 0.3, "context_dependency": "low",
            "reason": "test"}
