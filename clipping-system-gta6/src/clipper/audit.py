import difflib
import re
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from clipper.config import Settings
from clipper.edit_store import analysis_file, raw_clip
from clipper.env import Toolchain
from clipper.jsonio import read_json
from clipper.transcribe import extract_audio

SECOND_PASS_BEAM_SIZE = 5
AUDIT_SUFFIX = ".audit.md"


class Difference(NamedTuple):
    time: float
    word_id: str
    kind: str
    current: str
    second: str
    probability: float


def _plain(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def prompt_from(glossary: Sequence[str]) -> str | None:
    if not glossary:
        return None
    return f"A podcast conversation. Names and terms: {', '.join(glossary)}."


def compare_transcripts(current: Sequence[dict], second: Sequence[tuple[str, float]]) -> list[Difference]:
    first = [w for w in current if _plain(w["word"])]
    other = [(text.strip(), start) for text, start in second if _plain(text)]
    matcher = difflib.SequenceMatcher(a=[_plain(w["word"]) for w in first], b=[_plain(t) for t, _ in other],
                                      autojunk=False)
    differences = []
    for tag, a0, a1, b0, b1 in matcher.get_opcodes():
        if tag == "equal":
            continue
        anchor = first[min(a0, len(first) - 1)]
        differences.append(Difference(
            time=anchor["start"], word_id=anchor["id"], kind=tag,
            current=" ".join(w["word"].strip() for w in first[a0:a1]),
            second=" ".join(t for t, _ in other[b0:b1]),
            probability=min((w["probability"] for w in first[a0:a1]), default=1.0)))
    return differences


def format_differences(clip_id: str, differences: Sequence[Difference]) -> list[str]:
    if not differences:
        return [f"{clip_id} : les deux passes concordent"]
    lines = [f"{clip_id} : {len(differences)} différence(s) avec la seconde passe"]
    for d in differences:
        shown = {"replace": "remplacé par", "delete": "absent de la 2e passe, mot(s) :", "insert": "ajouté(s) par la 2e passe :"}
        lines.append(f"  {d.time:5.1f} s  {d.word_id}  « {d.current or '∅'} » (p={d.probability:.2f}) "
                     f"{shown[d.kind]} « {d.second or '∅'} »")
    return lines


def second_pass_words(model, wav: Path, language: str, prompt: str | None) -> list[tuple[str, float]]:
    segments, _ = model.transcribe(str(wav), language=language, word_timestamps=True, vad_filter=False,
                                   condition_on_previous_text=False, beam_size=SECOND_PASS_BEAM_SIZE,
                                   temperature=0.0, initial_prompt=prompt)
    return [(word.word, word.start) for segment in segments for word in segment.words]


def audit_clips(project_dir: Path, clip_ids: Sequence[str], settings: Settings, toolchain: Toolchain,
                glossary: Sequence[str]) -> dict[str, list[Difference]]:
    from faster_whisper import WhisperModel

    config = settings.hardware.whisper
    model = WhisperModel(config.model, device=config.device, compute_type=config.compute_type)
    prompt = prompt_from(glossary)
    results = {}
    for clip_id in clip_ids:
        wav = analysis_file(project_dir, clip_id, "_audit.wav")
        wav.parent.mkdir(parents=True, exist_ok=True)
        extract_audio(toolchain.ffmpeg, raw_clip(project_dir, clip_id), wav)
        try:
            second = second_pass_words(model, wav, config.language, prompt)
        finally:
            wav.unlink(missing_ok=True)
        current = read_json(project_dir / "clips_raw" / f"{clip_id}_words.json")
        results[clip_id] = compare_transcripts(current, second)
        analysis_file(project_dir, clip_id, AUDIT_SUFFIX).write_text(
            "\n".join(format_differences(clip_id, results[clip_id])) + "\n", encoding="utf-8")
    return results
