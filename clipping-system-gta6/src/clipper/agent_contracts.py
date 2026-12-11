from typing import Annotated, Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

from clipper.chat_models import ChatAssessment, ChatFeatures, ChatMessage, ChatWindow
from clipper.gta_candidates import GtaCandidateSet
from clipper.gta_moment_intelligence.contracts import GtaMoment, MomentSet, VisualAssessment
from clipper.gta_plan import GtaPlan
from clipper.gta_predictions import PredictionChecks
from clipper.plan import ClipPlan
from clipper.reaction_models import ReactionAssessment
from clipper.source_layout import SourceLayout

SCHEMA_DIALECT = "https://json-schema.org/draft/2020-12/schema"
EPSILON = 1e-6

Score = Annotated[float, Field(ge=0, le=1)]
Seconds = Annotated[float, Field(ge=0)]
OptionalSeconds = Annotated[float | None, Field(ge=0)]
ShortText = Annotated[str, Field(max_length=300)]
PoiId = Annotated[str, Field(pattern=r"^poi_\d{4}$")]
CandidateId = Annotated[str, Field(pattern=r"^cand_\d{4}$")]
HumorEventId = Annotated[str, Field(pattern=r"^humor_\d{4}$")]
BusinessId = Annotated[str, Field(pattern=r"^biz_\d{4}$")]
StoryId = Annotated[str, Field(pattern=r"^story_\d{4}$")]
SelectionId = Annotated[str, Field(pattern=r"^sel_\d{4}$")]

PoiCategory = Literal["hot_zone", "audience", "audio", "laughter", "humor_marker", "business_marker",
                      "story_marker", "question_marker"]
TriggerSignal = Literal["hot_zone", "replay", "comments", "chat", "audio_energy", "laughter", "keyword"]
AgentName = Literal["humor", "business", "story"]
HumorType = Literal["punchline", "irony", "sarcasm", "absurd", "reaction", "anticlimax", "contrast", "reveal",
                    "teasing", "none"]
BusinessTopic = Literal["credit", "funding", "money", "business", "entrepreneurship", "practical_advice",
                        "viewer_question", "strong_opinion", "none"]
StoryKind = Literal["personal_story", "conflict", "revelation", "anecdote", "strong_opinion", "entertaining_moment",
                    "none"]
ContextLevel = Literal["none", "low", "medium", "high"]
ClipCategory = Literal["business", "humor", "story", "reaction", "opinion", "question"]
CriticDecision = Literal["APPROVE", "REVISE", "REJECT"]
CriticProblemKind = Literal["weak_hook", "late_hook", "cut_payoff", "needs_context", "bad_boundaries",
                            "distorted_claim", "redundant", "no_standalone_value", "editorial_violation"]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


def _ordered(*times: float | None) -> bool:
    known = [t for t in times if t is not None]
    return all(a <= b + EPSILON for a, b in zip(known, known[1:]))


class Trigger(_Strict):
    signal: TriggerSignal
    value: Score
    detail: Annotated[str, Field(max_length=120)]


class Poi(_Strict):
    poi_id: PoiId
    start: Seconds
    end: Seconds
    categories: tuple[PoiCategory, ...] = Field(min_length=1)
    triggers: tuple[Trigger, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _start_before_end(self) -> Self:
        if self.start >= self.end:
            raise ValueError("start doit précéder end")
        return self


class TranscriptLine(_Strict):
    start: Seconds
    end: Seconds
    text: str


class CandidateSignals(_Strict):
    hot_zone_score: Score | None
    audience_score: Score | None
    audio_score: Score | None
    laughter_score: Score | None


class HumorCandidate(_Strict):
    candidate_id: CandidateId
    poi_ids: tuple[PoiId, ...] = Field(min_length=1)
    start: Seconds
    end: Seconds
    focus_start: Seconds
    focus_end: Seconds
    context_truncated: bool
    truncated_s: float = Field(ge=0)
    categories: tuple[PoiCategory, ...] = Field(min_length=1)
    agents: tuple[AgentName, ...]
    signals: CandidateSignals
    transcript: tuple[TranscriptLine, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _window_contains_focus_and_lines(self) -> Self:
        if not self.start <= self.focus_start + EPSILON < self.focus_end <= self.end + EPSILON:
            raise ValueError("bornes attendues : start ≤ focus_start < focus_end ≤ end")
        if any(line.start < self.start - EPSILON or line.end > self.end + EPSILON for line in self.transcript):
            raise ValueError("une ligne de transcription sort de la fenêtre du candidat")
        return self


class SkippedPoi(_Strict):
    poi_ids: tuple[PoiId, ...]
    reason: str


class CandidateSet(_Strict):
    schema_version: Literal[1] = 1
    duration_s: float = Field(gt=0)
    pois: tuple[Poi, ...]
    candidates: tuple[HumorCandidate, ...]
    skipped: tuple[SkippedPoi, ...] = ()


class HumorJudgement(_Strict):
    is_humorous: bool
    humor_score: Score
    confidence: Score
    humor_type: HumorType
    setup_start: OptionalSeconds
    payoff_start: OptionalSeconds
    payoff_end: OptionalSeconds
    reaction_end: OptionalSeconds
    reason: ShortText


class HumorStructure(_Strict):
    setup_start: OptionalSeconds
    payoff_start: OptionalSeconds
    payoff_end: OptionalSeconds
    reaction_end: OptionalSeconds

    @model_validator(mode="after")
    def _chronological(self) -> Self:
        if not _ordered(self.setup_start, self.payoff_start, self.payoff_end, self.reaction_end):
            raise ValueError("ordre attendu : setup_start ≤ payoff_start ≤ payoff_end ≤ reaction_end")
        return self


class HumorEvent(_Strict):
    event_id: HumorEventId
    candidate_id: CandidateId
    is_humorous: bool
    humor_score: Score
    confidence: Score
    humor_type: HumorType
    structure: HumorStructure
    reason: ShortText

    @model_validator(mode="after")
    def _type_matches_verdict(self) -> Self:
        if self.is_humorous and (self.humor_type == "none" or self.structure.payoff_start is None):
            raise ValueError("un moment drôle exige un humor_type et un payoff_start")
        if not self.is_humorous and self.humor_type != "none":
            raise ValueError("humor_type doit valoir « none » quand is_humorous est faux")
        return self


class BusinessJudgement(_Strict):
    business_value_score: Score
    confidence: Score
    topics: tuple[BusinessTopic, ...] = Field(min_length=1, max_length=4)
    key_start: OptionalSeconds
    key_end: OptionalSeconds
    key_quote: Annotated[str, Field(max_length=200)]
    reason: ShortText


class BusinessAssessment(BusinessJudgement):
    assessment_id: BusinessId
    candidate_id: CandidateId


class StoryJudgement(_Strict):
    story_score: Score
    confidence: Score
    kind: StoryKind
    arc_start: OptionalSeconds
    arc_end: OptionalSeconds
    has_conclusion: bool
    context_dependency: Literal["low", "medium", "high"]
    reason: ShortText


class StoryAssessment(StoryJudgement):
    assessment_id: StoryId
    candidate_id: CandidateId


class CandidateScores(_Strict):
    hot_zone_score: Score | None
    audience_score: Score | None
    audio_score: Score | None
    laughter_score: Score | None
    humor_score: Score | None
    humor_confidence: Score | None
    business_value_score: Score | None
    business_confidence: Score | None
    story_score: Score | None
    story_confidence: Score | None


class Span(_Strict):
    start: Seconds
    end: Seconds


class MapEntry(_Strict):
    candidate_id: CandidateId
    start: Seconds
    end: Seconds
    focus_start: Seconds
    focus_end: Seconds
    categories: tuple[PoiCategory, ...]
    scores: CandidateScores
    humor_event_id: HumorEventId | None
    business_id: BusinessId | None
    story_id: StoryId | None
    suggested_span: Span | None
    shortlisted: bool
    shortlist_reason: Annotated[str, Field(max_length=200)]
    agent_errors: tuple[str, ...] = ()


class CandidateMap(_Strict):
    schema_version: Literal[1] = 1
    project: str
    duration_s: float = Field(gt=0)
    model: str
    profile: str
    humor_events: tuple[HumorEvent, ...]
    business: tuple[BusinessAssessment, ...]
    story: tuple[StoryAssessment, ...]
    entries: tuple[MapEntry, ...]


class StrategyCriteria(_Strict):
    hook: Score
    standalone: Score
    value: Score
    payoff: Score
    pacing: Score


class StrategyJudgement(_Strict):
    select: bool
    start: Seconds
    end: Seconds
    category: ClipCategory
    hook_quote: Annotated[str, Field(min_length=1, max_length=200)]
    criteria: StrategyCriteria
    context_needed: ContextLevel
    hook: Annotated[str, Field(min_length=1, max_length=120)]
    title: Annotated[str, Field(min_length=1, max_length=90)]
    topic: Annotated[str, Field(min_length=1, max_length=150)]
    reason: ShortText


class Selection(_Strict):
    selection_id: SelectionId
    candidate_id: CandidateId
    start: Seconds
    end: Seconds
    category: ClipCategory
    hook_quote: str
    criteria: StrategyCriteria
    context_needed: ContextLevel
    clip_score: Score
    llm_select: bool
    hook: str
    title: str
    topic: str
    reason: str
    detection: CandidateScores


class CriticProblem(_Strict):
    kind: CriticProblemKind
    detail: Annotated[str, Field(max_length=200)]


class CriticJudgement(_Strict):
    decision: CriticDecision
    problems: tuple[CriticProblem, ...] = Field(max_length=5)
    revised_start: OptionalSeconds
    revised_end: OptionalSeconds
    revised_hook: Annotated[str | None, Field(max_length=120)]

    @model_validator(mode="after")
    def _decision_is_explained(self) -> Self:
        revised = (self.revised_start, self.revised_end, self.revised_hook)
        if self.decision != "APPROVE" and not self.problems:
            raise ValueError(f"{self.decision} exige au moins un problème décrit")
        if self.decision == "REVISE" and all(value is None for value in revised):
            raise ValueError("REVISE exige au moins une correction (revised_start, revised_end ou revised_hook)")
        return self


class ClipReview(_Strict):
    selection_id: SelectionId
    round: int = Field(ge=1)
    decision: CriticDecision
    problems: tuple[CriticProblem, ...]
    applied: tuple[str, ...]


def _schema(model: type[BaseModel], file: str, title: str) -> dict[str, Any]:
    schema = model.model_json_schema()
    return {"$schema": SCHEMA_DIALECT, "$id": f"clipper/{file}", **schema, "title": title}


SCHEMA_FILES: dict[str, tuple[type[BaseModel], str]] = {
    "humor_candidate.json": (HumorCandidate, "Candidat (POI + contexte) soumis aux agents d'analyse"),
    "humor_event.json": (HumorEvent, "Moment drôle détecté par l'agent humour (détection seule, sans clip_score)"),
    "business_assessment.json": (BusinessAssessment, "Évaluation de l'agent valeur business"),
    "story_assessment.json": (StoryAssessment, "Évaluation de l'agent histoire et divertissement"),
    "candidate_map.json": (CandidateMap, "Carte des candidats fusionnée (scores bruts préservés)"),
    "clip_selection.json": (Selection, "Clip retenu par le Clip Strategist (clip_score et critères)"),
    "clip_review.json": (ClipReview, "Décision du Clip Critic sur une sélection"),
    "clip_plan.json": (ClipPlan, "Plan de clips (clip-plan/clip_plan.json), format du pipeline existant"),
    "chat_message.json": (ChatMessage, "Message du chat importé (signals/chat.jsonl, une ligne par message)"),
    "chat_window.json": (ChatWindow, "Pic de réaction du chat mesuré sans modèle (auteurs distincts)"),
    "chat_features.json": (ChatFeatures, "Mesures du chat (signals/chat_features.json) : pics, questions, "
                                         "candidats prédictions sans verdict"),
    "chat_assessment.json": (ChatAssessment, "Évaluation de l'agent chat (détection seule, sans clip_score)"),
    "gta_moment.json": (GtaMoment, "Moment de gameplay GTA (module gta_moment_intelligence, sans clip_score)"),
    "gta_moment_set.json": (MomentSet, "Sortie du module gta_moment_intelligence (gta/moments/moments.json)"),
    "gta_visual_assessment.json": (VisualAssessment, "Réponse attendue de l'évaluateur visuel (skill /gta-moments)"),
    "source_layout.json": (SourceLayout, "Facecam du live (layout/source_layout.json), à valider par un humain"),
    "reaction_assessment.json": (ReactionAssessment, "Évaluation de l'agent reaction (détection seule)"),
    "gta_candidates.json": (GtaCandidateSet, "Candidats GTA fusionnés avec leurs rapprochements (gta/candidates.json)"),
    "prediction_checks.json": (PredictionChecks, "Vérification sémantique des prédictions du chat (R4)"),
    "gta_plan.json": (GtaPlan, "Plan éditorial GTA écrit à côté de clip_plan.json (clip-plan/gta_plan.json)"),
}


def contract_schemas() -> dict[str, dict[str, Any]]:
    return {file: _schema(model, file, title) for file, (model, title) in SCHEMA_FILES.items()}


def llm_schema(model: type[BaseModel]) -> dict[str, Any]:
    return model.model_json_schema()
