import re
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from clipper.jsonio import write_json_atomic

PROJECT_FILE = "project.json"
PROJECT_SUBDIRS = ("source", "transcript", "clip-plan", "clips_raw", "clips_final",
                   "edit", "subtitles", "assets", "qc", "logs")
RightsStatus = Literal["unknown", "own", "licensed", "permission", "creative_commons"]


class ProjectError(Exception):
    pass


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class SourceInfo(_Frozen):
    kind: Literal["url", "file"]
    reference: str
    title: str
    uploader: str | None = None
    channel: str | None = None
    duration_s: float | None = None
    upload_date: str | None = None
    webpage_url: str | None = None
    license: str | None = None
    was_live: bool | None = None


class MediaInfo(_Frozen):
    path: str
    container: str
    duration_s: float
    width: int
    height: int
    fps: float
    video_codec: str
    audio_codec: str
    audio_channels: int
    audio_sample_rate: int
    size_bytes: int
    modified_ns: int


class Rights(_Frozen):
    status: RightsStatus = "unknown"
    license_detected: str | None = None
    notes: str = ""


class StageRecord(_Frozen):
    completed_at: str
    details: dict[str, Any] = Field(default_factory=dict)


class Project(_Frozen):
    schema_version: Literal[1] = 1
    name: str
    created_at: str
    source: SourceInfo
    media: MediaInfo | None = None
    rights: Rights = Rights()
    campaign: str | None = None
    stages: dict[str, StageRecord] = Field(default_factory=dict)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def slugify(text: str, max_len: int = 40) -> str:
    ascii_text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode()
    words = re.findall(r"[a-z0-9]+", ascii_text.lower())
    slug = ""
    for word in words:
        candidate = f"{slug}-{word}" if slug else word
        if len(candidate) > max_len:
            break
        slug = candidate
    return slug or (words[0][:max_len] if words else "video")


def project_name(title: str, day: date) -> str:
    return f"{day:%Y-%m-%d}_{slugify(title)}"


def unique_project_dir(projects_dir: Path, name: str) -> Path:
    candidate, index = projects_dir / name, 2
    while candidate.exists():
        candidate, index = projects_dir / f"{name}-{index}", index + 1
    return candidate


def save_project(project_dir: Path, project: Project) -> None:
    write_json_atomic(project_dir / PROJECT_FILE, project.model_dump(mode="json"))


def create_project(project_dir: Path, source: SourceInfo, rights: Rights) -> Project:
    project_dir.mkdir(parents=True)
    for sub in PROJECT_SUBDIRS:
        (project_dir / sub).mkdir()
    project = Project(name=project_dir.name, created_at=now_iso(), source=source, rights=rights)
    save_project(project_dir, project)
    return project


def load_project(project_dir: Path) -> Project:
    path = project_dir / PROJECT_FILE
    if not path.is_file():
        raise ProjectError(f"aucun {PROJECT_FILE} dans {project_dir}")
    return Project.model_validate_json(path.read_text(encoding="utf-8"))


def with_stage(project: Project, stage: str, details: dict[str, Any]) -> Project:
    stages = {**project.stages, stage: StageRecord(completed_at=now_iso(), details=details)}
    return project.model_copy(update={"stages": stages})


def without_stages(project: Project, *stages: str) -> Project:
    kept = {name: record for name, record in project.stages.items() if name not in stages}
    return project.model_copy(update={"stages": kept})


def list_project_names(projects_dir: Path) -> list[str]:
    if not projects_dir.is_dir():
        return []
    return sorted(p.name for p in projects_dir.iterdir() if (p / PROJECT_FILE).is_file())


def resolve_project_dir(projects_dir: Path, reference: str) -> Path:
    for candidate in (Path(reference), projects_dir / reference):
        if (candidate / PROJECT_FILE).is_file():
            return candidate.resolve()
    available = ", ".join(list_project_names(projects_dir)) or "aucun"
    raise ProjectError(f"projet introuvable : {reference}. Projets disponibles : {available}")
