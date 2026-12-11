"""Phase 5 : contrôles qualité GTA (mesures, pas de note) et comparaison des trois stratégies."""
import hashlib
import json
from pathlib import Path

import pytest

from clipper.gta_compare import variant
from clipper.gta_config import load_gta_config
from clipper.gta_qc import gta_checks, summary
from clipper.gta_render import extend_render
from clipper.jsonio import write_json_atomic
from clipper.render_models import LayoutSpan
from tests.gta_selection_fixtures import editorial, moment, write_moments
from tests.test_gta_render import (  # noqa: F401  (fixtures réutilisées)
    CLIP_START,
    REPO,
    context,
    edit_plan,
    library,
    project,
    resolved,
    settings,
    write_chat,
)

GTA = load_gta_config(REPO / "config")


def checks(root: Path, plan) -> dict:
    found = gta_checks(root, "clip_001", plan, None, Path("ffmpeg"), (540, 960), (0, 960), GTA, REPO / "config", None)
    return {c.name: c for c in found}


def gta_plan(root: Path, settings, library, chat: list[str] | None = None):
    plan = edit_plan("gameplay_full", chat=chat)
    return extend_render(resolved(settings, library, plan), plan, root, "clip_001", settings, context())


def write_editorial(root: Path, **changes) -> None:
    (root / "clip-plan").mkdir(exist_ok=True)
    write_json_atomic(root / "clip-plan" / "gta_plan.json", {
        "schema_version": 1, "profile": "GTA6_LIVESTREAM",
        "clips": [editorial(1, "CRAZY_GAMEPLAY", CLIP_START, CLIP_START + 1, CLIP_START + 5, **changes)]})


def test_a_clean_gta_clip_passes_every_check(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    write_chat(root, [("c_000001", CLIP_START + 1.0, "LMAO no way")])
    write_moments(root, [moment(1, "crash_explosion", CLIP_START, CLIP_START + 3, CLIP_START + 10)])
    write_editorial(root, moment_ids=["gtam_0001"])
    plan = gta_plan(root, settings, library, chat=["c_000001"]).model_copy(update={"strategy": "GTA_STANDARD"})

    found = checks(root, plan)

    flagged = {n: c.detail for n, c in found.items() if c.status != "ok" and n not in ("gta_facecam", "gta_fallback")}
    assert flagged == {} and found["gta_facecam"].status == "ok"  # aucune mise en page avec facecam


def test_a_rewritten_or_late_chat_message_fails(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    write_chat(root, [("c_000001", CLIP_START + 1.0, "LMAO no way")])
    plan = gta_plan(root, settings, library, chat=["c_000001"])
    write_chat(root, [("c_000001", CLIP_START + 1.0, "LMAO no way!!")])
    late = plan.gta.chat.items[0].model_copy(update={"placement_error_s": 0.5})
    late_plan = plan.model_copy(update={"gta": plan.gta.model_copy(update={
        "chat": plan.gta.chat.model_copy(update={"items": (late,)})})})

    found = checks(root, late_plan)

    assert found["gta_chat_fidelity"].status == "fail" and found["gta_chat_sync"].status == "fail"


def test_a_teaser_and_a_forbidden_claim_fail_and_an_unwatched_moment_is_flagged(tmp_path: Path, settings,
                                                                              library) -> None:
    root = project(tmp_path)
    (root / "edit").mkdir(exist_ok=True)
    write_json_atomic(root / "edit" / "clip_001.edit.json", {"structure": {"teaser": {"start": "w_000010"}}})
    (root / "clip-plan").mkdir(exist_ok=True)
    write_json_atomic(root / "clip-plan" / "clip_plan.json", {"schema_version": 1, "source": "x", "clips": [
        {"id": "clip_001", "hook": "LEAKED gameplay", "title": "t", "caption": "", "text_overlay": ""}]})
    write_moments(root, [moment(1, "crash_explosion", CLIP_START, CLIP_START + 3, CLIP_START + 10, assessor="none")])
    write_editorial(root, moment_ids=["gtam_0001"])

    found = checks(root, gta_plan(root, settings, library))

    assert found["gta_chronology"].status == "fail" and found["gta_claims"].status == "fail"
    assert found["gta_evidence"].status == "warn" and "jamais regardé" in found["gta_evidence"].detail


def test_too_little_gameplay_and_a_podcast_strategy_are_flagged(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    write_editorial(root)
    plan = gta_plan(root, settings, library)
    stacked = plan.model_copy(update={"layouts": (LayoutSpan(start=0, end=plan.timeline.duration,
                                                             layout="reaction_stack", reason="test"),)})

    found = checks(root, stacked)

    assert found["gta_gameplay"].status == "warn" and "40%" in found["gta_gameplay"].detail
    assert found["gta_effects"].status == "warn" and "stratégie podcast" in found["gta_effects"].detail
    assert found["gta_facecam"].status == "warn"  # mise en page avec facecam, rendu non vérifiable ici


def test_the_report_lists_only_flagged_gta_checks() -> None:
    rows = [{"clip_id": "clip_001", "mode": "preview", "status": "warn", "checks": [
        {"name": "gta_gameplay", "status": "warn", "detail": "gameplay visible sur 40%"},
        {"name": "gta_claims", "status": "ok", "detail": "aucune"}, {"name": "loudness", "status": "warn",
                                                                     "detail": "x"}]}]
    text = summary(rows)
    assert "gta_gameplay (warn)" in text and "gta_claims" not in text and "loudness" not in text


def test_variants_respect_each_strategy_without_changing_the_content(settings) -> None:
    from tests.edit_fixtures import base_plan

    edit = base_plan()
    edit["zooms"] = edit["zooms"] * 3

    raw = variant(edit, "GTA_RAW", settings, 1.0)
    standard = variant(edit, "GTA_STANDARD", settings, 1.0)

    assert raw["style"]["strategy"] == "GTA_RAW" and raw["zooms"] == [] and raw["sfx"] == []
    assert raw["captions"]["preset"] == "minimal" and len(standard["zooms"]) == 2
    assert raw["structure"] == edit["structure"] and raw["cuts"][0]["start"] == edit["cuts"][0]["start"]
    assert all(c.get("transition", "cut") == "cut" for c in raw["cuts"])


@pytest.mark.slow
def test_the_three_strategies_are_rendered_side_by_side(mini_project, edit_settings, toolchain,
                                                        library_root) -> None:
    from clipper.assets import load_library
    from clipper.gta_compare import compare_strategies
    from clipper.plan_profiles import GTA_STAGE
    from clipper.project import Project, Rights, SourceInfo, now_iso, save_project, with_stage

    item = Project(name="demo", created_at=now_iso(), rights=Rights(status="permission"),
                   source=SourceInfo(kind="file", reference="x.mp4", title="GTA demo"))
    save_project(mini_project, with_stage(item, GTA_STAGE, {}))
    original = mini_project / "edit" / "clip_001.edit.json"
    before = hashlib.sha256(original.read_bytes()).hexdigest()

    document = compare_strategies(mini_project, "clip_001", edit_settings, toolchain, load_library(library_root))

    statuses = {row["strategy"]: row["status"] for row in document["variants"]}
    assert set(statuses) == {"GTA_RAW", "GTA_STANDARD", "GTA_ADVANCED"} and "refused" not in statuses.values()
    raw = next(r for r in document["variants"] if r["strategy"] == "GTA_RAW")
    assert raw["zooms"] == 0 and raw["sfx"] == 0 and not raw["music"]
    assert document["sheet"] and Path(document["sheet"]).is_file()
    assert hashlib.sha256(original.read_bytes()).hexdigest() == before  # l'original n'a pas bougé
    assert json.loads((mini_project / "gta" / "compare" / "clip_001_compare.json").read_text(encoding="utf-8"))
