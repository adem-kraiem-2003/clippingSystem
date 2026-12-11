from pathlib import Path
from typing import Any, Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from clipper.campaigns import Campaign, load_campaigns
from clipper.motion_catalog import CATALOG_FILE, Catalog, load_catalog
from clipper.styles import Styles, load_styles


class _FrozenModel(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class PathsConfig(_FrozenModel):
    ffmpeg_bin: Path
    deno_bin: Path
    font_file: Path
    hf_home: Path
    projects_dir: Path
    assets_dir: Path
    face_model: Path
    mask_model: Path | None = None
    hyperframes_bin: Path | None = None


class WhisperConfig(_FrozenModel):
    model: str
    language: str
    device: Literal["cuda", "cpu"]
    compute_type: str
    vad_filter: bool = True
    condition_on_previous_text: bool = False


class NvencSettings(_FrozenModel):
    preset: Literal["p1", "p2", "p3", "p4", "p5", "p6", "p7"]
    cq: int = Field(ge=0, le=51)


class X264Settings(_FrozenModel):
    preset: Literal["ultrafast", "superfast", "veryfast", "faster", "fast",
                    "medium", "slow", "slower", "veryslow"]
    crf: int = Field(ge=0, le=51)


class EncodeConfig(_FrozenModel):
    video_encoder: Literal["h264_nvenc", "libx264"]
    nvenc: NvencSettings
    x264: X264Settings
    audio_bitrate: str
    target_lufs: float


class HardwareConfig(_FrozenModel):
    paths: PathsConfig
    whisper: WhisperConfig
    encode: EncodeConfig


class AcquireConfig(_FrozenModel):
    max_height: int = Field(ge=144, le=4320)
    format_sort: tuple[str, ...]


class TranscriptConfig(_FrozenModel):
    paragraph_gap_s: float = Field(gt=0)
    max_words_per_second: float = Field(gt=0)
    vad_min_silence_ms: int = Field(ge=0)


class PlanConfig(_FrozenModel):
    min_words: int = Field(ge=1)
    target_min_s: float = Field(gt=0)
    target_max_s: float = Field(gt=0)
    snap_window_s: float = Field(ge=0)
    pre_roll_s: float = Field(ge=0)
    post_roll_s: float = Field(ge=0)
    fallback_margin_s: float = Field(ge=0)

    @model_validator(mode="after")
    def _targets_are_ordered(self) -> Self:
        if self.target_min_s >= self.target_max_s:
            raise ValueError("target_min_s doit être inférieur à target_max_s")
        return self


class ExtractConfig(_FrozenModel):
    nvenc: NvencSettings
    x264: X264Settings
    audio_bitrate: str


class SignalWeights(_FrozenModel):
    replay: float = Field(ge=0)
    comments: float = Field(ge=0)
    energy: float = Field(ge=0)
    chat: float = Field(ge=0)


class SignalsConfig(_FrozenModel):
    window_s: float = Field(gt=0)
    max_comments: int = Field(ge=0)
    hot_quantile: float = Field(gt=0, lt=1)
    max_hot_zones: int = Field(ge=1)
    weights: SignalWeights


class FramesConfig(_FrozenModel):
    per_zone: int = Field(ge=1, le=16)
    columns: int = Field(ge=1, le=8)
    width: int = Field(ge=64, le=1920)


class TrackingConfig(_FrozenModel):
    sample_fps: float = Field(gt=0, le=30)
    detect_width: int = Field(ge=160, le=1920)
    min_score: float = Field(gt=0, lt=1)
    min_face_width: float = Field(gt=0, lt=1)
    smooth_sigma_s: float = Field(gt=0)
    deadzone: float = Field(ge=0, lt=0.5)
    switch_distance: float = Field(gt=0, lt=1)
    settle_sigma_s: float = Field(gt=0)
    settle_speed: float = Field(gt=0)
    shot_change_threshold: float = Field(gt=0, le=255)
    headroom: float = Field(gt=0, lt=1)
    no_face_min_s: float = Field(ge=0)


class ShotsConfig(_FrozenModel):
    scene_threshold: float = Field(gt=0, lt=1)
    wide_face_width: float = Field(gt=0, lt=1)


class TimelineConfig(_FrozenModel):
    join_fade_ms: float = Field(ge=0, le=50)
    warn_cut_fraction: float = Field(gt=0, lt=1)
    max_cut_fraction: float = Field(gt=0, lt=1)
    teaser_max_s: float = Field(gt=0)
    min_output_s: float = Field(gt=0)
    max_output_s: float = Field(gt=0)


class CaptionTimingConfig(_FrozenModel):
    min_event_s: float = Field(gt=0)
    max_gap_fill_s: float = Field(ge=0)
    pause_break_s: float = Field(gt=0)
    hold_s: float = Field(ge=0)


class FrameSize(_FrozenModel):
    width: int = Field(ge=64, le=4320, multiple_of=2)
    height: int = Field(ge=64, le=7680, multiple_of=2)


class PreviewEncodeConfig(_FrozenModel):
    nvenc: NvencSettings
    x264: X264Settings
    audio_bitrate: str


class RenderConfig(_FrozenModel):
    fps: float = Field(gt=0, le=120)
    final: FrameSize
    preview: FrameSize
    preview_encode: PreviewEncodeConfig
    audio_sample_rate: int = Field(ge=8000, le=192000)
    sheet_frames: int = Field(ge=1, le=16)
    sheet_columns: int = Field(ge=1, le=8)
    sheet_width: int = Field(ge=64, le=1080)
    # motion_asset : une vidéo transparente par motion (mode de production). hyperframes_scene : les motions voisines
    # d'une même couche (écart d'au plus scene_max_gap_s) partagent une page et une vidéo ; repli automatique.
    motion_mode: Literal["motion_asset", "hyperframes_scene"] = "motion_asset"
    scene_max_gap_s: float = Field(default=2.0, ge=0)


class QcConfig(_FrozenModel):
    duration_tolerance_frames: int = Field(ge=0)
    loudness_tolerance_lu: float = Field(gt=0)
    max_true_peak_db: float = Field(le=0)
    silence_db: float = Field(lt=0)
    silence_min_s: float = Field(gt=0)
    black_min_s: float = Field(gt=0)
    freeze_min_s: float = Field(gt=0)
    face_sample_fps: float = Field(gt=0)
    face_centered_min: float = Field(ge=0, le=1)
    sync_max_offset_s: float = Field(gt=0)
    sync_min_matched: float = Field(ge=0, le=1)
    text_sample_fps: float = Field(gt=0)
    watermark_sample_fps: float = Field(gt=0)
    watermark_present_contrast: float = Field(gt=0, le=255)
    watermark_present_min: float = Field(ge=0, le=1)
    watermark_legible_contrast: float = Field(gt=0, le=255)
    watermark_legible_min: float = Field(ge=0, le=1)
    watermark_clearance_px: int = Field(ge=0)
    masking_max_over_s: float = Field(default=0.08, gt=0)


class EditConfig(_FrozenModel):
    tracking: TrackingConfig
    shots: ShotsConfig
    timeline: TimelineConfig
    captions: CaptionTimingConfig
    render: RenderConfig
    qc: QcConfig


AgentRole = Literal["humor", "business", "story"]
PoiCategoryName = Literal["hot_zone", "audience", "audio", "laughter", "humor_marker", "business_marker",
                          "story_marker", "question_marker"]


class LlmConfig(_FrozenModel):
    base_url: str
    model: str = Field(min_length=1)
    temperature: float = Field(ge=0, le=2)
    seed: int
    num_ctx: int = Field(ge=512)
    keep_alive: str
    timeout_s: float = Field(gt=0)
    max_concurrent: int = Field(ge=1, le=8)
    max_retries: int = Field(ge=0, le=3)
    allow_remote: bool = False
    max_output_tokens: dict[Literal["humor", "business", "story", "strategy", "critic"], int]


class PoiConfig(_FrozenModel):
    per_category: int = Field(ge=1)
    audience_quantile: float = Field(gt=0, lt=1)
    audio_quantile: float = Field(gt=0, lt=1)
    min_keyword_hits: int = Field(ge=1)
    merge_gap_s: float = Field(ge=0)
    max_pois: int = Field(ge=1)
    keywords: dict[Literal["humor_marker", "business_marker", "story_marker", "question_marker"], tuple[str, ...]]


class ContextConfig(_FrozenModel):
    before_s: float = Field(ge=0)
    after_s: float = Field(ge=0)
    max_context_tokens: int = Field(ge=200)
    tokens_per_word: float = Field(gt=0)
    max_window_s: float = Field(gt=0)
    merge_overlap: float = Field(gt=0, le=1)
    min_words: int = Field(ge=1)


class ShortlistConfig(_FrozenModel):
    min_agent_score: float = Field(ge=0, le=1)
    min_confidence: float = Field(ge=0, le=1)
    max_candidates: int = Field(ge=1)


class StrategyConfig(_FrozenModel):
    criteria_weights: dict[Literal["hook", "standalone", "value", "payoff", "pacing"], float]
    min_clip_score: float = Field(ge=0, le=1)
    max_clips: int = Field(ge=1)
    max_overlap: float = Field(ge=0, le=1)
    hook_max_s: float = Field(gt=0)
    bounds_tolerance_s: float = Field(ge=0)
    min_clip_s: float = Field(gt=0)
    max_clip_s: float = Field(gt=0, le=180)

    @model_validator(mode="after")
    def _weights_are_usable(self) -> Self:
        if self.min_clip_s >= self.max_clip_s:
            raise ValueError("min_clip_s doit être inférieur à max_clip_s")
        if set(self.criteria_weights) != {"hook", "standalone", "value", "payoff", "pacing"}:
            raise ValueError("criteria_weights : hook, standalone, value, payoff et pacing attendus")
        if any(w < 0 for w in self.criteria_weights.values()) or not sum(self.criteria_weights.values()):
            raise ValueError("criteria_weights : poids positifs, au moins un non nul")
        return self


class AgentsConfig(_FrozenModel):
    default_profile: str
    llm: LlmConfig
    poi: PoiConfig
    context: ContextConfig
    gating: dict[AgentRole, tuple[PoiCategoryName, ...]]
    shortlist: ShortlistConfig
    strategy: StrategyConfig
    critic_max_revisions: int = Field(ge=0, le=3)


class PipelineConfig(_FrozenModel):
    acquire: AcquireConfig
    transcript: TranscriptConfig
    plan: PlanConfig
    extract: ExtractConfig
    signals: SignalsConfig
    frames: FramesConfig
    edit: EditConfig
    agents: AgentsConfig | None = None


class Settings(_FrozenModel):
    hardware: HardwareConfig
    pipeline: PipelineConfig
    styles: Styles
    styles_path: Path
    campaigns: dict[str, Campaign]
    motions: Catalog | None = None

    @model_validator(mode="after")
    def _campaign_presets_exist(self) -> Self:
        for name, campaign in self.campaigns.items():
            unknown = sorted(set(campaign.caption_presets) - set(self.styles.caption_presets))
            if unknown:
                raise ValueError(f"campagne {name} : preset(s) de sous-titres inconnu(s) {unknown}")
        return self


def _read_yaml(path: Path) -> Any:
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def load_hardware_config(path: Path) -> HardwareConfig:
    return HardwareConfig.model_validate(_read_yaml(path))


def load_pipeline_config(path: Path) -> PipelineConfig:
    return PipelineConfig.model_validate(_read_yaml(path))


def load_settings(config_dir: Path) -> Settings:
    styles_path = config_dir / "styles.yaml"
    motions = config_dir / CATALOG_FILE
    return Settings(hardware=load_hardware_config(config_dir / "hardware.yaml"),
                    pipeline=load_pipeline_config(config_dir / "pipeline.yaml"),
                    styles=load_styles(styles_path), styles_path=styles_path,
                    campaigns=load_campaigns(config_dir / "campaigns.yaml"),
                    motions=load_catalog(motions) if motions.is_file() else None)
