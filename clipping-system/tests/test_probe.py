import os
from pathlib import Path

import pytest

from clipper.env import Toolchain
from clipper.probe import ProbeError, media_unchanged, parse_fps, parse_probe, probe_media

VIDEO = {"codec_type": "video", "codec_name": "h264", "width": 1920, "height": 1080,
         "avg_frame_rate": "30000/1001"}
AUDIO = {"codec_type": "audio", "codec_name": "aac", "channels": 2, "sample_rate": "48000"}
FORMAT = {"format_name": "mov,mp4,m4a,3gp,3g2,mj2", "duration": "3606.04"}


def test_parse_probe_reads_video_and_audio_properties() -> None:
    media = parse_probe({"streams": [VIDEO, AUDIO], "format": FORMAT}, Path("v.mp4"), 1000, 7)

    assert (media.width, media.height, media.fps) == (1920, 1080, 29.97)
    assert (media.video_codec, media.audio_codec, media.audio_channels) == ("h264", "aac", 2)
    assert media.duration_s == 3606.04
    assert (media.size_bytes, media.modified_ns) == (1000, 7)


def test_parse_probe_rejects_a_file_without_audio() -> None:
    with pytest.raises(ProbeError, match="audio"):
        parse_probe({"streams": [VIDEO], "format": FORMAT}, Path("v.mp4"), 1, 1)


def test_parse_probe_ignores_cover_art_when_looking_for_video() -> None:
    cover = {**VIDEO, "disposition": {"attached_pic": 1}}

    with pytest.raises(ProbeError, match="vidéo"):
        parse_probe({"streams": [cover, AUDIO], "format": FORMAT}, Path("a.m4a"), 1, 1)


def test_parse_probe_rejects_an_unreadable_duration() -> None:
    with pytest.raises(ProbeError, match="durée"):
        parse_probe({"streams": [VIDEO, AUDIO], "format": {"format_name": "mp4"}}, Path("v.mp4"), 1, 1)


def test_parse_fps_handles_fractions_and_unknown_rates() -> None:
    assert parse_fps("25/1") == 25.0
    assert parse_fps("0/0") == 0.0


def test_probe_media_reads_a_real_file(toolchain: Toolchain, sample_video: Path) -> None:
    media = probe_media(toolchain.ffprobe, sample_video)

    assert (media.width, media.height, media.fps) == (320, 180, 25.0)
    assert media.audio_codec == "aac"
    assert 5.9 <= media.duration_s <= 6.1


def test_probe_media_reports_a_missing_file(toolchain: Toolchain, tmp_path: Path) -> None:
    with pytest.raises(ProbeError, match="introuvable"):
        probe_media(toolchain.ffprobe, tmp_path / "absent.mp4")


def test_media_unchanged_detects_a_modified_file(toolchain: Toolchain, sample_video: Path,
                                                 tmp_path: Path) -> None:
    copy = tmp_path / "copy.mp4"
    copy.write_bytes(sample_video.read_bytes())
    media = probe_media(toolchain.ffprobe, copy)
    assert media_unchanged(media)

    stat = copy.stat()
    os.utime(copy, ns=(stat.st_atime_ns, stat.st_mtime_ns + 1_000_000_000))

    assert not media_unchanged(media)
