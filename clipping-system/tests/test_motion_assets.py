import clipper.motion_assets as assets
from clipper.styles import load_styles
from tests.test_motion_catalog import REPO

TONES = load_styles(REPO / "config" / "styles.yaml").tones
HALF_SIZE = (1080, 545)
CHART = {"bars": [{"label": "Before", "value": 6, "at_s": 0.5}, {"label": "After", "value": 7, "at_s": 1.5}]}
HEADLINE = {"kicker": "72 hours", "lines": ["$9,700"], "highlight": "$9,700"}
OTHER_DRIVER = "<script>/* autre pilote */</script>"


def test_a_template_animating_a_registered_property_is_keyed_on_the_driver_script(monkeypatch) -> None:
    before = assets.motion_key("chart_grow", CHART, 4.0, HALF_SIZE, TONES)

    monkeypatch.setattr(assets, "DRIVER_SCRIPT", OTHER_DRIVER)

    assert assets.motion_key("chart_grow", CHART, 4.0, HALF_SIZE, TONES) != before


def test_the_other_templates_keep_their_cache_key_when_the_driver_changes(monkeypatch) -> None:
    before = assets.motion_key("headline_wipe", HEADLINE, 3.0, HALF_SIZE, TONES)

    monkeypatch.setattr(assets, "DRIVER_SCRIPT", OTHER_DRIVER)

    assert assets.motion_key("headline_wipe", HEADLINE, 3.0, HALF_SIZE, TONES) == before
