"""Contrats de l'agent `reaction` (détection seule, sans `clip_score`)."""
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, model_validator

Score = Annotated[float, Field(ge=0, le=1)]
OptionalSeconds = Annotated[float | None, Field(ge=0)]
ReactionType = Literal["laugh", "surprise", "frustration", "fear", "excitement", "emotion_shift", "none"]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ReactionJudgement(_Strict):
    reaction_type: ReactionType
    streamer_reaction_score: Score
    confidence: Score
    reaction_start: OptionalSeconds
    reaction_end: OptionalSeconds
    evidence_quote: Annotated[str, Field(max_length=200)]
    reason: Annotated[str, Field(max_length=300)]


class ReactionAssessment(ReactionJudgement):
    assessment_id: Annotated[str, Field(pattern=r"^react_\d{4}$")]
    cue_id: Annotated[str, Field(pattern=r"^rc_\d{4}$")]

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if None not in (self.reaction_start, self.reaction_end) and self.reaction_start > self.reaction_end:
            raise ValueError("reaction_start doit précéder reaction_end")
        return self
