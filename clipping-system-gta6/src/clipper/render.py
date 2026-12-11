import logging
import re
import subprocess
import time
from pathlib import Path
from typing import Literal, NamedTuple

import cv2
import numpy as np

from clipper.ass import build_ass
from clipper.assets import Library
from clipper.audio_mix import (
    SILENT_DB,
    active_level_db,
    apply_ending,
    assemble_voice,
    decode_audio,
    loudnorm_filter,
    masking_report,
    measure_loudness,
    protect_voice,
    music_bed,
    place_sfx,
    raw_input_args,
    voice_filters,
    write_raw,
)
from clipper.camera import SubjectPath, subject_path
from clipper.campaign_check import campaign_context
from clipper.compositor import Composer, compose_frames, encoder_command, frame_plan
from clipper.config import NvencSettings, Settings, X264Settings
from clipper.edit_store import (
    EDIT_DIR,
    QC_DIR,
    archive_edit,
    clip_context,
    edit_file,
    is_approved,
    load_edit_plan,
    output_file,
    raw_clip,
    render_hash,
)
from clipper.edit_summary import captions_text
from clipper.edit_timeline import clip_timeline, timeline_markdown
from clipper.env import Toolchain
from clipper.frames import filter_path
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import ProjectError, now_iso
from clipper.qc import (
    face_check,
    format_checks,
    probe_streams,
    signal_checks,
    sync_check,
    text_checks,
    watermark_checks,
    worst,
)
from clipper.chat_feed import render_chat_feed
from clipper.gta_render import extend_render, profile_settings
from clipper.motion_assets import render_motion_assets
from clipper.motion_qc import motion_report_checks
from clipper.render_models import RenderPlan
from clipper.resolve import ClipContext, resolve_edit
from clipper.sheets import compare_sheet, key_moments, moments_sheet
from clipper.styles import styles_hash
from clipper.timeline import frame_count
from clipper.tracking import FaceDetector
from clipper.transcribe import extract_audio, run_whisper
from clipper.watermark import overlay_graph, overlay_input

RENDER_VERSION = 5
Mode = Literal["preview", "final"]
WORK_DIR = "work"
COLOR_TAIL = "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
WATERMARK_INPUT = 2
MIX_REPORT = ".mix.json"
MASKING_CAP_DB = -6.0
VOICE_GUARD_DB = MASKING_CAP_DB

log = logging.getLogger(__name__)


class RenderResult(NamedTuple):
    clip_id: str
    status: Literal["ok", "skipped", "failed"]
    path: Path
    problems: list[str]
    elapsed_s: float


def validate_clip(project_dir: Path, clip_id: str, settings: Settings, toolchain: Toolchain, library: Library
                  ) -> tuple[RenderPlan, list[str], ClipContext]:
    settings = profile_settings(project_dir, settings)  # GTA plein cadre : sans barres noires ; podcast : inchangé
    plan, data, digest = load_edit_plan(edit_file(project_dir, clip_id))
    context = clip_context(project_dir, clip_id, settings, toolchain)
    render, warnings = resolve_edit(plan, context, settings, library, digest, styles_hash(settings.styles_path),
                                    campaign_context(project_dir, settings))
    render = extend_render(render, plan, project_dir, clip_id, settings, context)  # podcast : inchangé
    archive_edit(project_dir, clip_id, data, digest)
    edit_dir = project_dir / EDIT_DIR
    write_json_atomic(edit_dir / f"{clip_id}.render.json", render.model_dump(mode="json"))
    (edit_dir / f"{clip_id}.ass").write_text(
        build_ass(render.captions, render.overlays, render.cards, render.progress_bar, render.timeline.duration,
                  render.colors, settings.styles), encoding="utf-8")
    (edit_dir / f"{clip_id}.captions.txt").write_text(captions_text(render.captions), encoding="utf-8")
    timeline = clip_timeline(render)
    write_json_atomic(edit_dir / f"{clip_id}.timeline.json", timeline.model_dump(mode="json"))
    (edit_dir / f"{clip_id}.timeline.md").write_text(timeline_markdown(timeline), encoding="utf-8")
    return render, warnings, context


def _codec_args(encoder: str, nvenc: NvencSettings, x264: X264Settings) -> list[str]:
    if encoder == "h264_nvenc":
        return ["-c:v", "h264_nvenc", "-preset", nvenc.preset, "-rc", "vbr", "-cq", str(nvenc.cq), "-b:v", "0"]
    return ["-c:v", "libx264", "-preset", x264.preset, "-crf", str(x264.crf)]


def _mode_settings(mode: Mode, settings: Settings) -> tuple[int, int, list[str], str, int]:
    render, encode = settings.pipeline.edit.render, settings.hardware.encode
    if mode == "preview":
        size, preview = render.preview, render.preview_encode
        codec = _codec_args(encode.video_encoder, preview.nvenc, preview.x264)
        return size.width, size.height, codec, preview.audio_bitrate, cv2.INTER_LINEAR
    size = render.final
    return (size.width, size.height, _codec_args(encode.video_encoder, encode.nvenc, encode.x264),
            encode.audio_bitrate, cv2.INTER_CUBIC)


def _render_key(plan: RenderPlan, mode: Mode, settings: Settings) -> dict:
    width, height, codec, bitrate, _ = _mode_settings(mode, settings)
    return {"render": render_hash(plan), "mode": mode, "size": [width, height], "codec": codec,
            "audio_bitrate": bitrate, "version": RENDER_VERSION}


def _mix_audio(plan: RenderPlan, toolchain: Toolchain, sample_rate: int, work: Path) -> tuple[Path, str | None]:
    voice = decode_audio(toolchain.ffmpeg, Path(plan.source), sample_rate, voice_filters(plan.audio))
    assembled = assemble_voice(voice, plan.timeline.segments, sample_rate, plan.audio.join_fade_ms)
    total = round(frame_count(plan.timeline) * sample_rate / plan.timeline.fps)
    assembled = np.pad(assembled, ((0, max(total - len(assembled), 0)), (0, 0)))[:total]
    level = active_level_db(assembled, sample_rate=sample_rate)
    gta = getattr(plan, "gta", None)
    if gta is not None and gta.censored and gta.censor is not None:
        from clipper.censor import apply_censor

        assembled = apply_censor(assembled, gta.censored, sample_rate, gta.censor, level)  # avant effets et musique
    effects = place_sfx(total, plan.sfx, level, sample_rate,
                        lambda file: decode_audio(toolchain.ffmpeg, Path(file), sample_rate), plan.speech)
    effects = protect_voice(effects, assembled, plan.speech, sample_rate, VOICE_GUARD_DB, reference_db=level)
    write_json_atomic(work / f"{plan.clip_id}{MIX_REPORT}",
                      masking_report(assembled, effects, plan.speech, sample_rate, MASKING_CAP_DB,
                                     reference_db=level))
    mix = assembled + effects
    if plan.music is not None:
        track = decode_audio(toolchain.ffmpeg, Path(plan.music.asset.file), sample_rate)
        mix = mix + music_bed(track, plan.music, total, plan.speech, level, sample_rate, plan.music_dips)
    path = work / f"{plan.clip_id}_mix.f32"
    write_raw(path, apply_ending(mix, plan.ending, sample_rate))
    if not plan.audio.normalize or level <= SILENT_DB:
        return path, None
    measured = measure_loudness(toolchain.ffmpeg, path, sample_rate, plan.audio.target_lufs, plan.audio.true_peak_db)
    return path, f"{loudnorm_filter(measured, plan.audio.target_lufs, plan.audio.true_peak_db)},aresample={sample_rate}"


def subject_for(plan: RenderPlan, context: ClipContext, settings: Settings) -> SubjectPath | None:
    if context.samples is None:
        return None
    no_face = "hold" if plan.no_face == "fit_blur" else plan.no_face
    return subject_path(context.samples, round(context.duration * context.fps), context.fps,
                        settings.pipeline.edit.tracking, no_face)


def _video_args(plan: RenderPlan, ass_path: Path, settings: Settings, width: int, height: int
                ) -> tuple[list[str], list[str]]:
    text_filter = (f"ass=filename='{filter_path(ass_path)}':"
                   f"fontsdir='{filter_path(settings.styles.identity.fonts_dir)}'")
    if plan.watermark is None:
        return [], ["-map", "0:v:0", "-map", "1:a:0", "-vf", f"{text_filter},{COLOR_TAIL}"]
    graph = overlay_graph(text_filter, COLOR_TAIL, plan.watermark, width, height, WATERMARK_INPUT)
    return overlay_input(plan.watermark, plan.timeline.fps), ["-filter_complex", graph, "-map", "[video]",
                                                               "-map", "1:a:0"]


def _encode(plan: RenderPlan, context: ClipContext, mode: Mode, settings: Settings, toolchain: Toolchain,
            audio: tuple[Path, str | None], ass_path: Path, target: Path, log_path: Path) -> list[str]:
    width, height, codec, bitrate, interpolation = _mode_settings(mode, settings)
    sample_rate = settings.pipeline.edit.render.audio_sample_rate
    extra_inputs, video_args = _video_args(plan, ass_path, settings, width, height)
    command = encoder_command(toolchain.ffmpeg, width, height, plan.timeline.fps,
                              [*raw_input_args(audio[0], sample_rate), *extra_inputs], video_args, audio[1], codec,
                              bitrate, sample_rate, target)
    frames = frame_plan(plan, subject_for(plan, context, settings), settings.styles.zoom.max_factor)
    composer = Composer(plan, settings.styles, width, height, interpolation,
                        settings.pipeline.edit.tracking.headroom, toolchain.ffmpeg)
    with log_path.open("w", encoding="utf-8") as log_file:
        sink = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=log_file)
        try:
            written = compose_frames(plan, frames, composer, toolchain.ffmpeg, sink)
        finally:
            sink.stdin.close()
            code = sink.wait()
    errors = log_path.read_text(encoding="utf-8", errors="replace").strip()
    if code != 0:
        return [f"ffmpeg (code {code}) : {errors[-400:]}"]
    return [] if written == len(frames.segment) else [f"{written} images écrites sur {len(frames.segment)}"]


def _preview_sheets(plan: RenderPlan, output: Path, settings: Settings, toolchain: Toolchain) -> None:
    render = settings.pipeline.edit.render
    moments = key_moments(plan, render.sheet_frames)
    fps = plan.timeline.fps
    edited = [min(round(m * fps), frame_count(plan.timeline) - 1) for m in moments]
    frames = frame_plan(plan, None, settings.styles.zoom.max_factor)
    raw = [int(frames.source_frame[i]) for i in edited]
    moments_sheet(toolchain.ffmpeg, output, edited, output.with_name(output.stem + "_sheet.jpg"),
                  render.sheet_columns, render.sheet_width, toolchain.font_file)
    compare_sheet(toolchain.ffmpeg, Path(plan.source), raw, output, edited,
                  output.with_name(output.stem.replace("_preview", "") + "_compare.jpg"), toolchain.font_file)


def _spoken(text: str) -> str:
    return re.sub(r"[^a-z0-9']", "", text.lower())


def heard_words(video: Path, settings: Settings, toolchain: Toolchain, work: Path) -> list[tuple[str, float]]:
    wav = work / f"{video.stem}_16k.wav"
    extract_audio(toolchain.ffmpeg, video, wav)
    try:
        segments, _ = run_whisper(wav, settings.hardware.whisper)
    finally:
        wav.unlink(missing_ok=True)
    return [(_spoken(word.word), word.start) for segment in segments for word in segment.words]


def _gta_qc(project_dir: Path, clip_id: str, plan: RenderPlan, path: Path, toolchain: Toolchain, settings: Settings,
            width: int, height: int) -> list:
    """Contrôles GTA (profil GTA6_LIVESTREAM seulement) : voir gta_qc.py."""
    from clipper.gta_config import load_gta_config
    from clipper.gta_qc import gta_checks
    from clipper.plan_profiles import config_dir_of

    letterbox = settings.styles.identity.letterbox
    box = (0, height) if letterbox is None else letterbox.band(height)
    model = settings.hardware.paths.face_model
    detector = FaceDetector(model, settings.pipeline.edit.tracking.min_score) if model.is_file() else None
    return gta_checks(project_dir, clip_id, plan, path, toolchain.ffmpeg, (width, height), box,
                      load_gta_config(config_dir_of(settings)), config_dir_of(settings),
                      detector.detect if detector else None)


def run_qc(project_dir: Path, clip_id: str, mode: Mode, plan: RenderPlan, context: ClipContext, settings: Settings,
           toolchain: Toolchain, sync: bool) -> dict:
    settings = profile_settings(project_dir, settings)
    path = output_file(project_dir, clip_id, mode)
    width, height, *_ = _mode_settings(mode, settings)
    config = settings.pipeline.edit.qc
    work = project_dir / EDIT_DIR / WORK_DIR
    work.mkdir(parents=True, exist_ok=True)
    checks = format_checks(probe_streams(toolchain.ffprobe, path), width, height, plan.timeline.duration,
                           plan.timeline.fps, config)
    checks += signal_checks(toolchain.ffmpeg, path, plan, config)
    checks += text_checks(toolchain.ffmpeg, plan, settings, work)
    if plan.watermark is not None:
        checks += watermark_checks(toolchain.ffmpeg, path, plan, width, height, config)
    subject = subject_for(plan, context, settings)
    model = settings.hardware.paths.face_model
    detector = FaceDetector(model, settings.pipeline.edit.tracking.min_score) if subject and model.is_file() else None
    frames = frame_plan(plan, subject, settings.styles.zoom.max_factor)
    checks.append(face_check(toolchain.ffmpeg, path, plan, frames, subject, detector, config,
                             settings.styles.identity.letterbox))
    checks += motion_report_checks(plan, work / f"{clip_id}{MIX_REPORT}", toolchain.ffprobe,
                                   config.masking_max_over_s)
    if sync:
        shown = [(_spoken(w.text), w.start) for e in plan.captions.events for w in e.words]
        checks.append(sync_check(shown, heard_words(path, settings, toolchain, work), config))
    if plan.gta is not None:
        checks += _gta_qc(project_dir, clip_id, plan, path, toolchain, settings, width, height)
    report = {"clip_id": clip_id, "mode": mode, "file": str(path), "status": worst(checks),
              "checks": [c._asdict() for c in checks], "created_at": now_iso()}
    qc_dir = project_dir / QC_DIR
    qc_dir.mkdir(exist_ok=True)
    write_json_atomic(qc_dir / f"{clip_id}_{mode}.qc.json", report)
    return report


def render_clip(project_dir: Path, clip_id: str, mode: Mode, settings: Settings, toolchain: Toolchain,
                library: Library, force: bool = False, sync: bool | None = None) -> RenderResult:
    settings = profile_settings(project_dir, settings)
    plan, warnings, context = validate_clip(project_dir, clip_id, settings, toolchain, library)
    target, meta_path = output_file(project_dir, clip_id, mode), output_file(project_dir, clip_id, mode, ".meta.json")
    key = _render_key(plan, mode, settings)
    if mode == "final" and not is_approved(project_dir, clip_id, key["render"]):
        raise ProjectError(f"{clip_id} : plan d'édition non approuvé dans cette version "
                           "(regarder l'aperçu puis `clipper edit approve`)")
    if mode == "final" and plan.watermark is not None and plan.watermark.origin != "official":
        raise ProjectError(f"{clip_id} : rendu final refusé, le filigrane de la campagne {plan.campaign} est "
                           f"« {plan.watermark.origin} » (installer le fichier officiel : `clipper campaign "
                           f"watermark {plan.campaign} --file <png>`)")
    if not force and target.is_file() and meta_path.is_file():
        previous = read_json(meta_path)
        if previous.get("key") == key and previous.get("status") == "ok":
            return RenderResult(clip_id, "skipped", target, [], 0.0)
    target.parent.mkdir(parents=True, exist_ok=True)
    work = project_dir / EDIT_DIR / WORK_DIR
    work.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    rendered = render_motion_assets(plan.motions, settings.hardware.paths.hyperframes_bin,
                                    settings.styles.identity.fonts_dir, settings.styles.tones)
    if rendered:
        log.info("%s : %d vidéo(s) de motion rendue(s) en %.1f s", clip_id, len(rendered),
                 time.perf_counter() - started)
    if plan.gta is not None and plan.gta.chat is not None:
        from clipper.gta_config import load_gta_config
        from clipper.plan_profiles import config_dir_of

        font = load_gta_config(config_dir_of(settings)).render.chat_font_px
        if render_chat_feed(plan.gta.chat, settings.hardware.paths.hyperframes_bin, font, plan.timeline.duration):
            log.info("%s : fil de chat rendu (%d messages)", clip_id, len(plan.gta.chat.items))
    temporary = target.with_name(f"{target.stem}.tmp.mp4")
    audio = _mix_audio(plan, toolchain, settings.pipeline.edit.render.audio_sample_rate, work)
    problems = _encode(plan, context, mode, settings, toolchain, audio, project_dir / EDIT_DIR / f"{clip_id}.ass",
                       temporary, work / f"{clip_id}_{mode}.log")
    audio[0].unlink(missing_ok=True)
    qc_status = None
    if not problems:
        temporary.replace(target)
        if mode == "preview":
            _preview_sheets(plan, target, settings, toolchain)
        qc = run_qc(project_dir, clip_id, mode, plan, context, settings, toolchain,
                    sync if sync is not None else mode == "final")
        qc_status = qc["status"]
        problems = [f"QC {c['name']} : {c['detail']}" for c in qc["checks"] if c["status"] == "fail"]
    elapsed = round(time.perf_counter() - started, 1)
    status = "failed" if problems else "ok"
    write_json_atomic(meta_path, {"key": key, "clip_id": clip_id, "mode": mode, "status": status,
                                  "problems": problems, "warnings": warnings, "qc": qc_status,
                                  "duration": plan.timeline.duration, "raw": str(raw_clip(project_dir, clip_id)),
                                  "created_at": now_iso(), "elapsed_s": elapsed})
    log.info("%s %s : %s en %.1f s", clip_id, mode, status, elapsed)
    return RenderResult(clip_id, status, target, problems, elapsed)
