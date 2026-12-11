"""Étage 2 : jugement visuel, seulement sur les fenêtres présélectionnées.

Interface unique `VisualAssessor` :
- `ClaudeSkillAssessor` (MVP) : le module prépare un dossier par fenêtre (images, planche, demande) ; Claude, dans la
  skill `/gta-moments`, lit les images et écrit `assessment.json`. Aucun appel d'API ajouté.
- `FakeAssessor` : réponses scriptées pour les tests.
- (plus tard) un modèle vision-langage local, seulement avec l'accord de l'utilisateur pour le télécharger.

Python vérifie chaque réponse : catégorie connue, horodatages dans le dossier, chaque image citée existe à l'instant
exact, aucune affirmation sur le son ou la parole (l'évaluateur ne voit que des images).
"""
import hashlib
import json
import re
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, NamedTuple, Protocol

from pydantic import ValidationError

from clipper.gta_moment_intelligence.contracts import CATEGORIES, CandidateWindow, VisualAssessment
from clipper.jsonio import read_json, write_json_atomic

TIME_TOLERANCE_S = 1.0
FRAME_TOLERANCE_S = 0.01
AUDIO_CLAIM = re.compile(r"\b(hear\w*|sound\w*|audio|voice\w*|say|says|said|saying|scream\w*|shout\w*|yell\w*|"
                         r"music\w*|laugh\w*|talk\w*|speak\w*|spoke|entend\w*|voix|crie\w*|musique|rire\w*|dit)\b",
                         re.IGNORECASE)
REQUEST_FILE, ASSESSMENT_FILE, ERRORS_FILE = "request.json", "assessment.json", "errors.json"
INSTRUCTIONS = """Look only at the frames of this dossier. Describe what is visible in the game, nothing else.
- category: one of the listed categories, or "unclassified" when nothing interesting is visible (menu, loading,
  walking, talking head).
- visual_evidence: 1 to 12 entries; each cites a frame file name and its exact time from the request, with what is
  visible on that frame.
- Never describe sounds, music, voices or what anyone says: you only see images.
- Times (setup_start, event_start, peak_time, resolution_end) must be real times of this dossier, in seconds of the
  source video, in that order.
- gameplay_interest_score, visual_potential_score (readability in a 9:16 crop), confidence and the five factors are
  between 0 and 1. Never judge whether it should be published: the editor decides."""
PROMPT_VERSION = hashlib.sha256(INSTRUCTIONS.encode("utf-8")).hexdigest()[:12]


class Dossier(NamedTuple):
    window: CandidateWindow
    directory: Path
    frames: tuple[tuple[str, float], ...]
    sheet: str | None


class VisualAssessor(Protocol):
    name: str
    prompt_version: str

    def assess(self, dossier: Dossier, errors: Sequence[str]) -> Any: ...


class FakeAssessor:
    """Évaluateur scripté : `script(dossier, errors)` renvoie un dict, un VisualAssessment ou None (en attente)."""
    name = "fake"
    prompt_version = "fake-v1"

    def __init__(self, script: Callable[[Dossier, Sequence[str]], Any]) -> None:
        self.script = script
        self.calls: list[str] = []

    def assess(self, dossier: Dossier, errors: Sequence[str]) -> Any:
        self.calls.append(dossier.window.window_id)
        return self.script(dossier, errors)


class ClaudeSkillAssessor:
    """Lit `assessment.json` écrit par Claude (skill /gta-moments). Absent : la fenêtre reste en attente.

    Une réponse refusée est gardée sous `assessment.rejected.json` avec la liste des erreurs (`errors.json`) pour une
    seule correction ; une deuxième réponse refusée écarte la fenêtre.
    """
    name = "claude_skill"
    prompt_version = PROMPT_VERSION

    def assess(self, dossier: Dossier, errors: Sequence[str]) -> Any:
        path = dossier.directory / ASSESSMENT_FILE
        if not path.is_file():
            return None
        if not errors:
            return read_json(path)
        rejected = dossier.directory / "assessment.rejected.json"
        if rejected.is_file():
            return read_json(path)
        path.replace(rejected)
        write_json_atomic(dossier.directory / ERRORS_FILE, {"window_id": dossier.window.window_id, "errors": list(errors),
                                                           "consigne": "corriger et réécrire assessment.json"})
        return None


def _texts(assessment: VisualAssessment) -> list[str]:
    return [assessment.description, assessment.reason, assessment.before, assessment.after,
            *(e.observation for e in assessment.visual_evidence)]


def validate(raw: Any, dossier: Dossier, duration: float) -> tuple[VisualAssessment | None, list[str]]:
    if isinstance(raw, VisualAssessment):
        assessment = raw
    else:
        try:
            assessment = VisualAssessment.model_validate(raw if not isinstance(raw, str) else json.loads(raw))
        except (ValidationError, ValueError) as exc:
            details = exc.errors() if isinstance(exc, ValidationError) else [{"loc": (), "msg": str(exc)}]
            return None, [f"schéma : {'.'.join(str(p) for p in e['loc']) or 'racine'} : {e['msg']}" for e in details]
    problems = []
    frames = dict(dossier.frames)
    for evidence in assessment.visual_evidence:
        if evidence.frame not in frames:
            problems.append(f"image {evidence.frame} absente du dossier")
        elif abs(frames[evidence.frame] - evidence.t) > FRAME_TOLERANCE_S:
            problems.append(f"{evidence.frame} est à {frames[evidence.frame]:.3f} s, pas à {evidence.t:.3f} s")
        elif not (dossier.directory / evidence.frame).is_file():
            problems.append(f"fichier {evidence.frame} introuvable")
    times = [t for _, t in dossier.frames] + [dossier.window.start, dossier.window.end]
    low, high = max(0.0, min(times) - TIME_TOLERANCE_S), min(duration, max(times) + TIME_TOLERANCE_S)
    named = {"setup_start": assessment.setup_start, "event_start": assessment.event_start,
             "peak_time": assessment.peak_time, "resolution_end": assessment.resolution_end}
    problems += [f"{name} = {value:.2f} s hors du dossier ({low:.2f} à {high:.2f} s)" for name, value in named.items()
                 if not low <= value <= high]
    values = list(named.values())
    if any(a > b for a, b in zip(values, values[1:])):
        problems.append("ordre attendu : setup_start ≤ event_start ≤ peak_time ≤ resolution_end")
    claims = sorted({m.group(0).lower() for text in _texts(assessment) for m in AUDIO_CLAIM.finditer(text)})
    if claims:
        problems.append(f"affirmation sur le son ou la parole ({', '.join(claims)}) : l'évaluateur ne voit que des images")
    return (None, problems) if problems else (assessment, [])


def request_document(dossier: Dossier) -> dict:
    return {"window": dossier.window.model_dump(mode="json"),
            "frames": [{"frame": name, "t": t} for name, t in dossier.frames], "sheet": dossier.sheet,
            "categories": [*CATEGORIES, "unclassified"], "instructions": INSTRUCTIONS,
            "prompt_version": PROMPT_VERSION, "answer_file": ASSESSMENT_FILE,
            "answer_schema": VisualAssessment.model_json_schema()}
