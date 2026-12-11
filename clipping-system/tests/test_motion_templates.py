import re
from html.parser import HTMLParser

import pytest
from pydantic import ValidationError

from clipper.motion_templates import (
    CAMERA_TEMPLATES,
    HALF_HEIGHT,
    TEMPLATES,
    build_motion,
    production_page,
    stage_size,
)
from clipper.styles import load_styles
from tests.test_motion_catalog import CATALOG, REPO

TONES = load_styles(REPO / "config" / "styles.yaml").tones
SAMPLES = {
    "digital_zoom": (3.0, {"at_s": 1.0, "focus_x": 0.5, "focus_y": 0.28}),
    "zoom_through": (2.6, {"at_s": 1.1}),
    "pull_back_reveal": (3.4, {"at_s": 0.3, "factor": 1.8, "hold_s": 2.0}),
    "checklist": (4.6, {"title": "Plan", "items": [{"label": "Swim", "at_s": 0.6, "mark": "cross"},
                                                   {"label": "Plan it out", "at_s": 2.6}]}),
    "chart_grow": (4.0, {"suffix": " min", "bars": [{"label": "Before", "value": 30, "at_s": 0.5},
                                                     {"label": "After", "value": 37, "at_s": 1.4, "tone": "red"}]}),
    "headline_wipe": (3.0, {"kicker": "72 hours", "lines": ["$9,700", "in 3 days"], "highlight": "$9,700"}),
    "doodle_boil": (3.2, {"marks": [{"shape": "circle", "x": 0.5, "y": 0.3}, {"shape": "arrow", "x": 0.6, "y": 0.3,
                                                                              "label": "him", "at_s": 0.9}]}),
    "phone_mockup": (4.4, {"screen": "notifications", "items": [{"at_s": 1.0, "title": "-$9,700.00", "big": True}]}),
    "glass_type": (4.0, {"kicker": "Remember", "text": "How far you came", "highlight": ["far"]}),
    "orbit": (4.6, {"items": [{"label": "NBA", "at_s": 0.4}, {"label": "Money", "at_s": 0.7},
                              {"label": "College", "at_s": 1.0}]}),
    "ui_world": (4.0, {"cards": [{"kind": "views", "text": "Views up", "slot": 0, "at_s": 0.4},
                                 {"kind": "payment", "text": "$0.00", "slot": 1, "at_s": 1.0}]}),
    "cover_story": (4.2, {"masthead": "JUVON", "headline": "The 72-hour weekend", "highlight": "72-hour",
                          "lines": [{"kicker": "Day 2", "text": "No dolphins"}]}),
    "paper_cut": (3.6, {"title": "Day 1", "subtitle": "Puerto Rico"}),
}


def test_every_lot_one_motion_of_the_catalog_has_a_template() -> None:
    import yaml

    catalog = yaml.safe_load(CATALOG.read_text(encoding="utf-8"))["motions"]
    lot_one = {m for m, motion in catalog.items() if motion["lot"] in ("1a", "1b")}

    assert lot_one == set(TEMPLATES) == set(SAMPLES)


@pytest.mark.parametrize("template_id", sorted(SAMPLES))
def test_each_template_fills_every_slot_and_keeps_its_events_inside_the_motion(template_id: str) -> None:
    duration, params = SAMPLES[template_id]

    page = build_motion(template_id, params, duration)

    leftovers = set(re.findall(r"\$\{?[a-z_]+", page.body)) - {"$backdrop_a", "$backdrop_b", "$backdrop_pix"}
    assert not leftovers, leftovers
    assert page.events and all(0 <= event.t <= duration for event in page.events)
    assert [e.t for e in page.events if e.at == "item"] == sorted(e.t for e in page.events if e.at == "item")


class _Attributes(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.names: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        self.names.update(name for name, _ in attrs)


@pytest.mark.parametrize("template_id", sorted(SAMPLES))
def test_no_quote_inside_an_attribute_breaks_the_markup(template_id: str) -> None:
    duration, params = SAMPLES[template_id]
    parser = _Attributes()

    parser.feed(build_motion(template_id, params, duration).body)

    assert parser.names <= {"class", "style", "d", "viewbox", "src", "alt", "id", "values", "width", "height", "x",
                            "y", "fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin", "cx", "cy", "r",
                            "rx", "preserveaspectratio"}, parser.names


def test_the_checklist_ticks_each_item_after_it_appears_and_ends_on_a_success() -> None:
    page = build_motion("checklist", *reversed(SAMPLES["checklist"]))

    assert [(e.at, e.t) for e in page.events] == [("start", 0.0), ("item", 0.85), ("item", 2.85), ("end", 3.25)]
    assert page.body.count('class="row') == 2 and "M12 12 L36 36" in page.body


def test_the_chart_counts_up_to_each_value_and_shows_the_formatted_number_at_the_end() -> None:
    page = build_motion("chart_grow", {"prefix": "$", "bars": [{"label": "A", "value": 500, "at_s": 0.2},
                                                               {"label": "B", "value": 9700, "at_s": 1.0}]}, 3.0)

    assert "--n: 9700" in page.body and ">$9,700<" in page.body
    assert page.events[-1] == ("end", 1.82)


@pytest.mark.parametrize("template_id, params, message", [
    ("checklist", {"items": [{"label": "B", "at_s": 2.0}, {"label": "A", "at_s": 1.0}]}, "dans l'ordre"),
    ("chart_grow", {"bars": [{"label": "A", "value": 0, "at_s": 0}, {"label": "B", "value": 0, "at_s": 1}]},
     "positive"),
    ("headline_wipe", {"lines": ["a much too long headline line"]}, "18 caractères"),
    ("ui_world", {"cards": [{"kind": "like", "text": "a", "slot": 0, "at_s": 0},
                            {"kind": "views", "text": "b", "slot": 0, "at_s": 1}]}, "même place"),
    ("phone_mockup", {"screen": "chat", "items": [{"at_s": 1.0}]}, "titre ou un texte"),
])
def test_impossible_parameters_are_refused(template_id: str, params: dict, message: str) -> None:
    with pytest.raises(ValidationError, match=message):
        build_motion(template_id, params, 4.0)


def test_an_event_after_the_end_of_the_motion_is_refused() -> None:
    with pytest.raises(ValueError, match="après la fin"):
        build_motion("checklist", {"items": [{"label": "late", "at_s": 3.9}]}, 4.0)


def test_text_is_escaped_in_the_page() -> None:
    page = build_motion("glass_type", {"text": "<b>bold</b> & co"}, 3.0)

    assert "&lt;b&gt;bold&lt;/b&gt;" in page.body and "&amp;" in page.body


def test_half_band_templates_are_drawn_for_the_top_half_and_scaled_to_the_requested_size() -> None:
    page = build_motion("checklist", *reversed(SAMPLES["checklist"]))

    document = production_page("checklist", page, TONES, 1080, HALF_HEIGHT, 4.6)

    assert stage_size("checklist") == (1080, HALF_HEIGHT) and stage_size("orbit") == (1080, 1090)
    assert 'data-duration="4.6"' in document and "data-no-timeline" in document
    assert "transform: scale(1.00000)" in document and "background: transparent" in document
    assert "m-exit 320ms var(--ease-in-out) 4.280s" in document


def test_a_template_animating_a_registered_property_reads_every_animation_so_the_renderer_drives_it() -> None:
    chart = production_page("chart_grow", build_motion("chart_grow", *reversed(SAMPLES["chart_grow"])), TONES, 1080,
                            HALF_HEIGHT, 4.0)
    headline = production_page("headline_wipe", build_motion("headline_wipe", *reversed(SAMPLES["headline_wipe"])),
                               TONES, 1080, HALF_HEIGHT, 3.0)

    assert "@property --n" in chart and "document.getAnimations()" in chart
    assert chart.rindex("</div>") < chart.index("<script>") < chart.index("</body>")
    assert "getAnimations" not in headline


def test_camera_templates_wait_for_the_mockup_backdrops() -> None:
    page = build_motion("zoom_through", {"at_s": 1.1}, 2.6)

    assert CAMERA_TEMPLATES == {"digital_zoom", "zoom_through", "pull_back_reveal"}
    assert "$backdrop_a" in page.body and "$backdrop_b" in page.body


def test_the_orbit_pills_never_travel_beyond_their_own_place() -> None:
    duration, params = SAMPLES["orbit"]
    page = build_motion("orbit", params, duration)
    template = (REPO / "src" / "clipper" / "motions" / "orbit.html").read_text(encoding="utf-8")

    assert "offset-path" not in template and "offset-distance" not in template
    assert "ob-travel" not in template
    assert all(f'--t:{item["at_s"]:.3f}s' in page.body for item in params["items"])
    assert [n for n in range(1, 7) if f".sat:nth-child({n})" in template] == [1, 2, 3, 4, 5, 6]
    assert "left: 60px" in template
    assert "scale(1.6)" in template
