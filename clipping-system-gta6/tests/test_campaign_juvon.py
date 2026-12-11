from pathlib import Path

import pytest
from typer.testing import CliRunner

from clipper.campaign_check import CampaignContext, campaign_context, source_problems, subject_problems
from clipper.campaigns import DurationRule
from clipper.cli import app
from clipper.edit_schema import EditPlan
from clipper.edit_summary import format_render_summary
from clipper.jsonio import write_json_atomic
from clipper.posts import post_lines
from clipper.project import Project, Rights, SourceInfo, create_project, load_project, now_iso, save_project
from clipper.report import write_report
from clipper.resolve import ClipContext, ResolveError, resolve_edit
from tests.edit_fixtures import CLIP_DURATION, GAPS, WORDS, base_plan
from tests.test_cli_campaign import config_with_assets
from tests.test_resolve import face_samples, library, settings  # noqa: F401  (fixtures)

NAME = "juvon"
FACES = face_samples()
MUSIC = {"enabled": True, "track": "pulse_upbeat", "volume": "low", "ducking": True, "reason": "énergie"}
runner = CliRunner()


def card(layout: str, first: str = "w_000002") -> list[dict]:
    return [{"at": first, "until": "w_000015:end", "reason": "chiffre", "suggestion": "ciel", "layout": layout,
             "source": {"kind": "card", "title": "WE GO UP", "subtitle": "and we fly"}}]


def context_for(settings, title: str = "Juvon vlog", rights: str = "permission", credit: str = ""
                ) -> CampaignContext:
    campaign = settings.campaigns[NAME].model_copy(update={
        "duration": DurationRule(min_s=4, max_s=90, aim_min_s=4, aim_max_s=50)})
    return CampaignContext(NAME, campaign, title, rights, Path("."), credit)


def resolve(settings, library, context: CampaignContext, samples=FACES, **changes):
    clip = ClipContext(clip_id="clip_001", source=Path("clip_001_source.mp4"), width=1920, height=1080, fps=30.0,
                       duration=CLIP_DURATION, words=WORDS, gaps=GAPS, samples=samples)
    return resolve_edit(EditPlan.model_validate(base_plan(**changes)), clip, settings, library, "e", "s", context)


def errors_of(settings, library, context: CampaignContext, samples=FACES, **changes) -> list[str]:
    with pytest.raises(ResolveError) as raised:
        resolve(settings, library, context, samples, **changes)
    return raised.value.messages


def test_a_campaign_without_watermark_or_hook_lets_music_sfx_and_half_screen_cards_through(settings,
                                                                                            library) -> None:
    render, warnings = resolve(settings, library, context_for(settings), music=MUSIC, broll=card("top_half"),
                               text_overlays=[])

    assert render.campaign == NAME and render.watermark is None
    assert render.music is not None and render.sfx and render.cards
    assert not any("filigrane" in w for w in warnings)


def test_a_face_on_screen_all_along_satisfies_the_subject_rule(settings, library) -> None:
    _, warnings = resolve(settings, library, context_for(settings))

    assert not any("visage" in w for w in warnings)


def test_a_clip_without_any_face_is_refused_by_the_subject_rule(settings, library) -> None:
    messages = errors_of(settings, library, context_for(settings), samples=face_samples(present=False))

    assert any(m.startswith(f"campagne {NAME}") and "visage à l'écran 0%" in m and "75%" in m for m in messages)


def test_a_full_frame_card_hides_the_face_but_a_half_frame_card_does_not(settings, library) -> None:
    hidden = errors_of(settings, library, context_for(settings), broll=card("full"))
    render, _ = resolve(settings, library, context_for(settings), broll=card("top_half"))

    assert any("visage à l'écran" in m for m in hidden)
    assert render.cards


def test_the_subject_rule_cannot_be_measured_without_the_face_tracking(settings, library) -> None:
    centred = {"layout": "center", "no_face": "center", "shots": []}

    messages = errors_of(settings, library, context_for(settings), samples=None, reframe=centred)

    assert any(m.startswith(f"campagne {NAME}") and "suivi du visage" in m for m in messages)


@pytest.mark.parametrize("share, errors, warnings", [(0.60, 1, 0), (0.77, 0, 1), (0.90, 0, 0)])
def test_the_share_of_face_is_an_error_below_the_minimum_and_a_warning_close_to_it(settings, share, errors,
                                                                                    warnings) -> None:
    found_errors, found_warnings = subject_problems(settings.campaigns[NAME], share)

    assert (len(found_errors), len(found_warnings)) == (errors, warnings)


def test_a_campaign_without_subject_rule_never_complains_about_faces(settings) -> None:
    assert subject_problems(settings.campaigns["curious_mike"], 0.0) == ([], [])


def test_the_source_is_recognised_by_its_channel_or_by_the_file_name(settings) -> None:
    by_channel = context_for(settings, title="How I make money", credit="CantFindJuvon")
    by_name = context_for(settings, title="Juvon raw footage 03")
    other = context_for(settings, title="Some podcast", credit="Other Channel")

    assert source_problems(by_channel) == [] and source_problems(by_name) == []
    assert any("source hors campagne" in p for p in source_problems(other))


def test_the_campaign_context_carries_the_channel_of_the_project_source(settings, tmp_path: Path) -> None:
    source = SourceInfo(kind="url", reference="https://example.com/v", title="How I spend money",
                        channel="DWNEngine")
    save_project(tmp_path, Project(name="demo", created_at=now_iso(), rights=Rights(status="permission"),
                                   source=source, campaign=NAME))

    context = campaign_context(tmp_path, settings)

    assert "DWNEngine" in context.source_credit and source_problems(context) == []


def test_each_caption_is_the_hook_followed_by_the_mention_of_its_platform(settings, library) -> None:
    render, _ = resolve(settings, library, context_for(settings))

    text = "\n".join(post_lines(NAME, settings.campaigns[NAME].post, [render]))

    assert "Follow @dwnengine for more" in text and "## clip_001" in text
    assert "- TikTok : THE PLAN @dwnengine" in text
    assert "- Instagram Reels : THE PLAN @dwnengine" in text
    assert "- YouTube Shorts : THE PLAN @cantfindjuvon" in text


def test_a_clip_without_hook_still_gets_the_mandatory_mention(settings, library) -> None:
    render, _ = resolve(settings, library, context_for(settings), text_overlays=[])

    text = "\n".join(post_lines(NAME, settings.campaigns[NAME].post, [render]))

    assert "- TikTok : @dwnengine" in text and "- YouTube Shorts : @cantfindjuvon" in text


def juvon_project(root: Path, render) -> Path:
    project_dir = root / "demo"
    create_project(project_dir, SourceInfo(kind="file", reference="x.mp4", title="Juvon vlog"),
                   Rights(status="permission"))
    save_project(project_dir, load_project(project_dir).model_copy(update={"campaign": NAME}))
    write_json_atomic(project_dir / "edit" / "clip_001.render.json", render.model_dump(mode="json"))
    return project_dir


def test_the_posts_command_writes_the_caption_sheet_of_the_resolved_clips(settings, library, tmp_path: Path,
                                                                           monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    render, _ = resolve(settings, library, context_for(settings))
    project_dir = juvon_project(tmp_path / "projects", render)

    result = runner.invoke(app, ["campaign", "posts", "demo"])

    assert result.exit_code == 0, result.output
    sheet = (project_dir / "POSTS.md").read_text(encoding="utf-8")
    assert "- TikTok : THE PLAN @dwnengine" in sheet and "@dwnengine" in result.output


def test_the_posts_command_explains_what_is_missing(settings, library, tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setenv("CLIPPER_CONFIG_DIR", str(config_with_assets(tmp_path)))
    project_dir = tmp_path / "projects" / "demo"
    create_project(project_dir, SourceInfo(kind="file", reference="x.mp4", title="Juvon vlog"),
                   Rights(status="permission"))

    no_campaign = runner.invoke(app, ["campaign", "posts", "demo"])
    save_project(project_dir, load_project(project_dir).model_copy(update={"campaign": NAME}))
    no_plan = runner.invoke(app, ["campaign", "posts", "demo"])
    save_project(project_dir, load_project(project_dir).model_copy(update={"campaign": "curious_mike"}))
    no_rule = runner.invoke(app, ["campaign", "posts", "demo"])

    assert no_campaign.exit_code == 1 and "aucune campagne" in no_campaign.output
    assert no_plan.exit_code == 1 and "edit validate" in no_plan.output
    assert no_rule.exit_code == 1 and "n'impose pas de légende" in no_rule.output


def test_the_report_of_a_campaign_without_watermark_does_not_ask_for_one(settings, library, tmp_path: Path) -> None:
    render, _ = resolve(settings, library, context_for(settings))
    project_dir = juvon_project(tmp_path, render)

    report = write_report(project_dir).read_text(encoding="utf-8")

    assert "## Campagne" in report and "| clip_001 |" in report
    assert "ABSENT" not in report and "Filigrane non officiel" not in report


def test_the_validation_summary_says_that_no_watermark_is_required(settings, library) -> None:
    render, warnings = resolve(settings, library, context_for(settings))

    assert f"campagne {NAME} : aucun filigrane exigé" in format_render_summary(render, warnings)
