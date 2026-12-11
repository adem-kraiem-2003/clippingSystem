import re
from pathlib import Path, PurePosixPath
from typing import Annotated, Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from clipper.project import RightsStatus
from clipper.styles import Fraction

CampaignName = Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
Platform = Literal["tiktok", "instagram", "youtube"]
ACCOUNT_MENTION = re.compile(r"@[\w.]+")


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class DurationRule(_Frozen):
    min_s: float = Field(gt=0)
    max_s: float = Field(gt=0)
    aim_min_s: float = Field(gt=0)
    aim_max_s: float = Field(gt=0)

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        if not self.min_s <= self.aim_min_s <= self.aim_max_s <= self.max_s:
            raise ValueError("durées : min_s ≤ aim_min_s ≤ aim_max_s ≤ max_s attendu")
        return self


class AudioRule(_Frozen):
    allow_music: bool
    allow_sfx: bool


class HookRule(_Frozen):
    max_start_s: float = Field(ge=0)
    min_visible_s: float = Field(gt=0)


class CornerZone(_Frozen):
    width: Fraction
    height: Fraction


class WatermarkRule(_Frozen):
    file: str
    x: Fraction
    y: Fraction
    width_fraction: float = Field(gt=0, le=1)
    min_width_fraction: float = Field(gt=0, le=1)
    corner_zone: CornerZone
    edge_margin: Fraction
    text_band_half: Fraction

    @field_validator("file")
    @classmethod
    def _relative_to_the_assets_folder(cls, value: str) -> str:
        path = PurePosixPath(value)
        if path.is_absolute() or ".." in path.parts or path.suffix.lower() != ".png":
            raise ValueError("file : chemin relatif au dossier des assets, sans « .. », terminé par .png")
        return value

    @model_validator(mode="after")
    def _width_is_not_below_the_minimum(self) -> Self:
        if self.width_fraction < self.min_width_fraction:
            raise ValueError("width_fraction ne peut pas être inférieure à min_width_fraction")
        return self


class WordRules(_Frozen):
    masked: tuple[str, ...]
    blocked: tuple[str, ...]

    @field_validator("masked", "blocked")
    @classmethod
    def _valid_patterns(cls, patterns: tuple[str, ...]) -> tuple[str, ...]:
        for pattern in patterns:
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ValueError(f"expression régulière invalide « {pattern} » : {exc}") from exc
        return patterns


class SubjectRule(_Frozen):
    min_share: float = Field(gt=0, le=1)
    warn_margin: float = Field(ge=0, lt=1)


class PostRule(_Frozen):
    bio: str = Field(min_length=1)
    mentions: dict[Platform, str] = Field(min_length=1)

    @field_validator("mentions")
    @classmethod
    def _are_account_mentions(cls, mentions: dict[Platform, str]) -> dict[Platform, str]:
        for platform, mention in mentions.items():
            if not ACCOUNT_MENTION.fullmatch(mention):
                raise ValueError(f"mentions.{platform} : « {mention} » n'est pas une mention de la forme @compte")
        return mentions


class Campaign(_Frozen):
    title: str = Field(min_length=1)
    rules_source: str = Field(min_length=1)
    allowed_sources: tuple[str, ...] = Field(min_length=1)
    allowed_rights: tuple[RightsStatus, ...] = Field(min_length=1)
    duration: DurationRule
    audio: AudioRule
    allow_broll: bool
    caption_presets: tuple[str, ...] = Field(min_length=1)
    words: WordRules
    hook: HookRule | None = None
    watermark: WatermarkRule | None = None
    subject: SubjectRule | None = None
    post: PostRule | None = None
    glossary: tuple[str, ...] = ()


class CampaignFile(_Frozen):
    campaigns: dict[CampaignName, Campaign]


def load_campaigns(path: Path) -> dict[str, Campaign]:
    return CampaignFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8"))).campaigns
