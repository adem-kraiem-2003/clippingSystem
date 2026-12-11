import hashlib
from pathlib import Path
from typing import Annotated, Literal, Self, get_args

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator

from clipper.vocab import (
    Animation,
    BrollLayout,
    CaptionPresetName,
    Ease,
    Highlight,
    MusicVolume,
    OverlayStyleName,
    PositionName,
    ProfileName,
    SfxLevel,
    StrategyName,
    TextCase,
    Transition,
    ZoomStrength,
)

HexColor = Annotated[str, Field(pattern=r"^#[0-9A-Fa-f]{6}$")]
Fraction = Annotated[float, Field(ge=0, le=1)]
BoxColor = Literal["none", "dark", "accent", "light"]
TextColor = Literal["primary", "accent", "dark"]


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class SafeZone(_Frozen):
    top: Annotated[float, Field(ge=0, le=0.4)]
    bottom: Annotated[float, Field(ge=0, le=0.4)]
    left: Annotated[float, Field(ge=0, le=0.4)]
    right: Annotated[float, Field(ge=0, le=0.4)]


class Letterbox(_Frozen):
    top: Fraction
    height: Fraction
    background: HexColor

    @model_validator(mode="after")
    def _fits_in_the_frame(self) -> Self:
        if self.top + self.height > 1:
            raise ValueError("letterbox : la bande dépasse le bas de l'image")
        return self

    def band(self, frame_height: int) -> tuple[int, int]:
        """Position et hauteur en pixels de l'image dans un cadre de cette hauteur (hauteur paire : exigence de ffmpeg)."""
        return round(self.top * frame_height), round(self.height * frame_height / 2) * 2


class Identity(_Frozen):
    fonts_dir: Path
    caption_font: str
    overlay_font: str
    card_font: str
    safe_zone: SafeZone
    positions: dict[PositionName, Fraction]
    fit_foreground_y: Fraction
    fit_background_dim: Fraction
    letterbox: Letterbox | None = None
    box_opacity: Fraction
    shadow_opacity: Fraction
    progress_bar_px: int = Field(ge=1, le=60)


class ColorProfile(_Frozen):
    description: str
    primary: HexColor
    accent: HexColor
    stroke: HexColor
    shadow: HexColor
    box: HexColor
    card: HexColor
    card_text: HexColor


class ToneStyle(_Frozen):
    color: HexColor
    words: tuple[str, ...]
    patterns: tuple[str, ...] = ()


class Tones(_Frozen):
    green: ToneStyle
    red: ToneStyle


class CaptionPreset(_Frozen):
    description: str
    font_size: int = Field(ge=24, le=200)
    bold: bool
    stroke_px: float = Field(ge=0, le=20)
    shadow_px: float = Field(ge=0, le=20)
    case: TextCase
    max_words: int = Field(ge=1, le=8)
    max_chars: int = Field(ge=4, le=60)
    animation: Animation
    highlight: Highlight
    emphasis_scale: float = Field(ge=1, le=1.5)
    strip_punctuation: bool
    reveal: bool = False
    tones: bool = False


class OverlayStyle(_Frozen):
    description: str
    font_size: int = Field(ge=24, le=240)
    case: TextCase
    text_color: TextColor
    box: BoxColor
    box_padding_px: float = Field(ge=0, le=60)
    stroke_px: float = Field(ge=0, le=20)
    max_chars: int = Field(ge=1, le=160)
    font: str | None = None
    side_margin_px: int | None = Field(default=None, ge=0, le=300)
    tones: bool = False


class CardStyle(_Frozen):
    title_size: int = Field(ge=24, le=240)
    subtitle_size: int = Field(ge=16, le=160)
    max_title_chars: int = Field(ge=1)
    max_subtitle_chars: int = Field(ge=0)
    fade_s: float = Field(ge=0, le=1)
    title_y: dict[BrollLayout, Fraction]


class Strategy(_Frozen):
    description: str
    caption_presets: tuple[str, ...] = Field(min_length=1)
    zoom_min_spacing_s: float = Field(gt=0)
    max_zooms_per_min: float = Field(ge=0)
    max_sfx_per_min: float = Field(ge=0)
    max_overlays: int = Field(ge=0)
    transitions: tuple[Transition, ...] = Field(min_length=1)
    music: Literal["never", "optional", "recommended"]
    max_motions_per_min: float = Field(default=0, ge=0)
    motion_min_gap_s: float = Field(default=0, ge=0)
    max_motion_sfx_per_min: float = Field(default=0, ge=0)
    max_sfx_per_10s: int = Field(default=4, ge=0)
    sound_character: tuple[str, ...] = ()


class ZoomStyle(_Frozen):
    strengths: dict[ZoomStrength, Annotated[float, Field(ge=1, le=2)]]
    ease_s: dict[Ease, Annotated[float, Field(gt=0, le=3)]]
    hold_s: float = Field(gt=0)
    return_s: float = Field(gt=0)
    hard_min_spacing_s: float = Field(ge=0)
    punch_in: float = Field(ge=1, le=1.5)
    max_factor: float = Field(ge=1, le=2)


class NoiseReductionLevel(_Frozen):
    reduction_db: float = Field(gt=0, le=40)
    floor_db: float = Field(ge=-80, le=-20)


class SoundStyle(_Frozen):
    sfx_db: dict[SfxLevel, float]
    music_db: dict[MusicVolume, float]
    ducking_db: float = Field(le=0)
    duck_margin_s: float = Field(ge=0)
    duck_smooth_s: float = Field(gt=0)
    highpass_hz: float = Field(ge=0, le=300)
    true_peak_db: float = Field(le=0)
    noise_reduction: dict[Literal["light", "medium"], NoiseReductionLevel]


class Styles(_Frozen):
    identity: Identity
    profiles: dict[str, ColorProfile]
    caption_presets: dict[str, CaptionPreset]
    overlay_styles: dict[str, OverlayStyle]
    tones: Tones
    card: CardStyle
    strategies: dict[str, Strategy]
    zoom: ZoomStyle
    sound: SoundStyle

    @model_validator(mode="after")
    def _covers_the_vocabulary(self) -> Self:
        missing_eases = set(get_args(Ease)) - set(self.zoom.ease_s)
        if missing_eases:
            raise ValueError(f"zoom.ease_s : manquant(s) {sorted(missing_eases)}")
        expected = {"profiles": ProfileName, "caption_presets": CaptionPresetName,
                    "overlay_styles": OverlayStyleName, "strategies": StrategyName}
        for field, names in expected.items():
            defined = set(getattr(self, field))
            missing, unknown = set(get_args(names)) - defined, defined - set(get_args(names))
            if missing or unknown:
                raise ValueError(f"{field} : manquant(s) {sorted(missing)}, inconnu(s) {sorted(unknown)}")
        for name, strategy in self.strategies.items():
            unknown_presets = sorted(set(strategy.caption_presets) - set(self.caption_presets))
            if unknown_presets:
                raise ValueError(f"stratégie {name} : preset(s) de sous-titres inconnu(s) {unknown_presets}")
        missing_positions = set(get_args(PositionName)) - set(self.identity.positions)
        if missing_positions:
            raise ValueError(f"identity.positions : manquant(s) {sorted(missing_positions)}")
        return self


def load_styles(path: Path) -> Styles:
    return Styles.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))


def styles_hash(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()[:16]


def ass_color(hex_color: str, alpha: int = 0) -> str:
    red, green, blue = hex_color[1:3], hex_color[3:5], hex_color[5:7]
    return f"&H{alpha:02X}{blue}{green}{red}".upper()


def opacity_to_alpha(opacity: float) -> int:
    return round((1 - opacity) * 255)


def safe_text_width(styles: Styles, frame_width: int) -> int:
    zone = styles.identity.safe_zone
    return round(frame_width * (1 - 2 * max(zone.left, zone.right)))
