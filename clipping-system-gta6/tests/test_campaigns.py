from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from clipper.campaigns import CampaignFile, load_campaigns
from clipper.config import load_settings

REPO_CONFIG = Path(__file__).resolve().parents[1] / "config"


def raw() -> dict:
    return yaml.safe_load((REPO_CONFIG / "campaigns.yaml").read_text(encoding="utf-8"))


def test_the_shipped_campaigns_load_and_carry_the_brief_rules() -> None:
    campaign = load_campaigns(REPO_CONFIG / "campaigns.yaml")["curious_mike"]

    assert (campaign.duration.min_s, campaign.duration.max_s) == (20, 60)
    assert not campaign.audio.allow_music and not campaign.audio.allow_sfx
    assert campaign.hook.max_start_s == 0.5
    assert "Trae Young" in campaign.allowed_sources and "Chandler Hutchison" in campaign.allowed_sources
    assert campaign.watermark.file.endswith(".png")


def test_the_juvon_campaign_carries_the_brief_rules() -> None:
    campaign = load_campaigns(REPO_CONFIG / "campaigns.yaml")["juvon"]

    assert campaign.duration.min_s == 10
    assert campaign.audio.allow_music and campaign.audio.allow_sfx and campaign.allow_broll
    assert campaign.watermark is None and campaign.hook is None
    assert campaign.subject.min_share == 0.75
    assert campaign.post.bio == "Follow @dwnengine for more"
    assert campaign.post.mentions == {"tiktok": "@dwnengine", "instagram": "@dwnengine", "youtube": "@cantfindjuvon"}


def test_the_watermark_default_spot_is_away_from_the_corners_and_centred() -> None:
    mark = load_campaigns(REPO_CONFIG / "campaigns.yaml")["curious_mike"].watermark

    assert 0.3 <= mark.x <= 0.7
    assert mark.corner_zone.height < mark.y < 1 - mark.corner_zone.height


@pytest.mark.parametrize("change, message", [
    (lambda c: c["duration"].update(min_s=70), "min_s"),
    (lambda c: c["watermark"].update(file="../outside.png"), "chemin relatif"),
    (lambda c: c["watermark"].update(file="watermark/mark.jpg"), "png"),
    (lambda c: c["watermark"].update(width_fraction=0.1), "min_width_fraction"),
    (lambda c: c["words"].update(masked=["(unclosed"]), "expression régulière"),
    (lambda c: c.update(allowed_sources=[]), "allowed_sources"),
    (lambda c: c.update(surprise=True), "surprise"),
])
def test_an_invalid_campaign_is_rejected(change, message) -> None:
    data = raw()
    change(data["campaigns"]["curious_mike"])

    with pytest.raises(ValidationError, match=message):
        CampaignFile.model_validate(data)


@pytest.mark.parametrize("change, message", [
    (lambda c: c["subject"].update(min_share=0), "min_share"),
    (lambda c: c["subject"].update(min_share=1.2), "min_share"),
    (lambda c: c["subject"].update(warn_margin=-0.1), "warn_margin"),
    (lambda c: c["post"]["mentions"].update(youtube="cantfindjuvon"), "mentions"),
    (lambda c: c["post"]["mentions"].update(myspace="@x"), "myspace"),
    (lambda c: c["post"].update(mentions={}), "mentions"),
    (lambda c: c["post"].update(bio=""), "bio"),
])
def test_an_invalid_subject_or_post_rule_is_rejected(change, message) -> None:
    data = raw()
    change(data["campaigns"]["juvon"])

    with pytest.raises(ValidationError, match=message):
        CampaignFile.model_validate(data)


def test_campaign_names_are_lowercase_identifiers() -> None:
    data = raw()
    data["campaigns"]["Bad Name"] = data["campaigns"].pop("curious_mike")

    with pytest.raises(ValidationError):
        CampaignFile.model_validate(data)


def test_settings_reject_a_campaign_naming_an_unknown_caption_preset(tmp_path: Path) -> None:
    for name in ("hardware.yaml", "pipeline.yaml", "styles.yaml"):
        (tmp_path / name).write_text((REPO_CONFIG / name).read_text(encoding="utf-8"), encoding="utf-8")
    data = raw()
    data["campaigns"]["curious_mike"]["caption_presets"] = ["does_not_exist"]
    (tmp_path / "campaigns.yaml").write_text(yaml.safe_dump(data), encoding="utf-8")

    with pytest.raises(ValidationError, match="does_not_exist"):
        load_settings(tmp_path)
