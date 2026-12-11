from pathlib import Path

from clipper.config import load_settings
from clipper.qc import Check, format_checks, sync_check, worst

QC = load_settings(Path(__file__).resolve().parents[1] / "config").pipeline.edit.qc


def probe(width: int = 1080, height: int = 1920, video_s: float = 10.0, audio_s: float = 10.0,
          codec: str = "h264") -> dict:
    return {"streams": [{"codec_type": "video", "codec_name": codec, "width": width, "height": height,
                         "pix_fmt": "yuv420p", "sample_aspect_ratio": "1:1", "duration": str(video_s)},
                        {"codec_type": "audio", "codec_name": "aac", "sample_rate": "48000",
                         "duration": str(audio_s)}]}


def test_format_checks_accept_a_conforming_short() -> None:
    checks = format_checks(probe(), 1080, 1920, 10.0, 30, QC)

    assert [c.status for c in checks] == ["ok", "ok"]


def test_format_checks_catch_wrong_size_codec_and_drifting_audio() -> None:
    assert format_checks(probe(width=1920, height=1080), 1080, 1920, 10.0, 30, QC)[0].status == "fail"
    assert format_checks(probe(codec="hevc"), 1080, 1920, 10.0, 30, QC)[0].status == "fail"
    assert format_checks(probe(audio_s=9.5), 1080, 1920, 10.0, 30, QC)[1].status == "fail"
    assert format_checks({"streams": []}, 1080, 1920, 10.0, 30, QC)[0].status == "fail"


def test_sync_check_measures_the_offset_between_captions_and_what_is_heard() -> None:
    shown = [("we", 1.0), ("go", 1.3), ("up", 1.6), ("now", 2.0)]
    heard = [("we", 1.05), ("go", 1.36), ("up", 1.62), ("later", 2.5)]

    check = sync_check(shown, heard, QC)

    assert check.status == "ok" and "75%" in check.detail and "50 ms" in check.detail
    late = sync_check(shown, [(w, t + 0.4) for w, t in shown], QC)
    assert late.status == "warn"


def test_worst_status_wins() -> None:
    assert worst([Check("a", "ok", ""), Check("b", "warn", "")]) == "warn"
    assert worst([Check("a", "fail", ""), Check("b", "warn", "")]) == "fail"
    assert worst([]) == "ok"
