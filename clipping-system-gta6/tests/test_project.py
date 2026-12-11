import json
from datetime import date
from pathlib import Path

import pytest

from clipper.project import (
    PROJECT_SUBDIRS,
    ProjectError,
    Rights,
    SourceInfo,
    create_project,
    load_project,
    project_name,
    resolve_project_dir,
    slugify,
    unique_project_dir,
    with_stage,
)

SOURCE = SourceInfo(kind="url", reference="https://www.youtube.com/live/20P6kQk6zII",
                    title="HITTING 60 MILLION SUBS RIGHT NOWWW🎈!", channel="IShowSpeed")


def test_slugify_keeps_ascii_words_lowercase_and_hyphenated() -> None:
    assert slugify("HITTING 60 MILLION SUBS RIGHT NOWWW🎈!") == "hitting-60-million-subs-right-nowww"


def test_slugify_transliterates_accents() -> None:
    assert slugify("Épisode spécial : ça démarre") == "episode-special-ca-demarre"


def test_slugify_cuts_on_a_word_boundary() -> None:
    assert slugify("one two three four", max_len=9) == "one-two"


def test_slugify_falls_back_when_no_letters_remain() -> None:
    assert slugify("🎈🎈 !!") == "video"


def test_project_name_prefixes_the_date() -> None:
    assert project_name("My Podcast #12", date(2026, 9, 29)) == "2026-09-29_my-podcast-12"


def test_unique_project_dir_adds_a_numeric_suffix(tmp_path: Path) -> None:
    (tmp_path / "2026-09-29_talk").mkdir()
    (tmp_path / "2026-09-29_talk-2").mkdir()

    assert unique_project_dir(tmp_path, "2026-09-29_talk") == tmp_path / "2026-09-29_talk-3"


def test_create_project_writes_manifest_and_every_subfolder(tmp_path: Path) -> None:
    project_dir = tmp_path / "2026-09-29_talk"

    project = create_project(project_dir, SOURCE, Rights())

    manifest = json.loads((project_dir / "project.json").read_text(encoding="utf-8"))
    assert manifest["name"] == "2026-09-29_talk"
    assert manifest["source"]["title"] == SOURCE.title
    assert manifest["rights"]["status"] == "unknown"
    assert all((project_dir / sub).is_dir() for sub in PROJECT_SUBDIRS)
    assert project.stages == {}


def test_load_project_round_trips_the_manifest(tmp_path: Path) -> None:
    project_dir = tmp_path / "p"
    created = create_project(project_dir, SOURCE, Rights())

    assert load_project(project_dir) == created


def test_load_project_fails_clearly_without_manifest(tmp_path: Path) -> None:
    with pytest.raises(ProjectError, match="project.json"):
        load_project(tmp_path)


def test_with_stage_returns_a_new_project_and_leaves_the_original_untouched(tmp_path: Path) -> None:
    original = create_project(tmp_path / "p", SOURCE, Rights())

    updated = with_stage(original, "transcribed", {"words": 12})

    assert original.stages == {}
    assert updated.stages["transcribed"].details == {"words": 12}
    assert updated.stages["transcribed"].completed_at


def test_resolve_project_dir_accepts_a_name_or_a_path(tmp_path: Path) -> None:
    project_dir = tmp_path / "2026-09-29_talk"
    create_project(project_dir, SOURCE, Rights())

    assert resolve_project_dir(tmp_path, "2026-09-29_talk") == project_dir.resolve()
    assert resolve_project_dir(tmp_path, str(project_dir)) == project_dir.resolve()


def test_resolve_project_dir_lists_available_projects_when_unknown(tmp_path: Path) -> None:
    create_project(tmp_path / "2026-09-29_talk", SOURCE, Rights())

    with pytest.raises(ProjectError, match="2026-09-29_talk"):
        resolve_project_dir(tmp_path, "nope")
