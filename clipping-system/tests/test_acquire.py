from pathlib import Path

import pytest

from clipper.acquire import (
    SourceError,
    clean_url,
    detect_source,
    rights_from_license,
    source_info_from_ytdlp,
    ytdlp_options,
)
from clipper.config import AcquireConfig

ACQUIRE = AcquireConfig(max_height=1080, format_sort=("res:1080", "vcodec:h264", "acodec:m4a"))


def test_detect_source_recognises_urls() -> None:
    assert detect_source("https://www.youtube.com/live/20P6kQk6zII") == "url"
    assert detect_source("HTTP://example.com/video") == "url"


def test_detect_source_recognises_an_existing_file(tmp_path: Path) -> None:
    video = tmp_path / "podcast.mp4"
    video.write_bytes(b"x")

    assert detect_source(str(video)) == "file"


def test_detect_source_rejects_a_missing_path(tmp_path: Path) -> None:
    with pytest.raises(SourceError, match="introuvable"):
        detect_source(str(tmp_path / "absent.mp4"))


def test_clean_url_drops_the_share_tracking_parameter() -> None:
    url = "https://www.youtube.com/live/20P6kQk6zII?si=T4K5A08QsB_yIHCp"

    assert clean_url(url) == "https://www.youtube.com/live/20P6kQk6zII"


def test_clean_url_keeps_video_and_time_parameters() -> None:
    url = "https://www.youtube.com/watch?v=abc&t=42&si=x&utm_source=y&feature=share"

    assert clean_url(url) == "https://www.youtube.com/watch?v=abc&t=42"


def test_ytdlp_options_cap_the_height_and_write_into_the_source_folder(tmp_path: Path) -> None:
    options = ytdlp_options(tmp_path, ACQUIRE)

    assert "height<=1080" in options["format"]
    assert options["format_sort"] == ["res:1080", "vcodec:h264", "acodec:m4a"]
    assert options["outtmpl"] == str(tmp_path / "source.%(ext)s")
    assert options["merge_output_format"] == "mp4"
    assert options["writeinfojson"] is True
    assert options["noplaylist"] is True


def test_source_info_from_ytdlp_maps_the_useful_metadata() -> None:
    info = {"id": "20P6kQk6zII", "title": "HITTING 60 MILLION SUBS", "channel": "IShowSpeed",
            "uploader": "IShowSpeed", "duration": 3606, "upload_date": "20260731", "license": None,
            "webpage_url": "https://www.youtube.com/watch?v=20P6kQk6zII", "was_live": True}

    source = source_info_from_ytdlp(info, "https://www.youtube.com/live/20P6kQk6zII")

    assert source.kind == "url"
    assert source.reference == "https://www.youtube.com/live/20P6kQk6zII"
    assert (source.title, source.channel, source.duration_s) == ("HITTING 60 MILLION SUBS", "IShowSpeed", 3606)
    assert source.was_live is True


def test_rights_stay_unknown_for_a_standard_youtube_license() -> None:
    rights = rights_from_license(None)

    assert rights.status == "unknown"
    assert rights.notes


def test_rights_are_creative_commons_only_when_the_license_says_so() -> None:
    rights = rights_from_license("Creative Commons Attribution license (reuse allowed)")

    assert rights.status == "creative_commons"
    assert rights.license_detected == "Creative Commons Attribution license (reuse allowed)"
