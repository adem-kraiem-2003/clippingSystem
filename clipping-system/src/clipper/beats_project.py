"""Passages candidats d'un projet : lit les mots, l'énergie de la voix et les moments drôles des agents, écrit
edit/analysis/<clip>.beats.json et .beats.md avec les motions du catalogue qui conviennent à chaque passage."""
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from clipper.audio_mix import decode_audio
from clipper.beats import Beat, BeatsConfig, detect_beats, energy_peaks
from clipper.edit_store import raw_clip
from clipper.jsonio import read_json, write_json_atomic
from clipper.motion_catalog import Catalog

ANALYSIS_DIR = Path("edit") / "analysis"
CANDIDATE_MAP = Path("agents") / "candidate_map.json"
ENERGY_RATE = 16000
SILENT_DB = -120.0
SUGGESTIONS = 4


def word_levels(samples: np.ndarray, words: Sequence[dict], sample_rate: int) -> list[float]:
    """Niveau RMS (dB) de chaque mot, sur la voix mono du clip brut."""
    levels = []
    for word in words:
        piece = samples[round(word["start"] * sample_rate):max(round(word["end"] * sample_rate),
                                                               round(word["start"] * sample_rate) + 1)]
        power = float(np.mean(piece ** 2)) if len(piece) else 0.0
        levels.append(10 * np.log10(power) if power > 0 else SILENT_DB)
    return levels


def humor_spans(project_dir: Path, clip_start: float, clip_end: float) -> list[tuple[float, float]]:
    """Chutes drôles repérées par les agents (lecture seule de candidate_map.json), ramenées au temps du clip."""
    path = project_dir / CANDIDATE_MAP
    if not path.is_file():
        return []
    spans = []
    for event in read_json(path).get("humor_events") or []:
        structure = event.get("structure") or {}
        start = structure.get("payoff_start") or structure.get("setup_start")
        end = structure.get("reaction_end") or structure.get("payoff_end")
        if event.get("is_humorous") and start is not None and end is not None and end > clip_start and \
                start < clip_end:
            spans.append((max(start, clip_start) - clip_start, min(end, clip_end) - clip_start))
    return spans


def suggestions(beat: Beat, catalog: Catalog) -> list[str]:
    usable = [(motion.status not in ("available", "verified"), motion.family == "mask", motion_id)
              for motion_id, motion in catalog.motions.items() if beat.kind in motion.good_for]
    return [motion_id for *_, motion_id in sorted(usable)][:SUGGESTIONS]


def beats_markdown(clip_id: str, beats: Sequence[Beat], catalog: Catalog) -> str:
    lines = [f"# Passages candidats : {clip_id} ({len(beats)})", "",
             "Repérés par les règles de config/beats.yaml, temps du clip brut. Ils ne décident rien : choisir les",
             "motions qui servent le passage (catalogue : `clipper motion list`), en laisser beaucoup sans motion.", "",
             "| Début | Fin | Passage | Texte | Indice | Conf. | Motions possibles |", "|---|---|---|---|---|---|---|"]
    for beat in beats:
        text = beat.text if len(beat.text) <= 70 else beat.text[:67] + "…"
        lines.append(f"| {beat.start:.2f} | {beat.end:.2f} | {beat.kind} | {text.replace('|', '/')} | "
                     f"{beat.evidence.replace('|', '/')} | {beat.confidence:.1f} | "
                     f"{', '.join(suggestions(beat, catalog)) or '-'} |")
    return "\n".join(lines) + "\n"


def write_beats(project_dir: Path, clip_id: str, ffmpeg: Path, config: BeatsConfig, catalog: Catalog,
                tones) -> Path:
    words = read_json(project_dir / "clips_raw" / f"{clip_id}_words.json")
    meta = read_json(project_dir / "clips_raw" / f"{clip_id}.meta.json")
    voice = decode_audio(ffmpeg, raw_clip(project_dir, clip_id), ENERGY_RATE).mean(axis=1)
    energy = energy_peaks(word_levels(voice, words, ENERGY_RATE), words, config.energy_z)
    jokes = humor_spans(project_dir, float(meta.get("start", 0.0)), float(meta.get("end", 0.0)))
    beats = detect_beats(words, config, tones, jokes, energy)
    folder = project_dir / ANALYSIS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    write_json_atomic(folder / f"{clip_id}.beats.json", [
        {**beat._asdict(), "first": words[beat.first]["id"], "last": words[beat.last]["id"],
         "motions": suggestions(beat, catalog)} for beat in beats])
    path = folder / f"{clip_id}.beats.md"
    path.write_text(beats_markdown(clip_id, beats, catalog), encoding="utf-8")
    return path
