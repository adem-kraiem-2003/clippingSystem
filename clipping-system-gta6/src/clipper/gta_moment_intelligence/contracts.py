"""Contrats du module gta_moment_intelligence. Renseignement de gameplay seulement : jamais de `clip_score`."""
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

EPSILON = 1e-6
Score = Annotated[float, Field(ge=0, le=1)]
Seconds = Annotated[float, Field(ge=0)]
ShortText = Annotated[str, Field(max_length=300)]
WindowId = Annotated[str, Field(pattern=r"^gtw_\d{4}$")]
MomentId = Annotated[str, Field(pattern=r"^gtam_\d{4}$")]
FrameName = Annotated[str, Field(pattern=r"^frame_\d{2}\.jpg$")]
CATEGORIES = ("police_chase", "crash_explosion", "npc_behavior", "funny_situation", "mission_failure", "rare_event",
              "combat_action", "discovery", "vehicle_stunt", "dangerous_situation", "environment_interaction",
              "cinematic_moment", "unusual_decision")
Category = Literal["police_chase", "crash_explosion", "npc_behavior", "funny_situation", "mission_failure",
                   "rare_event", "combat_action", "discovery", "vehicle_stunt", "dangerous_situation",
                   "environment_interaction", "cinematic_moment", "unusual_decision", "unclassified"]
CategoryHint = Literal["police_chase", "crash_explosion"]
ClipFormat = Literal["CRAZY_GAMEPLAY", "UNEXPECTED_EVENT", "GTA_DISCOVERY", "FUNNY_MOMENT", "STORY_DRIVEN"]
SignalName = Literal["local_motion", "camera_motion", "cut", "flash", "warm_flash", "police_lights",
                     "audio_transient", "loudness_jump"]
Family = Literal["motion", "shock", "audio", "police", "cut"]
AssessorName = Literal["claude_skill", "ollama_vision", "fake", "none"]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


def _ordered(*times: float) -> bool:
    return all(a <= b + EPSILON for a, b in zip(times, times[1:]))


class SignalEvidence(_Strict):
    """Valeur mesurée (sans modèle) à l'origine d'une fenêtre, à un instant réel de la vidéo source."""
    signal: SignalName
    t: Seconds
    value: float
    z: float | None = None


class VisualEvidence(_Strict):
    """Observation sur une image réellement extraite du dossier (nom de fichier et instant exacts)."""
    t: Seconds
    frame: FrameName
    observation: Annotated[str, Field(min_length=1, max_length=200)]


class AssessedFactors(_Strict):
    unexpectedness: Score
    visual_clarity: Score
    intensity: Score
    narrative_completeness: Score
    standalone_value: Score


class RankingFactors(AssessedFactors):
    rarity: Score


class NarrativeContext(_Strict):
    setup_start: Seconds
    event_start: Seconds
    peak_time: Seconds
    resolution_end: Seconds
    before: Annotated[str, Field(max_length=200)] = ""
    after: Annotated[str, Field(max_length=200)] = ""

    @model_validator(mode="after")
    def _chronological(self) -> Self:
        if not _ordered(self.setup_start, self.event_start, self.peak_time, self.resolution_end):
            raise ValueError("ordre attendu : setup_start ≤ event_start ≤ peak_time ≤ resolution_end")
        return self


class CandidateWindow(_Strict):
    """Fenêtre ouverte par l'étage 1 (accord d'au moins deux familles de signaux)."""
    window_id: WindowId
    start: Seconds
    end: Seconds
    peak: Seconds
    families: tuple[Family, ...] = Field(min_length=1)
    primary: Family
    strength: float = Field(ge=0)
    hint: CategoryHint | None
    evidence: tuple[SignalEvidence, ...] = Field(min_length=1)


class VisualAssessment(_Strict):
    """Réponse d'un évaluateur visuel sur une fenêtre présélectionnée. Python vérifie chaque champ."""
    category: Category
    description: Annotated[str, Field(min_length=1, max_length=300)]
    visual_evidence: tuple[VisualEvidence, ...] = Field(min_length=1, max_length=12)
    gameplay_interest_score: Score
    visual_potential_score: Score
    confidence: Score
    factors: AssessedFactors
    setup_start: Seconds
    event_start: Seconds
    peak_time: Seconds
    resolution_end: Seconds
    before: Annotated[str, Field(max_length=200)] = ""
    after: Annotated[str, Field(max_length=200)] = ""
    recommended_clip_format: ClipFormat | None
    reason: Annotated[str, Field(min_length=1, max_length=300)]


class GtaMoment(_Strict):
    moment_id: MomentId
    window_id: WindowId
    rank: int = Field(ge=1)
    start_time: Seconds
    end_time: Seconds
    category: Category
    description: ShortText
    visual_evidence: tuple[VisualEvidence, ...]
    signal_evidence: tuple[SignalEvidence, ...] = Field(min_length=1)
    gameplay_interest_score: Score
    visual_potential_score: Score
    confidence: Score
    ranking_factors: RankingFactors
    narrative_context: NarrativeContext
    recommended_clip_format: ClipFormat | None
    reason: ShortText
    assessor: AssessorName

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        context = self.narrative_context
        if not _ordered(self.start_time, context.peak_time, self.end_time) or self.start_time >= self.end_time:
            raise ValueError("bornes attendues : start_time ≤ peak_time ≤ end_time, start_time < end_time")
        if self.assessor == "none" and (self.category != "unclassified" or self.visual_evidence):
            raise ValueError("sans évaluation visuelle : catégorie « unclassified » et aucune preuve visuelle")
        if self.assessor != "none" and not self.visual_evidence:
            raise ValueError("une évaluation visuelle doit citer au moins une image")
        return self


class RejectedAssessment(_Strict):
    window_id: WindowId
    errors: tuple[str, ...]


class MomentSet(_Strict):
    schema_version: Literal[1] = 1
    source_fingerprint: str
    duration_s: float = Field(gt=0)
    rules_version: str
    assessor: AssessorName
    windows_detected: int = Field(ge=0)
    shortlisted: tuple[WindowId, ...]
    pending: tuple[WindowId, ...]
    rejected: tuple[RejectedAssessment, ...]
    moments: tuple[GtaMoment, ...]
