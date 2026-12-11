import json
from collections.abc import Sequence
from itertools import groupby
from pathlib import Path

import numpy as np

from clipper.audio_mix import decode_audio
from clipper.config import Settings
from clipper.edit_store import analysis_file, clip_context, raw_clip, raw_meta, tracking_key
from clipper.env import Toolchain
from clipper.frames import make_contact_sheet
from clipper.jsonio import read_json
from clipper.plan import PLAN_FILE
from clipper.resolve import ClipContext
from clipper.shots import CLOSE_UP, WIDE, ShotSpan, reframe_suggestion, scene_cuts, shot_spans
from clipper.timeline import silence_between
from clipper.tracking import Tracking, load_or_track

WINDOW_S = 5.0
PAUSE_LISTED_S = 0.4
ENERGY_RATE = 16000
SHEET_FRAMES, SHEET_COLUMNS, SHEET_WIDTH = 9, 3, 360


def _plan_entry(project_dir: Path, clip_id: str) -> dict:
    path = project_dir / "clip-plan" / PLAN_FILE
    clips = read_json(path)["clips"] if path.is_file() else []
    return next((c for c in clips if c["id"] == clip_id), {})


def _windows(duration: float) -> list[tuple[float, float]]:
    edges = np.arange(0, duration, WINDOW_S).tolist()
    return [(start, min(start + WINDOW_S, duration)) for start in edges]


def _energy_db(samples: np.ndarray, start: float, end: float) -> float:
    piece = samples[int(start * ENERGY_RATE):int(end * ENERGY_RATE)]
    return float(10 * np.log10(np.mean(piece ** 2) + 1e-12)) if len(piece) else -120.0


def _face_line(samples: Sequence, start: float, end: float) -> str:
    inside = [s for s in samples if start <= s.t < end]
    faces = [max(s.faces, key=lambda f: f[2] * f[3]) for s in inside if s.faces]
    if not faces:
        return "–"
    return f"{np.median([f[0] + f[2] / 2 for f in faces]):.2f}"


def _image_section(tracking: Tracking, duration: float) -> list[str]:
    samples = tracking.samples
    count = len(samples) or 1
    with_face = sum(bool(s.faces) for s in samples)
    several = sum(len(s.faces) > 1 for s in samples)
    widths = [max(f[2] for f in s.faces) for s in samples if s.faces]
    changes = [f"{s.t:.1f} s" for s in samples if s.shot_change]
    positions = " · ".join(f"{a:.0f}-{b:.0f} s {_face_line(samples, a, b)}" for a, b in _windows(duration))
    return ["## Image", "",
            f"Visage détecté sur {with_face / count:.0%} des échantillons ({tracking.sample_fps:g} par seconde) ; "
            f"deux visages ou plus sur {several / count:.0%}.",
            f"Taille médiane du visage : {np.median(widths):.0%} de la largeur de l'image." if widths
            else "Aucun visage : préférer fit_blur ou center.",
            f"Position horizontale du visage (0 = gauche, 1 = droite ; – = aucun) : {positions}",
            f"Changements de plan détectés : {', '.join(changes[:25]) if changes else 'aucun'}", ""]


def _shots_section(spans: Sequence[ShotSpan], fps: float) -> list[str]:
    labels = {CLOSE_UP: "gros plan (suivi du visage)", WIDE: "plan large (image entière sur fond flou)"}
    suggestion = json.dumps(reframe_suggestion(spans, fps), indent=2, ensure_ascii=False)
    return ["## Plans de caméra", "",
            "Changements de plan mesurés à l'image près ; ancres `t=` calées pour que le cadrage change sur la "
            "première image du nouveau plan :",
            *[f"- {span.start:.2f}-{span.end:.2f} s : {labels[span.layout]}" for span in spans], "",
            "Cadrage proposé pour `reframe` (le suivi du visage se trompe de personne sur un plan large) :", "",
            "```json", f'"reframe": {suggestion}', "```", ""]


def _voice_section(context: ClipContext, samples: np.ndarray) -> list[str]:
    words, duration = context.words, context.duration
    rate = len(words) / duration if duration else 0.0
    lines = ["## Voix", "", f"{len(words)} mots, {rate:.1f} mots/s en moyenne. Par tranche de 5 s :"]
    for start, end in _windows(duration):
        count = sum(start <= w["start"] < end for w in words)
        lines.append(f"- {start:.0f}-{end:.0f} s : {count / (end - start):.1f} mots/s, énergie "
                     f"{_energy_db(samples, start, end):.0f} dB")
    lines += ["", f"Silences mesurés de plus de {PAUSE_LISTED_S} s entre deux mots (id à mettre dans "
              "pauses.keep_after pour garder un silence qui porte l'émotion) :"]
    pauses = [(previous, silence) for previous, following in zip(words, words[1:])
              if (silence := silence_between(previous, following, context.gaps))
              and silence[1] - silence[0] >= PAUSE_LISTED_S]
    lines += [f"- après {p['id']} « {p['word']} » : {b - a:.2f} s ({a:.2f}-{b:.2f})" for p, (a, b) in pauses] or [
        "- aucun"]
    return [*lines, ""]


def _transcript_section(words: Sequence[dict]) -> list[str]:
    lines = ["## Transcription (temps dans le clip brut)", ""]
    for _, group in groupby(words, key=lambda w: w.get("segment")):
        chunk = list(group)
        lines.append(f"[{chunk[0]['start']:.2f}-{chunk[-1]['end']:.2f}] {chunk[0]['id']}…{chunk[-1]['id']} : "
                     + " ".join(w["word"] for w in chunk))
    lines += ["", "## Mots (pour les ancres)", ""]
    lines += [f"{w['id']} {w['start']:6.2f} {w['end']:6.2f} {w['word']}" for w in words]
    return lines


def _header(clip_id: str, entry: dict, context: ClipContext, sheet: Path, project_dir: Path) -> list[str]:
    evidence = entry.get("evidence") or {}
    heat, replay = evidence.get("heat_max"), evidence.get("replay_max")
    signals = (f"chaleur {heat:.2f}" + (f", revisionnage {replay:.2f}" if replay is not None else "")
               if heat is not None else "pas de signaux d'audience")
    return [f"# {clip_id} : {entry.get('title', '')}", "",
            f"Clip brut : clips_raw/{clip_id}_source.mp4 · {context.duration:.1f} s · {context.width}x{context.height} "
            f"{context.fps:g} i/s",
            f"Plan : accroche « {entry.get('hook', '')} » · texte prévu « {entry.get('text_overlay', '')} »",
            f"Pourquoi ce clip : {entry.get('reason', '')}",
            f"Contexte nécessaire : {entry.get('context_needed', '')}",
            f"Signaux d'audience : {signals} (0 = rien, 1 = le moment le plus fort du live)",
            f"Planche d'images à regarder : {sheet.relative_to(project_dir).as_posix()}", ""]


def prepare_clip(project_dir: Path, clip_id: str, settings: Settings, toolchain: Toolchain,
                 force: bool = False) -> Path:
    meta = raw_meta(project_dir, clip_id)
    context = clip_context(project_dir, clip_id, settings, toolchain)
    tracking = load_or_track(analysis_file(project_dir, clip_id, ".tracking.json"), toolchain.ffmpeg,
                             raw_clip(project_dir, clip_id), context.width, context.height,
                             settings.pipeline.edit.tracking, settings.hardware.paths.face_model,
                             tracking_key(meta, settings), force)
    sheet = analysis_file(project_dir, clip_id, "_frames.jpg")
    if force or not sheet.is_file():
        make_contact_sheet(toolchain, raw_clip(project_dir, clip_id), 0.0, context.duration, sheet, SHEET_FRAMES,
                           SHEET_COLUMNS, SHEET_WIDTH)
    mono = decode_audio(toolchain.ffmpeg, raw_clip(project_dir, clip_id), ENERGY_RATE).mean(axis=1)
    shots = settings.pipeline.edit.shots
    cuts = scene_cuts(toolchain.ffmpeg, raw_clip(project_dir, clip_id), shots.scene_threshold)
    spans = shot_spans(tracking.samples, context.duration, cuts, shots)
    lines = [*_header(clip_id, _plan_entry(project_dir, clip_id), context, sheet, project_dir),
             *_image_section(tracking, context.duration), *_shots_section(spans, context.fps),
             *_voice_section(context, mono), *_transcript_section(context.words)]
    path = analysis_file(project_dir, clip_id, ".md")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path
