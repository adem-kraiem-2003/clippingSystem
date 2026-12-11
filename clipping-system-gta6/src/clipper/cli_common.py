import logging
import os
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated

import typer

from clipper.acquire import SourceError
from clipper.assets import AssetError
from clipper.beats import BeatsError
from clipper.candidate_fusion import FusionError
from clipper.chat_ingest import ChatError
from clipper.config import Settings, load_settings
from clipper.edit_builder import SpecError
from clipper.env import Toolchain, configure_environment
from clipper.gta_config import GtaConfigError
from clipper.llm import LlmError
from clipper.motion_catalog import CatalogError
from clipper.plan import PlanError
from clipper.probe import ProbeError
from clipper.proc import ToolError
from clipper.project import ProjectError
from clipper.resolve import ResolveError

REPO_ROOT = Path(__file__).resolve().parents[2]
USER_ERRORS = (ProjectError, SourceError, ProbeError, ToolError, PlanError, ResolveError, AssetError, SpecError,
               LlmError, FusionError, CatalogError, BeatsError, ChatError, GtaConfigError)
ProjectArg = Annotated[str, typer.Argument(help="Nom ou chemin du projet")]
ClipsArg = Annotated[list[str] | None, typer.Argument(help="Clips (défaut : tous les clips extraits)")]


def config_dir() -> Path:
    return Path(os.environ.get("CLIPPER_CONFIG_DIR", REPO_ROOT / "config"))


def environment() -> tuple[Settings, Toolchain]:
    settings = load_settings(config_dir())
    return settings, configure_environment(settings.hardware.paths)


def log_to_project(project_dir: Path) -> None:
    handler = logging.FileHandler(project_dir / "logs" / "pipeline.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
    logging.getLogger().addHandler(handler)


def error_text(exc: Exception) -> str:
    messages = getattr(exc, "messages", None)
    if messages and len(messages) > 1:
        return "".join(f"\n  - {message}" for message in messages)
    return str(exc)


@contextmanager
def user_errors() -> Iterator[None]:
    try:
        yield
    except USER_ERRORS as exc:
        typer.secho(f"Erreur : {error_text(exc)}", err=True, fg=typer.colors.RED)
        raise typer.Exit(1) from exc
