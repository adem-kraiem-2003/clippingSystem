import logging
import time
from datetime import date
from pathlib import Path
from typing import Any

from clipper.acquire import (
    clean_url,
    detect_source,
    download,
    fetch_info,
    rights_from_license,
    source_info_from_ytdlp,
)
from clipper.config import Settings
from clipper.env import Toolchain
from clipper.probe import probe_media
from clipper.project import (
    Project,
    Rights,
    SourceInfo,
    create_project,
    load_project,
    project_name,
    save_project,
    unique_project_dir,
    with_stage,
)

log = logging.getLogger(__name__)


def ingest(reference: str, settings: Settings, toolchain: Toolchain, today: date,
           name: str | None = None) -> tuple[Path, Project]:
    projects_dir = settings.hardware.paths.projects_dir
    if detect_source(reference) == "file":
        return _ingest_file(Path(reference), projects_dir, toolchain, today, name)
    url = clean_url(reference)
    info = fetch_info(url)
    project_dir = unique_project_dir(projects_dir, name or project_name(info.get("title") or "video", today))
    project = create_project(project_dir, source_info_from_ytdlp(info, url),
                             rights_from_license(info.get("license")))
    log.info("Projet créé : %s", project_dir)
    return project_dir, _acquire_url(project_dir, project, info, settings, toolchain)


def reacquire(project_dir: Path, settings: Settings, toolchain: Toolchain) -> Project:
    project = load_project(project_dir)
    if project.source.kind == "file":
        media = probe_media(toolchain.ffprobe, Path(project.source.reference))
        project = with_stage(project.model_copy(update={"media": media}), "acquired",
                             {"mode": "reference", "copied": False})
        save_project(project_dir, project)
        return project
    return _acquire_url(project_dir, project, fetch_info(project.source.reference), settings, toolchain)


def _ingest_file(path: Path, projects_dir: Path, toolchain: Toolchain, today: date,
                 name: str | None) -> tuple[Path, Project]:
    media = probe_media(toolchain.ffprobe, path)
    source = SourceInfo(kind="file", reference=media.path, title=path.stem, duration_s=media.duration_s)
    project_dir = unique_project_dir(projects_dir, name or project_name(path.stem, today))
    rights = Rights(notes="Fichier local : préciser son origine et les droits.")
    project = create_project(project_dir, source, rights)
    project = with_stage(project.model_copy(update={"media": media}), "acquired",
                         {"mode": "reference", "copied": False})
    save_project(project_dir, project)
    log.info("Projet créé : %s (fichier référencé, non copié)", project_dir)
    return project_dir, project


def _acquire_url(project_dir: Path, project: Project, info: dict[str, Any], settings: Settings,
                 toolchain: Toolchain) -> Project:
    log.info("Téléchargement de « %s »…", project.source.title)
    started = time.perf_counter()
    result, media_path = download(info, project_dir / "source", settings.pipeline.acquire)
    media = probe_media(toolchain.ffprobe, media_path)
    details = {"mode": "download", "format_id": result.get("format_id"),
               "elapsed_s": round(time.perf_counter() - started, 1)}
    project = with_stage(project.model_copy(update={"media": media}), "acquired", details)
    save_project(project_dir, project)
    log.info("Vidéo récupérée : %s (%.0f Mo)", media_path.name, media.size_bytes / 1e6)
    return project
