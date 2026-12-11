"""Bibliothèque des techniques de motion design (config/motions.yaml) et des rôles sonores qu'elles appellent."""
from pathlib import Path
from typing import Annotated, Literal, Self

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from clipper.assets import Library
from clipper.vocab import SfxLevel

CATALOG_FILE = "motions.yaml"
NO_FALLBACK = "none"
MotionId = Annotated[str, Field(pattern=r"^[a-z0-9_]+$")]
SoundRole = Annotated[str, Field(pattern=r"^[a-z]+\.[a-z_]+$")]
Input = Literal["text", "items", "values", "shape", "screen", "center", "cards", "title", "lines", "image", "asset",
                "mask"]


class CatalogError(Exception):
    pass


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class SfxCue(_Frozen):
    at: Literal["start", "item", "peak", "end"]
    roles: tuple[SoundRole, ...] = Field(min_length=1)
    level: SfxLevel = "subtle"


class MotionSfx(_Frozen):
    probability: float = Field(ge=0, le=1)
    cues: tuple[SfxCue, ...] = ()

    @model_validator(mode="after")
    def _cues_match_probability(self) -> Self:
        if self.probability > 0 and not self.cues:
            raise ValueError(f"probabilité de son {self.probability:g} sans son prévu (cues vide)")
        if self.probability == 0 and self.cues:
            raise ValueError("probabilité de son nulle mais des sons sont prévus")
        return self


class Motion(_Frozen):
    name: str = Field(min_length=1)
    status: Literal["planned", "partial", "available", "verified"]
    lot: str = Field(min_length=1)
    family: Literal["camera", "graphic", "text", "mask"]
    engine: Literal["compositor", "hyperframes", "ass", "library"]
    version: str = Field(default="1", min_length=1)
    verified_at: str | None = None
    prerequisites: tuple[str, ...] = ()
    limits: tuple[str, ...] = ()
    hypothesis: str = Field(min_length=1)
    purpose: str = Field(min_length=1)
    good_for: tuple[str, ...] = Field(min_length=1)
    avoid: tuple[str, ...] = ()
    inputs: tuple[Input, ...] = ()
    energy: tuple[str, ...] = Field(min_length=1)
    min_s: float = Field(ge=0)
    max_s: float = Field(gt=0)
    cooldown_s: float = Field(ge=0)
    face_cover: Literal["none", "partial", "full"]
    zone: Literal["top", "upper", "band", "lower"]
    sfx: MotionSfx
    fallback: str
    inspiration: tuple[str, ...] = ()

    @model_validator(mode="after")
    def _consistent(self) -> Self:
        if self.min_s > self.max_s:
            raise ValueError(f"min_s ({self.min_s:g}) dépasse max_s ({self.max_s:g})")
        if self.family == "mask" and "mask" not in self.inputs:
            raise ValueError("une motion de la famille mask demande le masque de la personne (inputs: [mask])")
        if self.status == "verified" and not self.verified_at:
            raise ValueError("une motion « verified » porte sa date de vérification (verified_at)")
        if self.status != "verified" and self.verified_at:
            raise ValueError("verified_at est réservé aux motions « verified »")
        return self


class Recipe(_Frozen):
    description: str = Field(min_length=1)
    inspiration: tuple[str, ...] = Field(min_length=1)
    prefer: tuple[str, ...] = Field(min_length=1)


class Catalog(_Frozen):
    beat_kinds: dict[MotionId, str]
    energies: tuple[str, ...] = Field(min_length=1)
    sound_roles: dict[SoundRole, str]
    creators: dict[MotionId, str]
    recipes: dict[MotionId, Recipe]
    motions: dict[MotionId, Motion]

    @model_validator(mode="after")
    def _references_exist(self) -> Self:
        problems = [problem for motion_id, motion in self.motions.items() for problem in self._motion_problems(
            motion_id, motion)]
        for name, recipe in self.recipes.items():
            unknown = sorted({*set(recipe.prefer) - set(self.motions), *set(recipe.inspiration) - set(self.creators)})
            if unknown:
                problems.append(f"recette {name} : référence(s) inconnue(s) {unknown}")
        if problems:
            raise ValueError(" ; ".join(problems))
        for motion_id in self.motions:
            fallback_chain(self, motion_id)
        return self

    def _motion_problems(self, motion_id: str, motion: Motion) -> list[str]:
        checks = (("type de passage inconnu", set(motion.good_for) - set(self.beat_kinds)),
                  ("énergie inconnue", set(motion.energy) - set(self.energies)),
                  ("créateur inconnu", set(motion.inspiration) - set(self.creators)),
                  ("rôle sonore inconnu", {r for cue in motion.sfx.cues for r in cue.roles} - set(self.sound_roles)))
        problems = [f"{motion_id} : {label} {sorted(unknown)}" for label, unknown in checks if unknown]
        if motion.fallback != NO_FALLBACK and motion.fallback not in self.motions:
            problems.append(f"{motion_id} : repli inconnu « {motion.fallback} »")
        return problems


def fallback_chain(catalog: Catalog, motion_id: str) -> list[str]:
    """Replis successifs d'une technique, jusqu'au premier « none » (sans la technique elle-même)."""
    chain: list[str] = []
    current = catalog.motions[motion_id].fallback
    while current != NO_FALLBACK:
        if current == motion_id or current in chain:
            raise ValueError(f"{motion_id} : boucle de replis {' → '.join([motion_id, *chain, current])}")
        chain.append(current)
        current = catalog.motions[current].fallback
    return chain


def load_catalog(path: Path) -> Catalog:
    try:
        return Catalog.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except OSError as exc:
        raise CatalogError(f"catalogue des motions illisible : {path} ({exc.strerror})") from exc
    except yaml.YAMLError as exc:
        raise CatalogError(f"catalogue des motions {path.name} : YAML invalide ({exc})") from exc
    except ValidationError as exc:
        raise CatalogError(f"catalogue des motions {path.name} : " + " ; ".join(
            f"{'.'.join(str(p) for p in err['loc'])} : {err['msg']}".lstrip(" :") for err in exc.errors())) from exc


def unknown_sound_roles(catalog: Catalog, library: Library) -> list[str]:
    return [f"{sound.id} : {role}" for sound in library.sfx for role in sound.roles if role not in catalog.sound_roles]


def missing_roles(catalog: Catalog, library: Library) -> list[str]:
    """Rôles sonores du catalogue qu'aucun son de la bibliothèque ne couvre encore."""
    covered = {role for sound in library.sfx for role in sound.roles}
    return [role for role in catalog.sound_roles if role not in covered]


def format_catalog(catalog: Catalog) -> str:
    lines = []
    for lot in dict.fromkeys(motion.lot for motion in catalog.motions.values()):
        lines.append(f"Lot {lot} :")
        for motion_id, motion in catalog.motions.items():
            if motion.lot == lot:
                lines.append(f"  {motion.name:<24} {motion.status:<9} {motion.family:<7} {motion.engine:<11} "
                             f"{motion.hypothesis}")
    return "\n".join(lines)
