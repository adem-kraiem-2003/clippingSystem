"""Rendu des motions HyperFrames en vidéos WebM transparentes, mises en cache par le hash de leur contenu.

La clé couvre le gabarit (fichier HTML et CSS de base), les paramètres validés, la durée, la taille et les couleurs :
une motion inchangée n'est jamais rendue deux fois, une motion modifiée l'est automatiquement."""
import hashlib
import json
import shutil
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from clipper.assets import AssetError
from clipper.motion_templates import FONT_FILES, TEMPLATES_DIR, build_motion, production_page
from clipper.proc import run
from clipper.render_models import MotionSpec
from clipper.styles import Tones

CACHE_DIR = "motion_cache"
FPS = 30
TEMPLATE_VERSION = 1
RENDER_WORKERS = 2
FRAME_TOLERANCE = 1


def motion_key(template_id: str, params: dict, duration: float, size: tuple[int, int], tones: Tones) -> str:
    sources = [(TEMPLATES_DIR / "_base.css").read_text(encoding="utf-8"),
               (TEMPLATES_DIR / f"{template_id}.html").read_text(encoding="utf-8")]
    payload = {"template": template_id, "version": TEMPLATE_VERSION, "params": params, "duration": round(duration, 3),
               "size": list(size), "tones": [tones.green.color, tones.red.color],
               "sources": [hashlib.sha256(s.encode("utf-8")).hexdigest() for s in sources]}
    return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()[:20]


def cache_path(assets_dir: Path, key: str) -> Path:
    return assets_dir / CACHE_DIR / f"{key}.webm"


def _prepare(work_dir: Path, page: str, fonts_dir: Path) -> None:
    missing = [name for name in FONT_FILES if not (fonts_dir / name).is_file()]
    if missing:
        raise AssetError(f"polices introuvables dans {fonts_dir} : {', '.join(missing)}")
    (work_dir / "fonts").mkdir(parents=True, exist_ok=True)
    for name in FONT_FILES:
        shutil.copy2(fonts_dir / name, work_dir / "fonts" / name)
    (work_dir / "index.html").write_text(page, encoding="utf-8")


def _render_one(motion: MotionSpec, hyperframes: Path, fonts_dir: Path, tones: Tones) -> Path:
    target = Path(motion.asset)
    work_dir = target.parent / "work" / target.stem
    page = build_motion(motion.type, motion.params, motion.end - motion.start)
    _prepare(work_dir, production_page(motion.type, page, tones, motion.width, motion.height,
                                       motion.end - motion.start), fonts_dir)
    partial = target.with_name(f"{target.stem}.partial.webm")
    result = run([hyperframes, "render", "-o", partial, "--fps", FPS, "--format", "webm", "--quality", "high"],
                 cwd=work_dir)
    if result.returncode != 0 or not partial.is_file():
        partial.unlink(missing_ok=True)
        detail = (result.stderr or result.stdout).strip()[-600:]
        raise AssetError(f"rendu HyperFrames de la motion {motion.id} ({motion.type}) en échec : {detail}")
    partial.replace(target)
    return target


def missing_assets(motions: Sequence[MotionSpec]) -> list[MotionSpec]:
    """Motions HyperFrames dont la vidéo n'est pas encore dans le cache (une seule fois par clé)."""
    wanted: dict[str, MotionSpec] = {}
    for motion in motions:
        if motion.asset and not Path(motion.asset).is_file():
            wanted.setdefault(motion.asset, motion)
    return list(wanted.values())


def render_motion_assets(motions: Sequence[MotionSpec], hyperframes: Path | None, fonts_dir: Path, tones: Tones
                         ) -> list[Path]:
    """Rend les vidéos manquantes (au plus deux rendus HyperFrames en parallèle) et renvoie celles produites."""
    todo = missing_assets(motions)
    if not todo:
        return []
    if hyperframes is None or not hyperframes.is_file():
        raise AssetError("HyperFrames introuvable : renseigner paths.hyperframes_bin dans config/hardware.yaml")
    for motion in todo:
        Path(motion.asset).parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(RENDER_WORKERS) as pool:
        return list(pool.map(lambda m: _render_one(m, hyperframes, fonts_dir, tones), todo))


def asset_problems(probe: dict, motion: MotionSpec) -> list[str]:
    """Contrôle d'une vidéo de motion rendue : canal alpha, taille et nombre d'images attendus."""
    streams = [s for s in probe.get("streams", []) if s.get("codec_type") == "video"]
    if not streams:
        return [f"{motion.id} : aucune piste vidéo dans {motion.asset}"]
    video = streams[0]
    problems = []
    alpha = video.get("tags", {}).get("alpha_mode") == "1" or "a" in str(video.get("pix_fmt", "")).replace("yuv", "")
    if not alpha:
        problems.append(f"{motion.id} : pas de transparence dans {Path(motion.asset).name}")
    if (video.get("width"), video.get("height")) != (motion.width, motion.height):
        problems.append(f"{motion.id} : taille {video.get('width')}x{video.get('height')}, attendu "
                        f"{motion.width}x{motion.height}")
    expected = round((motion.end - motion.start) * FPS)
    frames = int(video.get("nb_read_frames") or video.get("nb_frames") or expected)
    if abs(frames - expected) > FRAME_TOLERANCE:
        problems.append(f"{motion.id} : {frames} images au lieu de {expected}")
    return problems
