import json
import math
from pathlib import Path

import numpy as np
import pytest

from clipper.signals import (
    annotate_transcript,
    chat_offsets,
    combine_heat,
    comments_from_info,
    energy_per_window,
    evidence_for,
    find_hot_zones,
    heatmap_windows,
    mention_weights,
    parse_clock,
    parse_timestamps,
    peak_01,
    rank_01,
    words_per_window,
)


def test_parse_timestamps_reads_minutes_and_hours() -> None:
    assert parse_timestamps("58:30 LMAO") == [3510.0]
    assert parse_timestamps("at 1:02:03 he fell (12:05) and 12:40") == [3723.0, 725.0, 760.0]


def test_parse_timestamps_ignores_invalid_or_out_of_range_times() -> None:
    assert parse_timestamps("10:99 nope, score 3-2, 1:30:00", max_s=3606) == []


def test_parse_clock_accepts_clock_or_seconds() -> None:
    assert parse_clock("58:17") == 3497.0
    assert parse_clock("1:02:03.5") == 3723.5
    assert parse_clock("3497.8") == 3497.8
    with pytest.raises(ValueError):
        parse_clock("demain")


def test_heatmap_windows_takes_the_highest_overlapping_value() -> None:
    heatmap = [{"start_time": 0, "end_time": 36, "value": 0.3}, {"start_time": 36, "end_time": 72, "value": 1.0}]

    assert heatmap_windows(heatmap, duration=50, window_s=10) == [0.3, 0.3, 0.3, 1.0, 1.0]
    assert heatmap_windows(None, duration=50, window_s=10) is None


def test_mention_weights_counts_popular_comments_more() -> None:
    comments = [{"text": "0:15 lol", "likes": 0}, {"text": "0:17 and 0:45", "likes": 99}]

    weights = mention_weights(comments, duration=60, window_s=10)

    assert weights[1] == pytest.approx(1 + 1 + math.log10(100))
    assert weights[4] == pytest.approx(1 + math.log10(100))
    assert weights[0] == 0


def test_words_per_window_counts_word_midpoints() -> None:
    words = [{"start": 1.0, "end": 1.2}, {"start": 9.9, "end": 10.3}, {"start": 25.0, "end": 25.5}]

    assert words_per_window(words, duration=30, window_s=10) == [1, 1, 1]


def test_energy_per_window_is_louder_where_the_signal_is_louder() -> None:
    rate = 1000
    quiet = np.full(rate * 2, 300, dtype=np.int16)
    loud = np.full(rate * 2, 20000, dtype=np.int16)

    levels = energy_per_window(np.concatenate([quiet, loud]), rate, window_s=2)

    assert len(levels) == 2 and levels[1] > levels[0] + 30


def test_rank_01_turns_levels_into_percentile_ranks() -> None:
    assert rank_01([-40.0, -20.0, -30.0, -10.0]) == [0.0, 0.667, 0.333, 1.0]
    assert rank_01([-5.0, -5.0]) == [0.5, 0.5]


def test_peak_01_keeps_zero_at_zero_and_softens_the_peak() -> None:
    assert peak_01([0, 1, 4, 16]) == [0.0, 0.25, 0.5, 1.0]
    assert peak_01([0, 0]) == [0.0, 0.0]


def test_combine_heat_reweights_over_the_available_signals() -> None:
    heat = combine_heat({"replay": [1.0, 0.0], "comments": None, "energy": [0.0, 1.0]},
                        {"replay": 0.5, "comments": 0.3, "energy": 0.2}, windows=2)

    assert heat == [0.714, 0.286]


def test_find_hot_zones_merges_neighbours_and_ranks_by_peak() -> None:
    heat = [0.1, 0.9, 0.95, 0.1, 0.1, 0.8, 0.1, 0.1, 0.1, 0.1]

    zones = find_hot_zones(heat, quantile=0.7, max_zones=5)

    assert zones == [(1, 2), (5, 5)]


def test_find_hot_zones_is_empty_when_everything_is_flat() -> None:
    assert find_hot_zones([0.0] * 10, quantile=0.9, max_zones=5) == []


def test_annotate_transcript_marks_hot_lines_and_adds_silent_hot_windows() -> None:
    segments = [{"start": 0.0, "end": 4.0, "text": "Calm intro."}, {"start": 12.0, "end": 14.0, "text": "Big moment!"}]
    zones = [{"rank": 1, "start": 10.0, "end": 30.0, "heat": 0.9, "window_heat": {1: 0.9, 2: 0.8}}]

    text = annotate_transcript(segments, zones, window_s=10, paragraph_gap_s=100)

    assert "[0:00:00.0-0:00:04.0] Calm intro.\n" in text
    assert "Big moment!  <- zone chaude 1" in text
    assert "[0:00:20.0-0:00:30.0] (sans parole, zone chaude 1, chaleur 0.80 : regarder les images)" in text


def test_chat_offsets_reads_replay_offsets_and_skips_noise() -> None:
    lines = [json.dumps({"replayChatItemAction": {"videoOffsetTimeMsec": "12500"}}), "not json",
             json.dumps({"other": 1})]

    assert chat_offsets(lines) == [12.5]


def test_comments_from_info_keeps_only_text_and_likes() -> None:
    info = {"comments": [{"text": "58:30 lol", "like_count": 12, "author": "someone", "author_id": "x"}]}

    assert comments_from_info(info) == [{"text": "58:30 lol", "likes": 12}]


def small_window_settings(settings):
    signals = settings.pipeline.signals.model_copy(update={"window_s": 1.0, "hot_quantile": 0.5})
    return settings.model_copy(update={"pipeline": settings.pipeline.model_copy(update={"signals": signals})})


def project_with_signal_inputs(tmp_path: Path, sample_video: Path, toolchain, settings) -> Path:
    from clipper.jsonio import write_json_atomic
    from clipper.transcribe import AUDIO_FILE, extract_audio
    from tests.test_extract import transcribed_project

    project_dir = transcribed_project(tmp_path, sample_video, toolchain, settings)
    write_json_atomic(project_dir / "transcript" / "segments.json",
                      [{"start": 0.5, "end": 2.5, "text": "early words"}, {"start": 3.2, "end": 5.37, "text": "late words"}])
    extract_audio(toolchain.ffmpeg, sample_video, project_dir / "transcript" / AUDIO_FILE)
    write_json_atomic(project_dir / "source" / "source.info.json", {"heatmap": [
        {"start_time": 0, "end_time": 3, "value": 0.2}, {"start_time": 3, "end_time": 6, "value": 1.0}]})
    (project_dir / "signals").mkdir()
    write_json_atomic(project_dir / "signals" / "comments.json", [{"text": "0:04 lol", "likes": 10}])
    return project_dir


def test_compute_signals_finds_the_hot_zone_and_writes_its_outputs(tmp_path: Path, sample_video: Path, toolchain,
                                                                   make_settings) -> None:
    from clipper.project import load_project
    from clipper.signals import compute_signals

    settings = small_window_settings(make_settings(tmp_path / "projects"))
    project_dir = project_with_signal_inputs(tmp_path, sample_video, toolchain, settings)

    document = compute_signals(project_dir, settings, fetch_comments_enabled=False, fetch_chat_enabled=False)

    assert document["sources"]["replay"] is True
    assert document["sources"]["comments"] == {"read": 1, "timestamps": 1}
    assert document["sources"]["chat"] is False
    zone = document["hot_zones"][0]
    assert zone["rank"] == 1 and zone["start"] <= 4.0 < zone["end"]
    assert "late words" in zone["excerpt"]
    assert "0:00:03.0" in (project_dir / "signals" / "hot_zones.md").read_text(encoding="utf-8")
    annotated = (project_dir / "transcript" / "transcript_annotated.txt").read_text(encoding="utf-8")
    assert "late words  <- zone chaude 1" in annotated and "early words\n" in annotated
    assert load_project(project_dir).stages["signals"].details["hot_zones"] == len(document["hot_zones"])


def test_validated_plan_carries_the_measured_evidence_of_each_clip(tmp_path: Path, sample_video: Path, toolchain,
                                                                   make_settings) -> None:
    from clipper.plan import validate_project_plan
    from clipper.signals import compute_signals

    settings = small_window_settings(make_settings(tmp_path / "projects"))
    project_dir = project_with_signal_inputs(tmp_path, sample_video, toolchain, settings)
    compute_signals(project_dir, settings, fetch_comments_enabled=False, fetch_chat_enabled=False)

    plan, _, _ = validate_project_plan(project_dir, settings)

    evidence = plan.clips[0].evidence
    assert evidence["replay_max"] == 1.0 and evidence["heat_max"] > 0.5


def test_evidence_for_summarises_the_windows_of_a_clip() -> None:
    document = {"window_s": 10, "windows": [
        {"heat": 0.2, "replay": 0.1, "mentions": 0.0, "energy_db": -30.0},
        {"heat": 0.9, "replay": 1.0, "mentions": 3.0, "energy_db": -12.0},
        {"heat": 0.4, "replay": 0.5, "mentions": 1.0, "energy_db": -20.0}]}

    assert evidence_for(document, 12.0, 25.0) == {"heat_max": 0.9, "replay_max": 1.0, "comment_mentions": 4.0,
                                                   "energy_max_db": -12.0}
    assert evidence_for(None, 12.0, 25.0) is None
