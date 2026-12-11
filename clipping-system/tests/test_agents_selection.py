import json
import re
from pathlib import Path

import pytest
from typer.testing import CliRunner

from clipper.agent_contracts import HumorEvent, Selection
from clipper.agent_orchestrator import agents_dir, stage_analysis, stage_poi, stage_selection
from clipper.agent_runtime import AgentRuntime
from clipper.agents_report import write_agents_report
from clipper.candidate_fusion import FusionError, fuse, reference_problems
from clipper.cli import app
from clipper.clip_verifier import verify
from clipper.config import load_settings
from clipper.editorial import load_editorial
from clipper.jsonio import read_json, write_json_atomic
from clipper.plan import ClipPlan
from tests.agent_fakes import FakeClient
from tests.agent_project import BUSINESS, JOKE, build_project, segments, words_of
from tests.test_cli_campaign import config_with_assets

REPO = Path(__file__).resolve().parents[1]
CRITERIA = {"hook": 0.9, "standalone": 0.9, "value": 0.9, "payoff": 0.8, "pacing": 0.8}


@pytest.fixture(scope="module")
def settings():
    return load_settings(REPO / "config")


@pytest.fixture(scope="module")
def profile():
    return load_editorial(REPO / "config" / "editorial.yaml")["hoodrich"]


def subject(messages) -> str:
    content = messages[1]["content"]
    return "business" if "fix your credit" in content else "joke" if "aerodynamic" in content else "filler"


def window(messages) -> tuple[float, float]:
    found = re.search(r"Excerpt from ([\d.]+) s to ([\d.]+) s", messages[1]["content"])
    return float(found.group(1)), float(found.group(2))


def analysis_reply(agent: str, messages) -> dict:
    what = subject(messages)
    if agent == "humor":
        funny = what == "joke"
        return {"is_humorous": funny, "humor_score": 0.95 if funny else 0.1, "confidence": 0.9,
                "humor_type": "punchline" if funny else "none", "setup_start": 300.0 if funny else None,
                "payoff_start": 305.0 if funny else None, "payoff_end": 309.5 if funny else None,
                "reaction_end": 314.5 if funny else None, "reason": "test"}
    if agent == "business":
        valuable = what == "business"
        return {"business_value_score": 0.85 if valuable else 0.1, "confidence": 0.9,
                "topics": ["credit", "funding"] if valuable else ["none"], "key_start": 100.0 if valuable else None,
                "key_end": 119.5 if valuable else None, "key_quote": BUSINESS[0] if valuable else "",
                "reason": "test"}
    return {"story_score": 0.2, "confidence": 0.7, "kind": "none", "arc_start": None, "arc_end": None,
            "has_conclusion": False, "context_dependency": "low", "reason": "test"}


def strategy_reply(messages, hook: str = "Fix your credit before funding") -> dict:
    if subject(messages) == "business":
        return {"select": True, "start": 100.0, "end": 119.5, "category": "business", "hook_quote": BUSINESS[0],
                "criteria": CRITERIA, "context_needed": "none", "hook": hook, "title": "Fix your credit first",
                "topic": "le crédit avant le financement", "reason": "conseil clair et complet"}
    return {"select": False, "start": 300.0, "end": 314.5, "category": "humor", "hook_quote": JOKE[0],
            "criteria": {"hook": 0.6, "standalone": 0.3, "value": 0.4, "payoff": 0.7, "pacing": 0.6},
            "context_needed": "high", "hook": "My uncle's car", "title": "No engine", "topic": "blague",
            "reason": "drôle mais dépend du live"}


def approve(messages) -> dict:
    return {"decision": "APPROVE", "problems": [], "revised_start": None, "revised_end": None, "revised_hook": None}


def script(critic=approve, strategy=strategy_reply):
    def reply(agent, messages, attempt):
        if agent == "strategy":
            return strategy(messages)
        if agent == "critic":
            return critic(messages)
        return analysis_reply(agent, messages)
    return reply


def run_chain(project_dir: Path, settings, profile, client: FakeClient):
    runtime = AgentRuntime(client, agents_dir(project_dir) / "cache", 1, 1)
    stage_poi(project_dir, settings)
    stage_analysis(project_dir, settings, runtime, "hoodrich")
    return stage_selection(project_dir, settings, runtime, "hoodrich", profile)


def test_the_chain_keeps_the_business_clip_and_drops_the_funny_but_dependent_joke(tmp_path, settings, profile) -> None:
    project_dir = build_project(tmp_path)

    outcome = run_chain(project_dir, settings, profile, FakeClient(script()))

    assert [s.category for s in outcome.selections] == ["business"]
    assert any("ne le publierait pas" in why for why in outcome.rejections.values())
    joke = next(e for e in read_json(agents_dir(project_dir) / "candidate_map.json")["humor_events"] if e["is_humorous"])
    assert joke["humor_score"] == 0.95
    plan = ClipPlan.model_validate(read_json(agents_dir(project_dir) / "clip_plan.json"))
    assert len(plan.clips) == 1 and plan.clips[0].snapped is not None and plan.clips[0].status == "proposed"
    assert 99.0 < plan.clips[0].snapped.start <= 100.0
    assert not (project_dir / "clip-plan" / "clip_plan.json").exists()
    assert "Clip Critic" in write_agents_report(agents_dir(project_dir)).read_text(encoding="utf-8")


def test_a_business_clip_is_selected_even_when_the_humor_detector_scores_it_low(tmp_path, settings, profile) -> None:
    agents = settings.pipeline.agents
    gating = {**agents.gating, "humor": (*agents.gating["humor"], "business_marker")}
    wide = settings.model_copy(update={"pipeline": settings.pipeline.model_copy(update={
        "agents": agents.model_copy(update={"gating": gating})})})
    project_dir = build_project(tmp_path)

    outcome = run_chain(project_dir, wide, profile, FakeClient(script()))

    business = next(s for s in outcome.selections if s.category == "business")
    assert business.detection.humor_score == 0.1 and business.clip_score > 0.8


def test_the_critic_gets_a_single_revision_round(tmp_path, settings, profile) -> None:
    def revise_then_approve(messages):
        if "119.5 s" in messages[1]["content"]:
            return {"decision": "REVISE", "problems": [{"kind": "bad_boundaries", "detail": "ends on filler"}],
                    "revised_start": None, "revised_end": 114.5, "revised_hook": None}
        return approve(messages)

    def always_revise(messages):
        return {"decision": "REVISE", "problems": [{"kind": "weak_hook", "detail": "flat"}], "revised_start": None,
                "revised_end": None, "revised_hook": "Credit first, funding second"}

    revised = run_chain(build_project(tmp_path / "a"), settings, profile, FakeClient(script(revise_then_approve)))
    endless = run_chain(build_project(tmp_path / "b"), settings, profile, FakeClient(script(always_revise)))

    assert [r.decision for r in revised.reviews] == ["REVISE", "APPROVE"] and revised.plan.clips[0].end == 114.5
    assert [r.decision for r in endless.reviews] == ["REVISE", "REVISE"] and not endless.plan.clips
    assert any("REVISE" in why for why in endless.dropped.values())


def test_changing_a_selection_threshold_reuses_every_cached_llm_call(tmp_path, settings, profile) -> None:
    project_dir = build_project(tmp_path)
    run_chain(project_dir, settings, profile, FakeClient(script()))
    agents = settings.pipeline.agents
    stricter = settings.model_copy(update={"pipeline": settings.pipeline.model_copy(update={"agents": agents.model_copy(
        update={"strategy": agents.strategy.model_copy(update={"min_clip_score": 0.95})})})})
    client = FakeClient(script())

    outcome = run_chain(project_dir, stricter, profile, client)

    assert client.calls == []
    assert not outcome.selections and any("sous le seuil" in why for why in outcome.rejections.values())


def selection(**changes) -> Selection:
    data = {"selection_id": "sel_0001", "candidate_id": "cand_0001", "start": 100.0, "end": 119.5,
            "category": "business", "hook_quote": BUSINESS[0], "criteria": CRITERIA, "context_needed": "none",
            "clip_score": 0.99, "llm_select": True, "hook": "Fix your credit first", "title": "Fix your credit first",
            "topic": "crédit", "reason": "test",
            "detection": {k: None for k in ("hot_zone_score", "audience_score", "audio_score", "laughter_score",
                                            "humor_score", "humor_confidence", "business_value_score",
                                            "business_confidence", "story_score", "story_confidence")}}
    return Selection.model_validate({**data, **changes})


def verify_one(settings, profile, item: Selection):
    lines = segments()
    return verify([item], "source/source.mp4", words_of(lines), [(l["end"], l["end"] + 0.5) for l in lines], 600.0,
                  settings.pipeline.plan, settings.pipeline.agents.strategy, profile)


def test_a_guarantee_in_the_hook_blocks_the_clip_whatever_its_score(settings, profile) -> None:
    checked = verify_one(settings, profile, selection(hook="Guaranteed approval in 30 days"))

    assert not checked.plan.clips and "promesse interdite" in checked.excluded["sel_0001"][0]


def test_a_late_opening_line_blocks_the_clip(settings, profile) -> None:
    checked = verify_one(settings, profile, selection(start=95.0, hook_quote=BUSINESS[1], end=119.5))

    assert not checked.plan.clips and "accroche tardive" in checked.excluded["sel_0001"][0]


def test_a_verified_selection_becomes_a_plan_clip_in_the_existing_format(settings, profile) -> None:
    checked = verify_one(settings, profile, selection())

    clip = checked.plan.clips[0]
    assert clip.id == "clip_001" and clip.estimated_quality == 10 and clip.context_needed == "aucun"
    assert checked.kept == {"clip_001": "sel_0001"}
    ClipPlan.model_validate(checked.plan.model_dump(mode="json"))


def test_fusion_rejects_duplicate_ids_and_dangling_references(tmp_path, settings) -> None:
    project_dir = build_project(tmp_path)
    candidate_set = stage_poi(project_dir, settings)
    event = HumorEvent.model_validate({"event_id": "humor_0001", "candidate_id": "cand_0001", "is_humorous": False,
                                       "humor_score": 0.1, "confidence": 0.5, "humor_type": "none", "reason": "x",
                                       "structure": {"setup_start": None, "payoff_start": None, "payoff_end": None,
                                                     "reaction_end": None}})
    shortlist = settings.pipeline.agents.shortlist

    with pytest.raises(FusionError, match="double"):
        fuse("demo", candidate_set, [event, event], [], [], {}, "m", "p", shortlist)
    with pytest.raises(FusionError, match="inconnu"):
        fuse("demo", candidate_set, [event.model_copy(update={"candidate_id": "cand_0099"})], [], [], {}, "m", "p",
             shortlist)
    good = fuse("demo", candidate_set, [event], [], [], {}, "m", "p", shortlist)
    broken = good.model_copy(update={"entries": (good.entries[0].model_copy(update={"humor_event_id": "humor_0042"}),
                                                 *good.entries[1:])})
    assert reference_problems(good) == [] and "humor_0042" in reference_problems(broken)[0]


def test_the_diagnostic_commands_show_the_stages_without_calling_the_model(tmp_path, settings, profile,
                                                                          monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    project_dir = build_project(tmp_path / "projects")
    runner = CliRunner()

    poi = runner.invoke(app, ["agents", "poi", "demo"])
    run_chain(project_dir, settings, profile, FakeClient(script()))
    status = runner.invoke(app, ["agents", "status", "demo"])

    assert poi.exit_code == 0 and "appels d'analyse prévus" in poi.output
    assert status.exit_code == 0, status.output
    assert "analysis" in status.output and "selection" in status.output and "Coût cloud : 0.00 $" in status.output


def test_adopt_never_replaces_a_plan_with_approved_clips_without_force(tmp_path, settings, profile, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    project_dir = build_project(tmp_path / "projects")
    run_chain(project_dir, settings, profile, FakeClient(script()))
    approved = {"schema_version": 1, "source": "source/source.mp4", "clips": [
        {"id": "clip_001", "status": "approved", "start": 300.0, "end": 314.5, "hook": "h", "topic": "t",
         "reason": "r", "context_needed": "aucun", "estimated_quality": 8, "title": "t", "caption": "c",
         "text_overlay": "o"}]}
    write_json_atomic(project_dir / "clip-plan" / "clip_plan.json", approved)
    runner = CliRunner()

    refused = runner.invoke(app, ["agents", "adopt", "demo"])
    forced = runner.invoke(app, ["agents", "adopt", "demo", "--force"])

    assert refused.exit_code == 1 and "approuvé" in refused.output
    assert forced.exit_code == 0, forced.output
    current = json.loads((project_dir / "clip-plan" / "clip_plan.json").read_text(encoding="utf-8"))
    assert current["clips"][0]["start"] == 100.0
    history = [json.loads(p.read_text(encoding="utf-8")) for p in (project_dir / "clip-plan" / "history").glob("*.json")]
    assert any(h["clips"][0]["status"] == "approved" for h in history)
