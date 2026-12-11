"""Censure GTA : insultes visant un groupe coupées au son (bip ou silence) et masquées à l'écran ; gros mots gardés
tels quels (choix de l'utilisateur) ; liste `captions` : masqués à l'écran seulement."""
import json
import re
from pathlib import Path

import numpy as np
import pytest

from clipper.censor import apply_censor, censor_spans, mask, masked_captions, matches, plain, settings_of
from clipper.gta_config import load_gta_config
from clipper.gta_qc import censor_checks
from clipper.gta_render import extend_render
from clipper.render_models import CensorSpan
from clipper.timeline import map_source_time
from tests.edit_fixtures import WORDS
from tests.test_gta_render import (  # noqa: F401  (fixtures réutilisées)
    REPO,
    context,
    edit_plan,
    library,
    project,
    resolved,
    settings,
)

CENSOR = load_gta_config(REPO / "config").censor


def words_with(**replacements: str) -> list[dict]:
    return [{**w, "word": f" {replacements[w['id']]}"} if w["id"] in replacements else w for w in WORDS]


@pytest.mark.parametrize(("text", "masked"), [("nigga,", "n****,"), ("Fuck", "F***"), ("fucking!", "f******!"),
                                               ("plan", "p***")])
def test_a_masked_word_keeps_its_first_letter_and_punctuation(text: str, masked: str) -> None:
    assert mask(text) == masked


@pytest.mark.parametrize("word", [" Nigga,", "niggas", "Nigga's", "niggaz", "faggot", "retarded"])
def test_slurs_are_found_whatever_the_case_or_punctuation(word: str) -> None:
    assert matches(CENSOR.audio, word)


@pytest.mark.parametrize("word", ["Motherfucker.", "fucking", "bullshit!", "shitty", "Dickhead", "bitches"])
def test_swear_words_are_masked_in_the_captions_but_not_bleeped(word: str) -> None:
    assert matches(CENSOR.captions, word) and not matches(CENSOR.audio, word)


def test_a_captions_only_word_is_masked_but_stays_audible(settings, library) -> None:
    render = resolved(settings, library, edit_plan("gameplay_full"))
    word = next(w for w in WORDS if w["id"] == "w_000003")
    config = CENSOR.model_copy(update={"audio": (), "captions": (re.escape(plain(word["word"])),)})

    captions, masked = masked_captions(render.captions, config)

    assert masked == ["w_000003"]
    assert {w.id: w.text for e in captions.events for w in e.words}["w_000003"] == mask(
        next(w.text for e in render.captions.events for w in e.words if w.id == "w_000003"))
    assert censor_spans(WORDS, render.timeline, config) == []


@pytest.mark.parametrize("word", ["bigger", "niggle", "niggling", "shitake", "Dickens", "Dickinson", "snigger"])
def test_ordinary_words_are_left_alone(word: str) -> None:
    assert not matches((*CENSOR.audio, *CENSOR.captions), word)


def test_a_slur_is_cut_at_its_place_in_the_edited_clip_and_a_cut_word_is_ignored(settings, library) -> None:
    render = resolved(settings, library, edit_plan("gameplay_full"))
    words = words_with(w_000003="nigga", w_000006="nigga")  # w_000006 (« Um, ») est retiré au montage

    spans = censor_spans(words, render.timeline, CENSOR)

    assert [s.word_id for s in spans] == ["w_000003"]
    word = next(w for w in WORDS if w["id"] == "w_000003")
    covered = (map_source_time(word["start"] - CENSOR.pad_s, render.timeline),
               map_source_time(word["end"] + CENSOR.pad_s, render.timeline))
    assert spans[0].start <= covered[0] + 1e-3 and spans[0].end >= covered[1] - 1e-3
    assert spans[0].end - spans[0].start >= CENSOR.min_span_s - 1e-3 and spans[0].mode == CENSOR.mode


def test_two_close_words_make_a_single_cut(settings, library) -> None:
    render = resolved(settings, library, edit_plan("gameplay_full"))
    first = next(w for w in WORDS if w["id"] == "w_000003")
    second = {**first, "id": "w_999999", "word": " niggas",
              "start": first["end"] + 2 * CENSOR.pad_s + 0.05, "end": first["end"] + 2 * CENSOR.pad_s + 0.35}
    words = [{**w, "word": " nigga"} if w["id"] == "w_000003" else w for w in WORDS] + [second]

    spans = censor_spans(sorted(words, key=lambda w: w["start"]), render.timeline, CENSOR)

    assert len(spans) == 1 and spans[0].word_id == "w_000003"
    assert spans[0].end >= map_source_time(second["end"] + CENSOR.pad_s, render.timeline) - 1e-3


def test_a_slur_whose_whisper_start_falls_in_a_removed_pause_is_still_cut() -> None:
    from types import SimpleNamespace

    # Gardé : 0-2 s puis 5-8 s de la source (2-5 s du clip) ; Whisper place le début du mot à 4,8 s, dans la coupe.
    timeline = SimpleNamespace(segments=[
        SimpleNamespace(kind="main", src_start=0.0, src_end=2.0, out_start=0.0, out_end=2.0),
        SimpleNamespace(kind="main", src_start=5.0, src_end=8.0, out_start=2.0, out_end=5.0)])
    words = [{"id": "w_000001", "word": " Nigga,", "start": 4.8, "end": 5.4}]

    spans = censor_spans(words, timeline, CENSOR)

    assert len(spans) == 1 and spans[0].start == pytest.approx(2.0, abs=1e-3)
    assert spans[0].end >= 2.4 + CENSOR.pad_s - 1e-3


def test_a_word_entirely_inside_a_cut_is_not_cut_again() -> None:
    from types import SimpleNamespace

    timeline = SimpleNamespace(segments=[
        SimpleNamespace(kind="main", src_start=0.0, src_end=2.0, out_start=0.0, out_end=2.0),
        SimpleNamespace(kind="main", src_start=5.0, src_end=8.0, out_start=2.0, out_end=5.0)])
    words = [{"id": "w_000001", "word": " nigga", "start": 3.0, "end": 3.4}]

    assert censor_spans(words, timeline, CENSOR) == []


def test_a_slur_still_shown_in_the_captions_always_gets_a_cut(settings, library) -> None:
    from clipper.censor import cover_caption_words

    clip_context = context()._replace(words=words_with(w_000003="nigga"))
    render = resolve_with(settings, library, edit_plan("center"), clip_context)
    word = next(w for e in render.captions.events for w in e.words if w.id == "w_000003")

    spans = cover_caption_words([], render.captions, CENSOR, render.timeline.duration)

    assert len(spans) == 1 and spans[0].start <= word.start and spans[0].end >= word.end


def test_a_word_too_short_in_whisper_still_gets_the_minimum_cut(settings, library) -> None:
    render = resolved(settings, library, edit_plan("gameplay_full"))
    word = next(w for w in WORDS if w["id"] == "w_000003")
    short = [{**w, "word": " nigga.", "end": w["start"] + 0.1} if w["id"] == "w_000003" else w for w in WORDS]

    span = censor_spans(short, render.timeline, CENSOR)[0]

    middle = map_source_time(word["start"] + 0.05, render.timeline)
    assert span.end - span.start == pytest.approx(CENSOR.min_span_s, abs=2e-3)
    assert (span.start + span.end) / 2 == pytest.approx(middle, abs=2e-3)


def test_extend_render_masks_captions_and_records_the_cuts_for_a_gta_clip(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    plan = edit_plan("center")
    clip_context = context()._replace(words=words_with(w_000003="nigga", w_000013="fucking"))
    render = resolve_with(settings, library, plan, clip_context)

    extended = extend_render(render, plan, root, "clip_001", settings, clip_context)

    texts = {w.id: w.text for e in extended.captions.events for w in e.words}
    assert texts["w_000003"].startswith("n*") and texts["w_000013"].startswith("f*")
    assert [s.word_id for s in extended.gta.censored] == ["w_000003"]  # l'insulte seule est bipée ; le gros mot reste
    assert set(extended.gta.masked_words) == {"w_000003", "w_000013"}  # les deux sont masqués à l'écran
    assert [s.layout for s in extended.layouts] == ["center"]  # la mise en page podcast ne change pas


def resolve_with(settings, library, plan, clip_context):
    from clipper.resolve import resolve_edit
    return resolve_edit(plan, clip_context, settings, library, "e", "s")[0]


def noise(seconds: float, rate: int = 16000) -> np.ndarray:
    rng = np.random.default_rng(4)
    return (rng.normal(0, 0.1, (int(seconds * rate), 2))).astype(np.float32)


def dominant_hz(signal: np.ndarray, rate: int) -> float:
    mono = signal.mean(axis=1)
    spectrum = np.abs(np.fft.rfft(mono * np.hanning(len(mono))))
    return float(np.fft.rfftfreq(len(mono), 1 / rate)[np.argmax(spectrum)])


def test_a_bleep_replaces_the_word_and_leaves_the_rest_untouched() -> None:
    rate, original = 16000, noise(3.0)
    spans = (CensorSpan(word_id="w_000003", start=1.0, end=1.4, mode="bleep"),)

    out = apply_censor(original, spans, rate, settings_of(CENSOR), -20.0)

    inside = out[int(1.05 * rate):int(1.35 * rate)]
    assert dominant_hz(inside, rate) == pytest.approx(CENSOR.bleep_hz, abs=10)
    assert np.array_equal(out[:int(0.99 * rate)], original[:int(0.99 * rate)])
    assert np.array_equal(out[int(1.41 * rate):], original[int(1.41 * rate):])


def test_mute_mode_silences_the_word() -> None:
    rate = 16000
    spans = (CensorSpan(word_id="w_000003", start=1.0, end=1.4, mode="mute"),)

    out = apply_censor(noise(3.0), spans, rate, settings_of(CENSOR), -20.0)

    assert float(np.abs(out[int(1.05 * rate):int(1.35 * rate)]).max()) < 1e-6


def test_the_qc_flags_a_slur_still_shown_on_screen(tmp_path: Path, settings, library) -> None:
    root = project(tmp_path)
    plan = edit_plan("center")
    clip_context = context()._replace(words=words_with(w_000003="nigga"))
    extended = extend_render(resolve_with(settings, library, plan, clip_context), plan, root, "clip_001", settings,
                             clip_context)
    unmasked = extended.model_copy(update={"captions": resolve_with(settings, library, plan, clip_context).captions})

    ok = {c.name: c for c in censor_checks(extended, None, Path("ffmpeg"), load_gta_config(REPO / "config"))}
    bad = {c.name: c for c in censor_checks(unmasked, None, Path("ffmpeg"), load_gta_config(REPO / "config"))}

    assert ok["gta_censor_text"].status == "ok" and ok["gta_censor_audio"].status == "warn"  # pas de rendu ici
    assert bad["gta_censor_text"].status == "fail"


def test_a_rendered_gta_clip_bleeps_the_slur(mini_project, edit_settings, toolchain, library_root) -> None:
    from clipper.assets import load_library
    from clipper.jsonio import read_json
    from clipper.plan_profiles import GTA_STAGE
    from clipper.project import Project, Rights, SourceInfo, now_iso, save_project, with_stage
    from clipper.render import render_clip

    item = Project(name="demo", created_at=now_iso(), rights=Rights(status="permission"),
                   source=SourceInfo(kind="file", reference="x.mp4", title="GTA demo"))
    save_project(mini_project, with_stage(item, GTA_STAGE, {"profile": "GTA6_LIVESTREAM"}))
    words_path = mini_project / "clips_raw" / "clip_001_words.json"
    words = json.loads(words_path.read_text(encoding="utf-8"))
    words[2] = {**words[2], "word": " nigga"}  # « plan »
    words_path.write_text(json.dumps(words), encoding="utf-8")

    result = render_clip(mini_project, "clip_001", "preview", edit_settings, toolchain, load_library(library_root))

    report = read_json(mini_project / "qc" / "clip_001_preview.qc.json")
    checks = {c["name"]: c for c in report["checks"]}
    assert result.status == "ok", result.problems
    assert checks["gta_censor_text"]["status"] == "ok"
    assert checks["gta_censor_audio"]["status"] == "ok"
    assert "1 mot(s) coupé(s)" in checks["gta_censor_audio"]["detail"]

    # Le contrôle entend vraiment : la même coupure déplacée sur un passage resté audible (la sinusoïde) échoue.
    from clipper.render_models import RenderPlan
    plan = RenderPlan.model_validate(read_json(mini_project / "edit" / "clip_001.render.json"))
    span = plan.gta.censored[0]
    elsewhere = span.model_copy(update={"start": span.start + 1.5, "end": span.end + 1.5})
    moved = plan.model_copy(update={"gta": plan.gta.model_copy(update={"censored": (elsewhere,)})})
    config = load_gta_config(REPO / "config")
    assert {c.name: c.status for c in censor_checks(moved, result.path, toolchain.ffmpeg, config)}[
        "gta_censor_audio"] == "fail"
