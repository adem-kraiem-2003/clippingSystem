import hashlib
import shutil
from pathlib import Path
from typing import Literal, NamedTuple

import cv2
import numpy as np

from clipper.assets import AssetError
from clipper.campaigns import WatermarkRule
from clipper.jsonio import read_json, write_json_atomic
from clipper.proc import run_checked
from clipper.project import now_iso
from clipper.render_models import WatermarkSpec

FRAME_WIDTH, FRAME_HEIGHT = 1080, 1920
MIN_TRANSPARENT_SHARE = 0.3
TRANSPARENT_ALPHA = 8
CORE_ALPHA = 0.6
BACKGROUND_ALPHA = 0.02
MASK_PAD_PX = 24
PLACEHOLDER_SIZE = (1000, 260)
PLACEHOLDER_TEXT = "YT\\: @mpj"
Origin = Literal["official", "placeholder", "unverified"]
INSTALL_HINT = "installer le fichier officiel avec `clipper campaign watermark <campagne> --file <png>`"


class WatermarkError(AssetError):
    pass


class WatermarkFile(NamedTuple):
    path: Path
    sha256: str
    image: np.ndarray
    origin: Origin


class Placement(NamedTuple):
    left: float
    top: float
    right: float
    bottom: float


class Resolution(NamedTuple):
    spec: WatermarkSpec
    errors: list[str]
    warnings: list[str]


class ContrastMasks(NamedTuple):
    core: np.ndarray
    background: np.ndarray
    polarity: float
    pad: int


def manifest_path(assets_dir: Path, rule: WatermarkRule) -> Path:
    return (assets_dir / rule.file).with_suffix(".json")


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_rgba(path: Path) -> np.ndarray:
    try:
        image = cv2.imdecode(np.fromfile(str(path), np.uint8), cv2.IMREAD_UNCHANGED)
    except OSError as exc:
        raise WatermarkError(f"filigrane illisible : {path} ({exc.strerror})") from exc
    if image is None:
        raise WatermarkError(f"filigrane illisible : {path} (PNG attendu)")
    if image.ndim != 3 or image.shape[2] != 4:
        raise WatermarkError(f"filigrane sans transparence : {path.name} doit être un PNG avec canal alpha")
    if image.dtype != np.uint8:
        image = (image.astype(np.float32) * 255 / np.iinfo(image.dtype).max).round().astype(np.uint8)
    share = float(np.mean(image[:, :, 3] <= TRANSPARENT_ALPHA))
    if share < MIN_TRANSPARENT_SHARE:
        raise WatermarkError(f"{path.name} : fond non transparent ({share:.0%} de pixels transparents), le brief "
                             "interdit de poser le filigrane sur un fond blanc")
    return image


def _origin(assets_dir: Path, rule: WatermarkRule, digest: str) -> Origin:
    path = manifest_path(assets_dir, rule)
    if not path.is_file():
        return "unverified"
    manifest = read_json(path)
    return manifest["origin"] if manifest.get("sha256") == digest and manifest.get("origin") in (
        "official", "placeholder") else "unverified"


def load_watermark(assets_dir: Path, rule: WatermarkRule) -> WatermarkFile:
    path = assets_dir / rule.file
    if not path.is_file():
        raise WatermarkError(f"filigrane introuvable : {path} ({INSTALL_HINT})")
    digest = file_digest(path)
    return WatermarkFile(path, digest, read_rgba(path), _origin(assets_dir, rule, digest))


def _write_manifest(assets_dir: Path, rule: WatermarkRule, digest: str, origin: Origin, source: str) -> None:
    write_json_atomic(manifest_path(assets_dir, rule), {"sha256": digest, "origin": origin, "source": source,
                                                        "installed_at": now_iso()})


def install_watermark(assets_dir: Path, rule: WatermarkRule, source: Path) -> WatermarkFile:
    if not source.is_file():
        raise WatermarkError(f"fichier introuvable : {source}")
    read_rgba(source)
    target = assets_dir / rule.file
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    _write_manifest(assets_dir, rule, file_digest(target), "official", str(source))
    return load_watermark(assets_dir, rule)


def write_placeholder(ffmpeg: Path, font_file: Path, assets_dir: Path, rule: WatermarkRule) -> WatermarkFile:
    target = assets_dir / rule.file
    if target.is_file() and _origin(assets_dir, rule, file_digest(target)) == "official":
        raise WatermarkError("le fichier officiel est déjà installé : le remplacer par une version de substitution "
                             "est refusé")
    width, height = PLACEHOLDER_SIZE
    font = font_file.as_posix().replace(":", "\\:")
    graph = (f"color=c=black:s={width}x{height}:d=1,format=gray,"
             f"drawtext=fontfile='{font}':text='{PLACEHOLDER_TEXT}':fontsize=150:fontcolor=white:borderw=3:"
             "bordercolor=white:x=(w-text_w)/2:y=(h-text_h)/2,split=2[text][glow_in];"
             "[glow_in]gblur=sigma=14,lut=y=val*0.8[glow];[text][glow]blend=all_mode=lighten[alpha];"
             f"color=c=white:s={width}x{height}:d=1,format=rgb24[base];[base][alpha]alphamerge[out]")
    target.parent.mkdir(parents=True, exist_ok=True)
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-filter_complex", graph, "-map", "[out]",
                 "-frames:v", "1", target])
    _write_manifest(assets_dir, rule, file_digest(target), "placeholder", "généré localement pour les aperçus")
    return load_watermark(assets_dir, rule)


def placement(rule: WatermarkRule, aspect: float) -> Placement:
    width = rule.width_fraction
    height = width * FRAME_WIDTH / aspect / FRAME_HEIGHT
    return Placement(rule.x - width / 2, rule.y - height / 2, rule.x + width / 2, rule.y + height / 2)


def _overlaps(box: Placement, other: Placement) -> bool:
    return box.left < other.right and box.right > other.left and box.top < other.bottom and box.bottom > other.top


def placement_problems(rule: WatermarkRule, box: Placement) -> list[str]:
    margin, corner = rule.edge_margin, rule.corner_zone
    problems = []
    if box.left < margin or box.top < margin or box.right > 1 - margin or box.bottom > 1 - margin:
        problems.append("filigrane trop près du bord de l'image ou coupé par le cadre")
    corners = [Placement(0, 0, corner.width, corner.height), Placement(1 - corner.width, 0, 1, corner.height),
               Placement(0, 1 - corner.height, corner.width, 1), Placement(1 - corner.width, 1 - corner.height, 1, 1)]
    if any(_overlaps(box, zone) for zone in corners):
        problems.append("filigrane dans un des quatre angles de l'image : interdit par la campagne")
    return problems


def resolve_watermark(assets_dir: Path, rule: WatermarkRule) -> Resolution:
    asset = load_watermark(assets_dir, rule)
    height, width = asset.image.shape[:2]
    box = placement(rule, width / height)
    warnings = []
    if width < rule.width_fraction * FRAME_WIDTH:
        warnings.append(f"filigrane de {width} px affiché à {round(rule.width_fraction * FRAME_WIDTH)} px en "
                        "1080x1920 : il sera agrandi et flou")
    spec = WatermarkSpec(file=str(asset.path), sha256=asset.sha256, origin=asset.origin, aspect=width / height,
                         width_fraction=rule.width_fraction, left=box.left, top=box.top, right=box.right,
                         bottom=box.bottom)
    return Resolution(spec, placement_problems(rule, box), warnings)


def displayed_size(spec: WatermarkSpec, frame_width: int) -> tuple[int, int]:
    width = round(spec.width_fraction * frame_width)
    return width, round(width / spec.aspect)


def overlay_input(spec: WatermarkSpec, fps: float) -> list[str]:
    return ["-loop", "1", "-framerate", f"{fps:g}", "-i", spec.file]


def overlay_graph(text_filter: str, tail_filter: str, spec: WatermarkSpec, width: int, height: int,
                  input_index: int) -> str:
    mark_width, mark_height = displayed_size(spec, width)
    x, y = round(spec.left * width), round(spec.top * height)
    return (f"[0:v]{text_filter}[text];[{input_index}:v]scale={mark_width}:{mark_height}:flags=lanczos,format=rgba"
            f"[mark];[text][mark]overlay=x={x}:y={y}:format=auto:shortest=1,{tail_filter}[video]")


def contrast_masks(spec: WatermarkSpec, width: int, height: int) -> ContrastMasks:
    image = read_rgba(Path(spec.file))
    mark_width, mark_height = displayed_size(spec, width)
    resized = cv2.resize(image, (mark_width, mark_height), interpolation=cv2.INTER_AREA)
    pad = min(MASK_PAD_PX * width // FRAME_WIDTH, round(width * 0.02))
    alpha = np.zeros((mark_height + 2 * pad, mark_width + 2 * pad), np.float32)
    alpha[pad:pad + mark_height, pad:pad + mark_width] = resized[:, :, 3] / 255.0
    luma = np.zeros_like(alpha)
    luma[pad:pad + mark_height, pad:pad + mark_width] = cv2.cvtColor(resized[:, :, :3], cv2.COLOR_BGR2GRAY)
    core = alpha >= min(CORE_ALPHA, 0.8 * float(alpha.max()))
    polarity = 1.0 if float(luma[core].mean()) >= 128 else -1.0
    return ContrastMasks(core, alpha <= BACKGROUND_ALPHA, polarity, pad)
