from datetime import date
from pathlib import Path

import pytest

import clipper.ingest as ingest_module
from clipper.acquire import SourceError
from clipper.ingest import ingest
from clipper.project import load_project

TODAY = date(2026, 9, 29)


def test_ingest_file_references_the_video_without_copying_it(tmp_path: Path, toolchain, sample_video: Path,
                                                             make_settings) -> None:
    project_dir, project = ingest(str(sample_video), make_settings(tmp_path), toolchain, TODAY)

    assert project.name == "2026-09-29_sample"
    assert project.media.path == str(sample_video.resolve())
    assert project.stages["acquired"].details == {"mode": "reference", "copied": False}
    assert list((project_dir / "source").iterdir()) == []
    assert project.rights.status == "unknown"
    assert load_project(project_dir) == project


def test_ingest_url_downloads_into_the_project_source_folder(tmp_path: Path, toolchain, sample_video: Path,
                                                             make_settings, monkeypatch) -> None:
    info = {"id": "abc", "title": "Great Talk", "channel": "Chan", "duration": 6, "license": None}

    def fake_download(raw_info: dict, source_dir: Path, _config) -> tuple[dict, Path]:
        target = source_dir / "source.mp4"
        target.write_bytes(sample_video.read_bytes())
        return {**raw_info, "format_id": "137+140"}, target

    monkeypatch.setattr(ingest_module, "fetch_info", lambda url: info)
    monkeypatch.setattr(ingest_module, "download", fake_download)

    project_dir, project = ingest("https://youtu.be/abc?si=zzz", make_settings(tmp_path), toolchain, TODAY)

    assert project.name == "2026-09-29_great-talk"
    assert project.source.reference == "https://youtu.be/abc"
    assert project.media.path == str((project_dir / "source" / "source.mp4").resolve())
    assert project.stages["acquired"].details["mode"] == "download"
    assert project.stages["acquired"].details["format_id"] == "137+140"


def test_ingest_url_keeps_the_project_when_the_download_fails(tmp_path: Path, toolchain, make_settings,
                                                              monkeypatch) -> None:
    def failing_download(*_args) -> None:
        raise SourceError("réseau coupé")

    monkeypatch.setattr(ingest_module, "fetch_info", lambda url: {"id": "abc", "title": "Talk"})
    monkeypatch.setattr(ingest_module, "download", failing_download)

    with pytest.raises(SourceError, match="réseau coupé"):
        ingest("https://youtu.be/abc", make_settings(tmp_path), toolchain, TODAY)

    project = load_project(tmp_path / "2026-09-29_talk")
    assert project.media is None
    assert "acquired" not in project.stages
