import json
import re
import subprocess
from collections.abc import Iterator, Sequence
from pathlib import Path
from typing import Literal, NamedTuple

import numpy as np

from clipper.ass import PLAY_HEIGHT, PLAY_WIDTH, build_ass
from clipper.camera import SubjectPath
from clipper.compositor import LAYOUT_CODES, FramePlan
from clipper.config import QcConfig, Settings
from clipper.frames import filter_path
from clipper.proc import run
from clipper.render_models import RenderPlan
from clipper.styles import Letterbox
from clipper.timeline import frame_count
from clipper.tracking import FaceDetector
from clipper.watermark import contrast_masks, displayed_size

Status = Literal["ok", "warn", "fail"]
TEXT_THRESHOLD = 40
TEXT_TOLERANCE_PX = 12
FACE_SAMPLE_WIDTH = 540
FACE_CENTER_RANGE = (0.2, 0.8)
MAX_LISTED_WORDS = 12
SEVERITY = {"ok": 0, "warn": 1, "fail": 2}


class Check(NamedTuple):
    name: str
    status: Status
    detail: str


def worst(checks: Sequence[Check]) -> Status:
    return max((c.status for c in checks), key=SEVERITY.__getitem__, default="ok")


def probe_streams(ffprobe: Path, path: Path) -> dict:
    result = run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", path])
    return json.loads(result.stdout) if result.returncode == 0 else {}


def format_checks(probe: dict, width: int, height: int, duration: float, fps: float, config: QcConfig) -> list[Check]:
    streams = probe.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if video is None or audio is None:
        return [Check("format", "fail", "piste vidéo ou audio absente")]
    expected = (width, height, "h264", "yuv420p", "aac")
    found = (video.get("width"), video.get("height"), video.get("codec_name"), video.get("pix_fmt"),
             audio.get("codec_name"))
    square = video.get("sample_aspect_ratio", "1:1") in ("1:1", "0:1", "N/A")
    checks = [Check("format", "ok" if found == expected and square else "fail",
                    f"{found[0]}x{found[1]} {found[2]} {found[3]} / {found[4]} {audio.get('sample_rate')} Hz "
                    f"(attendu {width}x{height} h264 yuv420p / aac), pixels carrés : {'oui' if square else 'non'}")]
    video_s, audio_s = float(video.get("duration", 0)), float(audio.get("duration", 0))
    tolerance = config.duration_tolerance_frames / fps
    duration_ok = abs(video_s - duration) <= tolerance and abs(video_s - audio_s) <= 0.1
    checks.append(Check("durée", "ok" if duration_ok else "fail",
                        f"vidéo {video_s:.2f} s, audio {audio_s:.2f} s, plan {duration:.2f} s"))
    return checks


def _intervals(pattern: str, text: str) -> list[tuple[float, float]]:
    return [(float(a), float(b)) for a, b in re.findall(pattern, text)]


def _outside(intervals: Sequence[tuple[float, float]], allowed: tuple[float, float] | None) -> list[tuple[float, float]]:
    if allowed is None:
        return list(intervals)
    return [(a, b) for a, b in intervals if not (a >= allowed[0] - 0.1 and b <= allowed[1] + 0.1)]


def _describe(intervals: Sequence[tuple[float, float]]) -> str:
    return ", ".join(f"{a:.1f}-{b:.1f} s" for a, b in intervals[:5])


def signal_checks(ffmpeg: Path, path: Path, plan: RenderPlan, config: QcConfig) -> list[Check]:
    command = [ffmpeg, "-hide_banner", "-nostats", "-i", path,
               "-vf", f"blackdetect=d={config.black_min_s}:pix_th=0.10,freezedetect=n=-60dB:d={config.freeze_min_s}",
               "-af", f"silencedetect=noise={config.silence_db}dB:d={config.silence_min_s},ebur128=peak=true",
               "-f", "null", "-"]
    result = run(command)
    log = result.stderr
    errors = [line for line in log.splitlines() if re.search(r"\berror\b", line, re.IGNORECASE)]
    checks = [Check("décodage", "ok" if result.returncode == 0 and not errors else "fail",
                    "aucune erreur" if not errors else errors[0][:200])]
    duration = plan.timeline.duration
    ending = (duration - plan.ending.duration_s, duration) if plan.ending.type != "cut" else None
    black = _outside(_intervals(r"black_start:([\d.]+) black_end:([\d.]+)", log), ending)
    checks.append(Check("images noires", "fail" if black else "ok", _describe(black) or "aucune"))
    freeze_starts = [float(v) for v in re.findall(r"freeze_start: ([\d.]+)", log)]
    freeze_ends = [float(v) for v in re.findall(r"freeze_end: ([\d.]+)", log)] + [duration] * len(freeze_starts)
    frozen = _outside(list(zip(freeze_starts, freeze_ends)), ending)
    checks.append(Check("images figées", "warn" if frozen else "ok",
                        (_describe(frozen) + " (plan fixe voulu ?)") if frozen else "aucune"))
    silence_ends = [(float(e), float(d)) for e, d in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)",
                                                                  log)]
    silences = _outside([(end - length, end) for end, length in silence_ends], ending)
    checks.append(Check("silences", "warn" if silences else "ok", _describe(silences) or "aucun silence involontaire"))
    checks.append(_loudness_check(log, plan, config))
    return checks


def _loudness_check(log: str, plan: RenderPlan, config: QcConfig) -> Check:
    integrated = re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", log)
    peak = re.findall(r"Peak:\s+(-?[\d.]+|-inf) dBFS", log)
    if not integrated or not peak:
        return Check("volume", "fail", "mesure EBU R128 impossible")
    loudness, true_peak = float(integrated[-1]), float(peak[-1])
    target_ok = not plan.audio.normalize or abs(loudness - plan.audio.target_lufs) <= config.loudness_tolerance_lu
    status = "ok" if target_ok and true_peak <= config.max_true_peak_db else "fail"
    return Check("volume", status, f"{loudness:.1f} LUFS (cible {plan.audio.target_lufs:g}), crête vraie "
                                   f"{true_peak:.1f} dBTP (max {config.max_true_peak_db:g})")


def _text_frames(ffmpeg: Path, plan: RenderPlan, settings: Settings, work: Path) -> Iterator[tuple[float, np.ndarray]]:
    config = settings.pipeline.edit.qc
    ass_path = work / f"{plan.clip_id}_qc.ass"
    ass_path.write_text(build_ass(plan.captions, plan.overlays, plan.cards, False, plan.timeline.duration,
                                  plan.colors, settings.styles), encoding="utf-8")
    graph = (f"ass=filename='{filter_path(ass_path)}':fontsdir='{filter_path(settings.styles.identity.fonts_dir)}',"
             f"fps={config.text_sample_fps:g},format=gray")
    command = [str(ffmpeg), "-hide_banner", "-v", "error", "-f", "lavfi", "-i",
               f"color=c=black:s={PLAY_WIDTH}x{PLAY_HEIGHT}:r=30:d={plan.timeline.duration:.3f}", "-vf", graph,
               "-f", "rawvideo", "pipe:1"]
    frame_bytes = PLAY_WIDTH * PLAY_HEIGHT
    try:
        with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
            index = 0
            while len(data := process.stdout.read(frame_bytes)) == frame_bytes:
                yield index / config.text_sample_fps, np.frombuffer(data, np.uint8).reshape(PLAY_HEIGHT, PLAY_WIDTH)
                index += 1
    finally:
        ass_path.unlink(missing_ok=True)


def _watermark_zone(plan: RenderPlan, clearance: int) -> tuple[int, int, int, int] | None:
    mark = plan.watermark
    if mark is None:
        return None
    return (max(round(mark.top * PLAY_HEIGHT) - clearance, 0), min(round(mark.bottom * PLAY_HEIGHT) + clearance,
                                                                    PLAY_HEIGHT),
            max(round(mark.left * PLAY_WIDTH) - clearance, 0), min(round(mark.right * PLAY_WIDTH) + clearance,
                                                                   PLAY_WIDTH))


def text_checks(ffmpeg: Path, plan: RenderPlan, settings: Settings, work: Path) -> list[Check]:
    config, zone = settings.pipeline.edit.qc, settings.styles.identity.safe_zone
    outside, lit_times, covering = [], [], []
    limits = (zone.top * PLAY_HEIGHT, (1 - zone.bottom) * PLAY_HEIGHT, max(zone.left, zone.right) * PLAY_WIDTH,
              (1 - max(zone.left, zone.right)) * PLAY_WIDTH)
    mark = _watermark_zone(plan, config.watermark_clearance_px)
    for moment, frame in _text_frames(ffmpeg, plan, settings, work):
        lit = frame > TEXT_THRESHOLD
        rows, cols = np.nonzero(lit)
        if not len(rows):
            continue
        lit_times.append(moment)
        box = (rows.min(), rows.max(), cols.min(), cols.max())
        if (box[0] < limits[0] - TEXT_TOLERANCE_PX or box[1] > limits[1] + TEXT_TOLERANCE_PX
                or box[2] < limits[2] - TEXT_TOLERANCE_PX or box[3] > limits[3] + TEXT_TOLERANCE_PX):
            outside.append(moment)
        if mark is not None and lit[mark[0]:mark[1], mark[2]:mark[3]].any():
            covering.append(moment)
    checks = [Check("textes dans la zone sûre", "fail" if outside else "ok",
                    f"hors zone à {', '.join(f'{t:.1f} s' for t in outside[:5])}" if outside
                    else "tous les textes dans la zone sûre")]
    if mark is not None:
        checks.append(Check("filigrane non recouvert", "fail" if covering else "ok",
                            f"du texte touche le filigrane à {', '.join(f'{t:.1f} s' for t in covering[:5])}"
                            if covering else "aucun texte sur ou contre le filigrane"))
    if plan.captions.enabled:
        events = plan.captions.events
        step = 1 / config.text_sample_fps
        sampled = [e for e in events if e.end - e.start >= 2 * step]
        seen = sum(any(e.start <= t < e.end for t in lit_times) for e in sampled)
        checks.append(Check("sous-titres visibles", "ok" if seen == len(sampled) else "fail",
                            f"{seen}/{len(sampled)} groupes vus à l'image ({len(events)} au total)"))
    return checks


def _contrast_ranges(times: Sequence[float], weak: Sequence[bool], step: float) -> str:
    ranges: list[list[float]] = []
    for moment, is_weak in zip(times, weak):
        if not is_weak:
            continue
        if ranges and moment - ranges[-1][1] <= step * 1.5:
            ranges[-1][1] = moment
        else:
            ranges.append([moment, moment])
    return ", ".join(f"{a:.1f}-{b:.1f} s" for a, b in ranges[:4])


def watermark_checks(ffmpeg: Path, path: Path, plan: RenderPlan, width: int, height: int, config: QcConfig
                     ) -> list[Check]:
    spec = plan.watermark
    masks = contrast_masks(spec, width, height)
    mark_w, mark_h = displayed_size(spec, width)
    region_w, region_h = mark_w + 2 * masks.pad, mark_h + 2 * masks.pad
    x0, y0 = round(spec.left * width) - masks.pad, round(spec.top * height) - masks.pad
    count, fps = frame_count(plan.timeline), plan.timeline.fps
    step = max(round(fps / config.watermark_sample_fps), 1)
    select = f"not(mod(n\\,{step}))+eq(n\\,{count - 1})"
    command = [str(ffmpeg), "-hide_banner", "-v", "error", "-i", str(path), "-an",
               "-vf", f"select='{select}',format=gray,crop={region_w}:{region_h}:{x0}:{y0}",
               "-fps_mode", "passthrough", "-f", "rawvideo", "pipe:1"]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        data = process.stdout.read()
    size = region_w * region_h
    if not data or len(data) % size:
        return [Check("filigrane présent", "fail", "images illisibles pour mesurer le filigrane")]
    frames = np.frombuffer(data, np.uint8).reshape(-1, region_h, region_w).astype(np.float32)
    contrasts = (masks.polarity * (frames[:, masks.core].mean(axis=1) - frames[:, masks.background].mean(axis=1))
                 ).tolist()
    times = [min(k * step, count - 1) / fps for k in range(len(contrasts))]
    times[-1] = (count - 1) / fps
    present = [c >= config.watermark_present_contrast for c in contrasts]
    legible = [c >= config.watermark_legible_contrast for c in contrasts]
    present_ratio, legible_ratio = sum(present) / len(present), sum(legible) / len(legible)
    ends_ok = present[0] and present[-1]
    missing = _contrast_ranges(times, [not p for p in present], step / fps)
    checks = [Check("filigrane présent", "ok" if present_ratio >= config.watermark_present_min and ends_ok else "fail",
                    f"détecté sur {present_ratio:.0%} des {len(present)} images contrôlées, première et dernière "
                    f"{'comprises' if ends_ok else 'NON comprises'}" + (f" ; absent vers {missing}" if missing else ""))]
    weak = _contrast_ranges(times, [not v for v in legible], step / fps)
    checks.append(Check("filigrane lisible", "ok" if legible_ratio >= config.watermark_legible_min else "warn",
                        f"contraste suffisant sur {legible_ratio:.0%} des images (médiane {np.median(contrasts):.0f}/255)"
                        + (f" ; fond trop proche vers {weak}" if weak else "")))
    return checks


def face_sample_filter(select: str, letterbox: Letterbox | None) -> tuple[str, int]:
    """Filtre ffmpeg des images contrôlées et hauteur envoyée au détecteur (la bande seule si le cadre a des barres)."""
    frame_height = round(FACE_SAMPLE_WIDTH * 16 / 9 / 2) * 2
    graph = f"select='{select}',scale={FACE_SAMPLE_WIDTH}:{frame_height}"
    if letterbox is None:
        return graph, frame_height
    top, band = letterbox.band(frame_height)
    return f"{graph},crop={FACE_SAMPLE_WIDTH}:{band}:0:{top}", band


def face_check(ffmpeg: Path, path: Path, plan: RenderPlan, frames: FramePlan, subject: SubjectPath | None,
               detector: FaceDetector | None, config: QcConfig, letterbox: Letterbox | None = None) -> Check:
    if subject is None or detector is None:
        return Check("visage cadré", "ok", "non applicable (pas de suivi du visage)")
    fps = plan.timeline.fps
    step = max(round(fps / config.face_sample_fps), 1)
    candidates = [k for k in range(0, len(frames.segment), step)
                  if frames.layout[k] == LAYOUT_CODES["track_face"] and frames.visual[k] < 0
                  and subject.present[min(int(frames.source_frame[k]), len(subject.present) - 1)]]
    if not candidates:
        return Check("visage cadré", "ok", "non applicable (aucun plan suivi avec visage)")
    select = "+".join(f"eq(n\\,{k})" for k in candidates)
    graph, height = face_sample_filter(select, letterbox)
    command = [str(ffmpeg), "-hide_banner", "-v", "error", "-i", str(path), "-an",
               "-vf", graph, "-fps_mode", "passthrough",
               "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"]
    good = 0
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as process:
        size = FACE_SAMPLE_WIDTH * height * 3
        while len(data := process.stdout.read(size)) == size:
            faces = detector.detect(np.frombuffer(data, np.uint8).reshape(height, FACE_SAMPLE_WIDTH, 3))
            good += any(FACE_CENTER_RANGE[0] <= f[0] + f[2] / 2 <= FACE_CENTER_RANGE[1] and f[0] >= 0
                        and f[0] + f[2] <= 1 for f in faces)
    ratio = good / len(candidates)
    return Check("visage cadré", "ok" if ratio >= config.face_centered_min else "warn",
                 f"visage entier et centré sur {ratio:.0%} des images contrôlées ({len(candidates)})")


def sync_check(caption_words: Sequence[tuple[str, float]], heard: Sequence[tuple[str, float]],
               config: QcConfig) -> Check:
    if not caption_words:
        return Check("synchro sous-titres", "ok", "pas de sous-titres")
    remaining = list(heard)
    offsets, unmatched = [], []
    for text, start in caption_words:
        match = min((h for h in remaining if h[0] == text and abs(h[1] - start) <= 1.0),
                    key=lambda h: abs(h[1] - start), default=None)
        if match is None:
            unmatched.append(f"{text} ({start:.1f} s)")
            continue
        offsets.append(match[1] - start)
        remaining.remove(match)
    matched = len(offsets) / len(caption_words)
    if not offsets:
        return Check("synchro sous-titres", "warn", "aucun mot des sous-titres retrouvé à l'oreille")
    median = float(np.median(np.abs(offsets)))
    status = "ok" if matched >= config.sync_min_matched and median <= config.sync_max_offset_s else "warn"
    return Check("synchro sous-titres", status, f"{matched:.0%} des mots retrouvés à l'oreille, écart médian "
                                                f"{median * 1000:.0f} ms"
                 + (f" ; non retrouvés : {', '.join(unmatched[:MAX_LISTED_WORDS])}" if unmatched else ""))
