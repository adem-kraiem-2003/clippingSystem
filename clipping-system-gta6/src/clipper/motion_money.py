"""Effet « argent » : billets, pièces et grand « $ » qui jaillissent d'un coup, sur fond noir (superposition)."""
import math
import random
import shutil
from pathlib import Path
from string import Template
from typing import NamedTuple

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from clipper.assets import AssetError
from clipper.motion_list import FONT_FILES, video_size
from clipper.motion_render import WORK_DIR, render_composition_asset

ORIGIN_Y = 0.62
FAN_DEGREES = (-160.0, -20.0)
SPEED_WIDTHS = (0.22, 0.58)
FALL_HEIGHT = 0.8
SPIN_DEGREES = 200.0
START_DELAY_S = 0.12
SIZE_RANGE = (0.6, 1.0)
TEMPLATE_FILE = Path(__file__).with_name("motion_money.html")


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class MoneyBurst(_Frozen):
    id: str = Field(pattern=r"^[a-z0-9_\-]+$")
    description: str = Field(min_length=1)
    duration_s: float = Field(default=1.4, gt=0.5, le=5)
    bills: int = Field(default=14, ge=0, le=60)
    coins: int = Field(default=8, ge=0, le=40)
    seed: int = 7


class MoneyFile(_Frozen):
    bursts: tuple[MoneyBurst, ...] = Field(min_length=1)


class Particle(NamedTuple):
    kind: str
    x0: int
    y0: int
    x1: int
    y1: int
    x2: int
    y2: int
    spin1: int
    spin2: int
    delay_s: float
    size: float


def load_money_file(path: Path) -> MoneyFile:
    try:
        return MoneyFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError, ValidationError) as exc:
        raise AssetError(f"effets argent illisibles ({path}) : {exc}") from exc


def particles(spec: MoneyBurst, width: int, height: int) -> list[Particle]:
    """Billets et pièces tirés en éventail vers le haut depuis le bas de l'image, puis qui retombent (graine fixe).

    x1, y1 : sommet du vol ; x2, y2 : fin de la chute ; tous en pixels absolus dans la vidéo."""
    rng = random.Random(spec.seed)
    result = []
    for kind in ["bill"] * spec.bills + ["coin"] * spec.coins:
        angle = math.radians(rng.uniform(*FAN_DEGREES))
        speed = rng.uniform(*SPEED_WIDTHS) * width
        x0, y0 = round(width / 2 + rng.uniform(-60, 60)), round(ORIGIN_Y * height)
        reach_x, reach_y = speed * math.cos(angle), speed * math.sin(angle)
        spin = rng.uniform(-SPIN_DEGREES, SPIN_DEGREES)
        result.append(Particle(
            kind, x0, y0, round(x0 + reach_x), round(y0 + reach_y), round(x0 + reach_x * 1.15),
            round(y0 + reach_y + FALL_HEIGHT * height), round(spin), round(spin + rng.uniform(-160, 160)),
            round(rng.uniform(0, START_DELAY_S), 3), round(rng.uniform(*SIZE_RANGE), 2)))
    return result


def _particle_html(item: Particle) -> str:
    style = (f"--x0:{item.x0}px;--y0:{item.y0}px;--x1:{item.x1}px;--y1:{item.y1}px;--x2:{item.x2}px;--y2:{item.y2}px;"
             f"--r1:{item.spin1}deg;--r2:{item.spin2}deg;--d:{item.delay_s}s;--s:{item.size}")
    return f'<div class="p {item.kind}" style="{style}"><span>$</span></div>'


def money_html(spec: MoneyBurst, box_height: int) -> str:
    width, height = video_size("overlay", box_height)
    return Template(TEMPLATE_FILE.read_text(encoding="utf-8")).substitute(
        width=width, height=height, duration=f"{spec.duration_s:g}", title=spec.description,
        mega_y=round(0.4 * height), items="\n      ".join(_particle_html(p) for p in particles(spec, width, height)))


def _prepare_work_dir(spec: MoneyBurst, work_dir: Path, fonts_dir: Path, box_height: int) -> None:
    missing = [name for name in FONT_FILES if not (fonts_dir / name).is_file()]
    if missing:
        raise AssetError(f"polices introuvables dans {fonts_dir} : {', '.join(missing)}")
    (work_dir / "fonts").mkdir(parents=True, exist_ok=True)
    for name in FONT_FILES:
        shutil.copy2(fonts_dir / name, work_dir / "fonts" / name)
    (work_dir / "index.html").write_text(money_html(spec, box_height), encoding="utf-8")


def render_money_burst(spec: MoneyBurst, hyperframes: Path | None, assets_dir: Path, fonts_dir: Path,
                       box_height: int, replace: bool = False) -> Path:
    """Rend l'effet en MP4 muet sur fond noir (à poser en `layout: overlay`) et le déclare (licence « original »)."""
    return render_composition_asset(
        hyperframes, assets_dir, spec.id, spec.description, "original", None,
        f"Effet argent généré (HyperFrames, {WORK_DIR}/{spec.id}/index.html)",
        lambda work_dir: _prepare_work_dir(spec, work_dir, fonts_dir, box_height), replace)
