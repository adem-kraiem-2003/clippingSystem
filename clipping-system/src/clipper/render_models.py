from typing import Literal

from pydantic import BaseModel, ConfigDict

from clipper.styles import ColorProfile, NoiseReductionLevel
from clipper.timeline import Timeline
from clipper.vocab import (
    Animation,
    BrollLayout,
    EndingType,
    LayoutName,
    License,
    MusicVolume,
    NoFaceFallback,
    OverlayPurpose,
    OverlayStyleName,
    PositionName,
    SfxCategory,
    SfxLevel,
)


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class CaptionWordSpec(_Frozen):
    id: str
    text: str
    start: float
    end: float
    emphasized: bool
    tone: str | None = None


class CaptionEventSpec(_Frozen):
    start: float
    end: float
    words: tuple[CaptionWordSpec, ...]
    position: PositionName | None = None


class CaptionSpec(_Frozen):
    enabled: bool
    preset: str
    position: PositionName
    events: tuple[CaptionEventSpec, ...]


class OverlaySpec(_Frozen):
    text: str
    start: float
    end: float
    style: OverlayStyleName
    position: PositionName
    animation: Animation
    purpose: OverlayPurpose


class CardSpec(_Frozen):
    start: float
    end: float
    title: str
    subtitle: str
    layout: BrollLayout
    reason: str = ""
    paraphrase: bool = False


class AssetUse(_Frozen):
    asset_id: str
    file: str
    license: License
    source: str
    attribution: str | None


class BrollSpec(_Frozen):
    start: float
    end: float
    layout: BrollLayout
    kind: Literal["image", "video"]
    asset: AssetUse
    reason: str = ""


class MissingBrollSpec(_Frozen):
    start: float
    end: float
    reason: str
    suggestion: str


class LayoutSpan(_Frozen):
    start: float
    end: float
    layout: LayoutName
    reason: str


class ZoomSpec(_Frozen):
    start: float
    peak_start: float
    peak_end: float
    end: float
    factor: float
    reason: str


class SfxSpec(_Frozen):
    """Un son posé sur la timeline. `at` : départ de la lecture ; l'attaque du fichier (`impact_s`) tombe à
    `at + impact_s`, sur l'événement visuel. `voice_cap_db` : plafond par rapport à la voix pendant la parole."""
    at: float
    category: SfxCategory
    level: SfxLevel
    gain_db: float
    asset: AssetUse
    reason: str = ""
    impact_s: float = 0.0
    duration_s: float | None = None
    fade_in_s: float = 0.0
    fade_out_s: float = 0.0
    voice_cap_db: float | None = None
    role: str | None = None
    origin: str = "plan"
    priority: int = 2


class MotionEventSpec(_Frozen):
    at: str
    t: float


class MotionSpec(_Frozen):
    """Une motion résolue, en temps du clip monté. `layer` : half (demi-bande du haut, présentateur dessous), band
    (calque transparent sur la bande), camera (mouvement appliqué à l'image), text (texte ASS), library (B-roll)."""
    id: str
    type: str
    start: float
    end: float
    layer: Literal["half", "band", "camera", "text", "library"]
    params: dict
    events: tuple[MotionEventSpec, ...]
    asset: str | None = None
    asset_hash: str | None = None
    width: int
    height: int
    beat: str
    reason: str
    priority: int
    confidence: float
    face_cover: Literal["none", "partial", "full"]
    fallback_from: str | None = None


class MusicSpec(_Frozen):
    volume: MusicVolume
    level_db: float
    ducking_db: float
    duck_margin_s: float
    duck_smooth_s: float
    offset_s: float
    fade_in_s: float
    fade_out_s: float
    asset: AssetUse


class AudioSpec(_Frozen):
    highpass_hz: float
    noise_reduction: NoiseReductionLevel | None
    normalize: bool
    target_lufs: float
    true_peak_db: float
    join_fade_ms: float


class EndingSpec(_Frozen):
    type: EndingType
    duration_s: float


class WatermarkSpec(_Frozen):
    file: str
    sha256: str
    origin: Literal["official", "placeholder", "unverified"]
    aspect: float
    width_fraction: float
    left: float
    top: float
    right: float
    bottom: float


class RenderPlan(_Frozen):
    schema_version: Literal[1] = 1
    clip_id: str
    source: str
    source_width: int
    source_height: int
    source_fps: float
    source_duration: float
    edit_hash: str
    styles_hash: str
    strategy: str
    profile: str
    colors: ColorProfile
    timeline: Timeline
    layouts: tuple[LayoutSpan, ...]
    no_face: NoFaceFallback
    zooms: tuple[ZoomSpec, ...]
    punch_factor: float
    punch_segments: tuple[int, ...]
    flashes: tuple[float, ...]
    captions: CaptionSpec
    overlays: tuple[OverlaySpec, ...]
    cards: tuple[CardSpec, ...]
    broll: tuple[BrollSpec, ...]
    missing_broll: tuple[MissingBrollSpec, ...]
    motions: tuple[MotionSpec, ...] = ()
    sfx: tuple[SfxSpec, ...]
    music: MusicSpec | None
    music_dips: tuple[tuple[float, float], ...] = ()
    audio: AudioSpec
    ending: EndingSpec
    progress_bar: bool
    speech: tuple[tuple[float, float], ...]
    transformation_facts: tuple[str, ...]
    original: str
    added_value: str
    campaign: str | None = None
    watermark: WatermarkSpec | None = None
