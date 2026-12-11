"""Listes numérotées animées (scène de lampe sur fond bleu-nuit), rendues par HyperFrames, déclarées en B-roll."""
import html
import math
import shutil
from pathlib import Path
from string import Template
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from clipper.assets import AssetError
from clipper.motion_render import WORK_DIR, render_composition_asset
from clipper.styles import Letterbox, Tones
from clipper.vocab import BrollLayout

CANVAS_WIDTH, CANVAS_HEIGHT = 1080, 1920
FONT_FILES = ("ariblk.ttf",)
GRAIN_CYCLE_S = 0.4
STRUCK_OPACITY = 0.45
REFERENCE_HEIGHT = 1090
MIN_SCALE = 0.7
LOW_SCORE = 3
TEMPLATE_FILE = Path(__file__).with_name("motion_list.html")


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ListItem(_Frozen):
    label: str = Field(min_length=1, max_length=6)
    title: str = Field(min_length=1, max_length=28)
    detail: str = Field(default="", max_length=44)
    at_s: float = Field(default=0.0, ge=0)
    score: float | None = Field(default=None, ge=0, le=10)
    score_text: str = Field(default="", max_length=14)
    struck_at_s: float | None = Field(default=None, ge=0)
    tone: Literal["green", "red"] = "green"


class MotionList(_Frozen):
    id: str = Field(pattern=r"^[a-z0-9_\-]+$")
    description: str = Field(min_length=1)
    layout: BrollLayout = "full"
    duration_s: float = Field(gt=0.5, le=20)
    intro: bool = True
    items: tuple[ListItem, ...] = Field(min_length=1, max_length=5)

    @model_validator(mode="after")
    def _items_fit_the_timeline(self) -> "MotionList":
        times = [item.at_s for item in self.items]
        if times != sorted(times):
            raise ValueError("les éléments doivent apparaître dans l'ordre de la liste")
        moments = [t for item in self.items for t in (item.at_s, item.struck_at_s) if t is not None]
        late = [t for t in moments if t >= self.duration_s]
        if late:
            raise ValueError(f"un élément apparaît après la fin de la liste ({self.duration_s:g} s)")
        return self


class MotionFile(_Frozen):
    lists: tuple[MotionList, ...] = Field(min_length=1)


def load_motion_file(path: Path) -> MotionFile:
    try:
        return MotionFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError, ValidationError) as exc:
        raise AssetError(f"listes animées illisibles ({path}) : {exc}") from exc


def band_height(letterbox: Letterbox | None) -> int:
    return CANVAS_HEIGHT if letterbox is None else letterbox.band(CANVAS_HEIGHT)[1]


def video_size(layout: BrollLayout, box_height: int) -> tuple[int, int]:
    """Taille de la vidéo : la zone d'image (cadre entier ou bande à barres), ou sa moitié haute pour top_half."""
    return CANVAS_WIDTH, box_height // 2 if layout == "top_half" else box_height


def _meter(item: ListItem) -> str:
    if item.score is None and not item.score_text:
        return ""
    is_low = item.score is None or item.score <= LOW_SCORE
    return (f'<div class="meter{" low" if is_low else ""}"><div class="bar"><div class="fill"></div></div>'
            f'<div class="score">{html.escape(item.score_text)}</div></div>')


def _row(spec: MotionList, index: int) -> str:
    item = spec.items[index]
    entering = spec.intro or item.at_s > 0
    classes = ["row", "enter" if entering else "", f"tone-{item.tone}"]
    styles = [f"--enter:{item.at_s:.3f}s", f"--score:{(item.score or 0) / 10:.3f}"]
    if item.struck_at_s is not None:
        classes.append("struck")
        styles.append(f"--struck:{item.struck_at_s:.3f}s")
    if item.score is not None:
        classes.append("scored")
    detail = f'<div class="detail">{html.escape(item.detail)}</div>' if item.detail else ""
    return (f'<div class="{" ".join(c for c in classes if c)}" style="{";".join(styles)}"><div class="row-body">'
            f'<div class="num">{html.escape(item.label)}</div><div class="text">'
            f'<div class="title"><span class="title-text">{html.escape(item.title)}</span><span class="strike"></span>'
            f'</div>{detail}{_meter(item)}</div></div></div>')


def list_html(spec: MotionList, tones: Tones, box_height: int = CANVAS_HEIGHT) -> str:
    width, height = video_size(spec.layout, box_height)
    label_chars = max(len(item.label) for item in spec.items)
    return Template(TEMPLATE_FILE.read_text(encoding="utf-8")).substitute(
        width=width, height=height, duration=f"{spec.duration_s:g}", title=html.escape(spec.description),
        layout=spec.layout, scale=f"{max(min(height / REFERENCE_HEIGHT, 1.0), MIN_SCALE):.3f}",
        label_chars=label_chars, grain_cycle=GRAIN_CYCLE_S, green=tones.green.color, red=tones.red.color,
        grain_repeat=max(1, math.floor(spec.duration_s / GRAIN_CYCLE_S)), struck_opacity=STRUCK_OPACITY,
        rows="\n        ".join(_row(spec, i) for i in range(len(spec.items))))


def _prepare_work_dir(spec: MotionList, work_dir: Path, fonts_dir: Path, tones: Tones, box_height: int) -> Path:
    missing = [name for name in FONT_FILES if not (fonts_dir / name).is_file()]
    if missing:
        raise AssetError(f"polices introuvables dans {fonts_dir} : {', '.join(missing)}")
    (work_dir / "fonts").mkdir(parents=True, exist_ok=True)
    for name in FONT_FILES:
        shutil.copy2(fonts_dir / name, work_dir / "fonts" / name)
    (work_dir / "index.html").write_text(list_html(spec, tones, box_height), encoding="utf-8")
    return work_dir


def render_motion_list(spec: MotionList, hyperframes: Path | None, assets_dir: Path, fonts_dir: Path, tones: Tones,
                       box_height: int = CANVAS_HEIGHT, replace: bool = False) -> Path:
    """Rend la liste en MP4 muet dans assets/broll et la déclare (licence « original ») ; renvoie le fichier."""
    return render_composition_asset(
        hyperframes, assets_dir, spec.id, spec.description, "original", None,
        f"Liste animée générée (HyperFrames, {WORK_DIR}/{spec.id}/index.html)",
        lambda work_dir: _prepare_work_dir(spec, work_dir, fonts_dir, tones, box_height), replace)
