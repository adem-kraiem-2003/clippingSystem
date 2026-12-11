import json

import pytest
from pydantic import ValidationError

from clipper.edit_schema import EditPlan, edit_json_schema
from tests.edit_fixtures import base_plan


def test_a_complete_edit_plan_is_accepted_and_immutable() -> None:
    plan = EditPlan.model_validate(base_plan())

    assert plan.style.strategy == "FAST_PACED"
    assert plan.cuts[0].type == "words"
    with pytest.raises(ValidationError):
        plan.clip_id = "clip_002"


@pytest.mark.parametrize("anchor", ["w_000123", "w_000123:end", "t=12", "t=12.40", "@start", "@end"])
def test_anchors_accept_words_word_ends_clip_times_and_output_edges(anchor: str) -> None:
    zooms = [{"at": anchor, "until": None, "strength": "subtle", "ease": "snap", "reason": "r"}]

    assert EditPlan.model_validate(base_plan(zooms=zooms)).zooms[0].at == anchor


@pytest.mark.parametrize("anchor", ["12.5", "w_12", "t=-1", "w_000123:start", "00:12", "x=100"])
def test_anchors_reject_pixel_coordinates_and_free_syntax(anchor: str) -> None:
    zooms = [{"at": anchor, "until": None, "strength": "subtle", "ease": "snap", "reason": "r"}]

    with pytest.raises(ValidationError):
        EditPlan.model_validate(base_plan(zooms=zooms))


def test_unknown_keys_and_unknown_vocabulary_are_rejected() -> None:
    with pytest.raises(ValidationError):
        EditPlan.model_validate(base_plan(ffmpeg_filter="zoompan=z=1.2"))
    with pytest.raises(ValidationError):
        EditPlan.model_validate(base_plan(style={"strategy": "EPIC", "profile": "DEFAULT", "reason": "r"}))


def test_cuts_are_either_word_ranges_or_pauses() -> None:
    cuts = [{"type": "pause", "after": "w_000005", "keep_s": 0.3, "reason": "blanc", "transition": "punch_in"}]

    plan = EditPlan.model_validate(base_plan(cuts=cuts))

    assert plan.cuts[0].type == "pause" and plan.cuts[0].keep_s == 0.3
    with pytest.raises(ValidationError):
        EditPlan.model_validate(base_plan(cuts=[{"type": "pause", "after": "w_000005", "reason": "r",
                                                 "transition": "cut"}]))


def test_music_needs_a_track_a_volume_and_a_ducking_choice_when_enabled() -> None:
    enabled = {"enabled": True, "track": "pad_calm", "volume": "low", "offset_s": 0, "ducking": True,
               "fade_in_s": 0.5, "fade_out_s": 1.5, "reason": "émotion"}

    assert EditPlan.model_validate(base_plan(music=enabled)).music.track == "pad_calm"
    with pytest.raises(ValidationError, match="track"):
        EditPlan.model_validate(base_plan(music={**enabled, "track": None}))


def test_an_ending_other_than_a_cut_needs_a_duration() -> None:
    structure = base_plan()["structure"]

    with pytest.raises(ValidationError, match="duration_s"):
        EditPlan.model_validate(base_plan(structure={**structure, "ending": {"type": "freeze", "duration_s": 0}}))
    with pytest.raises(ValidationError, match="duration_s"):
        EditPlan.model_validate(base_plan(structure={**structure, "ending": {"type": "cut", "duration_s": 1}}))


@pytest.mark.parametrize("text", ["HE DID IT 😭", "{\\an8}HACK", "LINE\\NBREAK"])
def test_on_screen_text_rejects_emoji_and_subtitle_markup(text: str) -> None:
    overlay = {**base_plan()["text_overlays"][0], "text": text}

    with pytest.raises(ValidationError):
        EditPlan.model_validate(base_plan(text_overlays=[overlay]))


def test_broll_source_is_a_card_a_library_asset_or_an_explicit_gap() -> None:
    broll = [{"at": "w_000007", "until": "w_000013:end", "reason": "chiffre", "suggestion": "photo du ciel",
              "source": {"kind": "card", "title": "20,000 GONE", "subtitle": "in ten minutes"}, "layout": "full"},
             {"at": "w_000014", "until": "w_000016", "reason": "lieu", "suggestion": "archive photo",
              "source": {"kind": "none"}, "layout": "top_half"}]

    plan = EditPlan.model_validate(base_plan(broll=broll))

    assert [b.source.kind for b in plan.broll] == ["card", "none"]


def test_json_schema_lists_the_closed_vocabulary() -> None:
    schema = json.dumps(edit_json_schema())

    for name in ("FAST_PACED", "bold_highlight", "track_face", "whoosh", "punch_in", "fade_out"):
        assert name in schema
