"""Réaction du streamer : indices vocaux sans modèle, puis agent `reaction` (faux client, jamais Ollama)."""
from pathlib import Path

import numpy as np
import pytest

from clipper.agent_runtime import AgentRuntime
from clipper.gta_config import load_gta_config
from clipper.jsonio import read_json, write_json_atomic
from clipper.reaction_agent import ASSESSMENTS_FILE, assess_reactions
from clipper.reaction_signals import CUES_FILE, compute_reaction_cues, find_cues
from tests.agent_fakes import FakeClient
from tests.agent_project import DURATION, build_project
from tests.gta_synth import write_wav

REPO = Path(__file__).resolve().parents[1]
CONFIG = load_gta_config(REPO / "config").reaction


def words(texts: list[tuple[float, str]]) -> list[dict]:
    return [{"id": f"w_{i + 1:06d}", "word": f" {text}", "start": t, "end": t + 0.3, "probability": 0.9}
            for i, (t, text) in enumerate(texts)]


def calm_speech(count: int = 400) -> list[tuple[float, str]]:
    return [(i * 0.5, "word") for i in range(count)]


def test_a_burst_of_loud_words_is_a_cue_and_normal_speech_is_not() -> None:
    speech = calm_speech()
    levels = np.full(len(speech), -30.0) + np.random.default_rng(2).normal(0, 1, len(speech))
    levels[300:305] = -12.0

    cues = find_cues(words(speech), levels, CONFIG)

    assert len(cues) == 1 and cues[0].loud_words >= CONFIG.min_loud_words
    assert 150.0 <= cues[0].peak <= 152.5 and cues[0].first_word.startswith("w_")


def test_a_reaction_word_needs_a_raised_voice() -> None:
    speech = calm_speech()
    speech[200] = (100.0, "no")
    speech[201] = (100.5, "way")
    speech[350] = (175.0, "no")
    speech[351] = (175.5, "way")
    levels = np.full(len(speech), -30.0) + np.random.default_rng(3).normal(0, 1, len(speech))
    levels[200:202] = -24.0

    cues = find_cues(words(speech), levels, CONFIG)

    assert [(c.start, c.markers) for c in cues] == [(100.0, ("no way",))]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    project_dir = build_project(tmp_path)
    clicks = tuple(300.0 + 0.3 * i for i in range(8))  # la voix monte pendant la blague (300-315 s)
    write_wav(project_dir / "transcript" / "audio_16k.wav", DURATION, clicks, level=0.01)
    return project_dir


def test_cues_are_written_and_missing_audio_is_reported(project: Path, tmp_path: Path) -> None:
    cues = compute_reaction_cues(project, CONFIG)
    assert cues.available and read_json(project / "signals" / CUES_FILE)["available"] is True

    other = build_project(tmp_path / "sans_son")
    assert not compute_reaction_cues(other, CONFIG).available


def reply(quote: str, kind: str = "laugh", score: float = 0.8) -> dict:
    return {"reaction_type": kind, "streamer_reaction_score": score, "confidence": 0.7, "reaction_start": None,
            "reaction_end": None, "evidence_quote": quote, "reason": "Only the voice hints at laughter."}


def test_the_reaction_agent_quotes_the_transcript_and_is_corrected_once(project: Path, tmp_path: Path) -> None:
    cues = compute_reaction_cues(project, CONFIG)
    assert cues.cues
    client = FakeClient(lambda agent, messages, attempt:
                        reply("an invented sentence") if attempt == 0 else reply("I laughed for ten minutes"))
    runtime = AgentRuntime(client, tmp_path / "cache", max_retries=1, max_concurrent=1)

    document = assess_reactions(project, cues, runtime, CONFIG, DURATION, limit=1)

    assert len(document["assessments"]) == 1 and client.calls == ["reaction", "reaction"]
    assert "clip_score" not in str(document) and (project / "agents" / ASSESSMENTS_FILE).is_file()


def test_no_reaction_cannot_carry_a_high_score(project: Path, tmp_path: Path) -> None:
    cues = compute_reaction_cues(project, CONFIG)
    client = FakeClient(lambda agent, messages, attempt: reply("", kind="none", score=0.9))
    runtime = AgentRuntime(client, tmp_path / "cache", max_retries=1, max_concurrent=1)

    document = assess_reactions(project, cues, runtime, CONFIG, DURATION, limit=1)

    assert not document["assessments"] and "≤ 0.3" in " ".join(document["failures"][0]["errors"])


def test_without_cues_the_agent_is_not_called(tmp_path: Path) -> None:
    project_dir = build_project(tmp_path)
    write_json_atomic(project_dir / "signals" / CUES_FILE, {"schema_version": 1, "available": True, "cues": []})
    cues = compute_reaction_cues(project_dir, CONFIG)
    client = FakeClient(lambda agent, messages, attempt: pytest.fail("aucun appel attendu"))
    with pytest.raises(Exception, match="aucun indice"):
        assess_reactions(project_dir, cues, AgentRuntime(client, tmp_path / "c", 1, 1), CONFIG, DURATION)
