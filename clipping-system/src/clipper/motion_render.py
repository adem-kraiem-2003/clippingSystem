"""Rendu local d'une composition HyperFrames en vidéo B-roll muette, déclarée dans la bibliothèque."""
from collections.abc import Callable
from pathlib import Path

from clipper.assets import LIBRARY_FILE, AssetError, load_library
from clipper.broll_cut import append_broll_entry
from clipper.proc import run

FPS = 30
WORK_DIR = ".motion"


def render_composition_asset(hyperframes: Path | None, assets_dir: Path, asset_id: str, description: str,
                             license_: str, attribution: str | None, source: str,
                             prepare: Callable[[Path], None], replace: bool) -> Path:
    """Prépare le dossier de travail (`prepare`), rend `index.html` en MP4 dans assets/broll et le déclare."""
    if hyperframes is None or not hyperframes.is_file():
        raise AssetError("HyperFrames introuvable : renseigner paths.hyperframes_bin dans config/hardware.yaml")
    broll_dir = assets_dir / "broll"
    known = {asset.id for asset in load_library(assets_dir).broll}
    if asset_id in known and not replace:
        raise AssetError(f"le B-roll {asset_id} existe déjà (--replace pour refaire la vidéo)")
    work_dir = broll_dir / WORK_DIR / asset_id
    prepare(work_dir)
    output = broll_dir / f"{asset_id}.mp4"
    partial = broll_dir / f"{asset_id}.partial.mp4"
    result = run([hyperframes, "render", "-o", partial, "--fps", FPS, "--quality", "high"], cwd=work_dir)
    if result.returncode != 0 or not partial.is_file():
        partial.unlink(missing_ok=True)
        detail = (result.stderr or result.stdout).strip()[-600:]
        raise AssetError(f"rendu HyperFrames de {asset_id} en échec : {detail}")
    partial.replace(output)
    if asset_id not in known:
        append_broll_entry(broll_dir / LIBRARY_FILE, {
            "id": asset_id, "file": output.name, "kind": "video", "description": description,
            "license": license_, "source": source, "attribution": attribution})
    return output
