import json
from pathlib import Path

import pytest
import yaml
from pydantic import ValidationError

from clipper.assets import load_library
from clipper.edit_builder import (
    BrollSpec,
    CaptionsSpec,
    ClipSpec,
    ClipWords,
    MomentSpec,
    MusicSpec,
    OverlaySpec,
    SfxSpec,
    SpecError,
    WordsCutSpec,
    ZoomSpec,
    build_plan,
    build_project,
    load_specs,
)
from clipper.edit_schema import EditPlan
from clipper.edit_store import edit_file
from clipper.render import validate_clip
from clipper.shots import CLOSE_UP, WIDE, ShotSpan
from tests.conftest import MINI_WORDS


def spec(**changes) -> ClipSpec:
    base = dict(
        types=("story",), emotion="excited", pace="medium", summary="un plan puis une chute",
        moments=(MomentSpec(phrase="nobody believed", kind="payoff", note="personne ne l'a cru"),),
        strategy="FAST_PACED", profile="ENERGETIC", reason="rapide", payoff=("nobody believed me", "@end"),
        pauses=(0.5, 0.2), pauses_reason="rythme", reframe="center",
        zooms=(ZoomSpec(at="nobody", until="@end", strength="medium", ease="smooth", reason="chute"),),
        captions=CaptionsSpec(preset="bold_highlight", corrections={"plan is": "PLAN|IS"}, emphasis=("fly",)),
        overlays=(OverlaySpec(text="THE PLAN", until="simple"),), added_value="accroche et rythme")
    return ClipSpec(**{**base, **changes})


def test_phrases_are_found_case_and_punctuation_insensitively_with_an_optional_time_floor() -> None:
    words = ClipWords("clip_001", MINI_WORDS)

    assert words.find("the plan is simple") == (1, 4)
    assert words.find("we@2") == (5, 5)
    assert words.first_id("Nobody believed") == "w_000011"
    assert words.last_id("fly") == "w_000010"
    with pytest.raises(SpecError, match="introuvable"):
        words.find("nobody believed you")


def test_a_phrase_tolerates_a_word_split_in_two_tokens_and_star_finds_every_occurrence() -> None:
    split = [{"id": "w_000001", "word": "y", "start": 0.0, "end": 0.1}, {"id": "w_000002", "word": "'all", "start": 0.1, "end": 0.3},
             {"id": "w_000003", "word": "go", "start": 0.4, "end": 0.6}, {"id": "w_000004", "word": "go", "start": 0.7, "end": 0.9}]
    words = ClipWords("clip_001", split)

    assert words.find("yall go") == (0, 2)
    assert words.matches("go*") == [(2, 2), (3, 3)]


def test_the_plan_carries_word_ids_corrections_and_overlay_anchors() -> None:
    plan = build_plan("clip_001", spec(), MINI_WORDS, 6.0, None, 30.0)

    assert plan["structure"]["start"] == "w_000001" and plan["structure"]["end"] == "w_000013:end"
    assert plan["structure"]["payoff"] == {"start": "w_000011", "end": "w_000013:end"}
    assert plan["captions"]["corrections"] == {"w_000003": "PLAN", "w_000004": "IS"}
    assert plan["captions"]["emphasis"] == ["w_000010"]
    assert plan["text_overlays"][0]["at"] == "@start" and plan["text_overlays"][0]["until"] == "w_000005:end"
    assert plan["zooms"][0] == {"at": "w_000011", "until": "@end", "strength": "medium", "ease": "smooth",
                                "reason": "chute"}
    assert plan["reframe"] == {"layout": "center", "no_face": "center", "shots": []}
    EditPlan.model_validate(plan)


def test_a_correction_with_fewer_parts_than_words_hides_the_rest_and_fillers_are_hidden() -> None:
    words = [{"id": f"w_{i:06d}", "word": w, "start": i * 0.4, "end": i * 0.4 + 0.3}
             for i, w in enumerate(["so", "bo", "don", "um", "go"], 1)]
    plan = build_plan("clip_001", spec(payoff=("go", "@end"), moments=(), zooms=(), overlays=(
        OverlaySpec(text="HELLO", until="so"),),
        captions=CaptionsSpec(preset="karaoke", corrections={"bo don": "Bogdanovic"})), words, 2.5, None, 30.0)

    hidden = {h["start"] for h in plan["captions"]["hide"]}
    assert plan["captions"]["corrections"] == {"w_000002": "Bogdanovic"}
    assert hidden == {"w_000003", "w_000004"}


def test_broll_sfx_and_music_are_written_with_word_anchored_times() -> None:
    plan = build_plan("clip_001", spec(
        broll=(BrollSpec(at="we go", until="fly", reason="illustrer", asset="golf_swing"),
               BrollSpec(at="nobody", until="@end", layout="full", reason="liste", card_title="1 THE PLAN",
                         card_subtitle="simple")),
        sfx=(SfxSpec(at="we go", sound="whoosh", reason="entrée du B-roll"),),
        music=MusicSpec(track="pad_calm", reason="ambiance")), MINI_WORDS, 6.0, None, 30.0)

    assert plan["broll"][0] == {"at": "w_000006", "until": "w_000010:end", "reason": "illustrer",
                                "suggestion": "golf_swing", "source": {"kind": "asset", "asset": "golf_swing"},
                                "layout": "top_half"}
    assert plan["broll"][1]["source"] == {"kind": "card", "title": "1 THE PLAN", "subtitle": "simple"}
    assert plan["broll"][1]["until"] == "@end" and plan["broll"][1]["layout"] == "full"
    assert plan["sfx"] == [{"at": "w_000006", "sound": "whoosh", "variant": None, "level": "subtle",
                            "reason": "entrée du B-roll"}]
    assert plan["music"] == {"enabled": True, "track": "pad_calm", "volume": "low", "offset_s": 0, "ducking": True,
                             "fade_in_s": 0.3, "fade_out_s": 0.6, "reason": "ambiance"}
    EditPlan.model_validate(plan)


def test_caption_tones_are_forced_by_phrase_and_validate_against_the_plan_schema() -> None:
    plan = build_plan("clip_001", spec(captions=CaptionsSpec(preset="pop", green=("fly",), red=("nobody believed",),
                                                             neutral=("plan",))), MINI_WORDS, 6.0, None, 30.0)

    assert plan["captions"]["tones"] == {"w_000010": "green", "w_000011": "red", "w_000012": "red",
                                         "w_000003": "none"}
    EditPlan.model_validate(plan)


def test_a_broll_needs_exactly_one_source() -> None:
    with pytest.raises(ValidationError, match="asset"):
        BrollSpec(at="we go", until="fly", reason="x")
    with pytest.raises(ValidationError, match="asset"):
        BrollSpec(at="we go", until="fly", reason="x", asset="golf_swing", card_title="TITRE")


def test_without_broll_sfx_or_music_the_plan_keeps_its_voice_only_defaults() -> None:
    plan = build_plan("clip_001", spec(), MINI_WORDS, 6.0, None, 30.0)

    assert plan["broll"] == [] and plan["sfx"] == []
    assert plan["music"] == {"enabled": False, "reason": "audio du podcast seul"}


def test_wide_shots_become_fit_blur_changes_anchored_on_the_cuts() -> None:
    spans = [ShotSpan(0.0, 2.0, CLOSE_UP), ShotSpan(2.0, 4.0, WIDE), ShotSpan(4.0, 6.0, CLOSE_UP)]

    plan = build_plan("clip_001", spec(reframe="auto"), MINI_WORDS, 6.0, spans, 30.0)

    assert plan["reframe"]["layout"] == CLOSE_UP and plan["reframe"]["no_face"] == WIDE
    assert [(s["layout"], s["at"]) for s in plan["reframe"]["shots"]] == [(WIDE, "t=1.9833"), (CLOSE_UP, "t=3.9833")]


def test_the_track_mode_forces_the_face_crop_even_on_wide_shots() -> None:
    spans = [ShotSpan(0.0, 6.0, WIDE)]

    plan = build_plan("clip_001", spec(reframe="track"), MINI_WORDS, 6.0, spans, 30.0)

    assert plan["reframe"] == {"layout": "track_face", "no_face": "hold", "shots": []}
    EditPlan.model_validate(plan)


def test_cuts_become_word_cuts_with_their_transition() -> None:
    plan = build_plan("clip_001", spec(cuts=(WordsCutSpec(phrase="so the", reason="amorce", transition="punch_in"),)),
                      MINI_WORDS, 6.0, None, 30.0)

    assert plan["cuts"] == [{"type": "words", "start": "w_000001", "end": "w_000002", "reason": "amorce",
                             "transition": "punch_in"}]


def test_specification_errors_are_reported_readably(tmp_path: Path) -> None:
    bad = tmp_path / "specs.yaml"
    bad.write_text(yaml.safe_dump({"clips": {"clip_001": {"types": ["story"], "surprise": 1}}}), encoding="utf-8")

    with pytest.raises(SpecError, match="clip_001"):
        load_specs(bad)
    bad.write_text("clips: [unclosed", encoding="utf-8")
    with pytest.raises(SpecError, match="YAML invalide"):
        load_specs(bad)


def test_building_a_project_refuses_to_overwrite_a_different_plan_unless_forced(mini_project, edit_settings, toolchain,
                                                                                   library_root) -> None:
    specs = {"clip_001": spec()}
    existing = json.loads(edit_file(mini_project, "clip_001").read_text(encoding="utf-8"))

    with pytest.raises(SpecError, match="--force"):
        build_project(mini_project, specs, ["clip_001"], edit_settings, toolchain, None, force=False)
    [written] = build_project(mini_project, specs, ["clip_001"], edit_settings, toolchain, None, force=True)

    assert json.loads(written.read_text(encoding="utf-8"))["style"]["strategy"] == "FAST_PACED"
    assert any((mini_project / "edit" / "history").glob("clip_001.edit.*.json"))
    assert existing["music"]["enabled"] is True
    plan, _, _ = validate_clip(mini_project, "clip_001", edit_settings, toolchain, load_library(library_root))
    assert plan.strategy == "FAST_PACED" and plan.captions.events
    build_project(mini_project, specs, ["clip_001"], edit_settings, toolchain, None, force=False)
