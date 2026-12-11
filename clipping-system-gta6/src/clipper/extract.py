import json
import logging
import time
from collections.abc import Sequence
from pathlib import Path
from typing import Any, Literal, NamedTuple

from clipper.config import ExtractConfig, Settings
from clipper.env import Toolchain
from clipper.jsonio import read_json, write_json_atomic
from clipper.plan import PLAN_FILE, Clip, load_plan, plan_hash
from clipper.probe import media_unchanged
from clipper.proc import run
from clipper.project import MediaInfo, ProjectError, load_project, now_iso, save_project, with_stage

RAW_DIR = "clips_raw"
MAX_AV_GAP_S = 0.1
MIN_DURATION_TOLERANCE_S = 0.1

log = logging.getLogger(__name__)


class ExtractResult(NamedTuple):
    clip_id: str
    status: Literal["ok", "skipped", "failed"]
    path: Path
    problems: list[str]
    elapsed_s: float


def clip_words(words: Sequence[dict], start: float, end: float) -> list[dict]:
    return [{**word, "start": round(max(word["start"] - start, 0.0), 3),
             "end": round(min(word["end"], end) - start, 3)}
            for word in words if word["end"] > start and word["start"] < end]


def video_args(encoder: str, config: ExtractConfig) -> list[str]:
    if encoder == "h264_nvenc":
        return ["-c:v", "h264_nvenc", "-preset", config.nvenc.preset, "-rc", "vbr", "-cq", str(config.nvenc.cq),
                "-b:v", "0"]
    return ["-c:v", "libx264", "-preset", config.x264.preset, "-crf", str(config.x264.crf)]


def extract_command(ffmpeg: Path, source: Path, start: float, end: float, output: Path, encoder: str,
                    config: ExtractConfig) -> list[str]:
    return [str(ffmpeg), "-y", "-hide_banner", "-nostats", "-loglevel", "error",
            "-ss", f"{start:.3f}", "-i", str(source), "-t", f"{end - start:.3f}",
            "-map", "0:v:0", "-map", "0:a:0", *video_args(encoder, config), "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", config.audio_bitrate, "-ar", "48000", "-movflags", "+faststart", str(output)]


def verify_clip(ffprobe: Path, path: Path, expected_s: float, fps: float) -> list[str]:
    result = run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    if result.returncode != 0:
        return [f"fichier illisible : {result.stderr.strip()[-200:]}"]
    streams = json.loads(result.stdout).get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None or audio is None:
        return ["piste vidéo ou audio manquante"]
    video_s, audio_s = float(video.get("duration", 0)), float(audio.get("duration", 0))
    problems = []
    tolerance = max(MIN_DURATION_TOLERANCE_S, 2 / fps if fps else 0)
    if abs(video_s - expected_s) > tolerance:
        problems.append(f"durée {video_s:.2f} s au lieu de {expected_s:.2f} s")
    if abs(video_s - audio_s) > MAX_AV_GAP_S:
        problems.append(f"écart audio/vidéo de {abs(video_s - audio_s):.2f} s")
    return problems


def _extraction_key(clip: Clip, media: MediaInfo, encoder: str, config: ExtractConfig) -> dict[str, Any]:
    return {"start": clip.snapped.start, "end": clip.snapped.end, "source_size": media.size_bytes,
            "source_modified_ns": media.modified_ns, "encoder": encoder, "config": config.model_dump()}


def _extract_one(raw_dir: Path, clip: Clip, media: MediaInfo, words: Sequence[dict], settings: Settings,
                 toolchain: Toolchain, force: bool) -> ExtractResult:
    output, meta_path = raw_dir / f"{clip.id}_source.mp4", raw_dir / f"{clip.id}.meta.json"
    encoder, config = settings.hardware.encode.video_encoder, settings.pipeline.extract
    key = _extraction_key(clip, media, encoder, config)
    if not force and output.is_file() and meta_path.is_file():
        previous = read_json(meta_path)
        if previous.get("key") == key and previous.get("status") == "ok":
            return ExtractResult(clip.id, "skipped", output, [], 0.0)

    start, end = clip.snapped.start, clip.snapped.end
    command = extract_command(toolchain.ffmpeg, Path(media.path), start, end, output, encoder, config)
    started = time.perf_counter()
    result = run(command)
    problems = ([f"ffmpeg : {result.stderr.strip()[-300:]}"] if result.returncode != 0
                else verify_clip(toolchain.ffprobe, output, end - start, media.fps))
    elapsed = round(time.perf_counter() - started, 1)
    status = "failed" if problems else "ok"
    write_json_atomic(raw_dir / f"{clip.id}_words.json", clip_words(words, start, end))
    write_json_atomic(meta_path, {"key": key, "clip_id": clip.id, "status": status, "problems": problems,
                                  "source": media.path, "start": start, "end": end,
                                  "duration": round(end - start, 3), "created_at": now_iso(),
                                  "elapsed_s": elapsed, "command": command})
    return ExtractResult(clip.id, status, output, problems, elapsed)


def _select_clips(clips: Sequence[Clip], clip_ids: set[str] | None) -> list[Clip]:
    if clip_ids is not None:
        unknown = sorted(clip_ids - {c.id for c in clips})
        not_approved = sorted(c.id for c in clips if c.id in clip_ids and c.status != "approved")
        if unknown or not_approved:
            raise ProjectError(f"clips inconnus : {unknown or '-'} ; non approuvés : {not_approved or '-'}")
    selected = [c for c in clips if c.status == "approved" and (clip_ids is None or c.id in clip_ids)]
    if not selected:
        raise ProjectError("aucun clip approuvé : utiliser `clipper plan approve`")
    return selected


def extract_project(project_dir: Path, settings: Settings, toolchain: Toolchain,
                    clip_ids: set[str] | None = None, force: bool = False) -> list[ExtractResult]:
    project = load_project(project_dir)
    plan = load_plan(project_dir / "clip-plan" / PLAN_FILE)
    validated = project.stages.get("plan_validated")
    if validated is None or validated.details.get("plan_hash") != plan_hash(plan):
        raise ProjectError("plan modifié depuis la dernière validation : lancer `clipper plan validate`")
    if not media_unchanged(project.media):
        raise ProjectError("la vidéo source a changé depuis l'acquisition : relancer `clipper acquire`")
    words = read_json(project_dir / "transcript" / "words.json")
    raw_dir = project_dir / RAW_DIR
    results = []
    for clip in _select_clips(plan.clips, clip_ids):
        result = _extract_one(raw_dir, clip, project.media, words, settings, toolchain, force)
        log.info("%s : %s%s", clip.id, result.status, f" ({'; '.join(result.problems)})" if result.problems else "")
        results.append(result)
    previous = project.stages.get("extracted")
    clips_status = {**(previous.details.get("clips", {}) if previous else {}),
                    **{r.clip_id: ("ok" if r.status == "skipped" else r.status) for r in results}}
    save_project(project_dir, with_stage(project, "extracted", {"clips": clips_status,
                                                                "plan_hash": validated.details["plan_hash"]}))
    return results
