import numpy as np
import pytest

from clipper.audio_mix import (
    active_level_db,
    apply_ending,
    assemble_voice,
    decode_audio,
    loudnorm_filter,
    measure_loudness,
    music_bed,
    place_sfx,
    write_raw,
)
from clipper.render_models import AssetUse, EndingSpec, MusicSpec, SfxSpec
from clipper.timeline import Segment

SR = 48000
FPS = 30


def segment(kind: str, src_start: float, src_end: float, out_start: float, out_end: float) -> Segment:
    return Segment(kind=kind, src_start=src_start, src_end=src_end, out_start=out_start, out_end=out_end,
                   transition="cut")


def asset(file: str = "x.wav") -> AssetUse:
    return AssetUse(asset_id="a", file=file, license="original", source="generated:x", attribution=None)


def tone(seconds: float, amplitude: float = 0.5, frequency: float = 440.0) -> np.ndarray:
    t = np.arange(int(seconds * SR)) / SR
    mono = amplitude * np.sin(2 * np.pi * frequency * t)
    return np.stack([mono, mono], axis=1).astype(np.float32)


def rms_db(signal: np.ndarray) -> float:
    return 20 * np.log10(np.sqrt(np.mean(signal ** 2)) + 1e-12)


def test_assemble_voice_places_each_kept_piece_at_its_output_time() -> None:
    ramp = np.tile(np.arange(10 * SR, dtype=np.float32)[:, None] / SR, (1, 2))
    segments = [segment("main", 1.0, 2.0, 0.0, 1.0), segment("main", 5.0, 6.0, 1.0, 2.0)]

    voice = assemble_voice(ramp, segments, SR, join_fade_ms=0)

    assert voice.shape == (2 * SR, 2)
    assert voice[100, 0] == pytest.approx(1.0 + 100 / SR)
    assert voice[SR + 100, 0] == pytest.approx(5.0 + 100 / SR)


def test_assemble_voice_fades_the_joins_and_leaves_freeze_frames_silent() -> None:
    segments = [segment("main", 0.0, 1.0, 0.0, 1.0), segment("freeze", 0.9667, 1.0, 1.0, 1.5)]

    voice = assemble_voice(tone(2.0, 0.8, 50.0) + 0.5, segments, SR, join_fade_ms=6)

    assert abs(voice[0, 0]) < 0.01 and abs(voice[SR - 1, 0]) < 0.01
    assert np.all(voice[SR:] == 0)


def test_active_level_ignores_silence() -> None:
    signal = np.concatenate([tone(1.0, 0.5), np.zeros((SR, 2), np.float32)])

    assert active_level_db(signal) == pytest.approx(20 * np.log10(0.5 / np.sqrt(2)), abs=0.2)


def test_sound_effects_land_at_their_time_and_level_relative_to_the_voice() -> None:
    effect = SfxSpec(at=1.0, category="pop", level="normal", gain_db=-6.0, asset=asset())

    track = place_sfx(3 * SR, [effect], voice_level_db=-20.0, sample_rate=SR, load=lambda _: tone(0.1, 0.9))

    assert np.all(track[:SR] == 0)
    assert active_level_db(track) == pytest.approx(-26.0, abs=0.3)


def test_music_is_ducked_under_speech_and_faded_at_both_ends() -> None:
    spec = MusicSpec(volume="low", level_db=-20.0, ducking_db=-8.0, duck_margin_s=0.2, duck_smooth_s=0.3,
                     offset_s=1.0, fade_in_s=0.5, fade_out_s=0.5, asset=asset())

    bed = music_bed(tone(3.0, 0.5), spec, length=8 * SR, speech=((3.0, 5.0),), voice_level_db=-15.0,
                    sample_rate=SR)

    quiet, loud = rms_db(bed[int(3.5 * SR):int(4.5 * SR)]), rms_db(bed[int(1.0 * SR):int(2.0 * SR)])
    assert loud == pytest.approx(-35.0, abs=0.5)
    assert quiet == pytest.approx(loud - 8.0, abs=0.5)
    assert abs(bed[0, 0]) < 1e-3 and abs(bed[-1, 0]) < 1e-3


def test_fade_out_ending_brings_the_mix_to_silence() -> None:
    faded = apply_ending(tone(3.0), EndingSpec(type="fade_out", duration_s=1.0), SR)

    assert rms_db(faded[-100:]) < -40 and rms_db(faded[:SR]) == pytest.approx(rms_db(tone(1.0)), abs=0.1)


def test_decode_audio_returns_stereo_float_samples(toolchain, sample_video) -> None:
    samples = decode_audio(toolchain.ffmpeg, sample_video, SR, ["highpass=f=70"])

    assert samples.shape[1] == 2 and samples.dtype == np.float32
    assert samples.shape[0] / SR == pytest.approx(6.0, abs=0.1)


def test_measure_loudness_then_build_a_linear_loudnorm_filter(toolchain, tmp_path) -> None:
    path = tmp_path / "mix.f32"
    write_raw(path, tone(3.0, 0.3))

    measured = measure_loudness(toolchain.ffmpeg, path, SR, target_lufs=-14.0, true_peak_db=-1.5)

    assert float(measured["input_i"]) == pytest.approx(-11.1, abs=1.0)
    assert loudnorm_filter(measured, -14.0, -1.5).startswith("loudnorm=I=-14:TP=-1.5")
    assert "linear=true" in loudnorm_filter(measured, -14.0, -1.5)


def test_active_level_measures_sounds_shorter_than_one_window() -> None:
    click = tone(0.03, 0.5)

    assert active_level_db(click) == pytest.approx(20 * np.log10(0.5 / np.sqrt(2)), abs=0.5)


def test_a_very_short_effect_is_never_boosted_beyond_the_safety_cap() -> None:
    effect = SfxSpec(at=0.0, category="click", level="strong", gain_db=-3.0, asset=asset())

    track = place_sfx(SR, [effect], voice_level_db=-20.0, sample_rate=SR, load=lambda _: tone(0.03, 0.001))

    assert np.abs(track).max() < 1.0
