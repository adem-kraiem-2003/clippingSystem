"""Contrats JSON du chat (profil GTA6_LIVESTREAM) : messages importés, fenêtres mesurées, avis de l'agent chat.

Détection seulement : aucun de ces contrats ne porte de `clip_score`, et les scores ne sont jamais fusionnés.
"""
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Score = Annotated[float, Field(ge=0, le=1)]
Seconds = Annotated[float, Field(ge=0)]
ChatId = Annotated[str, Field(pattern=r"^c_\d{6}$")]
ChatWindowId = Annotated[str, Field(pattern=r"^cw_\d{4}$")]
ChatAssessmentId = Annotated[str, Field(pattern=r"^chat_\d{4}$")]
Alias = Annotated[str, Field(pattern=r"^viewer_[0-9a-f]{10}$")]
Platform = Literal["youtube", "twitch", "file"]
MessageKind = Literal["text", "paid", "membership"]
ReactionClass = Literal["laugh", "shock", "hype", "fail"]
DominantReaction = Literal["laugh", "shock", "hype", "fail", "mixed", "none"]
ChatReactionType = Literal["laugh", "shock", "hype", "fail", "sympathy", "disagreement", "question", "mixed", "none"]
SourceFormat = Literal["youtube_live_chat", "twitch_comments", "csv", "json"]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ChatMessage(_Strict):
    """Un message du chat, horodaté dans le temps de la vidéo source. Le texte n'est jamais réécrit."""
    id: ChatId
    t: Seconds
    t_precision_s: float = Field(gt=0, le=60)
    author: Alias
    text: str
    kind: MessageKind = "text"
    emotes: tuple[str, ...] = ()
    platform: Platform
    source_id: str | None = None


class ChatImportReport(_Strict):
    schema_version: Literal[1] = 1
    source_file: str
    source_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    source_format: SourceFormat
    platform: Platform
    duration_s: float = Field(gt=0)
    messages: int = Field(ge=0)
    authors: int = Field(ge=0)
    first_t: Seconds | None
    last_t: Seconds | None
    precision_counts: dict[str, int]
    skipped: dict[str, int]
    anonymized: Literal[True] = True
    author_table: str


class ReactionCounts(_Strict):
    """Nombre d'auteurs distincts par classe de réaction (un auteur compte une fois par classe)."""
    laugh: int = Field(ge=0)
    shock: int = Field(ge=0)
    hype: int = Field(ge=0)
    fail: int = Field(ge=0)


class ChatWindow(_Strict):
    """Fenêtre de chat mesurée sans modèle. Les réactions se comptent en auteurs distincts, jamais en messages."""
    window_id: ChatWindowId
    start: Seconds
    end: Seconds
    messages: int = Field(ge=0)
    unique_authors: int = Field(ge=0)
    spam_messages: int = Field(ge=0)
    top_author_share: Score
    baseline_authors: float = Field(ge=0)
    surge: float = Field(ge=0)
    reaction_authors: ReactionCounts
    convergence: Score
    dominant_reaction: DominantReaction
    message_ids: tuple[ChatId, ...]

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if self.start >= self.end:
            raise ValueError("start doit précéder end")
        if any(count > self.unique_authors for count in self.reaction_authors.model_dump().values()):
            raise ValueError("une classe de réaction compte plus d'auteurs que la fenêtre n'en a")
        return self


class ChatQuestion(_Strict):
    message_id: ChatId
    t: Seconds
    text: str
    answered_at: Seconds | None
    answer_word_id: Annotated[str, Field(pattern=r"^w_\d{6}$")] | None
    shared_terms: tuple[str, ...]


class PredictionCandidate(_Strict):
    """Message qui annonce une action de jeu. Candidat seulement : aucun verdict ici (vérification R4 en phase 3)."""
    message_id: ChatId
    t: Seconds
    text: str
    marker: str
    actions: tuple[str, ...] = Field(min_length=1)
    prior_similar: int = Field(ge=0)
    horizon_end: Seconds


class ChatStats(_Strict):
    messages: int = Field(ge=0)
    authors: int = Field(ge=0)
    spam_messages: int = Field(ge=0)
    questions: int = Field(ge=0)
    windows_with_chat: int = Field(ge=0)


class ChatFeatures(_Strict):
    schema_version: Literal[1] = 1
    available: bool
    reason: str | None = None
    window_s: float = Field(gt=0)
    baseline_s: float = Field(gt=0)
    stats: ChatStats | None = None
    peaks: tuple[ChatWindow, ...] = ()
    answered_questions: tuple[ChatQuestion, ...] = ()
    predictions: tuple[PredictionCandidate, ...] = ()


class ChatJudgement(_Strict):
    """Réponse de l'agent chat (modèle local). Chaque affirmation renvoie à des identifiants de messages."""
    reaction_type: ChatReactionType
    collective: bool
    chat_reaction_score: Score
    confidence: Score
    evidence_message_ids: tuple[ChatId, ...] = Field(min_length=1, max_length=6)
    summary: Annotated[str, Field(max_length=300)]


class ChatAssessment(ChatJudgement):
    assessment_id: ChatAssessmentId
    window_id: ChatWindowId
    start: Seconds
    end: Seconds
