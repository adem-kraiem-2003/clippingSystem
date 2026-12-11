"""Entrée du module : `analyze_moments(project_dir, config, toolchain, assessor) -> MomentSet`.

Lit la vidéo source, le son du projet et, s'il existe, `layout/source_layout.json` (pour masquer la facecam).
N'importe aucun agent (humour, chat, réaction) : la fusion lit `gta/moments/moments.json`, pas ce module.
Cache : mesures de l'étage 1 par empreinte de la source et réglages ; évaluations par empreinte, fenêtre, règles,
évaluateur et version des consignes. Une seconde exécution ne décode rien et ne réévalue rien.
"""
import hashlib
import json
import logging
from collections.abc import Sequence
from pathlib import Path

import cv2
import numpy as np

from clipper.env import Toolchain
from clipper.gta_config import MomentsConfig
from clipper.gta_moment_intelligence import measures
from clipper.gta_moment_intelligence.assessor import (
    REQUEST_FILE,
    Dossier,
    VisualAssessor,
    request_document,
    validate,
)
from clipper.gta_moment_intelligence.contracts import CandidateWindow, MomentSet, RejectedAssessment, VisualAssessment
from clipper.gta_moment_intelligence.measures import FrameSignals
from clipper.gta_moment_intelligence.ranking import build_moments
from clipper.gta_moment_intelligence.windows import detect_windows, shortlist
from clipper.jsonio import read_json, write_json_atomic
from clipper.proc import run_checked
from clipper.project import load_project, save_project, with_stage
from clipper.transcribe import AUDIO_FILE

RULES_VERSION = "gtam-rules-v1"
MOMENTS_DIR = Path("gta") / "moments"
MOMENTS_FILE = "moments.json"
LAYOUT_FILE = Path("layout") / "source_layout.json"
BLOCK = 1 << 20

log = logging.getLogger(__name__)


def source_fingerprint(video: Path, duration: float) -> str:
    """Taille, durée et trois blocs de 1 Mo (début, milieu, fin) : pas de hachage du fichier entier."""
    size = video.stat().st_size
    digest = hashlib.sha256(f"{size}|{duration:.3f}".encode())
    with video.open("rb") as handle:
        for offset in sorted({0, max(0, size // 2 - BLOCK // 2), max(0, size - BLOCK)}):
            handle.seek(offset)
            digest.update(handle.read(BLOCK))
    return digest.hexdigest()[:24]


def _digest(payload: object) -> str:
    return hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode("utf-8")).hexdigest()[:12]


def masked_regions(project_dir: Path) -> list[tuple[float, float, float, float]]:
    path = project_dir / LAYOUT_FILE
    if not path.is_file():
        return []
    layout = read_json(path)
    regions = [layout["facecam"]["region"]] if layout.get("facecam") else []
    return [tuple(r) for r in regions + layout.get("extra_masks", [])]


def load_signals(project_dir: Path, config: MomentsConfig, toolchain: Toolchain, fingerprint: str
                 ) -> tuple[FrameSignals, str]:
    project = load_project(project_dir)
    masked = masked_regions(project_dir)
    wav = project_dir / "transcript" / AUDIO_FILE
    gaps_path = project_dir / "transcript" / "gaps.json"
    audio_key = [wav.stat().st_size, wav.stat().st_mtime_ns] if wav.is_file() else None
    settings = {"fps": config.sample_fps, "width": config.width, "hwaccel": config.hwaccel, "masked": masked,
                "audio": audio_key, "gaps": gaps_path.stat().st_mtime_ns if gaps_path.is_file() else None,
                "rules": RULES_VERSION}
    key = _digest(settings)
    path = project_dir / MOMENTS_DIR / f"signals_{fingerprint[:12]}_{key}.npz"
    if path.is_file():
        return FrameSignals.load(path), key
    # La parole se déduit des silences mesurés (gaps.json), sans lire le texte de la transcription.
    span = (0.0, project.media.duration_s) if gaps_path.is_file() else None
    log.info("Mesures de l'étage 1 (%s, %g i/s, %d px)…", Path(project.media.path).name, config.sample_fps,
             config.width)
    signals = measures.measure_source(toolchain.ffmpeg, Path(project.media.path),
                                      (project.media.width, project.media.height), config.sample_fps, config.width,
                                      config.hwaccel, masked, wav if wav.is_file() else None,
                                      read_json(gaps_path) if gaps_path.is_file() else None, span)
    signals.save(path)
    return signals, key


def _extract_frame(toolchain: Toolchain, video: Path, t: float, width: int, out: Path) -> None:
    run_checked([toolchain.ffmpeg, "-y", "-hide_banner", "-v", "error", "-ss", f"{t:.3f}", "-i", video,
                 "-frames:v", "1", "-vf", f"scale={width}:-2", "-q:v", "3", out])


def _sheet(directory: Path, frames: Sequence[tuple[str, float]], columns: int = 4) -> str | None:
    images = []
    for name, t in frames:
        image = cv2.imread(str(directory / name))
        if image is None:
            return None
        cv2.putText(image, f"{name} {t:.2f}s", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.putText(image, f"{name} {t:.2f}s", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        images.append(image)
    height, width = images[0].shape[:2]
    blank = np.zeros((height, width, 3), np.uint8)
    rows = [images[i:i + columns] + [blank] * (columns - len(images[i:i + columns]))
            for i in range(0, len(images), columns)]
    cv2.imwrite(str(directory / "sheet.jpg"), np.vstack([np.hstack(row) for row in rows]))
    return "sheet.jpg"


def prepare_dossier(project_dir: Path, toolchain: Toolchain, video: Path, window: CandidateWindow,
                    config: MomentsConfig, duration: float) -> Dossier:
    directory = project_dir / MOMENTS_DIR / "dossiers" / window.window_id
    request = directory / REQUEST_FILE
    if request.is_file():
        document = read_json(request)
        if document["window"] == window.model_dump(mode="json"):
            return Dossier(window, directory, tuple((f["frame"], f["t"]) for f in document["frames"]),
                           document["sheet"])
    directory.mkdir(parents=True, exist_ok=True)
    first = max(0.0, window.peak - config.dossier_before_s)
    last = min(duration - 0.05, window.peak + config.dossier_after_s)
    times = np.linspace(first, max(first, last), config.frames_per_dossier)
    frames = []
    for index, t in enumerate(times, start=1):
        name = f"frame_{index:02d}.jpg"
        _extract_frame(toolchain, video, float(t), config.dossier_width, directory / name)
        frames.append((name, round(float(t), 3)))
    dossier = Dossier(window, directory, tuple(frames), _sheet(directory, frames))
    write_json_atomic(request, request_document(dossier))
    return dossier


def _judge(dossier: Dossier, assessor: VisualAssessor, duration: float
           ) -> tuple[VisualAssessment | None, list[str] | None]:
    """(évaluation valide, None) ; (None, None) en attente ; (None, erreurs) refusée après une correction."""
    raw = assessor.assess(dossier, ())
    if raw is None:
        return None, None
    assessment, errors = validate(raw, dossier, duration)
    if not errors:
        return assessment, None
    log.warning("%s : évaluation refusée (%s)", dossier.window.window_id, "; ".join(errors))
    retry = assessor.assess(dossier, errors)
    if retry is None:
        return None, None
    assessment, errors = validate(retry, dossier, duration)
    return (assessment, None) if not errors else (None, errors)


def analyze_moments(project_dir: Path, config: MomentsConfig, toolchain: Toolchain, assessor: VisualAssessor
                    ) -> MomentSet:
    project = load_project(project_dir)
    video, duration = Path(project.media.path), project.media.duration_s
    fingerprint = source_fingerprint(video, duration)
    signals, signals_key = load_signals(project_dir, config, toolchain, fingerprint)
    windows, _ = detect_windows(signals, config)
    chosen = shortlist(windows, duration, config.shortlist_per_hour)
    cache_dir = project_dir / MOMENTS_DIR / "cache"
    judged, pending, rejected = [], [], []
    for window in chosen:
        key = _digest({"source": fingerprint, "signals": signals_key, "start": round(window.start, 1),
                       "end": round(window.end, 1), "rules": RULES_VERSION, "assessor": assessor.name,
                       "prompt": assessor.prompt_version})
        cached = cache_dir / f"{key}.json"
        if cached.is_file():
            judged.append((window, VisualAssessment.model_validate(read_json(cached)), assessor.name))
            continue
        dossier = prepare_dossier(project_dir, toolchain, video, window, config, duration)
        assessment, errors = _judge(dossier, assessor, duration)
        if assessment is not None:
            cache_dir.mkdir(parents=True, exist_ok=True)
            write_json_atomic(cached, assessment.model_dump(mode="json"))
            judged.append((window, assessment, assessor.name))
        else:
            judged.append((window, None, "none"))
            if errors:
                rejected.append(RejectedAssessment(window_id=window.window_id, errors=tuple(errors)))
            else:
                pending.append(window.window_id)
    moments = build_moments(judged, windows, config, duration)
    result = MomentSet(source_fingerprint=fingerprint, duration_s=duration, rules_version=RULES_VERSION,
                       assessor=assessor.name, windows_detected=len(windows),
                       shortlisted=tuple(w.window_id for w in chosen), pending=tuple(pending),
                       rejected=tuple(rejected), moments=tuple(moments))
    out_dir = project_dir / MOMENTS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    write_json_atomic(out_dir / MOMENTS_FILE, result.model_dump(mode="json"))
    write_json_atomic(out_dir / "windows.json", [w.model_dump(mode="json") for w in windows])
    save_project(project_dir, with_stage(project, "gta_moments", {
        "windows": len(windows), "shortlisted": len(chosen), "moments": len(moments), "pending": len(pending),
        "rejected": len(rejected), "assessor": assessor.name}))
    return result
