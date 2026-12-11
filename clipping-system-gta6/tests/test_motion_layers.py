import numpy as np
import pytest

from clipper.audio_mix import dip_envelope, masking_report, place_sfx
from clipper.motion_layers import alpha_over, camera_curves, focus_shift, glitched, half_backdrop, split_opacity
from clipper.motion_qc import masking_check, sound_checks
from clipper.render_models import AssetUse, MotionEventSpec, MotionSpec, SfxSpec

FPS = 30


def camera(type_: str, events: dict[str, float], **params) -> MotionSpec:
    return MotionSpec(id="m01", type=type_, start=1.0, end=3.0, layer="camera", params=params, width=1080, height=1090,
                      events=tuple(MotionEventSpec(at=k, t=v) for k, v in events.items()), beat="reaction",
                      reason="r", priority=2, confidence=0.8, face_cover="none")


def times(seconds: float = 4.0) -> np.ndarray:
    return np.arange(round(seconds * FPS)) / FPS


def test_alpha_over_keeps_the_base_where_the_layer_is_transparent_and_mixes_half_alpha() -> None:
    base = np.full((2, 2, 3), 100, np.uint8)
    layer = np.zeros((2, 2, 4), np.uint8)
    layer[0, 0] = (200, 200, 200, 255)
    layer[1, 1] = (200, 200, 200, 128)

    out = alpha_over(base, layer)

    assert out[0, 0].tolist() == [200, 200, 200] and out[0, 1].tolist() == [100, 100, 100]
    assert 145 <= out[1, 1, 0] <= 155
    assert alpha_over(base, np.zeros((2, 2, 4), np.uint8)) is base


def test_the_digital_zoom_snaps_holds_glitches_briefly_then_returns() -> None:
    t = times()
    curves = camera_curves([camera("digital_zoom", {"start": 1.5, "end": 2.4}, factor=1.35)], t)

    assert curves.zoom[round(1.4 * FPS)] == 1.0 and curves.zoom[round(2.0 * FPS)] == pytest.approx(1.35)
    assert curves.zoom[round(3.0 * FPS)] == pytest.approx(1.0)
    assert curves.glitch[round(1.5 * FPS)] == pytest.approx(1.0) and curves.glitch[round(1.8 * FPS)] == 0


def test_the_zoom_through_peaks_blurred_on_the_cut_then_lands_sharp() -> None:
    t = times()
    curves = camera_curves([camera("zoom_through", {"peak": 2.0})], t)
    before, after = round(1.97 * FPS), round(2.0 * FPS)

    assert curves.zoom[before] > 1.4 and curves.blur[before] > 10
    assert curves.zoom[after] == pytest.approx(1.25) and curves.zoom[round(2.5 * FPS)] == pytest.approx(1.0)
    assert curves.blur[round(2.5 * FPS)] == 0


def test_the_pull_back_starts_tight_on_its_focus_and_ends_wide() -> None:
    t = times()
    curves = camera_curves([camera("pull_back_reveal", {"start": 1.2}, factor=1.4, hold_s=1.0, focus_y=0.8)], t)

    assert curves.zoom[round(1.1 * FPS)] == pytest.approx(1.4) and curves.zoom[round(2.5 * FPS)] == pytest.approx(1.0)
    assert curves.focus_y[round(1.5 * FPS)] == 0.8 and curves.focus_weight[round(3.5 * FPS)] == 0
    x, y = focus_shift(0.5, 0.3, 1.4, (0.5, 0.8), 1.0, 1080 / 1090, (1920, 1080))
    assert x == pytest.approx(0.5) and y > 0.3
    assert focus_shift(0.5, 0.3, 1.0, (0.5, 0.8), 1.0, 1.0, (1920, 1080)) == (0.5, 0.3)


def test_glitch_and_half_backdrop_keep_the_image_size() -> None:
    image = np.random.default_rng(1).integers(0, 255, (120, 108, 3), dtype=np.uint8)

    assert glitched(image, 0) is image and glitched(image, 1).shape == image.shape
    backdrop = half_backdrop(image, 60, 8)
    assert backdrop.shape == (60, 108, 3) and backdrop.mean() < image.mean()


def test_the_split_fades_in_and_out_over_its_edges() -> None:
    motion = camera("checklist", {}).model_copy(update={"layer": "half"})

    assert split_opacity(motion, 1.0) == 0 and split_opacity(motion, 1.06) == pytest.approx(0.5, abs=0.01)
    assert split_opacity(motion, 2.0) == 1 and split_opacity(motion, 2.99) < 0.1


def effect(at: float, file: str = "a.wav", cap: float | None = -6.0, **changes) -> SfxSpec:
    return SfxSpec(at=at, category="hit", level="strong", gain_db=-3.0, voice_cap_db=cap, duration_s=0.2,
                   asset=AssetUse(asset_id=file.removesuffix(".wav"), file=file, license="cc0", source="s",
                                  attribution=None), **changes)


def test_during_speech_a_capped_effect_stays_below_the_voice_and_fades_at_its_edges() -> None:
    rate, sound = 1000, np.ones(200, np.float32) * 0.5
    voice_level = -20.0

    capped = place_sfx(1000, [effect(0.1)], voice_level, rate, lambda f: sound, speech=[(0.0, 0.5)])
    free = place_sfx(1000, [effect(0.1)], voice_level, rate, lambda f: sound, speech=[(0.6, 0.9)])
    faded = place_sfx(1000, [effect(0.1, fade_in_s=0.05)], voice_level, rate, lambda f: sound)

    assert capped[150, 0] < free[150, 0]
    assert faded[101, 0] < faded[180, 0]


def test_the_music_dips_to_silence_after_an_impact_with_short_ramps() -> None:
    envelope = dip_envelope(1000, [(0.4, 0.7)], 1000, ramp_s=0.05)

    assert envelope[200] == 1 and envelope[500] == 0 and 0 < envelope[380] < 1 and envelope[800] == 1


def test_the_masking_report_measures_effects_louder_than_the_voice_during_speech() -> None:
    rate = 1000
    voice = np.full((1000, 2), 0.1, np.float32)
    effects = np.zeros((1000, 2), np.float32)
    effects[200:400] = 0.3

    report = masking_report(voice, effects, [(0.0, 1.0)], rate, -6.0)

    assert report["worst_excess_db"] == pytest.approx(9.5, abs=0.2) and report["over_voice_s"] == pytest.approx(0.2)
    assert masking_check(report, 0.08).status == "fail"
    assert masking_check({**report, "over_cap_s": 0.05}, 0.08).status == "warn"
    assert masking_check({**report, "over_cap_s": 0.0}, 0.08).status == "ok"
    assert masking_check(None, 0.08).status == "warn"


def test_voice_protection_lowers_effects_under_the_voice_only_while_someone_speaks() -> None:
    from clipper.audio_mix import protect_voice

    rate = 1000
    voice = np.zeros((1000, 2), np.float32)
    voice[:500] = 0.1
    effects = np.full((1000, 2), 0.3, np.float32)

    protected = protect_voice(effects, voice, [(0.0, 0.5)], rate, -3.0)

    report = masking_report(voice, protected, [(0.0, 0.5)], rate, -6.0)
    assert report["over_voice_s"] == 0 and report["worst_excess_db"] <= -2.9
    assert protected[900, 0] == pytest.approx(0.3, abs=0.01)
    assert protect_voice(effects, voice, [], rate, -3.0) is effects


def test_an_effect_in_a_pause_of_the_phrase_is_left_alone_and_not_counted_as_masking() -> None:
    from clipper.audio_mix import protect_voice

    rate = 1000
    voice = np.full((2000, 2), 0.1, np.float32)
    voice[800:1000] = 0.002
    effects = np.zeros((2000, 2), np.float32)
    effects[820:960] = 0.3
    reference_db = 20 * np.log10(0.1)

    protected = protect_voice(effects, voice, [(0.0, 2.0)], rate, -3.0, reference_db=reference_db)
    report = masking_report(voice, protected, [(0.0, 2.0)], rate, -6.0, reference_db=reference_db)

    assert protected[940, 0] == pytest.approx(0.3, abs=0.02)
    assert report["over_voice_s"] == 0 and report["worst_excess_db"] == -120.0


def test_the_protection_never_lets_a_window_through_that_the_measure_would_flag() -> None:
    from clipper.audio_mix import protect_voice

    rate = 1000
    rng = np.random.default_rng(4)
    voice = (rng.standard_normal((3000, 2)) * 0.05 * (1 + np.sin(np.arange(3000) / 90))[:, None]).astype(np.float32)
    effects = (rng.standard_normal((3000, 2)) * 0.2).astype(np.float32)

    protected = protect_voice(effects, voice, [(0.0, 3.0)], rate, -3.0)

    assert masking_report(voice, protected, [(0.0, 3.0)], rate, -2.5)["over_cap_s"] == 0


def test_sound_checks_flag_a_repeated_file_and_a_sound_off_its_animation(make_plan) -> None:
    plan = make_plan([effect(1.0, "x.wav"), effect(3.0, "x.wav")])

    repeated, stacked, sync = sound_checks(plan)

    assert repeated.status == "warn" and stacked.status == "ok" and sync.status == "ok"


@pytest.fixture
def make_plan():
    from clipper.render_models import RenderPlan

    class Plan:
        def __init__(self, sfx):
            self.sfx, self.motions = tuple(sfx), ()
            self.timeline = type("T", (), {"fps": 30.0})()

    def build(sfx) -> RenderPlan:
        return Plan(sfx)

    return build
