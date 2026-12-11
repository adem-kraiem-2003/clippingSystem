import json
import re
from pathlib import Path

import yaml
from pydantic import ValidationError

from clipper.assets import LIBRARY_FILE, AssetError, BrollAsset, load_library
from clipper.config import ExtractConfig, Settings
from clipper.env import Toolchain
from clipper.extract import video_args
from clipper.proc import run, run_checked
from clipper.project import load_project

BROLL_DIR = "broll"
EMPTY_ITEMS = re.compile(r"^items:[ \t]*\[\][ \t]*$", re.MULTILINE)
HAS_ITEMS = re.compile(r"^items:", re.MULTILINE)
ASSET_ID = re.compile(r"^[a-z0-9_\-]+$")
LICENSE_BY_RIGHTS = {"own": "user-owned", "permission": "licensed", "licensed": "licensed"}
DURATION_TOLERANCE_S = 0.15


def _scalar(value: object) -> str:
    return "null" if value is None else json.dumps(value, ensure_ascii=False)


def append_broll_entry(manifest: Path, entry: dict) -> None:
    original = manifest.read_text(encoding="utf-8") if manifest.is_file() else "items:\n"
    body = EMPTY_ITEMS.sub("items:", original)
    if not HAS_ITEMS.search(body):
        body = body.rstrip("\n") + "\nitems:"
    line = "  - {" + ", ".join(f"{key}: {_scalar(value)}" for key, value in entry.items()) + "}\n"
    updated = body.rstrip("\n") + "\n" + line
    try:
        for item in (yaml.safe_load(updated) or {}).get("items") or []:
            BrollAsset.model_validate(item)
    except (yaml.YAMLError, ValidationError) as exc:
        raise AssetError(f"entrée de B-roll refusée, bibliothèque inchangée : {exc}") from exc
    manifest.write_text(updated, encoding="utf-8")


def broll_command(ffmpeg: Path, source: Path, start: float, end: float, output: Path, encoder: str,
                  config: ExtractConfig) -> list[str]:
    return [str(ffmpeg), "-y", "-hide_banner", "-nostats", "-loglevel", "error", "-ss", f"{start:.3f}", "-i",
            str(source), "-t", f"{end - start:.3f}", "-map", "0:v:0", "-an", *video_args(encoder, config),
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]


def _duration(ffprobe: Path, path: Path) -> float:
    result = run([ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "json", path])
    try:
        return float(json.loads(result.stdout)["format"]["duration"])
    except (ValueError, KeyError, TypeError):
        return 0.0


def _check_request(project_dir: Path, start: float, end: float, asset_id: str, description: str):
    project = load_project(project_dir)
    if project.media is None:
        raise AssetError(f"{project.name} : média du projet non analysé (aucun media dans project.json)")
    if not ASSET_ID.fullmatch(asset_id):
        raise AssetError(f"identifiant invalide « {asset_id} » (minuscules, chiffres, _ et - seulement)")
    if not description.strip():
        raise AssetError("description du plan obligatoire")
    if start < 0 or end > project.media.duration_s:
        raise AssetError(f"bornes {start:.1f}-{end:.1f} s hors de la durée de la source "
                         f"(0 à {project.media.duration_s:.1f} s)")
    if end <= start:
        raise AssetError(f"la fin ({end:.1f} s) doit suivre le début ({start:.1f} s)")
    license_name = LICENSE_BY_RIGHTS.get(project.rights.status)
    if license_name is None:
        raise AssetError(f"droits « {project.rights.status} » : déclarer la propriété ou l'autorisation de la source "
                         "dans project.json avant de couper du B-roll")
    return project, license_name


def cut_broll(project_dir: Path, settings: Settings, toolchain: Toolchain, assets_dir: Path, start: float, end: float,
              asset_id: str, description: str) -> BrollAsset:
    project, license_name = _check_request(project_dir, start, end, asset_id, description)
    folder = assets_dir / BROLL_DIR
    if any(b.id == asset_id for b in load_library(assets_dir).broll) or (folder / f"{asset_id}.mp4").exists():
        raise AssetError(f"le B-roll {asset_id} existe déjà : choisir un autre identifiant")
    folder.mkdir(parents=True, exist_ok=True)
    target, temporary = folder / f"{asset_id}.mp4", folder / f"{asset_id}.tmp.mp4"
    command = broll_command(toolchain.ffmpeg, Path(project.media.path), start, end, temporary,
                            settings.hardware.encode.video_encoder, settings.pipeline.extract)
    try:
        run_checked(command)
        if abs(_duration(toolchain.ffprobe, temporary) - (end - start)) > DURATION_TOLERANCE_S:
            raise AssetError(f"{asset_id} : durée coupée différente des {end - start:.1f} s demandées")
        temporary.replace(target)
    finally:
        temporary.unlink(missing_ok=True)
    origin = f"{project.campaign or 'sans campagne'}, droits {project.rights.status}"
    entry = {"id": asset_id, "file": target.name, "kind": "video", "description": description.strip(),
             "license": license_name, "source": f"{project.source.title} ({origin}) {start:.1f}-{end:.1f} s",
             "attribution": None}
    try:
        append_broll_entry(folder / LIBRARY_FILE, entry)
    except AssetError:
        target.unlink(missing_ok=True)
        raise
    return BrollAsset.model_validate(entry)
