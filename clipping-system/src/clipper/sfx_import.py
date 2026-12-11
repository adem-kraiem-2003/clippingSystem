"""Import de sons tiers à licence vérifiée (packs CC0 téléchargés avec l'accord de l'utilisateur) dans assets/sfx.

Chaque son choisi est converti en WAV mono 48 kHz, coupé si besoin, son instant d'attaque est mesuré, puis il est
déclaré dans assets/sfx/library.yaml avec sa licence et sa provenance exacte (pack, page, fichier d'origine)."""
import json
import re
import wave
from pathlib import Path

import numpy as np
import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from clipper.assets import LIBRARY_FILE, AssetError, SoundAsset, load_library
from clipper.proc import run_checked
from clipper.vocab import License, SfxCategory, SfxLevel

SAMPLE_RATE = 48000
ATTACK_FRACTION = 0.5
ENVELOPE_S = 0.005
HAS_SOUNDS = re.compile(r"^sounds:", re.MULTILINE)
EMPTY_SOUNDS = re.compile(r"^sounds:[ \t]*\[\][ \t]*$", re.MULTILINE)
THIRD_PARTY = ("cc0", "public-domain", "cc-by", "licensed", "user-owned")


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ImportItem(_Frozen):
    id: str = Field(pattern=r"^[a-z0-9_\-]+$")
    file: str = Field(min_length=1)
    category: SfxCategory
    roles: tuple[str, ...] = Field(min_length=1)
    intensity: SfxLevel = "subtle"
    character: tuple[str, ...] = ()
    context: str | None = None
    priority: int = Field(default=2, ge=1, le=3)
    start_s: float = Field(default=0.0, ge=0)
    duration_s: float | None = Field(default=None, gt=0, le=10)
    fade_out_s: float = Field(default=0.0, ge=0, le=2)


class ImportPack(_Frozen):
    name: str = Field(min_length=1)
    page: str = Field(pattern=r"^https://")
    folder: str = Field(min_length=1)
    items: tuple[ImportItem, ...] = Field(min_length=1)


class ImportFile(_Frozen):
    """Sélection de sons : `root` est relatif à assets/sfx (les packs y sont extraits, hors du dépôt git)."""
    root: str = Field(min_length=1)
    license: License
    attribution: str | None = None
    packs: tuple[ImportPack, ...] = Field(min_length=1)

    @model_validator(mode="after")
    def _third_party_licence(self) -> "ImportFile":
        if self.license not in THIRD_PARTY:
            raise ValueError(f"licence « {self.license} » : un son importé a une licence tierce vérifiée")
        if self.license == "cc-by" and not self.attribution:
            raise ValueError("licence cc-by : texte d'attribution obligatoire")
        ids = [item.id for pack in self.packs for item in pack.items]
        duplicates = sorted({i for i in ids if ids.count(i) > 1})
        if duplicates:
            raise ValueError(f"identifiants en double : {duplicates}")
        return self


def load_import_file(path: Path) -> ImportFile:
    try:
        return ImportFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError, ValidationError) as exc:
        raise AssetError(f"sélection de sons illisible ({path}) : {exc}") from exc


def attack_time(samples: np.ndarray, sample_rate: int) -> float:
    """Instant (s) où l'enveloppe atteint la moitié de son maximum : c'est ce moment qu'on cale sur l'image."""
    width = max(int(ENVELOPE_S * sample_rate), 1)
    envelope = np.convolve(np.abs(samples), np.ones(width) / width, mode="same")
    peak = float(envelope.max())
    if peak <= 0:
        return 0.0
    return round(int(np.argmax(envelope >= ATTACK_FRACTION * peak)) / sample_rate, 3)


def _read_mono(path: Path) -> np.ndarray:
    with wave.open(str(path)) as wav:
        return np.frombuffer(wav.readframes(wav.getnframes()), "<i2").astype(np.float32) / 32768


def _source(item: ImportItem, pack: ImportPack, root: Path) -> Path:
    folder = (root / pack.folder).resolve()
    path = (folder / item.file).resolve()
    if not path.is_relative_to(folder):
        raise AssetError(f"{item.id} : le fichier {item.file} sort du dossier du pack")
    if not path.is_file():
        raise AssetError(f"{item.id} : fichier introuvable {path}")
    return path


def convert(ffmpeg: Path, source: Path, item: ImportItem, target: Path) -> Path:
    command: list[object] = [ffmpeg, "-y", "-hide_banner", "-v", "error"]
    if item.start_s:
        command += ["-ss", f"{item.start_s:.3f}"]
    if item.duration_s:
        command += ["-t", f"{item.duration_s:.3f}"]
    command += ["-i", source, "-map", "0:a:0", "-ac", "1", "-ar", SAMPLE_RATE, "-c:a", "pcm_s16le"]
    if item.fade_out_s and item.duration_s:
        command += ["-af", f"afade=t=out:st={max(item.duration_s - item.fade_out_s, 0):.3f}:d={item.fade_out_s:.3f}"]
    temporary = target.with_name(f"{target.stem}.part.wav")
    run_checked([*command, temporary])
    temporary.replace(target)
    return target


def _entry(item: ImportItem, pack: ImportPack, spec: ImportFile, impact_s: float) -> dict:
    origin = f"{pack.name} ({pack.page}), fichier {item.file}"
    if item.start_s or item.duration_s:
        origin += f", extrait de {item.start_s:g} s" + (f" sur {item.duration_s:g} s" if item.duration_s else "")
    entry = {"id": item.id, "category": item.category, "file": f"{item.id}.wav", "license": spec.license,
             "source": origin, "attribution": spec.attribution, "roles": list(item.roles),
             "intensity": item.intensity, "character": list(item.character), "impact_s": impact_s,
             "context": item.context, "priority": item.priority}
    return {key: value for key, value in entry.items() if value is not None}


def append_sound_entries(manifest: Path, entries: list[dict]) -> None:
    original = manifest.read_text(encoding="utf-8") if manifest.is_file() else "sounds:\n"
    body = EMPTY_SOUNDS.sub("sounds:", original)
    if not HAS_SOUNDS.search(body):
        body = body.rstrip("\n") + "\nsounds:"
    lines = "".join("  - {" + ", ".join(f"{key}: {json.dumps(value, ensure_ascii=False)}" for key, value in e.items())
                    + "}\n" for e in entries)
    updated = body.rstrip("\n") + "\n" + lines
    try:
        for sound in (yaml.safe_load(updated) or {}).get("sounds") or []:
            SoundAsset.model_validate(sound)
    except (yaml.YAMLError, ValidationError) as exc:
        raise AssetError(f"entrées de sons refusées, bibliothèque inchangée : {exc}") from exc
    manifest.write_text(updated, encoding="utf-8")


def import_sounds(spec: ImportFile, assets_dir: Path, ffmpeg: Path) -> list[dict]:
    """Convertit et déclare les sons de la sélection qui ne sont pas encore dans la bibliothèque."""
    sfx_dir = assets_dir / "sfx"
    known = {sound.id for sound in load_library(assets_dir).sfx}
    root = sfx_dir / spec.root
    entries = []
    for pack in spec.packs:
        for item in pack.items:
            if item.id in known:
                continue
            target = convert(ffmpeg, _source(item, pack, root), item, sfx_dir / f"{item.id}.wav")
            entries.append(_entry(item, pack, spec, attack_time(_read_mono(target), SAMPLE_RATE)))
    if entries:
        append_sound_entries(sfx_dir / LIBRARY_FILE, entries)
    return entries
