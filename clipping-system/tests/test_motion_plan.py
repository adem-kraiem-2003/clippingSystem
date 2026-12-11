import pytest

from clipper.assets import load_library
from clipper.motion_catalog import Catalog
from clipper.motion_plan import _montage_problems, layer_of
from clipper.render_models import AssetUse, BrollSpec, MotionEventSpec, MotionSpec
from clipper.resolve import ResolveError
from clipper.sfx_cues import Cue, music_dips, place_cues, thin, wants_sound
from tests.edit_fixtures import base_plan
from tests.test_resolve import REPO, context, library, overlay_broll, settings  # noqa: F401  (fixtures)

from clipper.edit_schema import EditPlan
from clipper.resolve import resolve_edit


def with_available(settings, *types: str, status: str = "available"):
    """Le catalogue réel porte des dates de vérification ; un statut recalé en blackbox doit les effacer."""
    motions = {k: (v.model_copy(update={"status": status, "verified_at": None}) if k in types else v)
               for k, v in settings.motions.motions.items()}
    catalog = Catalog.model_validate({**settings.motions.model_dump(), "motions": {
        k: v.model_dump() for k, v in motions.items()}})
    return settings.model_copy(update={"motions": catalog})


CHECKLIST = {"type": "checklist", "at": "w_000007", "until": "w_000013:end", "beat": "enumeration",
             "reason": "deux étapes dites", "params": {"title": "Plan", "items": [
                 {"label": "Go up", "at": "w_000008"}, {"label": "Fly", "at": "w_000013"}]}}


def resolve_with(settings, library, motions, **changes):
    plan = EditPlan.model_validate(base_plan(motions=motions, zooms=[], **changes))
    return resolve_edit(plan, context(), settings, library, "e", "s")


def test_a_half_band_motion_gets_output_times_its_size_its_asset_and_moves_the_captions_down(settings, library):
    ready = with_available(settings, "checklist")

    render, warnings = resolve_with(ready, library, [CHECKLIST])

    [motion] = render.motions
    assert (motion.id, motion.layer, motion.width, motion.height) == ("m01", "half", 1080, 545)
    first, second = (item["at_s"] for item in motion.params["items"])
    assert first == pytest.approx(0.2, abs=0.02) and second > first
    assert [e.at for e in motion.events][:3] == ["start", "item", "item"]
    assert motion.events[1].t == pytest.approx(motion.start + first + 0.25, abs=0.01)
    assert motion.asset.endswith(".webm") and "motion_cache" in motion.asset
    moved = [e for e in render.captions.events if e.position == "band_bottom"]
    assert moved and all(e.start < motion.end and e.end > motion.start for e in moved)


def test_motion_sounds_land_their_attack_on_the_motion_event_and_keep_the_plan_sounds(settings, library):
    ready = with_available(settings, "checklist")

    render, _ = resolve_with(ready, library, [{**CHECKLIST, "sfx": "on"}])

    from_motion = [s for s in render.sfx if s.origin == "motion:m01"]
    assert from_motion and any(s.origin == "plan" for s in render.sfx)
    events = {round(e.t, 3) for e in render.motions[0].events}
    assert all(round(s.at + s.impact_s, 3) in events or s.at == 0 for s in from_motion)
    assert all(s.voice_cap_db is not None and s.fade_out_s > 0 for s in from_motion)


def test_a_muted_motion_adds_no_sound(settings, library):
    render, _ = resolve_with(with_available(settings, "checklist"), library, [{**CHECKLIST, "sfx": "none"}])

    assert all(s.origin == "plan" for s in render.sfx)


@pytest.mark.parametrize("motion, message", [
    ({**CHECKLIST, "type": "laser_show"}, "inconnue du catalogue"),
    ({**CHECKLIST, "type": "frame_break"}, "détourage"),
    ({**CHECKLIST, "type": "money_burst"}, "sa propre section"),
    ({**CHECKLIST, "beat": "birthday"}, "passage « birthday » inconnu"),
    ({**CHECKLIST, "until": "w_000007:end"}, "dure de 2 à 12 s"),
    ({**CHECKLIST, "params": {"items": [{"label": "x", "at": "w_000013"}, {"label": "y", "at": "w_000008"}]}},
     "dans l'ordre"),
])
def test_impossible_motions_are_refused_with_a_reason(settings, library, motion, message):
    with pytest.raises(ResolveError, match=message):
        resolve_with(with_available(settings, "checklist"), library, [motion])


def test_a_planned_motion_is_not_usable_yet(settings, library):
    with pytest.raises(ResolveError, match="pas encore branchée"):
        resolve_with(with_available(settings, "checklist", status="planned"), library, [CHECKLIST])


def test_two_main_motions_at_the_same_time_and_too_many_motions_are_refused(settings, library):
    ready = with_available(settings, "checklist", "headline_wipe")
    headline = {"type": "headline_wipe", "at": "w_000009", "until": "w_000013:end", "beat": "claim",
                "reason": "titre", "params": {"lines": ["WE FLY"]}}

    with pytest.raises(ResolveError) as error:
        resolve_with(ready, library, [CHECKLIST, headline])

    assert any("en même temps" in m for m in error.value.messages)
    assert any("en autorise 1" in m for m in error.value.messages)


def test_a_motion_on_an_unusual_passage_and_a_calm_clip_only_warn(settings, library):
    ready = with_available(settings, "checklist")
    analysis = {**base_plan()["analysis"], "pace": "slow", "emotion": "calm"}

    _, warnings = resolve_with(ready, library, [{**CHECKLIST, "beat": "joke", "confidence": 0.3}], analysis=analysis)

    assert any("ne sert pas d'habitude" in w for w in warnings)
    assert any("confiance faible" in w for w in warnings)


def test_layers_follow_the_template_and_the_catalog(settings):
    catalog = settings.motions

    assert layer_of("checklist", catalog.motions["checklist"]) == "half"
    assert layer_of("orbit", catalog.motions["orbit"]) == "band"
    assert layer_of("digital_zoom", catalog.motions["digital_zoom"]) == "camera"


def motion(id_: str = "m01", type_: str = "checklist") -> MotionSpec:
    return MotionSpec(id=id_, type=type_, start=1.0, end=3.0, layer="half", params={}, width=1080, height=545,
                      events=(MotionEventSpec(at="start", t=1.0),), beat="enumeration", reason="r", priority=2,
                      confidence=0.8, face_cover="partial")


def test_the_auto_decision_is_reproducible_and_on_or_none_are_forced():
    first = [wants_sound("clip_001", motion(f"m{i:02d}"), "auto", 0.5) for i in range(1, 40)]

    assert first == [wants_sound("clip_001", motion(f"m{i:02d}"), "auto", 0.5) for i in range(1, 40)]
    assert 5 < sum(first) < 35
    assert wants_sound("clip_001", motion(), "on", 0.0) and not wants_sound("clip_001", motion(), "none", 1.0)


def test_sounds_rotate_instead_of_repeating_and_thinning_spares_the_plan_sounds(settings, library):
    repo = load_library(REPO / "assets")
    if not all((repo.root / "sfx" / s.file).is_file() for s in repo.sfx if "text.tick" in s.roles):
        pytest.skip("sons importés absents de assets/sfx")
    strategy = settings.styles.strategies["FAST_PACED"]
    cues = [Cue(t, ("text.tick", "data.tick"), "subtle", 2, "m01") for t in (1.0, 1.5, 2.0)]
    placed, missing = place_cues("clip_001", cues, repo, settings.styles.sound, strategy)

    assert not missing and len({s.asset.asset_id for s in placed}) == len(placed)
    crowd = [Cue(1.0 + i * 0.05, ("accent.short_impact",), "normal", 2, "m01") for i in range(6)]
    loud, _ = place_cues("clip_001", crowd, library, settings.styles.sound, strategy)
    kept, notes = thin(loud, strategy, "FAST_PACED", 30.0)
    assert len(kept) < len(loud) and notes and all("retiré" in n for n in notes)


def test_music_dips_follow_the_heavy_hits_only(settings, library):
    strategy = settings.styles.strategies["DRAMATIC"]
    placed, _ = place_cues("clip_001", [Cue(2.0, ("accent.bass_impact",), "strong", 1, "m01"),
                                        Cue(4.0, ("text.pop",), "subtle", 2, "m01")], library,
                           settings.styles.sound, strategy)

    [(start, end)] = music_dips(placed)
    assert start == pytest.approx(2.0, abs=0.01) and end == pytest.approx(2.3, abs=0.01)


def test_a_text_in_the_top_half_under_a_half_band_motion_is_refused(settings, library):
    overlay = {"text": "CONTEXT HERE", "at": "w_000007", "until": "w_000013:end", "style": "label",
               "position": "upper", "animation": "pop", "purpose": "context"}

    with pytest.raises(ResolveError, match="dans la zone de la motion"):
        resolve_with(with_available(settings, "checklist"), library, [CHECKLIST],
                     text_overlays=[*base_plan()["text_overlays"], overlay])


def test_a_camera_motion_keeps_its_window_and_needs_no_exit_margin(settings, library):
    zoom = {"type": "digital_zoom", "at": "w_000014", "until": "w_000015:end", "beat": "reaction", "reason": "choc",
            "params": {"at": "w_000014", "hold_s": 0.5}}

    render, warnings = resolve_with(settings, library, [zoom])

    [motion] = render.motions
    assert motion.layer == "camera" and motion.asset is None
    assert not any("prolongée" in w for w in warnings)


def test_on_face_params_are_replaced_by_the_tracked_face_position_in_the_resolved_plan(settings, library):
    ready = with_available(settings, "doodle_boil")
    doodle = {"type": "doodle_boil", "at": "w_000014", "until": "w_000016:end", "beat": "joke", "reason": "chute",
              "params": {"marks": [{"shape": "circle", "on_face": True, "w": 0.3, "h": 0.36, "at": "w_000014"}]}}

    render, warnings = resolve_with(ready, library, [doodle])

    [mark] = render.motions[0].params["marks"]
    assert "on_face" not in mark and 0.4 < mark["x"] < 0.6 and 0.2 < mark["y"] < 0.6
    assert not any("visage non repéré" in w for w in warnings)


def test_plan_sounds_are_never_thinned_and_motion_sounds_have_their_own_budget(settings, library):
    repo = load_library(REPO / "assets")
    strategy = settings.styles.strategies["FAST_PACED"]
    plan_effects = [effect for effect in place_cues(
        "clip_001", [Cue(1.0, ("accent.short_impact",), "normal", 2, "m01")], repo, settings.styles.sound, strategy)[0]]
    plan_effects = [e.model_copy(update={"origin": "plan"}) for e in plan_effects]
    motion_cues = [Cue(2.0 + 3 * i, ("accent.short_impact",), "normal", 2, "m02") for i in range(4)]
    placed, _ = place_cues("clip_001", motion_cues, repo, settings.styles.sound, strategy)

    kept, notes = thin([*plan_effects, *placed], strategy, "FAST_PACED", 20.0)

    assert sum(e.origin == "plan" for e in kept) == 1
    assert sum(e.origin != "plan" for e in kept) == 2 and len(notes) == 2
    assert all("effets de motion" in n or "sons en 10 s" in n for n in notes)


def overlay_spec(start: float, end: float) -> BrollSpec:
    return BrollSpec(start=start, end=end, layout="overlay", kind="video",
                     asset=AssetUse(asset_id="money_burst", file="broll/money_burst.mp4", license="original",
                                    source="fait maison", attribution=None), reason="argent")


def test_an_overlay_broll_counts_in_the_motion_stack_limit():
    main, accent = motion(), motion(type_="doodle_boil")

    assert _montage_problems([main], [overlay_spec(1.2, 2.0)], []) == []
    assert _montage_problems([main], [overlay_spec(4.0, 5.0)], []) == []
    stacked = _montage_problems([main, accent], [overlay_spec(1.2, 2.0)], [])

    assert any("empilement" in message and "money_burst" in message for message in stacked)


def test_one_motion_over_one_overlay_broll_still_renders(settings, library):
    ready = with_available(settings, "checklist")
    (library.root / "broll" / "money_burst.mp4").write_bytes(b"video")

    render, _ = resolve_with(ready, library, [CHECKLIST],
                             broll=[overlay_broll("money_burst", "w_000008", "w_000010:end")])

    assert [b.layout for b in render.broll] == ["overlay"] and render.broll[0].reason == "argent"


def test_motion_labels_are_checked_against_the_corrected_captions(settings, library):
    ready = with_available(settings, "checklist")
    corrected = {**base_plan()["captions"], "corrections": {"w_000013": "glide."}}
    items = {"type": "checklist", "at": "w_000007", "until": "w_000013:end", "beat": "enumeration", "reason": "r",
             "params": {"title": "Plan", "items": [{"label": "Go up", "at": "w_000008"},
                                                   {"label": "Fly", "at": "w_000013"}]}}

    with pytest.raises(ResolveError, match="non fidèle"):
        resolve_with(ready, library, [items], captions=corrected)

    glide = {**items, "params": {**items["params"], "items": [items["params"]["items"][0],
                                                              {"label": "Glide", "at": "w_000013"}]}}
    render, _ = resolve_with(ready, library, [glide], captions=corrected)

    assert render.motions[0].params["items"][1]["label"] == "Glide"


def test_motion_labels_must_come_from_the_spoken_words(settings, library):
    ready = with_available(settings, "checklist")
    items = {"type": "checklist", "at": "w_000007", "until": "w_000013:end", "beat": "enumeration", "reason": "r",
             "params": {"title": "Plan", "items": [{"label": "NoWay", "at": "w_000008"},
                                                   {"label": "Fly", "at": "w_000013"}]}}

    with pytest.raises(ResolveError, match="non fidèle"):
        resolve_with(ready, library, [items])

    render, warnings = resolve_with(ready, library, [{**items, "paraphrase": True}])

    assert any("non fidèle" in w for w in warnings)
    assert render.motions[0].params["items"][0]["label"] == "NoWay"
