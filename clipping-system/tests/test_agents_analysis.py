import json
from pathlib import Path

import pytest

from clipper.agent_contracts import HumorCandidate
from clipper.agent_orchestrator import analyse_candidates
from clipper.agent_runtime import AgentFailure, AgentRuntime
from clipper.config import load_settings
from clipper.humor import humor_task
from clipper.llm import LlmError, OllamaClient
from clipper.value_agents import business_task
from tests.agent_fakes import FakeClient, business_reply, humor_reply, story_reply

REPO = Path(__file__).resolve().parents[1]
DURATION = 600.0


@pytest.fixture(scope="module")
def llm():
    return load_settings(REPO / "config").pipeline.agents.llm


def candidate(number: int = 1, agents=("humor", "business"), start: float = 100.0) -> HumorCandidate:
    lines = [{"start": start + 5 * i, "end": start + 5 * i + 4, "text": text} for i, text in enumerate(
        ["Fix your credit before you ask anybody for funding", "Banks look at utilization first",
         "And then he said my cat runs the business, haha"])]
    return HumorCandidate.model_validate({
        "candidate_id": f"cand_{number:04d}", "poi_ids": [f"poi_{number:04d}"], "start": start, "end": start + 14,
        "focus_start": start + 5, "focus_end": start + 10, "context_truncated": False, "truncated_s": 0.0,
        "categories": ["business_marker", "humor_marker"], "agents": list(agents),
        "signals": {"hot_zone_score": None, "audience_score": None, "audio_score": 0.4, "laughter_score": None},
        "transcript": lines})


def runtime(tmp_path: Path, client: FakeClient) -> AgentRuntime:
    return AgentRuntime(client, tmp_path / "cache", max_retries=1, max_concurrent=1)


def test_a_valid_reply_is_validated_cached_and_reused(tmp_path: Path, llm) -> None:
    client = FakeClient(lambda agent, messages, attempt: humor_reply(candidate()))
    task = humor_task(candidate(), DURATION, llm.max_output_tokens["humor"])

    first = runtime(tmp_path, client).ask(task)
    again = runtime(tmp_path, client).ask(task)

    assert first == again and first.is_humorous
    assert client.calls == ["humor"]


def test_a_reused_answer_keeps_its_original_cost_so_a_resumed_run_does_not_hide_it(tmp_path: Path) -> None:
    client = FakeClient(lambda agent, messages, attempt: humor_reply(candidate()))
    task = humor_task(candidate(), DURATION, 200)
    runtime(tmp_path, client).ask(task)
    resumed = runtime(tmp_path, client)

    resumed.ask(task)

    stats = resumed.metrics.as_dict()["humor"]
    assert stats["calls"] == 0 and stats["cache_hits"] == 1
    assert stats["reused_calls"] == 1 and stats["reused_llm_seconds"] == 0.0 and stats["reused_prompt_tokens"] == 100
    assert stats["reused_unmeasured"] == 0


def test_an_answer_cached_before_costs_were_recorded_is_counted_as_unmeasured(tmp_path: Path) -> None:
    client = FakeClient(lambda agent, messages, attempt: humor_reply(candidate()))
    task = humor_task(candidate(), DURATION, 200)
    first = runtime(tmp_path, client)
    first.ask(task)
    entry_path = next((tmp_path / "cache").rglob("*.json"))
    entry = json.loads(entry_path.read_text(encoding="utf-8"))
    del entry["cost"]
    entry_path.write_text(json.dumps(entry), encoding="utf-8")
    resumed = runtime(tmp_path, client)

    resumed.ask(task)

    assert resumed.metrics.as_dict()["humor"]["reused_unmeasured"] == 1


def test_another_model_never_reuses_a_cached_answer(tmp_path: Path) -> None:
    task = humor_task(candidate(), DURATION, 200)
    first = FakeClient(lambda agent, messages, attempt: humor_reply(candidate()), model="model-a")
    second = FakeClient(lambda agent, messages, attempt: humor_reply(candidate()), model="model-b")

    runtime(tmp_path, first).ask(task)
    runtime(tmp_path, second).ask(task)

    assert first.calls == ["humor"] and second.calls == ["humor"]


def test_a_remote_ollama_address_is_refused_unless_explicitly_allowed(llm) -> None:
    remote = llm.model_copy(update={"base_url": "https://llm.example.com"})

    with pytest.raises(LlmError, match="non locale"):
        OllamaClient(remote)
    assert OllamaClient(remote.model_copy(update={"allow_remote": True})).model == llm.model


def test_malformed_json_gets_one_controlled_retry(tmp_path: Path, llm) -> None:
    client = FakeClient(lambda agent, messages, attempt: "{not json" if attempt == 0 else humor_reply(candidate()))
    run = runtime(tmp_path, client)

    result = run.ask(humor_task(candidate(), DURATION, 200))

    assert not isinstance(result, AgentFailure)
    assert client.calls == ["humor", "humor"] and run.metrics.as_dict()["humor"]["retries"] == 1


def test_an_output_that_stays_invalid_is_a_recorded_failure_and_is_never_cached(tmp_path: Path) -> None:
    client = FakeClient(lambda agent, messages, attempt: "{not json")
    run = runtime(tmp_path, client)

    result = run.ask(humor_task(candidate(), DURATION, 200))

    assert isinstance(result, AgentFailure) and "JSON illisible" in result.errors[0]
    assert len(client.calls) == 2 and not list((tmp_path / "cache").rglob("*.json"))
    assert run.metrics.as_dict()["humor"]["failures"] == 1


def test_the_humor_detector_cannot_hand_out_a_clip_score(tmp_path: Path) -> None:
    client = FakeClient(lambda agent, messages, attempt: {**humor_reply(candidate()), "clip_score": 0.9})

    result = runtime(tmp_path, client).ask(humor_task(candidate(), DURATION, 200))

    assert isinstance(result, AgentFailure) and any("clip_score" in e for e in result.errors)


def test_a_humor_payoff_outside_the_excerpt_is_rejected(tmp_path: Path) -> None:
    reply = {**humor_reply(candidate()), "payoff_start": 400.0, "payoff_end": 401.0}
    client = FakeClient(lambda agent, messages, attempt: reply)

    result = runtime(tmp_path, client).ask(humor_task(candidate(), DURATION, 200))

    assert isinstance(result, AgentFailure) and any("hors de l'extrait" in e for e in result.errors)


def test_a_business_quote_absent_from_the_transcript_is_rejected_then_corrected(tmp_path: Path) -> None:
    def script(agent, messages, attempt):
        quote = "you are guaranteed approval in thirty days" if attempt == 0 else None
        return business_reply(candidate(), quote=quote)
    client = FakeClient(script)

    result = runtime(tmp_path, client).ask(business_task(candidate(), DURATION, 200))

    assert not isinstance(result, AgentFailure) and result.key_quote.startswith("Fix your credit")
    assert len(client.calls) == 2


def test_agents_only_run_where_the_gating_allows_and_ids_reference_their_candidate(tmp_path: Path, llm) -> None:
    candidates = [candidate(1, agents=("business",)), candidate(2, agents=("humor", "story"), start=300.0)]
    replies = {"business": business_reply(candidates[0]), "humor": humor_reply(candidates[1]),
               "story": story_reply(candidates[1])}
    client = FakeClient(lambda agent, messages, attempt: replies[agent])

    outcome = analyse_candidates(candidates, DURATION, runtime(tmp_path, client), llm)

    assert client.calls == ["business", "humor", "story"]
    assert [(b.assessment_id, b.candidate_id) for b in outcome.business] == [("biz_0001", "cand_0001")]
    assert [(e.event_id, e.candidate_id) for e in outcome.events] == [("humor_0001", "cand_0002")]
    assert not outcome.failures


def test_an_interrupted_analysis_resumes_without_repeating_finished_calls(tmp_path: Path, llm) -> None:
    candidates = [candidate(1), candidate(2, start=300.0)]
    replies = {1: {"humor": humor_reply(candidates[0]), "business": business_reply(candidates[0])},
               2: {"humor": humor_reply(candidates[1]), "business": business_reply(candidates[1])}}

    def script(agent, messages, attempt):
        return replies[1 if "100.0 s" in messages[1]["content"] else 2][agent]

    with pytest.raises(LlmError):
        analyse_candidates(candidates, DURATION, runtime(tmp_path, FakeClient(script, fail_after=2)), llm)
    resumed = FakeClient(script)
    outcome = analyse_candidates(candidates, DURATION, runtime(tmp_path, resumed), llm)

    assert resumed.calls == ["humor", "business"]
    assert len(outcome.events) == 2 and len(outcome.business) == 2
