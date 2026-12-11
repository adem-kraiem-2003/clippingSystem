from pathlib import Path

import pytest
from pydantic import ValidationError

from clipper.config import load_pipeline_config, load_settings
from tests.test_config import VALID_YAML

REPO_CONFIG = Path(__file__).resolve().parents[1] / "config"

PIPELINE_YAML = """
acquire:
  max_height: 1080
  format_sort: ["res:1080", "vcodec:h264", "acodec:m4a"]
transcript:
  paragraph_gap_s: 1.5
  max_words_per_second: 12
  vad_min_silence_ms: 150
plan:
  min_words: 5
  target_min_s: 20
  target_max_s: 60
  snap_window_s: 1.0
  pre_roll_s: 0.15
  post_roll_s: 0.25
  fallback_margin_s: 0.15
extract:
  nvenc:
    preset: p5
    cq: 17
  x264:
    preset: veryfast
    crf: 16
  audio_bitrate: 192k
signals:
  window_s: 10
  max_comments: 2000
  hot_quantile: 0.9
  max_hot_zones: 12
  weights:
    replay: 0.5
    comments: 0.3
    energy: 0.2
    chat: 0.3
frames:
  per_zone: 6
  columns: 3
  width: 426
edit:
  tracking:
    sample_fps: 5
    detect_width: 640
    min_score: 0.7
    min_face_width: 0.03
    smooth_sigma_s: 0.5
    deadzone: 0.05
    switch_distance: 0.15
    settle_sigma_s: 0.25
    settle_speed: 0.02
    shot_change_threshold: 35
    headroom: 0.38
    no_face_min_s: 1.0
  shots:
    scene_threshold: 0.3
    wide_face_width: 0.06
  timeline:
    join_fade_ms: 6
    warn_cut_fraction: 0.4
    max_cut_fraction: 0.8
    teaser_max_s: 3.5
    min_output_s: 8
    max_output_s: 180
  captions:
    min_event_s: 0.35
    max_gap_fill_s: 0.6
    pause_break_s: 0.4
    hold_s: 0.2
  render:
    fps: 30
    final: {width: 1080, height: 1920}
    preview: {width: 540, height: 960}
    preview_encode:
      nvenc: {preset: p1, cq: 30}
      x264: {preset: ultrafast, crf: 30}
      audio_bitrate: 96k
    audio_sample_rate: 48000
    sheet_frames: 9
    sheet_columns: 3
    sheet_width: 270
  qc:
    duration_tolerance_frames: 2
    loudness_tolerance_lu: 1.5
    max_true_peak_db: -1.0
    silence_db: -45
    silence_min_s: 1.5
    black_min_s: 0.2
    freeze_min_s: 2.5
    face_sample_fps: 2
    face_centered_min: 0.85
    sync_max_offset_s: 0.15
    sync_min_matched: 0.6
    text_sample_fps: 10
    watermark_sample_fps: 2
    watermark_present_contrast: 25
    watermark_present_min: 0.9
    watermark_legible_contrast: 60
    watermark_legible_min: 0.8
    watermark_clearance_px: 12
"""


def write(tmp_path: Path, name: str, text: str) -> Path:
    path = tmp_path / name
    path.write_text(text, encoding="utf-8")
    return path


def test_load_pipeline_config_reads_every_section(tmp_path: Path) -> None:
    config = load_pipeline_config(write(tmp_path, "pipeline.yaml", PIPELINE_YAML))

    assert config.acquire.format_sort == ("res:1080", "vcodec:h264", "acodec:m4a")
    assert config.transcript.paragraph_gap_s == 1.5
    assert (config.plan.target_min_s, config.plan.target_max_s) == (20, 60)
    assert config.extract.nvenc.cq == 17


def test_pipeline_config_rejects_inverted_duration_targets(tmp_path: Path) -> None:
    text = PIPELINE_YAML.replace("target_min_s: 20", "target_min_s: 90")

    with pytest.raises(ValidationError):
        load_pipeline_config(write(tmp_path, "pipeline.yaml", text))


def test_pipeline_config_reads_signal_weights_and_frame_settings(tmp_path: Path) -> None:
    config = load_pipeline_config(write(tmp_path, "pipeline.yaml", PIPELINE_YAML))

    assert config.signals.weights.replay == 0.5
    assert (config.frames.per_zone, config.frames.columns) == (6, 3)


def test_pipeline_config_rejects_a_negative_signal_weight(tmp_path: Path) -> None:
    text = PIPELINE_YAML.replace("energy: 0.2", "energy: -0.2")

    with pytest.raises(ValidationError):
        load_pipeline_config(write(tmp_path, "pipeline.yaml", text))


def test_pipeline_config_rejects_unknown_keys(tmp_path: Path) -> None:
    text = PIPELINE_YAML.replace("min_words: 5", "min_words: 5\n  min_wrods: 3")

    with pytest.raises(ValidationError):
        load_pipeline_config(write(tmp_path, "pipeline.yaml", text))


def test_pipeline_config_reads_the_edit_engine_settings(tmp_path: Path) -> None:
    config = load_pipeline_config(write(tmp_path, "pipeline.yaml", PIPELINE_YAML))

    assert (config.edit.render.final.width, config.edit.render.final.height) == (1080, 1920)
    assert config.edit.render.preview_encode.nvenc.preset == "p1"
    assert config.edit.tracking.sample_fps == 5
    assert config.edit.qc.face_centered_min == 0.85


def test_the_scene_render_mode_is_off_by_default_and_the_repository_config_keeps_it_off(tmp_path: Path) -> None:
    config = load_pipeline_config(write(tmp_path, "pipeline.yaml", PIPELINE_YAML))
    repository = load_pipeline_config(REPO_CONFIG / "pipeline.yaml")

    assert config.edit.render.motion_mode == "motion_asset" and config.edit.render.scene_max_gap_s == 2.0
    assert repository.edit.render.motion_mode == "motion_asset" and repository.edit.render.scene_max_gap_s == 2.0


def test_the_scene_render_mode_accepts_only_known_modes_and_a_positive_gap(tmp_path: Path) -> None:
    enabled = PIPELINE_YAML.replace("    sheet_width: 270", "    sheet_width: 270\n    motion_mode: hyperframes_scene\n"
                                    "    scene_max_gap_s: 3.5")

    config = load_pipeline_config(write(tmp_path, "pipeline.yaml", enabled))

    assert (config.edit.render.motion_mode, config.edit.render.scene_max_gap_s) == ("hyperframes_scene", 3.5)
    for text in (enabled.replace("hyperframes_scene", "autre"), enabled.replace("3.5", "-1")):
        with pytest.raises(ValidationError):
            load_pipeline_config(write(tmp_path, "pipeline.yaml", text))


def test_pipeline_config_rejects_an_odd_render_size(tmp_path: Path) -> None:
    text = PIPELINE_YAML.replace("preview: {width: 540, height: 960}", "preview: {width: 541, height: 960}")

    with pytest.raises(ValidationError):
        load_pipeline_config(write(tmp_path, "pipeline.yaml", text))


def test_load_settings_reads_hardware_pipeline_and_styles_files(tmp_path: Path) -> None:
    write(tmp_path, "hardware.yaml", VALID_YAML)
    write(tmp_path, "pipeline.yaml", PIPELINE_YAML)
    write(tmp_path, "styles.yaml", (REPO_CONFIG / "styles.yaml").read_text(encoding="utf-8"))
    write(tmp_path, "campaigns.yaml", (REPO_CONFIG / "campaigns.yaml").read_text(encoding="utf-8"))

    settings = load_settings(tmp_path)

    assert settings.hardware.whisper.language == "en"
    assert settings.pipeline.plan.min_words == 5
    assert settings.styles.identity.caption_font
    assert "curious_mike" in settings.campaigns
