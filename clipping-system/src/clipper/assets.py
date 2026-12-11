import wave
from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from clipper.synth import RECIPES, render_recipe
from clipper.vocab import License, SfxCategory, SfxLevel

LIBRARY_FILE = "library.yaml"
GENERATED_PREFIX = "generated:"
AssetKind = Literal["sfx", "music", "broll"]
AssetId = Annotated[str, Field(pattern=r"^[a-z0-9_\-]+$")]


class AssetError(Exception):
    pass


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class _Asset(_Frozen):
    id: AssetId
    file: str
    license: License
    source: str = Field(min_length=1)
    attribution: str | None = None


class SoundAsset(_Asset):
    """Effet sonore. `roles` : rôles du catalogue (config/motions.yaml) ; `impact_s` : instant de l'attaque dans le
    fichier, aligné sur l'événement visuel ; `priority` : 1 l'emporte sur 3 quand deux sons se gênent."""
    category: SfxCategory
    roles: tuple[str, ...] = ()
    intensity: SfxLevel | None = None
    character: tuple[str, ...] = ()
    impact_s: float = Field(default=0.0, ge=0)
    context: str | None = None
    priority: int = Field(default=2, ge=1, le=3)


class MusicAsset(_Asset):
    moods: tuple[str, ...] = Field(min_length=1)


class BrollAsset(_Asset):
    kind: Literal["image", "video"]
    description: str = Field(min_length=1)


class Library(_Frozen):
    root: Path
    sfx: tuple[SoundAsset, ...]
    music: tuple[MusicAsset, ...]
    broll: tuple[BrollAsset, ...]


def _read_manifest(path: Path, key: str) -> list[dict]:
    if not path.is_file():
        return []
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return data.get(key) or []


def load_library(assets_dir: Path) -> Library:
    try:
        return Library(root=assets_dir,
                       sfx=tuple(_read_manifest(assets_dir / "sfx" / LIBRARY_FILE, "sounds")),
                       music=tuple(_read_manifest(assets_dir / "music" / LIBRARY_FILE, "tracks")),
                       broll=tuple(_read_manifest(assets_dir / "broll" / LIBRARY_FILE, "items")))
    except ValidationError as exc:
        raise AssetError(f"bibliothèque d'assets invalide ({assets_dir}) : {exc}") from exc


def asset_path(library: Library, kind: AssetKind, asset: _Asset) -> Path:
    return library.root / kind / asset.file


def asset_problems(asset: _Asset, directory: Path) -> list[str]:
    problems = []
    if not (directory / asset.file).is_file():
        hint = " (lancer `clipper assets init`)" if asset.source.startswith(GENERATED_PREFIX) else ""
        problems.append(f"{asset.id} : fichier introuvable {directory / asset.file}{hint}")
    if asset.license == "cc-by" and not asset.attribution:
        problems.append(f"{asset.id} : licence cc-by sans texte d'attribution")
    if asset.license in ("licensed", "user-owned", "cc0", "cc-by", "public-domain") and \
            asset.source.startswith(GENERATED_PREFIX):
        problems.append(f"{asset.id} : licence {asset.license} incohérente avec une source générée")
    return problems


def find_sfx(library: Library, category: str, variant: str | None, avoid: Sequence[str] = ()) -> SoundAsset:
    """Son d'une catégorie : la variante demandée, sinon le premier de la bibliothèque. `avoid` : sons entendus il y a
    peu ; le premier son disponible (fichier présent) qui n'y figure pas est alors préféré, pour varier."""
    candidates = [s for s in library.sfx if s.category == category]
    if variant is not None:
        chosen = next((s for s in candidates if s.id == variant), None)
        if chosen is None:
            raise AssetError(f"effet sonore {variant} absent de la catégorie {category} "
                             f"(disponibles : {', '.join(s.id for s in candidates) or 'aucun'})")
        return chosen
    if not candidates:
        raise AssetError(f"aucun effet sonore de catégorie {category} dans la bibliothèque")
    fresh = [s for s in candidates if s.id not in avoid and (library.root / "sfx" / s.file).is_file()]
    return fresh[0] if avoid and fresh else candidates[0]


def find_music(library: Library, track_id: str) -> MusicAsset:
    track = next((t for t in library.music if t.id == track_id), None)
    if track is None:
        raise AssetError(f"musique {track_id} absente de la bibliothèque "
                         f"(disponibles : {', '.join(t.id for t in library.music) or 'aucune'})")
    return track


def find_broll(library: Library, asset_id: str) -> BrollAsset:
    item = next((b for b in library.broll if b.id == asset_id), None)
    if item is None:
        raise AssetError(f"B-roll {asset_id} absent de la bibliothèque "
                         f"(disponibles : {', '.join(b.id for b in library.broll) or 'aucun'})")
    return item


def write_wav(path: Path, samples: np.ndarray, sample_rate: int) -> None:
    pcm = (np.clip(samples, -1.0, 1.0) * 32767).astype("<i2")
    temporary = path.with_name(f"{path.name}.tmp")
    with wave.open(str(temporary), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(pcm.tobytes())
    temporary.replace(path)


def generate_missing(library: Library, sample_rate: int,
                     kinds: Sequence[AssetKind] = ("sfx", "music")) -> list[Path]:
    written = []
    for kind in kinds:
        for asset in getattr(library, kind):
            recipe = asset.source.removeprefix(GENERATED_PREFIX)
            path = asset_path(library, kind, asset)
            if not asset.source.startswith(GENERATED_PREFIX) or path.is_file():
                continue
            if recipe not in RECIPES:
                raise AssetError(f"{asset.id} : recette de synthèse inconnue « {recipe} »")
            path.parent.mkdir(parents=True, exist_ok=True)
            write_wav(path, render_recipe(recipe, sample_rate), sample_rate)
            written.append(path)
    return written


def sound_duration(path: Path) -> float | None:
    """Durée d'un WAV en secondes (None si le fichier manque ou n'est pas un WAV lisible)."""
    try:
        with wave.open(str(path)) as wav:
            return wav.getnframes() / wav.getframerate()
    except (OSError, wave.Error, EOFError):
        return None


def _detail(asset: _Asset, directory: Path) -> str:
    if isinstance(asset, SoundAsset):
        duration = sound_duration(directory / asset.file)
        length = f"{duration:.2f} s" if duration is not None else "? s"
        return f"{asset.category} {length} {', '.join(asset.roles)}"
    return ", ".join(getattr(asset, "moods", ())) or getattr(asset, "description", "")


def library_report(library: Library) -> str:
    lines = []
    for kind, label in (("sfx", "Effets sonores"), ("music", "Musiques"), ("broll", "B-roll")):
        assets = getattr(library, kind)
        lines.append(f"{label} ({len(assets)}) :")
        for asset in assets:
            problems = asset_problems(asset, library.root / kind)
            status = "ok" if not problems else "; ".join(problems)
            lines.append(f"  {asset.id:<20} {_detail(asset, library.root / kind):<40} licence {asset.license:<13} "
                         f"{status}")
    return "\n".join(lines)
