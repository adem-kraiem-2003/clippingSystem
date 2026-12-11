import json
from pathlib import Path

import cv2
import numpy as np
import pytest

from clipper.campaign_check import CampaignContext, campaign_context
from clipper.campaigns import DurationRule
from clipper.edit_schema import EditPlan
from clipper.project import Project, ProjectError, Rights, SourceInfo, now_iso, save_project
from clipper.resolve import ClipContext, ResolveError, resolve_edit
from clipper.watermark import install_watermark, manifest_path
from tests.edit_fixtures import CLIP_DURATION, GAPS, WORDS, base_plan, w
from tests.test_resolve import face_samples, library, settings  # noqa: F401  (fixtures)

NAME = "curious_mike"
COMPLIANT = {"sfx": []}


@pytest.fixture(scope="module")
def assets(tmp_path_factory: pytest.TempPathFactory, settings) -> Path:
    root = tmp_path_factory.mktemp("campaign_assets")
    image = np.zeros((250, 1000, 4), np.uint8)
    image[:, :, :3] = 255
    image[80:170, 100:900, 3] = 255
    source = root / "supplied.png"
    cv2.imencode(".png", image)[1].tofile(str(source))
    install_watermark(root, settings.campaigns[NAME].watermark, source)
    return root


def campaign_for(settings, assets: Path, title: str = "Trae Young Opens Up", rights: str = "permission",
                 min_s: float = 4, aim_min_s: float = 4) -> CampaignContext:
    campaign = settings.campaigns[NAME].model_copy(update={
        "duration": DurationRule(min_s=min_s, max_s=60, aim_min_s=aim_min_s, aim_max_s=50)})
    return CampaignContext(NAME, campaign, title, rights, assets)


def resolve(settings, library, context: CampaignContext, words=None, **changes):
    clip = ClipContext(clip_id="clip_001", source=Path("clip_001_source.mp4"), width=1920, height=1080, fps=30.0,
                       duration=CLIP_DURATION, words=words or WORDS, gaps=GAPS, samples=face_samples())
    plan = EditPlan.model_validate(base_plan(**{**COMPLIANT, **changes}))
    return resolve_edit(plan, clip, settings, library, "e", "s", context)


def errors_of(settings, library, context: CampaignContext, words=None, **changes) -> list[str]:
    with pytest.raises(ResolveError) as raised:
        resolve(settings, library, context, words, **changes)
    return raised.value.messages


def test_a_compliant_plan_resolves_with_the_watermark_on_the_render_plan(settings, library, assets) -> None:
    render, warnings = resolve(settings, library, campaign_for(settings, assets))

    assert render.campaign == NAME
    assert render.watermark is not None and render.watermark.origin == "official"
    assert render.watermark.top < render.watermark.bottom
    assert not any("substitution" in w for w in warnings)


@pytest.mark.parametrize("changes, expected", [
    ({"music": {"enabled": True, "track": "pulse_upbeat", "volume": "low", "ducking": True, "reason": "x"}},
     "musique interdite"),
    ({"sfx": [{"at": "w_000014", "sound": "whoosh", "variant": None, "level": "subtle", "reason": "x"}]},
     "effets sonores interdits"),
    ({"broll": [{"at": "w_000007", "until": "w_000010:end", "reason": "x", "suggestion": "y",
                 "source": {"kind": "none"}, "layout": "full"}]}, "B-roll interdit"),
    ({"text_overlays": []}, "accroche absente"),
])
def test_the_plan_is_refused_when_it_breaks_an_editing_rule(settings, library, assets, changes, expected) -> None:
    messages = errors_of(settings, library, campaign_for(settings, assets), **changes)

    assert any(expected in m and m.startswith(f"campagne {NAME}") for m in messages), messages


def test_a_caption_preset_outside_the_campaign_list_is_refused(settings, library, assets) -> None:
    plan = base_plan()
    plan["style"] = {"strategy": "STORYTELLING", "profile": "DEFAULT", "reason": "récit"}
    plan["captions"] = {**plan["captions"], "preset": "clean"}

    messages = errors_of(settings, library, campaign_for(settings, assets), style=plan["style"],
                         captions=plan["captions"])

    assert any("sous-titres « clean »" in m for m in messages)


def test_captions_cannot_be_switched_off(settings, library, assets) -> None:
    captions = {**base_plan()["captions"], "enabled": False}

    assert any("sous-titres obligatoires" in m
               for m in errors_of(settings, library, campaign_for(settings, assets), captions=captions))


def test_a_late_hook_is_refused(settings, library, assets) -> None:
    late = [{**base_plan()["text_overlays"][0], "at": "w_000007", "until": "w_000010:end"}]

    assert any("accroche absente" in m for m in errors_of(settings, library, campaign_for(settings, assets),
                                                          text_overlays=late))


@pytest.mark.parametrize("position", ["middle"])
def test_text_whose_band_would_cover_the_watermark_is_refused(settings, library, assets, position) -> None:
    hook = base_plan()["text_overlays"][0]
    overlays = [hook, {**hook, "text": "MORE", "at": "w_000007", "until": "w_000010:end", "position": position,
                       "purpose": "context", "style": "context"}]

    messages = errors_of(settings, library, campaign_for(settings, assets), text_overlays=overlays)

    assert any(f"position « {position} »" in m and "filigrane" in m for m in messages)


def test_captions_placed_over_the_watermark_are_refused(settings, library, assets) -> None:
    captions = {**base_plan()["captions"], "position": "middle"}

    assert any("sous-titres en position « middle »" in m for m in errors_of(
        settings, library, campaign_for(settings, assets), captions=captions))


def test_the_default_duration_limits_refuse_a_short_clip_and_only_advise_inside_the_hard_limits(
        settings, library, assets) -> None:
    default = CampaignContext(NAME, settings.campaigns[NAME], "Trae Young", "permission", assets)
    assert any("durée" in m and "20 à 60" in m for m in errors_of(settings, library, default))

    _, warnings = resolve(settings, library, campaign_for(settings, assets, min_s=4, aim_min_s=30))
    assert any("recommande" in w for w in warnings)


def test_a_source_outside_the_campaign_or_with_unknown_rights_is_refused(settings, library, assets) -> None:
    sky = errors_of(settings, library, campaign_for(settings, assets, title="The REAL Sky Bri"))
    unknown = errors_of(settings, library, campaign_for(settings, assets, rights="unknown"))

    assert any("source hors campagne" in m for m in sky)
    assert any("droits « unknown »" in m for m in unknown)


def test_an_unmasked_crude_word_on_screen_is_refused_but_a_masked_one_passes(settings, library, assets) -> None:
    words = [{**word, "word": "damn" if word["id"] == "w_000003" else word["word"]} for word in WORDS]
    bare = {**base_plan()["captions"], "corrections": {"w_000003": "fucking"}}
    masked = {**base_plan()["captions"], "corrections": {"w_000003": "f***ing"}}

    assert any("gros mot non masqué" in m for m in errors_of(settings, library, campaign_for(settings, assets),
                                                              words, captions=bare))
    render, _ = resolve(settings, library, campaign_for(settings, assets), words, captions=masked)
    assert render.watermark is not None


def test_a_crude_word_left_in_the_voice_is_reported_and_a_slur_is_refused(settings, library, assets) -> None:
    crude = [{**word, "word": "shit" if word["id"] == "w_000003" else word["word"]} for word in WORDS]
    hidden = {**base_plan()["captions"], "hide": [{"start": "w_000003", "end": "w_000003", "reason": "gros mot"}]}

    _, warnings = resolve(settings, library, campaign_for(settings, assets), crude, captions=hidden)
    assert any("audible" in w and "w_000003" in w for w in warnings)

    slur = [{**word, "word": "retarded" if word["id"] == "w_000003" else word["word"]} for word in WORDS]
    assert any("mot interdit prononcé" in m for m in errors_of(settings, library, campaign_for(settings, assets),
                                                              slur, captions=hidden))


def test_a_missing_watermark_blocks_the_plan_and_a_substitute_only_warns(settings, library, assets,
                                                                        tmp_path: Path) -> None:
    empty = campaign_for(settings, tmp_path)
    assert any("filigrane introuvable" in m for m in errors_of(settings, library, empty))

    substitute = tmp_path / "with_substitute"
    install_watermark(substitute, settings.campaigns[NAME].watermark, assets / "watermark" / "curious_mike.png")
    manifest = manifest_path(substitute, settings.campaigns[NAME].watermark)
    manifest.write_text(json.dumps({**json.loads(manifest.read_text(encoding="utf-8")), "origin": "placeholder"}),
                        encoding="utf-8")
    render, warnings = resolve(settings, library, campaign_for(settings, substitute))

    assert render.watermark.origin == "placeholder"
    assert any("substitution" in w for w in warnings)


def test_a_project_without_campaign_resolves_exactly_as_before(settings, library) -> None:
    clip = ClipContext(clip_id="clip_001", source=Path("x.mp4"), width=1920, height=1080, fps=30.0,
                       duration=CLIP_DURATION, words=WORDS, gaps=GAPS, samples=face_samples())

    render, _ = resolve_edit(EditPlan.model_validate(base_plan()), clip, settings, library, "e", "s")

    assert render.campaign is None and render.watermark is None


def project_file(directory: Path, **changes) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    save_project(directory, Project(name="demo", created_at=now_iso(), rights=Rights(status="permission"),
                                    source=SourceInfo(kind="file", reference="x.mp4", title="Trae Young"), **changes))
    return directory


def test_the_campaign_context_follows_the_project_file(settings, tmp_path: Path) -> None:
    assert campaign_context(tmp_path / "no_project", settings) is None
    assert campaign_context(project_file(tmp_path / "plain"), settings) is None

    context = campaign_context(project_file(tmp_path / "active", campaign=NAME), settings)

    assert context.name == NAME and context.source_title == "Trae Young" and context.rights == "permission"
    with pytest.raises(ProjectError, match="campagne inconnue"):
        campaign_context(project_file(tmp_path / "typo", campaign="curious_mik"), settings)
