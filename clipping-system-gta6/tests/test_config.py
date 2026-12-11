from pathlib import Path

import pytest
from pydantic import ValidationError

from clipper.config import load_hardware_config

VALID_YAML = """
paths:
  ffmpeg_bin: D:/tools/ffmpeg/bin
  deno_bin: D:/tools/deno
  font_file: C:/Windows/Fonts/arial.ttf
  hf_home: D:/tools/cache/huggingface
  projects_dir: D:/clipping-system/projects
  assets_dir: D:/clipping-system/assets
  face_model: D:/tools/models/face_detection_yunet_2023mar.onnx
whisper:
  model: large-v3-turbo
  language: en
  device: cuda
  compute_type: int8_float16
  vad_filter: true
encode:
  video_encoder: h264_nvenc
  nvenc:
    preset: p5
    cq: 21
  x264:
    preset: medium
    crf: 20
  audio_bitrate: 160k
  target_lufs: -14
"""


def write_config(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "hardware.yaml"
    path.write_text(text, encoding="utf-8")
    return path


def test_load_hardware_config_reads_paths_whisper_and_encode_sections(tmp_path: Path) -> None:
    config = load_hardware_config(write_config(tmp_path, VALID_YAML))

    assert config.paths.ffmpeg_bin == Path("D:/tools/ffmpeg/bin")
    assert config.paths.deno_bin == Path("D:/tools/deno")
    assert config.whisper.language == "en"
    assert config.whisper.compute_type == "int8_float16"
    assert config.encode.video_encoder == "h264_nvenc"
    assert config.paths.face_model.name == "face_detection_yunet_2023mar.onnx"


def test_encode_keeps_nvenc_and_x264_settings_separate(tmp_path: Path) -> None:
    config = load_hardware_config(write_config(tmp_path, VALID_YAML))

    assert (config.encode.nvenc.preset, config.encode.nvenc.cq) == ("p5", 21)
    assert (config.encode.x264.preset, config.encode.x264.crf) == ("medium", 20)


def test_encode_rejects_nvenc_preset_given_to_x264(tmp_path: Path) -> None:
    text = VALID_YAML.replace("preset: medium", "preset: p5")

    with pytest.raises(ValidationError):
        load_hardware_config(write_config(tmp_path, text))


def test_encode_rejects_out_of_range_quality(tmp_path: Path) -> None:
    text = VALID_YAML.replace("crf: 20", "crf: 60")

    with pytest.raises(ValidationError):
        load_hardware_config(write_config(tmp_path, text))


def test_whisper_does_not_condition_on_previous_text_by_default(tmp_path: Path) -> None:
    config = load_hardware_config(write_config(tmp_path, VALID_YAML))

    assert config.whisper.condition_on_previous_text is False


def test_whisper_condition_on_previous_text_can_be_enabled(tmp_path: Path) -> None:
    text = VALID_YAML.replace("vad_filter: true", "vad_filter: true\n  condition_on_previous_text: true")

    config = load_hardware_config(write_config(tmp_path, text))

    assert config.whisper.condition_on_previous_text is True


def test_load_hardware_config_rejects_unknown_keys(tmp_path: Path) -> None:
    text = VALID_YAML.replace("language: en", "language: en\n  langauge: fr")

    with pytest.raises(ValidationError):
        load_hardware_config(write_config(tmp_path, text))


def test_load_hardware_config_rejects_unsupported_device(tmp_path: Path) -> None:
    text = VALID_YAML.replace("device: cuda", "device: tpu")

    with pytest.raises(ValidationError):
        load_hardware_config(write_config(tmp_path, text))


def test_hardware_config_is_immutable(tmp_path: Path) -> None:
    config = load_hardware_config(write_config(tmp_path, VALID_YAML))

    with pytest.raises(ValidationError):
        config.whisper.language = "fr"
