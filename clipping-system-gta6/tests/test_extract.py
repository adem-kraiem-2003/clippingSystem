import json
from datetime import date
from pathlib import Path

import pytest

from clipper.config import ExtractConfig, NvencSettings, X264Settings
from clipper.extract import clip_words, extract_command, extract_project
from clipper.ingest import ingest
from clipper.jsonio import write_json_atomic
from clipper.plan import PLAN_FILE, validate_project_plan
from clipper.probe import probe_media
from clipper.project import ProjectError, load_project, save_project, with_stage

EXTRACT = ExtractConfig(nvenc=NvencSettings(preset="p5", cq=17), x264=X264Settings(preset="veryfast", crf=16),
                        audio_bitrate="192k")
WORDS = [{"id": f"w_{i + 1:06d}", "word": f"word{i}", "start": round(0.5 + i * 0.33, 3),
          "end": round(0.75 + i * 0.33, 3), "probability": 0.9} for i in range(15)]
CLIP = {"id": "clip_001", "status": "approved", "start": 0.5, "end": 5.37, "hook": "Hook", "topic": "Topic",
        "reason": "Why", "context_needed": "aucun", "estimated_quality": 7, "title": "Title",
        "caption": "Caption", "text_overlay": "Overlay"}


def test_clip_words_rebases_times_and_keeps_global_ids() -> None:
    words = [{"id": "w_000001", "word": "a", "start": 9.0, "end": 9.4},
             {"id": "w_000002", "word": "b", "start": 10.0, "end": 10.4},
             {"id": "w_000003", "word": "c", "start": 13.0, "end": 13.4}]

    assert clip_words(words, 9.9, 12.65) == [{"id": "w_000002", "word": "b", "start": 0.1, "end": 0.5}]


def test_extract_command_seeks_before_the_input_and_reencodes_with_nvenc() -> None:
    command = extract_command(Path("ffmpeg.exe"), Path("src.mp4"), 9.9, 12.65, Path("out.mp4"), "h264_nvenc", EXTRACT)

    assert command[command.index("-ss") + 1] == "9.900"
    assert command.index("-ss") < command.index("-i")
    assert command[command.index("-t") + 1] == "2.750"
    assert command[command.index("-c:v") + 1] == "h264_nvenc"
    assert command[command.index("-cq") + 1] == "17"
    assert command[-1] == "out.mp4"


def test_extract_command_uses_x264_settings_when_asked() -> None:
    command = extract_command(Path("ffmpeg"), Path("s.mp4"), 0, 1, Path("o.mp4"), "libx264", EXTRACT)

    assert command[command.index("-c:v") + 1] == "libx264"
    assert command[command.index("-crf") + 1] == "16"


def transcribed_project(tmp_path: Path, sample_video: Path, toolchain, settings, clip: dict = CLIP) -> Path:
    project_dir, project = ingest(str(sample_video), settings, toolchain, date(2026, 9, 29), "demo")
    write_json_atomic(project_dir / "transcript" / "words.json", WORDS)
    write_json_atomic(project_dir / "transcript" / "gaps.json", [{"start": 0.0, "end": 0.5},
                                                                 {"start": 5.4, "end": 6.0}])
    save_project(project_dir, with_stage(project, "transcribed", {"words": len(WORDS)}))
    write_json_atomic(project_dir / "clip-plan" / PLAN_FILE, {"source": "x", "clips": [clip]})
    return project_dir


def test_extract_project_writes_a_verified_clip_and_its_words(tmp_path: Path, sample_video: Path, toolchain,
                                                               make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    validate_project_plan(project_dir, settings)

    results = extract_project(project_dir, settings, toolchain)

    assert [(r.clip_id, r.status, r.problems) for r in results] == [("clip_001", "ok", [])]
    media = probe_media(toolchain.ffprobe, project_dir / "clips_raw" / "clip_001_source.mp4")
    assert abs(media.duration_s - 5.3) <= 0.1
    assert (media.width, media.height) == (320, 180)
    words = json.loads((project_dir / "clips_raw" / "clip_001_words.json").read_text(encoding="utf-8"))
    assert words[0]["id"] == "w_000001" and words[0]["start"] == 0.15
    assert load_project(project_dir).stages["extracted"].details["clips"] == {"clip_001": "ok"}
    assert probe_media(toolchain.ffprobe, sample_video).size_bytes == sample_video.stat().st_size


def test_extract_project_skips_clips_that_are_already_up_to_date(tmp_path: Path, sample_video: Path, toolchain,
                                                                  make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    validate_project_plan(project_dir, settings)
    extract_project(project_dir, settings, toolchain)

    assert [r.status for r in extract_project(project_dir, settings, toolchain)] == ["skipped"]
    assert [r.status for r in extract_project(project_dir, settings, toolchain, force=True)] == ["ok"]


def test_extract_project_refuses_a_plan_edited_after_validation(tmp_path: Path, sample_video: Path, toolchain,
                                                                make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    validate_project_plan(project_dir, settings)
    plan_path = project_dir / "clip-plan" / PLAN_FILE
    edited = json.loads(plan_path.read_text(encoding="utf-8"))
    edited["clips"][0]["title"] = "Edited by hand"
    plan_path.write_text(json.dumps(edited), encoding="utf-8")

    with pytest.raises(ProjectError, match="modifié"):
        extract_project(project_dir, settings, toolchain)


def test_extract_project_needs_at_least_one_approved_clip(tmp_path: Path, sample_video: Path, toolchain,
                                                          make_settings) -> None:
    settings = make_settings(tmp_path / "projects")
    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings, {**CLIP, "status": "proposed"})
    validate_project_plan(project_dir, settings)

    with pytest.raises(ProjectError, match="approuvé"):
        extract_project(project_dir, settings, toolchain)
