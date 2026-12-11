import hashlib
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from clipper.config import Settings
from clipper.edit_schema import EditPlan
from clipper.env import Toolchain
from clipper.jsonio import read_json, write_json_atomic
from clipper.probe import probe_media
from clipper.project import ProjectError, now_iso
from clipper.render_models import RenderPlan
from clipper.resolve import ClipContext, ResolveError
from clipper.tracking import Tracking

RAW_DIR, EDIT_DIR, PREVIEW_DIR, FINAL_DIR, QC_DIR = "clips_raw", "edit", "previews", "clips_final", "qc"
ANALYSIS_DIR, HISTORY_DIR = "analysis", "history"
APPROVALS_FILE = "approvals.json"
HASH_CHARS = 12


def edit_file(project_dir: Path, clip_id: str) -> Path:
    return project_dir / EDIT_DIR / f"{clip_id}.edit.json"


def analysis_file(project_dir: Path, clip_id: str, suffix: str) -> Path:
    return project_dir / EDIT_DIR / ANALYSIS_DIR / f"{clip_id}{suffix}"


def raw_clip(project_dir: Path, clip_id: str) -> Path:
    return project_dir / RAW_DIR / f"{clip_id}_source.mp4"


def output_file(project_dir: Path, clip_id: str, mode: str, suffix: str = ".mp4") -> Path:
    folder, name = (PREVIEW_DIR, "preview") if mode == "preview" else (FINAL_DIR, "final")
    return project_dir / folder / f"{clip_id}_{name}{suffix}"


def canonical_hash(data: Any) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()


def render_hash(plan: RenderPlan) -> str:
    return canonical_hash(plan.model_dump(mode="json"))


def extracted_clip_ids(project_dir: Path) -> list[str]:
    ids = []
    for meta_path in sorted((project_dir / RAW_DIR).glob("clip_*.meta.json")):
        if read_json(meta_path).get("status") == "ok":
            ids.append(meta_path.name.removesuffix(".meta.json"))
    return ids


def select_clips(project_dir: Path, clip_ids: list[str] | None) -> list[str]:
    available = extracted_clip_ids(project_dir)
    if not available:
        raise ProjectError("aucun clip extrait : lancer d'abord `clipper extract`")
    unknown = sorted(set(clip_ids or []) - set(available))
    if unknown:
        raise ProjectError(f"clips non extraits ou inconnus : {', '.join(unknown)}")
    return clip_ids or available


def load_edit_plan(path: Path) -> tuple[EditPlan, dict[str, Any], str]:
    if not path.is_file():
        raise ResolveError([f"plan d'édition introuvable : {path.name} (skill /clip-edit)"])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        plan = EditPlan.model_validate(data)
    except json.JSONDecodeError as exc:
        raise ResolveError([f"{path.name} : JSON invalide ligne {exc.lineno} ({exc.msg})"]) from exc
    except ValidationError as exc:
        raise ResolveError([f"{path.name} : {'.'.join(str(p) for p in err['loc'])} : {err['msg']}"
                            for err in exc.errors()]) from exc
    return plan, data, canonical_hash(data)


def archive_edit(project_dir: Path, clip_id: str, data: dict[str, Any], digest: str) -> None:
    history = project_dir / EDIT_DIR / HISTORY_DIR
    history.mkdir(parents=True, exist_ok=True)
    if not any(history.glob(f"{clip_id}.edit.*.{digest[:HASH_CHARS]}.json")):
        write_json_atomic(history / f"{clip_id}.edit.{datetime.now():%Y%m%d-%H%M%S}.{digest[:HASH_CHARS]}.json", data)


def tracking_key(raw_meta: dict[str, Any], settings: Settings) -> dict[str, Any]:
    model = settings.hardware.paths.face_model
    return {"raw": raw_meta.get("key"), "tracking": settings.pipeline.edit.tracking.model_dump(),
            "model": model.name, "model_size": model.stat().st_size if model.is_file() else None}


def _clip_gaps(project_dir: Path, start: float, end: float) -> list[tuple[float, float]]:
    gaps = read_json(project_dir / "transcript" / "gaps.json")
    return [(round(max(g["start"], start) - start, 3), round(min(g["end"], end) - start, 3))
            for g in gaps if g["end"] > start and g["start"] < end]


def raw_meta(project_dir: Path, clip_id: str) -> dict[str, Any]:
    path = project_dir / RAW_DIR / f"{clip_id}.meta.json"
    if not path.is_file() or read_json(path).get("status") != "ok":
        raise ProjectError(f"{clip_id} n'est pas extrait (ou l'extraction a échoué) : `clipper extract`")
    return read_json(path)


def clip_context(project_dir: Path, clip_id: str, settings: Settings, toolchain: Toolchain) -> ClipContext:
    meta = raw_meta(project_dir, clip_id)
    media = probe_media(toolchain.ffprobe, raw_clip(project_dir, clip_id))
    tracking_path = analysis_file(project_dir, clip_id, ".tracking.json")
    samples = None
    if tracking_path.is_file():
        tracking = Tracking.model_validate(read_json(tracking_path))
        if tracking.key == tracking_key(meta, settings):
            samples = tracking.samples
    return ClipContext(clip_id=clip_id, source=raw_clip(project_dir, clip_id), width=media.width,
                       height=media.height, fps=media.fps, duration=media.duration_s,
                       words=read_json(project_dir / RAW_DIR / f"{clip_id}_words.json"),
                       gaps=_clip_gaps(project_dir, meta["start"], meta["end"]), samples=samples)


def load_approvals(project_dir: Path) -> dict[str, dict[str, str]]:
    path = project_dir / EDIT_DIR / APPROVALS_FILE
    return read_json(path) if path.is_file() else {}


def record_approval(project_dir: Path, clip_id: str, digest: str) -> None:
    approvals = {**load_approvals(project_dir), clip_id: {"render_hash": digest, "approved_at": now_iso()}}
    write_json_atomic(project_dir / EDIT_DIR / APPROVALS_FILE, approvals)


def is_approved(project_dir: Path, clip_id: str, digest: str) -> bool:
    return load_approvals(project_dir).get(clip_id, {}).get("render_hash") == digest
