"""Images d'illustration à halo vert : une photo de la bibliothèque en carte lumineuse, rendue par HyperFrames."""
import html
from pathlib import Path
from string import Template

import cv2
import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from clipper.assets import AssetError, BrollAsset, load_library
from clipper.motion_list import video_size
from clipper.motion_render import WORK_DIR, render_composition_asset
from clipper.styles import HexColor
from clipper.vocab import BrollLayout

CARD_MAX_WIDTH = 0.80
CARD_MAX_HEIGHT = 0.84
TEMPLATE_FILE = Path(__file__).with_name("motion_image.html")


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class HaloImage(_Frozen):
    id: str = Field(pattern=r"^[a-z0-9_\-]+$")
    description: str = Field(min_length=1)
    image: str = Field(pattern=r"^[a-z0-9_\-]+$")
    layout: BrollLayout = "top_half"
    duration_s: float = Field(gt=0.5, le=10)
    color: HexColor = "#2BFF6B"


class HaloFile(_Frozen):
    images: tuple[HaloImage, ...] = Field(min_length=1)


def load_halo_file(path: Path) -> HaloFile:
    try:
        return HaloFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError, ValidationError) as exc:
        raise AssetError(f"images à halo illisibles ({path}) : {exc}") from exc


def _still(assets_dir: Path, image_id: str) -> tuple[BrollAsset, Path]:
    found = next((asset for asset in load_library(assets_dir).broll if asset.id == image_id), None)
    if found is None or found.kind != "image":
        raise AssetError(f"image « {image_id} » absente de la bibliothèque de B-roll (kind image)")
    return found, assets_dir / "broll" / found.file


def card_size(photo: tuple[int, int], video: tuple[int, int]) -> tuple[int, int]:
    """Taille de la carte : la photo entière, au plus 80 % de la largeur et 84 % de la hauteur de la vidéo."""
    scale = min(CARD_MAX_WIDTH * video[0] / photo[0], CARD_MAX_HEIGHT * video[1] / photo[1])
    return round(photo[0] * scale), round(photo[1] * scale)


def halo_html(spec: HaloImage, photo_file: str, photo_size: tuple[int, int], box_height: int) -> str:
    width, height = video_size(spec.layout, box_height)
    card_w, card_h = card_size(photo_size, (width, height))
    red, green, blue = (int(spec.color[i:i + 2], 16) for i in (1, 3, 5))
    return Template(TEMPLATE_FILE.read_text(encoding="utf-8")).substitute(
        width=width, height=height, duration=f"{spec.duration_s:g}", title=html.escape(spec.description),
        layout=spec.layout, photo=html.escape(photo_file), card_w=card_w, card_h=card_h,
        card_x=(width - card_w) // 2, card_y=(height - card_h) // 2, color=spec.color, rgb=f"{red},{green},{blue}")


def _prepare_work_dir(spec: HaloImage, work_dir: Path, photo: Path, box_height: int) -> None:
    pixels = cv2.imread(str(photo), cv2.IMREAD_COLOR)
    if pixels is None:
        raise AssetError(f"image illisible : {photo}")
    work_dir.mkdir(parents=True, exist_ok=True)
    local = f"photo{photo.suffix.lower()}"
    (work_dir / local).write_bytes(photo.read_bytes())
    size = (pixels.shape[1], pixels.shape[0])
    (work_dir / "index.html").write_text(halo_html(spec, local, size, box_height), encoding="utf-8")


def render_halo_image(spec: HaloImage, hyperframes: Path | None, assets_dir: Path, box_height: int,
                      replace: bool = False) -> Path:
    """Rend l'image avec halo en MP4 muet dans assets/broll ; la vidéo garde la licence et la source de la photo."""
    still, photo = _still(assets_dir, spec.image)
    return render_composition_asset(
        hyperframes, assets_dir, spec.id, spec.description, still.license, still.attribution,
        f"Halo vert (HyperFrames, {WORK_DIR}/{spec.id}/index.html) sur « {still.id} » : {still.source}",
        lambda work_dir: _prepare_work_dir(spec, work_dir, photo, box_height), replace)

