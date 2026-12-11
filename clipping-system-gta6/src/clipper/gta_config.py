"""Réglages du profil GTA6_LIVESTREAM (config/gta.yaml), chargés à part de `Settings`.

Comme `editorial.yaml`, ce fichier est séparé : les réglages podcast de `pipeline.yaml` ne changent pas.
"""
import re
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

GTA_FILE = "gta.yaml"
REACTION_CLASSES = ("laugh", "shock", "hype", "fail")


class GtaConfigError(Exception):
    pass


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ChatLexicon(_Frozen):
    reactions: dict[str, tuple[str, ...]]
    question_words: tuple[str, ...]
    prediction_markers: tuple[str, ...] = Field(min_length=1)
    actions: dict[str, tuple[str, ...]] = Field(min_length=1)

    @field_validator("reactions")
    @classmethod
    def _known_reactions(cls, value: dict[str, tuple[str, ...]]) -> dict[str, tuple[str, ...]]:
        unknown = sorted(set(value) - set(REACTION_CLASSES))
        if unknown:
            raise ValueError(f"classes de réaction inconnues : {', '.join(unknown)} (connues : "
                             f"{', '.join(REACTION_CLASSES)})")
        return value

    @field_validator("prediction_markers")
    @classmethod
    def _valid_patterns(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        for pattern in value:
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ValueError(f"motif illisible « {pattern} » : {exc}") from exc
        return value


class ChatAgentConfig(_Frozen):
    max_tokens: int = Field(ge=100, le=2000)
    max_messages: int = Field(ge=5, le=200)
    max_windows: int = Field(ge=1, le=200)


class ChatConfig(_Frozen):
    window_s: float = Field(gt=0, le=60)
    baseline_s: float = Field(gt=0)
    max_messages_per_author: int = Field(ge=1)
    repeat_window_s: float = Field(ge=0)
    min_unique_authors: int = Field(ge=1)
    surge_ratio: float = Field(ge=1)
    max_peaks_per_hour: int = Field(ge=1)
    answer_window_s: float = Field(gt=0)
    min_shared_terms: int = Field(ge=1)
    prediction_horizon_s: float = Field(gt=0)
    similar_lookback_s: float = Field(ge=0)
    agent: ChatAgentConfig
    lexicon: ChatLexicon


class SourceLayoutConfig(_Frozen):
    samples: int = Field(ge=10, le=1000)
    detect_width: int = Field(ge=160, le=1920)
    min_score: float = Field(gt=0, lt=1)
    min_persistence: float = Field(gt=0, le=1)
    min_cut_persistence: float = Field(gt=0, le=1)
    cut_threshold: float = Field(gt=0, le=255)
    max_position_std: float = Field(gt=0, lt=1)
    max_background_ratio: float = Field(gt=0)
    central_radius: float = Field(ge=0, lt=1)
    central_min_persistence: float = Field(gt=0, le=1)
    central_max_position_std: float = Field(gt=0, lt=1)
    central_max_background_ratio: float = Field(gt=0)
    min_confidence: float = Field(gt=0, le=1)
    facecam_scale: tuple[float, float]
    clip_min_presence: float = Field(gt=0, le=1)


class RankingWeights(_Frozen):
    unexpectedness: float = Field(ge=0)
    visual_clarity: float = Field(ge=0)
    intensity: float = Field(ge=0)
    narrative_completeness: float = Field(ge=0)
    rarity: float = Field(ge=0)
    standalone_value: float = Field(ge=0)


class MomentsConfig(_Frozen):
    sample_fps: float = Field(gt=0, le=15)
    width: int = Field(ge=96, le=1280)
    hwaccel: str | None = None
    baseline_s: float = Field(gt=0)
    z_on: float = Field(gt=0)
    dilate_s: float = Field(ge=0)
    min_families: int = Field(ge=1, le=5)
    min_moving_share: float = Field(ge=0, lt=1)
    max_window_s: float = Field(gt=0)
    merge_gap_s: float = Field(ge=0)
    context_before_s: float = Field(ge=0)
    context_after_s: float = Field(ge=0)
    shortlist_per_hour: int = Field(ge=1)
    menu_min_s: float = Field(gt=0)
    police_window_s: float = Field(gt=0)
    police_min_flips: int = Field(ge=1)
    police_min_share: float = Field(gt=0, lt=1)
    flash_min_jump: float = Field(gt=0, le=255)
    warm_min_share: float = Field(gt=0, lt=1)
    loudness_jump_db: float = Field(gt=0)
    speech_attenuation: float = Field(gt=0, le=1)
    frames_per_dossier: int = Field(ge=4, le=24)
    dossier_before_s: float = Field(ge=0)
    dossier_after_s: float = Field(ge=0)
    dossier_width: int = Field(ge=160, le=1280)
    unassessed_max_confidence: float = Field(gt=0, le=1)
    dedupe_overlap: float = Field(gt=0, le=1)
    dedupe_peak_gap_s: float = Field(ge=0)
    ranking_weights: RankingWeights


class ActionConfig(_Frozen):
    threshold_on: float = Field(gt=0, le=1)
    threshold_off: float = Field(gt=0, le=1)
    min_span_s: float = Field(ge=0)
    pan_limit: float = Field(gt=0)
    coherence_radius: float = Field(gt=0)


class ReactionAgentConfig(_Frozen):
    max_tokens: int = Field(ge=100, le=2000)
    max_cues: int = Field(ge=1, le=500)


class ReactionConfig(_Frozen):
    window_s: float = Field(gt=0)
    energy_z: float = Field(gt=0)
    min_loud_words: int = Field(ge=1)
    context_s: float = Field(ge=0)
    markers: tuple[str, ...]
    agent: ReactionAgentConfig


ClipFormatName = Literal["FUNNY_MOMENT", "CRAZY_GAMEPLAY", "STREAMER_REACTION", "CHAT_PREDICTION", "CHAT_VS_STREAMER",
                         "UNEXPECTED_EVENT", "GTA_DISCOVERY", "COMMUNITY_MOMENT", "STORY_DRIVEN"]


class CriteriaWeights(_Frozen):
    hook: float = Field(ge=0)
    narrative_completeness: float = Field(ge=0)
    standalone_clarity: float = Field(ge=0)
    payoff: float = Field(ge=0)
    visual_readability: float = Field(ge=0)


class SelectionConfig(_Frozen):
    profile: str = Field(min_length=1)
    min_words: int = Field(ge=0)
    gameplay_min_interest: float = Field(ge=0, le=1)
    gameplay_min_confidence: float = Field(ge=0, le=1)
    reaction_min_score: float = Field(ge=0, le=1)
    cue_min_energy_z: float = Field(gt=0)
    cue_min_loud_words: int = Field(ge=1)
    chat_min_unique_authors: int = Field(ge=1)
    chat_min_convergence: float = Field(ge=0, le=1)
    merge_gap_s: float = Field(ge=0)
    reaction_before_s: float = Field(ge=0)
    reaction_after_s: float = Field(ge=0)
    chat_after_s: float = Field(ge=0)
    default_chat_delay_s: float = Field(ge=0)
    chat_delay_max_s: float = Field(gt=0)
    chat_delay_min_events: int = Field(ge=1)
    max_prior_similar: int = Field(ge=0)
    confirmation_before_s: float = Field(ge=0)
    confirmation_after_s: float = Field(ge=0)
    action_categories: dict[str, tuple[str, ...]]
    opposite_actions: dict[str, tuple[str, ...]] = {}
    bounds_tolerance_s: float = Field(ge=0)
    min_duration_s: float = Field(gt=0)
    max_duration_s: float = Field(gt=0)
    criteria_weights: CriteriaWeights
    formats_need_chat: tuple[ClipFormatName, ...]
    formats_need_reaction: tuple[ClipFormatName, ...]


class GtaRenderConfig(_Frozen):
    pip_width: float = Field(gt=0, lt=1)
    pip_margin: float = Field(ge=0, lt=0.5)
    stack_facecam_share: float = Field(gt=0, lt=1)
    reaction_facecam_share: float = Field(gt=0, lt=1)
    full_frame: bool = False               # image sur tout le 9:16, sans les barres noires de l'identité podcast
    stack_requires_reaction: bool = True   # piles B et D seulement si une réaction du streamer est mesurée
    chat_region: tuple[float, float, float, float]
    chat_max_visible: int = Field(ge=1, le=6)
    chat_min_s: float = Field(gt=0)
    chat_max_s: float = Field(gt=0)
    chat_s_per_word: float = Field(ge=0)
    chat_font_px: int = Field(ge=16, le=120)


class CensorConfig(_Frozen):
    mode: Literal["bleep", "mute"]
    pad_s: float = Field(ge=0, le=0.5)
    min_span_s: float = Field(ge=0, le=1.5)
    fade_ms: float = Field(ge=0, le=50)
    bleep_hz: float = Field(gt=100, lt=8000)
    bleep_gain_db: float = Field(ge=-40, le=0)
    audio: tuple[str, ...]
    captions: tuple[str, ...]

    @field_validator("audio", "captions")
    @classmethod
    def _valid(cls, value: tuple[str, ...]) -> tuple[str, ...]:
        for pattern in value:
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ValueError(f"motif illisible « {pattern} » : {exc}") from exc
        return value


class GtaConfig(_Frozen):
    chat: ChatConfig
    source_layout: SourceLayoutConfig
    moments: MomentsConfig
    action: ActionConfig
    reaction: ReactionConfig
    selection: SelectionConfig
    render: GtaRenderConfig
    censor: CensorConfig


def load_gta_config(config_dir: Path) -> GtaConfig:
    path = config_dir / GTA_FILE
    if not path.is_file():
        raise GtaConfigError(f"{path} introuvable : le profil GTA6_LIVESTREAM a besoin de config/{GTA_FILE}")
    try:
        return GtaConfig.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")) or {})
    except ValidationError as exc:
        details = "; ".join(f"{'.'.join(str(p) for p in e['loc'])} : {e['msg']}" for e in exc.errors())
        raise GtaConfigError(f"{path.name} invalide : {details}") from exc
