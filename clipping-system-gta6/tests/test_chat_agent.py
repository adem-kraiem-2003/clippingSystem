import json
from pathlib import Path

import pytest

from clipper.agent_runtime import AgentRuntime
from clipper.chat_agent import ASSESSMENTS_FILE, assess_chat
from clipper.chat_features import compute_chat_features
from clipper.chat_ingest import CHAT_FILE
from clipper.gta_config import load_gta_config
from tests.agent_fakes import FakeClient
from tests.agent_project import DURATION, build_project
from tests.chat_fixtures import Builder

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def config():
    return load_gta_config(REPO / "config").chat


@pytest.fixture
def project(tmp_path: Path, config) -> tuple[Path, object]:
    project_dir = build_project(tmp_path)
    chat = Builder()
    chat.background(0, DURATION)
    for author in range(8):
        chat.add(300 + author * 0.4, 100 + author, "LMAO he really said aerodynamic")
    chat.add(301, 100, "LMAO")
    lines = [m.model_dump_json() for m in chat.sorted()]
    (project_dir / "signals" / CHAT_FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return project_dir, compute_chat_features(project_dir, config)


def ids_in(messages: list[dict]) -> list[str]:
    return [line.split("]")[0].strip("[") for line in messages[1]["content"].splitlines() if line.startswith("[c_")]


def reply(ids: list[str], collective: bool = True, kind: str = "laugh") -> dict:
    return {"reaction_type": kind, "collective": collective, "chat_reaction_score": 0.8, "confidence": 0.7,
            "evidence_message_ids": ids, "summary": "Viewers laugh at the aerodynamic line."}


def runtime(tmp_path: Path, script) -> AgentRuntime:
    return AgentRuntime(FakeClient(script), tmp_path / "cache", max_retries=1, max_concurrent=1)


def test_the_chat_agent_cites_real_message_ids_and_never_scores_a_clip(project, tmp_path: Path, config) -> None:
    project_dir, features = project
    seen = {}

    def script(agent, messages, attempt):
        seen["block"] = messages[1]["content"]
        return reply(ids_in(messages)[:3])

    document = assess_chat(project_dir, features, runtime(tmp_path, script), config)

    assert len(document["assessments"]) == 1 and not document["failures"]
    assessment = document["assessments"][0]
    assert assessment["window_id"] == features.peaks[0].window_id and assessment["reaction_type"] == "laugh"
    assert set(assessment["evidence_message_ids"]) <= set(features.peaks[0].message_ids)
    assert "clip_score" not in json.dumps(document)
    assert "viewer_" in seen["block"] and "aerodynamic" in seen["block"]
    assert (project_dir / "agents" / ASSESSMENTS_FILE).is_file()


def test_an_invented_id_is_corrected_once_then_accepted(project, tmp_path: Path, config) -> None:
    project_dir, features = project
    client_runtime = runtime(tmp_path, lambda agent, messages, attempt:
                             reply(["c_999999"]) if attempt == 0 else reply(ids_in(messages)[:2]))

    document = assess_chat(project_dir, features, client_runtime, config)

    assert len(document["assessments"]) == 1 and client_runtime.client.calls == ["chat", "chat"]


def test_a_collective_claim_from_one_viewer_is_rejected(project, tmp_path: Path, config) -> None:
    project_dir, features = project

    def script(agent, messages, attempt):
        lines = [line for line in messages[1]["content"].splitlines() if line.startswith("[c_")]
        one_author = [line for line in lines if lines[0].split()[3] in line][:1]
        return reply([line.split("]")[0].strip("[") for line in one_author])

    document = assess_chat(project_dir, features, runtime(tmp_path, script), config)

    assert not document["assessments"] and "un seul spectateur" in " ".join(document["failures"][0]["errors"])


def test_a_second_run_reuses_the_cache_without_calling_the_model(project, tmp_path: Path, config) -> None:
    project_dir, features = project
    first = runtime(tmp_path, lambda agent, messages, attempt: reply(ids_in(messages)[:2]))
    assess_chat(project_dir, features, first, config)
    second = runtime(tmp_path, lambda agent, messages, attempt: pytest.fail("le modèle ne doit pas être appelé"))

    document = assess_chat(project_dir, features, second, config)

    assert len(document["assessments"]) == 1 and second.client.calls == []
