import shutil
from pathlib import Path

import pytest

from clipper.assets import generate_missing, load_library
from clipper.config import load_settings
from clipper.edit_schema import EditPlan
from clipper.edit_timeline import clip_timeline, timeline_markdown
from clipper.resolve import ClipContext, ResolveError, resolve_edit
from clipper.tracking import TrackingSample
from tests.edit_fixtures import CLIP_DURATION, GAPS, WORDS, base_plan

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def library(tmp_path_factory: pytest.TempPathFactory):
    root = tmp_path_factory.mktemp("assets")
    for kind in ("sfx", "music", "broll"):
        (root / kind).mkdir()
        shutil.copy(REPO / "assets" / kind / "library.yaml", root / kind / "library.yaml")
    generate_missing(load_library(root), 48000)
    return load_library(root)


@pytest.fixture(scope="module")
def settings():
    base = load_settings(REPO / "config")
    timeline = base.pipeline.edit.timeline.model_copy(update={"min_output_s": 4})
    edit = base.pipeline.edit.model_copy(update={"timeline": timeline})
    plan = base.pipeline.plan.model_copy(update={"min_words": 3})
    return base.model_copy(update={"pipeline": base.pipeline.model_copy(update={"edit": edit, "plan": plan})})


def face_samples(present: bool = True) -> tuple[TrackingSample, ...]:
    box = ((0.45, 0.3, 0.1, 0.17, 0.95),) if present else ()
    return tuple(TrackingSample(t=i / 5, faces=box, shot_change=False) for i in range(int(CLIP_DURATION * 5)))


def context(samples=None) -> ClipContext:
    return ClipContext(clip_id="clip_001", source=Path("clip_001_source.mp4"), width=1920, height=1080, fps=30.0,
                       duration=CLIP_DURATION, words=WORDS, gaps=GAPS,
                       samples=face_samples() if samples is None else samples)


def resolve(settings, library, samples=None, **changes):
    return resolve_edit(EditPlan.model_validate(base_plan(**changes)), context(samples), settings, library, "e", "s")


def test_a_valid_plan_resolves_every_decision_to_explicit_times_and_values(settings, library) -> None:
    render, warnings = resolve(settings, library)

    assert render.captions.enabled and render.captions.events
    assert render.overlays[0].start == 0.0
    assert render.zooms[0].factor == settings.styles.zoom.strengths["medium"]
    assert render.sfx[0].gain_db == settings.styles.sound.sfx_db["subtle"]
    assert render.sfx[0].asset.license == "original"
    assert render.music is None
    assert [span.layout for span in render.layouts] == ["track_face"]
    assert render.colors == settings.styles.profiles["DEFAULT"]


def test_the_caption_preset_must_belong_to_the_strategy(settings, library) -> None:
    captions = {**base_plan()["captions"], "preset": "minimal"}

    with pytest.raises(ResolveError, match="minimal"):
        resolve(settings, library, captions=captions)


def test_zooms_closer_than_the_strategy_allows_are_refused(settings, library) -> None:
    zooms = [{"at": "w_000007", "until": None, "strength": "subtle", "ease": "snap", "reason": "a"},
             {"at": "w_000009", "until": None, "strength": "subtle", "ease": "snap", "reason": "b"}]

    with pytest.raises(ResolveError, match="zoom"):
        resolve(settings, library, zooms=zooms)


def test_an_overlay_cannot_sit_where_the_captions_are(settings, library) -> None:
    overlay = {**base_plan()["text_overlays"][0], "position": "lower_middle"}

    with pytest.raises(ResolveError, match="sous-titres"):
        resolve(settings, library, text_overlays=[overlay])


def test_an_overlay_longer_than_its_style_allows_is_refused(settings, library) -> None:
    overlay = {**base_plan()["text_overlays"][0], "text": "A" * 40}

    with pytest.raises(ResolveError, match="caractères"):
        resolve(settings, library, text_overlays=[overlay])


def test_an_anchor_inside_a_cut_part_is_refused(settings, library) -> None:
    sfx = [{"at": "w_000006", "sound": "pop", "variant": None, "level": "normal", "reason": "r"}]

    with pytest.raises(ResolveError, match="coupée"):
        resolve(settings, library, sfx=sfx)


def test_music_is_refused_by_the_minimal_strategy_and_resolved_with_its_licence_otherwise(settings, library) -> None:
    music = {"enabled": True, "track": "pad_calm", "volume": "low", "offset_s": 2, "ducking": True,
             "fade_in_s": 0.5, "fade_out_s": 1.0, "reason": "émotion"}
    minimal = {"strategy": "MINIMAL", "profile": "CLEAN", "reason": "r"}

    render, _ = resolve(settings, library, music=music)
    assert render.music.asset.license == "original" and render.music.offset_s == 2
    assert render.music.ducking_db == settings.styles.sound.ducking_db
    with pytest.raises(ResolveError, match="musique"):
        resolve(settings, library, music=music, style=minimal,
                captions={**base_plan()["captions"], "preset": "minimal"}, zooms=[], sfx=[])


def test_a_transition_the_strategy_does_not_allow_is_refused(settings, library) -> None:
    cuts = [{**base_plan()["cuts"][0], "transition": "flash"}]
    podcast = {"strategy": "CLEAN_PODCAST", "profile": "CLEAN", "reason": "r"}

    with pytest.raises(ResolveError, match="flash"):
        resolve(settings, library, cuts=cuts, style=podcast, captions={**base_plan()["captions"], "preset": "clean"},
                zooms=[], sfx=[])


def test_broll_cards_resolve_and_missing_broll_is_kept_as_a_suggestion(settings, library) -> None:
    broll = [{"at": "w_000007", "until": "w_000013:end", "reason": "chiffre", "suggestion": "photo",
              "source": {"kind": "card", "title": "WE FLY", "subtitle": ""}, "layout": "top_half"},
             {"at": "w_000014", "until": "w_000016:end", "reason": "lieu", "suggestion": "archive photo",
              "source": {"kind": "none"}, "layout": "full"}]

    render, _ = resolve(settings, library, broll=broll)

    assert render.cards[0].title == "WE FLY" and render.cards[0].layout == "top_half"
    assert render.missing_broll[0].suggestion == "archive photo"
    with pytest.raises(ResolveError, match="balloons"):
        resolve(settings, library, broll=[{**broll[0], "source": {"kind": "asset", "asset": "balloons"}}])


def overlay_broll(asset: str, at: str, until: str, layout: str = "overlay") -> dict:
    return {"at": at, "until": until, "reason": "argent", "suggestion": asset,
            "source": {"kind": "asset", "asset": asset}, "layout": layout}


def test_an_overlay_effect_may_play_over_another_broll_but_not_over_another_overlay(settings, library) -> None:
    (library.root / "broll" / "money_burst.mp4").write_bytes(b"video")
    card = {"at": "w_000007", "until": "w_000013:end", "reason": "chiffre", "suggestion": "photo",
            "source": {"kind": "card", "title": "WE FLY", "subtitle": ""}, "layout": "top_half"}
    money = overlay_broll("money_burst", "w_000008", "w_000010:end")

    render, _ = resolve(settings, library, broll=[card, money])

    assert [b.layout for b in render.broll] == ["overlay"] and render.cards[0].layout == "top_half"
    with pytest.raises(ResolveError, match="se chevauchent"):
        resolve(settings, library, broll=[money, overlay_broll("money_burst", "w_000009", "w_000011:end")])


def test_an_overlay_needs_a_video_asset_not_a_card_or_a_photo(settings, library) -> None:
    (library.root / "broll" / "web_dolphin.jpg").write_bytes(b"image")
    card = {"at": "w_000007", "until": "w_000013:end", "reason": "chiffre", "suggestion": "photo",
            "source": {"kind": "card", "title": "WE FLY", "subtitle": ""}, "layout": "overlay"}

    with pytest.raises(ResolveError, match="overlay est réservé"):
        resolve(settings, library, broll=[card])
    with pytest.raises(ResolveError, match="exige une vidéo"):
        resolve(settings, library, broll=[overlay_broll("web_dolphin", "w_000007", "w_000013:end")])


def test_pop_captions_take_their_tones_from_the_lexicon_and_the_plan(settings, library) -> None:
    words = {w["id"]: w["word"] for w in WORDS}
    captions = {**base_plan()["captions"], "preset": "pop", "tones": {"w_000008": "red", "w_000015": "none"}}

    render, _ = resolve(settings, library, captions=captions)

    tones = {w.id: w.tone for e in render.captions.events for w in e.words}
    assert tones["w_000008"] == "red" and words["w_000008"] == "go"
    assert tones.get("w_000015") is None and tones["w_000003"] is None
    assert not any(tone == "green" for tone in tones.values())


def test_only_presets_with_tones_colour_the_words(settings, library) -> None:
    captions = {**base_plan()["captions"], "tones": {"w_000008": "red"}}

    render, _ = resolve(settings, library, captions=captions)

    assert all(w.tone is None for e in render.captions.events for w in e.words)


def test_flash_transitions_and_punch_ins_are_listed_explicitly(settings, library) -> None:
    render, _ = resolve(settings, library, cuts=[{**base_plan()["cuts"][0], "transition": "punch_in"}])

    assert render.punch_segments == (1,)
    assert render.punch_factor == settings.styles.zoom.punch_in


def test_a_fit_blur_fallback_covers_the_moments_without_a_face(settings, library) -> None:
    reframe = {"layout": "track_face", "no_face": "fit_blur", "shots": []}

    render, _ = resolve(settings, library, samples=face_samples(present=False), reframe=reframe)

    assert [span.layout for span in render.layouts] == ["fit_blur"]


def test_transformation_facts_describe_what_the_edit_added(settings, library) -> None:
    render, _ = resolve(settings, library)

    facts = " ".join(render.transformation_facts)
    assert "coupe" in facts and "sous-titres" in facts and "recadrage" in facts.lower()


def test_a_word_whose_whisper_start_falls_in_a_tightened_pause_anchors_on_its_voiced_start(settings,
                                                                                          library) -> None:
    words = [{**w, "start": 7.2} if w["id"] == "w_000014" else w for w in WORDS]
    pauses = {"tighten_over_s": 0.5, "keep_s": 0.2, "keep_after": [], "reason": "rythme"}
    plan = EditPlan.model_validate(base_plan(pauses=pauses))

    render, _ = resolve_edit(plan, context()._replace(words=words), settings, library, "e", "s")

    zoom_start = render.zooms[0].start
    kept = next(s for s in render.timeline.segments if s.src_start <= 8.0 < s.src_end)
    assert zoom_start == pytest.approx(kept.out_start + 7.95 - kept.src_start)


def test_a_camera_change_inside_a_tightened_pause_switches_the_layout_at_the_next_kept_moment(settings, library) -> None:
    pauses = {"tighten_over_s": 0.5, "keep_s": 0.2, "keep_after": [], "reason": "rythme"}
    reframe = {"layout": "track_face", "no_face": "hold",
               "shots": [{"at": "t=7.2", "layout": "fit_blur", "reason": "plan large"}]}

    render, _ = resolve(settings, library, pauses=pauses, reframe=reframe)

    nobody = next(w.start for e in render.captions.events for w in e.words if w.id == "w_000014")
    assert [span.layout for span in render.layouts] == ["track_face", "fit_blur"]
    assert render.layouts[1].start == pytest.approx(nobody - 0.15, abs=0.02)
    with pytest.raises(ResolveError, match="coupée"):
        resolve(settings, library, pauses=pauses, sfx=[{"at": "t=7.2", "sound": "pop", "variant": None,
                                                         "level": "normal", "reason": "r"}])


def test_a_camera_change_after_the_kept_end_is_ignored(settings, library) -> None:
    reframe = {"layout": "track_face", "no_face": "hold",
               "shots": [{"at": "t=11.9", "layout": "fit_blur", "reason": "plan large"}]}

    render, _ = resolve(settings, library, reframe=reframe)

    assert [span.layout for span in render.layouts] == ["track_face"]


def test_a_card_must_quote_the_spoken_words_unless_it_declares_a_paraphrase(settings, library) -> None:
    card = {"at": "w_000007", "until": "w_000013:end", "reason": "chiffre", "suggestion": "photo",
            "source": {"kind": "card", "title": "WE FLY HIGH", "subtitle": ""}, "layout": "top_half"}

    with pytest.raises(ResolveError, match="non fidèle"):
        resolve(settings, library, broll=[card])

    render, warnings = resolve(settings, library, broll=[{**card, "paraphrase": True}])

    assert render.cards[0].title == "WE FLY HIGH" and any("non fidèle" in w for w in warnings)
    assert render.cards[0].reason == "chiffre" and render.cards[0].paraphrase


def test_a_card_is_checked_against_the_corrected_captions_not_the_raw_transcript(settings, library) -> None:
    corrected = {**base_plan()["captions"], "corrections": {"w_000013": "glide."}}
    card = {"at": "w_000007", "until": "w_000013:end", "reason": "r", "suggestion": "photo",
            "source": {"kind": "card", "title": "WE FLY", "subtitle": ""}, "layout": "top_half"}

    with pytest.raises(ResolveError, match="non fidèle"):
        resolve(settings, library, captions=corrected, broll=[card])

    render, _ = resolve(settings, library, captions=corrected,
                        broll=[{**card, "source": {**card["source"], "title": "WE GLIDE"}}])

    assert render.cards[0].title == "WE GLIDE"


def test_a_fixed_image_stays_on_screen_at_least_1_5_s_unless_the_plan_owns_the_shortcut(settings, library) -> None:
    (library.root / "broll" / "web_dolphin.jpg").write_bytes(b"image")
    photo = {"at": "w_000007", "until": "w_000008:end", "reason": "arc", "suggestion": "photo",
             "source": {"kind": "asset", "asset": "web_dolphin"}, "layout": "top_half"}

    with pytest.raises(ResolveError, match="s affichées"):
        resolve(settings, library, broll=[photo])

    render, warnings = resolve(settings, library, broll=[{**photo, "allow_short": True}])

    assert render.broll[0].kind == "image" and any("s affichées" in w for w in warnings)
    assert render.broll[0].reason == "arc"


def test_an_overlay_effect_waits_10_s_before_playing_again(settings, library) -> None:
    (library.root / "broll" / "money_burst.mp4").write_bytes(b"video")
    first = overlay_broll("money_burst", "w_000007", "w_000010:end")
    second = overlay_broll("money_burst", "w_000013", "w_000016:end")

    with pytest.raises(ResolveError, match="revient"):
        resolve(settings, library, broll=[first, second])


def test_the_plan_justifications_reach_the_render_and_the_timeline(settings, library) -> None:
    (library.root / "broll" / "money_burst.mp4").write_bytes(b"video")
    card = {"at": "w_000007", "until": "w_000013:end", "reason": "chiffre", "suggestion": "photo",
            "source": {"kind": "card", "title": "WE FLY", "subtitle": ""}, "layout": "top_half"}

    render, _ = resolve(settings, library, broll=[card, overlay_broll("money_burst", "w_000008", "w_000010:end")])

    text = timeline_markdown(clip_timeline(render))
    assert render.broll[0].reason == "argent" and render.cards[0].reason == "chiffre"
    assert render.sfx[0].reason == "entrée de la chute"
    assert "chiffre" in text and "argent" in text and "chute" in text
