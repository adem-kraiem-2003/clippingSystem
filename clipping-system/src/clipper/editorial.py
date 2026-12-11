import re
from collections.abc import Iterable
from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

from clipper.project import ProjectError

EDITORIAL_FILE = "editorial.yaml"
CONTEXT_LEVELS = ("none", "low", "medium", "high")


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class EditorialBlocking(_Frozen):
    max_context_needed: Literal["none", "low", "medium", "high"]
    claim_patterns: tuple[str, ...]

    @field_validator("claim_patterns")
    @classmethod
    def _valid_patterns(cls, patterns: tuple[str, ...]) -> tuple[str, ...]:
        for pattern in patterns:
            try:
                re.compile(pattern)
            except re.error as exc:
                raise ValueError(f"expression régulière invalide « {pattern} » : {exc}") from exc
        return patterns


class EditorialProfile(_Frozen):
    title: str = Field(min_length=1)
    priorities: tuple[str, ...] = Field(min_length=1)
    selection_rules: tuple[str, ...] = Field(min_length=1)
    blocking: EditorialBlocking
    execution: tuple[str, ...] = ()


class EditorialFile(_Frozen):
    profiles: dict[str, EditorialProfile] = Field(min_length=1)


def load_editorial(path: Path) -> dict[str, EditorialProfile]:
    try:
        return EditorialFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8"))).profiles
    except OSError as exc:
        raise ProjectError(f"profils éditoriaux illisibles : {path} ({exc.strerror})") from exc
    except ValidationError as exc:
        raise ProjectError(f"{path.name} : " + " ; ".join(
            f"{'.'.join(str(p) for p in err['loc'])} : {err['msg']}" for err in exc.errors())) from exc


def editorial_profile(profiles: dict[str, EditorialProfile], name: str) -> EditorialProfile:
    if name not in profiles:
        raise ProjectError(f"profil éditorial inconnu : {name} (profils : {', '.join(profiles)})")
    return profiles[name]


def claim_violations(profile: EditorialProfile, texts: Iterable[str]) -> list[str]:
    found = []
    for text in texts:
        for pattern in profile.blocking.claim_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                found.append(f"promesse interdite « {match.group(0)} » dans « {text[:60]} »")
    return found


def context_too_high(profile: EditorialProfile, level: str) -> bool:
    return CONTEXT_LEVELS.index(level) > CONTEXT_LEVELS.index(profile.blocking.max_context_needed)
