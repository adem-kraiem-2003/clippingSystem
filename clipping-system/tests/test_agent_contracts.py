import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from clipper.agent_contracts import (
    SCHEMA_DIALECT,
    CriticJudgement,
    HumorCandidate,
    HumorEvent,
    StrategyJudgement,
    contract_schemas,
)

SCHEMAS = Path(__file__).resolve().parents[1] / "schemas"


def humor_event(**changes) -> dict:
    event = {"event_id": "humor_0001", "candidate_id": "cand_0001", "is_humorous": True, "humor_score": 0.8,
             "confidence": 0.7, "humor_type": "punchline", "reason": "chute inattendue",
             "structure": {"setup_start": 10.0, "payoff_start": 14.0, "payoff_end": 15.0, "reaction_end": 18.0}}
    return {**event, **changes}


def candidate(**changes) -> dict:
    data = {"candidate_id": "cand_0001", "poi_ids": ["poi_0001"], "start": 0.0, "end": 60.0, "focus_start": 30.0,
            "focus_end": 40.0, "context_truncated": False, "truncated_s": 0.0, "categories": ["hot_zone"],
            "agents": ["humor"], "signals": {"hot_zone_score": 0.9, "audience_score": None, "audio_score": 0.5,
                                             "laughter_score": None},
            "transcript": [{"start": 31.0, "end": 35.0, "text": "So the plan is simple."}]}
    return {**data, **changes}


def objects(node):
    if isinstance(node, dict):
        if "properties" in node:
            yield node
        for value in node.values():
            yield from objects(value)
    elif isinstance(node, list):
        for value in node:
            yield from objects(value)


def test_the_committed_schemas_match_the_contracts() -> None:
    for file, schema in contract_schemas().items():
        assert json.loads((SCHEMAS / file).read_text(encoding="utf-8")) == schema, f"{file} périmé : clipper agents schema"


def test_every_schema_is_draft_2020_12_and_its_objects_are_closed() -> None:
    for file, schema in contract_schemas().items():
        assert schema["$schema"] == SCHEMA_DIALECT
        assert all(node.get("additionalProperties") is False for node in objects(schema)), file


def test_a_valid_humor_event_passes_and_unknown_boundaries_are_explicit_nulls() -> None:
    HumorEvent.model_validate(humor_event())
    unknown = {"setup_start": None, "payoff_start": 14.0, "payoff_end": None, "reaction_end": None}

    assert HumorEvent.model_validate(humor_event(structure=unknown)).structure.setup_start is None


@pytest.mark.parametrize("changes, message", [
    ({"structure": {"setup_start": 20.0, "payoff_start": 14.0, "payoff_end": 15.0, "reaction_end": 18.0}}, "ordre"),
    ({"structure": {"setup_start": 10.0, "payoff_start": None, "payoff_end": None, "reaction_end": None}},
     "payoff_start"),
    ({"is_humorous": False}, "none"),
    ({"humor_score": 1.2}, "humor_score"),
    ({"structure": {"setup_start": -1.0, "payoff_start": 14.0, "payoff_end": 15.0, "reaction_end": 18.0}},
     "setup_start"),
    ({"event_id": "joke_1"}, "event_id"),
    ({"surprise": True}, "surprise"),
])
def test_an_incoherent_humor_event_is_rejected(changes, message) -> None:
    with pytest.raises(ValidationError, match=message):
        HumorEvent.model_validate(humor_event(**changes))


@pytest.mark.parametrize("changes", [{"focus_start": 70.0, "focus_end": 80.0},
                                     {"start": 50.0, "end": 40.0},
                                     {"transcript": [{"start": 61.0, "end": 64.0, "text": "outside"}]}])
def test_a_candidate_whose_window_does_not_contain_its_focus_and_lines_is_rejected(changes) -> None:
    with pytest.raises(ValidationError):
        HumorCandidate.model_validate(candidate(**changes))


@pytest.mark.parametrize("judgement, message", [
    ({"decision": "REVISE", "problems": [{"kind": "late_hook", "detail": "x"}], "revised_start": None,
      "revised_end": None, "revised_hook": None}, "correction"),
    ({"decision": "REJECT", "problems": [], "revised_start": None, "revised_end": None, "revised_hook": None},
     "problème"),
])
def test_a_critic_decision_must_be_explained(judgement, message) -> None:
    with pytest.raises(ValidationError, match=message):
        CriticJudgement.model_validate(judgement)


def test_the_strategist_output_is_closed_and_bounded() -> None:
    base = {"select": True, "start": 1.0, "end": 30.0, "category": "business", "hook_quote": "So the plan",
            "criteria": {"hook": 0.8, "standalone": 0.9, "value": 0.7, "payoff": 0.6, "pacing": 0.8},
            "context_needed": "low", "hook": "THE PLAN", "title": "The plan", "topic": "le plan", "reason": "clair"}
    StrategyJudgement.model_validate(base)

    with pytest.raises(ValidationError):
        StrategyJudgement.model_validate({**base, "clip_score": 0.9})
    with pytest.raises(ValidationError):
        StrategyJudgement.model_validate({**base, "criteria": {**base["criteria"], "hook": 2}})
