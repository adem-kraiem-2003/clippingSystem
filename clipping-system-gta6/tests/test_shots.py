import subprocess
from pathlib import Path

import pytest

from clipper.config import ShotsConfig
from clipper.shots import CLOSE_UP, WIDE, cut_anchor, reframe_suggestion, scene_cuts, shot_spans
from clipper.tracking import TrackingSample

CONFIG = ShotsConfig(scene_threshold=0.3, wide_face_width=0.06)


def sample(t: float, width: float | None, change: bool = False) -> TrackingSample:
    faces = () if width is None else ((0.4, 0.3, width, 0.15, 0.9),)
    return TrackingSample(t=t, faces=faces, shot_change=change)


def test_close_ups_and_wide_shots_are_told_apart_by_face_width() -> None:
    samples = [sample(0.0, 0.08), sample(0.2, 0.08), sample(0.4, 0.03, change=True), sample(0.6, 0.03),
               sample(0.8, 0.08, change=True), sample(1.0, 0.08)]

    spans = shot_spans(samples, 1.2, [0.39, 0.81], CONFIG)

    assert [(s.layout, round(s.start, 2), round(s.end, 2)) for s in spans] == [
        (CLOSE_UP, 0.0, 0.39), (WIDE, 0.39, 0.81), (CLOSE_UP, 0.81, 1.2)]


def test_consecutive_shots_of_the_same_kind_merge_and_a_shot_without_face_counts_as_wide() -> None:
    samples = [sample(0.0, 0.08), sample(0.2, 0.08, change=True), sample(0.4, None, change=True),
               sample(0.6, None)]

    spans = shot_spans(samples, 0.8, [], CONFIG)

    assert [(s.layout, s.start) for s in spans] == [(CLOSE_UP, 0.0), (WIDE, 0.4)]


def test_a_cut_anchor_points_half_a_frame_before_the_first_frame_of_the_new_shot() -> None:
    fps = 30000 / 1001

    assert cut_anchor(348 / fps, fps) == "t=11.5949"
    assert float(cut_anchor(348 / fps, fps)[2:]) * fps == pytest.approx(347.5, abs=0.01)


def test_the_reframe_suggestion_starts_on_the_first_shot_and_lists_the_changes() -> None:
    samples = [sample(0.0, 0.03), sample(0.4, 0.08, change=True)]

    suggestion = reframe_suggestion(shot_spans(samples, 1.0, [0.4], CONFIG), 30.0)

    assert suggestion["layout"] == WIDE and suggestion["no_face"] == WIDE
    assert [(s["layout"], s["at"]) for s in suggestion["shots"]] == [(CLOSE_UP, "t=0.3833")]


def test_scene_cuts_finds_the_hard_cut_between_two_different_shots(toolchain, tmp_path: Path) -> None:
    video = tmp_path / "cut.mp4"
    subprocess.run([str(toolchain.ffmpeg), "-y", "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
                    "color=c=black:s=160x90:r=25:d=1", "-f", "lavfi", "-i", "color=c=white:s=160x90:r=25:d=1",
                    "-filter_complex", "[0][1]concat=n=2:v=1:a=0", "-pix_fmt", "yuv420p", str(video)], check=True)

    assert scene_cuts(toolchain.ffmpeg, video, 0.3) == [pytest.approx(1.0, abs=0.05)]
