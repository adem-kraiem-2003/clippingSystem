"""Maquettes des motions : chaque technique jouée sur une image réelle d'un clip, dans le cadre à barres noires, avec
son nom, son hypothèse et les instants où tombent ses sons. Elles servent à valider les interprétations avant tout
branchement dans un plan d'édition."""
import html
import shutil
from collections.abc import Sequence
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from string import Template
from typing import NamedTuple

import yaml
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from clipper.assets import AssetError
from clipper.motion_catalog import Catalog, Motion
from clipper.motion_templates import (
    CAMERA_TEMPLATES,
    FONT_FILES,
    HALF_TEMPLATES,
    MotionPage,
    base_css,
    build_motion,
    stage_size,
)
from clipper.probe import probe_media
from clipper.proc import run, run_checked
from clipper.sheets import moments_sheet
from clipper.styles import Letterbox, Tones

FRAME_WIDTH, FRAME_HEIGHT = 1080, 1920
FPS = 30
BACKDROPS = ("backdrop_a", "backdrop_b")
PIXEL_BLOCK = 20
SHEET_COLUMNS = 4
SHEET_WIDTH = 270
TRACK_MARGIN = 60
FACE_HEADROOM = 0.38
CAPTION_Y = 0.575
HALF_CAPTION_FROM_BOTTOM = 110
RENDER_WORKERS = 2
OUTPUT_DIR = Path("previews") / "motion_mockups"
MOCKUP_FILE = Path("edit") / "motion_mockups.yaml"
EVENT_COLOURS = {"start": "#ffffff", "item": "#2bff6b", "peak": "#ffe14d", "end": "#ff8a00"}


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Backdrop(_Frozen):
    """Image d'un clip brut ; `x`, `y` : centre du visage (fractions de l'image source, cf. edit/analysis/*.tracking.json)."""
    clip: str = Field(pattern=r"^clip_\d{3}$")
    at_s: float = Field(ge=0)
    x: float = Field(default=0.5, ge=0, le=1)
    y: float = Field(default=0.3, ge=0, le=1)


class MockupSample(_Frozen):
    duration_s: float = Field(gt=0.8, le=12)
    params: dict


class MockupFile(_Frozen):
    backdrop_a: Backdrop
    backdrop_b: Backdrop
    caption: str = Field(default="", max_length=14)
    motions: dict[str, MockupSample] = Field(min_length=1)


class Mockup(NamedTuple):
    motion_id: str
    video: Path
    duration_s: float
    page: MotionPage


def load_mockup_file(path: Path) -> MockupFile:
    try:
        return MockupFile.model_validate(yaml.safe_load(path.read_text(encoding="utf-8")))
    except (OSError, yaml.YAMLError, ValidationError) as exc:
        raise AssetError(f"maquettes illisibles ({path}) : {exc}") from exc


def face_crop(source_size: tuple[int, int], target_size: tuple[int, int], x: float, y: float
              ) -> tuple[int, int, int, int]:
    """Découpe (largeur, hauteur, gauche, haut) de l'image source au rapport voulu, le visage en `x` et un peu au-dessus
    du milieu en hauteur, sans sortir de l'image."""
    width, height = source_size
    aspect = target_size[0] / target_size[1]
    crop_w, crop_h = min(round(height * aspect), width), min(height, round(width / aspect))
    left = min(max(round(x * width - crop_w / 2), 0), width - crop_w)
    top = min(max(round(y * height - FACE_HEADROOM * crop_h), 0), height - crop_h)
    return crop_w, crop_h, left, top


def _still(ffmpeg: Path, source: Path, at_s: float, crop: tuple[int, int, int, int], size: tuple[int, int],
           target: Path) -> Path:
    crop_w, crop_h, left, top = crop
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-ss", f"{at_s:.3f}", "-i", source, "-frames:v", "1",
                 "-vf", f"crop={crop_w}:{crop_h}:{left}:{top},scale={size[0]}:{size[1]}", "-q:v", "2", target])
    return target


def extract_backdrops(ffmpeg: Path, ffprobe: Path, project_dir: Path, spec: MockupFile, band_size: tuple[int, int],
                      out_dir: Path) -> dict[str, Path]:
    """Images fixes des clips bruts au format de la bande, le plan recadré pour la moitié basse (présentateur sous une
    motion de demi-bande) et une version pixellisée de la première."""
    out_dir.mkdir(parents=True, exist_ok=True)
    width, height = band_size
    low_size = (width, height // 2)
    written = {}
    for name in BACKDROPS:
        backdrop: Backdrop = getattr(spec, name)
        source = project_dir / "clips_raw" / f"{backdrop.clip}_source.mp4"
        if not source.is_file():
            raise AssetError(f"clip brut introuvable pour la maquette : {source}")
        media = probe_media(ffprobe, source)
        source_size = (media.width, media.height)
        written[name] = _still(ffmpeg, source, backdrop.at_s, face_crop(source_size, band_size, backdrop.x, backdrop.y),
                               band_size, out_dir / f"{name}.jpg")
        if name == "backdrop_a":
            written["backdrop_low"] = _still(ffmpeg, source, backdrop.at_s,
                                             face_crop(source_size, low_size, backdrop.x, backdrop.y), low_size,
                                             out_dir / "backdrop_low.jpg")
    pixel = out_dir / "backdrop_pix.jpg"
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", written["backdrop_a"], "-vf",
                 f"scale={width // PIXEL_BLOCK}:-2:flags=area,scale={width}:{height}:flags=neighbor", "-q:v", "2",
                 pixel])
    written["backdrop_pix"] = pixel
    return written


def _timeline(page: MotionPage, duration: float) -> str:
    return "".join(f'<div class="mk-tick" style="left:{100 * event.t / duration:.2f}%;--c:{EVENT_COLOURS[event.at]}">'
                   f'<i></i><span>{event.at}</span></div>' for event in page.events)


def _sound_legend(motion: Motion) -> str:
    cues = [f"{cue.at} → {' / '.join(cue.roles)}" for cue in motion.sfx.cues]
    return "son : " + (" · ".join(cues) if cues else "aucun (motion muette)")


def mockup_html(motion_id: str, motion: Motion, page: MotionPage, duration: float, index: int, total: int,
                tones: Tones, letterbox: Letterbox, caption: str) -> str:
    """Page de maquette 1080x1920 : nom et hypothèse dans la barre du haut, la motion dans la bande (sur la demi-bande
    du haut avec le présentateur recadré dessous, ou sur toute la bande), un sous-titre d'exemple, les instants sonores."""
    top, band_height = letterbox.band(FRAME_HEIGHT)
    fragment = Template(page.body).safe_substitute(backdrop_a="backdrop_a.jpg", backdrop_b="backdrop_b.jpg",
                                                   backdrop_pix="backdrop_pix.jpg")
    stage = stage_size(motion_id)
    caption_top = round(CAPTION_Y * FRAME_HEIGHT)
    if motion_id in HALF_TEMPLATES:
        body = (f'<div class="mk-upper"><img class="mk-blurred" src="backdrop_a.jpg" alt=""><div class="m-stage">'
                f'{fragment}</div></div><div class="mk-lower"><img src="backdrop_low.jpg" alt=""></div>')
        caption_top = top + band_height - HALF_CAPTION_FROM_BOTTOM
    elif motion_id in CAMERA_TEMPLATES:
        body = f'<div class="m-stage">{fragment}</div>'
    else:
        body = f'<img class="mk-backdrop" src="backdrop_a.jpg" alt=""><div class="m-stage">{fragment}</div>'
    caption_html = f'<div class="mk-caption">{html.escape(caption)}</div>' if caption else ""
    return Template(MOCKUP_TEMPLATE).substitute(
        base=base_css(tones, stage[0], stage[1], duration, stage), width=FRAME_WIDTH, height=FRAME_HEIGHT,
        duration=f"{duration:g}", band_top=top, band_height=band_height, caption_top=caption_top,
        track_width=FRAME_WIDTH - 2 * TRACK_MARGIN, track_margin=TRACK_MARGIN, lot=html.escape(motion.lot.upper()),
        index=index, total=total, name=html.escape(motion.name), hypothesis=html.escape(motion.hypothesis),
        triggers=html.escape(", ".join(motion.good_for)), sounds=html.escape(_sound_legend(motion)),
        ticks=_timeline(page, duration), body=body, caption=caption_html, half=stage[1])


def _prepare(work_dir: Path, html_page: str, fonts_dir: Path, backdrops: dict[str, Path]) -> None:
    missing = [name for name in FONT_FILES if not (fonts_dir / name).is_file()]
    if missing:
        raise AssetError(f"polices introuvables dans {fonts_dir} : {', '.join(missing)}")
    (work_dir / "fonts").mkdir(parents=True, exist_ok=True)
    for name in FONT_FILES:
        shutil.copy2(fonts_dir / name, work_dir / "fonts" / name)
    for name, path in backdrops.items():
        shutil.copy2(path, work_dir / f"{name}.jpg")
    (work_dir / "index.html").write_text(html_page, encoding="utf-8")


def _render(hyperframes: Path, work_dir: Path, output: Path) -> Path:
    partial = output.with_name(f"{output.stem}.partial.mp4")
    result = run([hyperframes, "render", "-o", partial, "--fps", FPS, "--quality", "draft"], cwd=work_dir)
    if result.returncode != 0 or not partial.is_file():
        partial.unlink(missing_ok=True)
        detail = (result.stderr or result.stdout).strip()[-600:]
        raise AssetError(f"rendu HyperFrames de la maquette {output.stem} en échec : {detail}")
    partial.replace(output)
    return output


def render_mockups(project_dir: Path, spec: MockupFile, catalog: Catalog, only: Sequence[str] | None,
                   hyperframes: Path | None, ffmpeg: Path, ffprobe: Path, fonts_dir: Path, tones: Tones,
                   letterbox: Letterbox) -> list[Mockup]:
    """Rend une vidéo par motion demandée, dans l'ordre du catalogue, dans previews/motion_mockups/."""
    if hyperframes is None or not hyperframes.is_file():
        raise AssetError("HyperFrames introuvable : renseigner paths.hyperframes_bin dans config/hardware.yaml")
    wanted = [m for m in catalog.motions if m in spec.motions and (not only or m in only)]
    unknown = sorted(set(only or ()) - set(wanted)) + sorted(set(spec.motions) - set(catalog.motions))
    if unknown:
        raise AssetError(f"motions inconnues ou sans exemple : {', '.join(unknown)}")
    out_dir = project_dir / OUTPUT_DIR
    _, band_height = letterbox.band(FRAME_HEIGHT)
    backdrops = extract_backdrops(ffmpeg, ffprobe, project_dir, spec, (FRAME_WIDTH, band_height), out_dir / "work")
    jobs = []
    for index, motion_id in enumerate(wanted, 1):
        sample = spec.motions[motion_id]
        try:
            page = build_motion(motion_id, sample.params, sample.duration_s)
        except (ValueError, ValidationError) as exc:
            raise AssetError(f"maquette {motion_id} : {exc}") from exc
        work_dir = out_dir / "work" / motion_id
        _prepare(work_dir, mockup_html(motion_id, catalog.motions[motion_id], page, sample.duration_s, index,
                                       len(wanted), tones, letterbox, spec.caption), fonts_dir, backdrops)
        jobs.append(Mockup(motion_id, out_dir / f"{index:02d}_{motion_id}.mp4", sample.duration_s, page))
    with ThreadPoolExecutor(RENDER_WORKERS) as pool:
        list(pool.map(lambda job: _render(hyperframes, out_dir / "work" / job.motion_id, job.video), jobs))
    return jobs


def sheet_times(mockup: Mockup) -> list[float]:
    """Quatre instants lisibles d'une maquette : début, après chaque événement, fin (sans doublon serré)."""
    candidates = sorted({0.45, *(e.t + 0.35 for e in mockup.page.events), mockup.duration_s - 0.45})
    usable = [t for t in candidates if 0.2 <= t <= mockup.duration_s - 0.2]
    spaced: list[float] = []
    for t in usable:
        if not spaced or t - spaced[-1] >= 0.3:
            spaced.append(t)
    if len(spaced) <= SHEET_COLUMNS:
        return spaced
    return [spaced[round(i * (len(spaced) - 1) / (SHEET_COLUMNS - 1))] for i in range(SHEET_COLUMNS)]


def assemble(ffmpeg: Path, mockups: Sequence[Mockup], out_dir: Path, font_file: Path) -> tuple[Path, list[Path]]:
    """Bobine de toutes les maquettes et une planche par lot (une ligne de 4 images par motion)."""
    listing = out_dir / "work" / "reel.txt"
    listing.write_text("".join(f"file '{m.video.as_posix()}'\n" for m in mockups), encoding="utf-8")
    reel = out_dir / "reel.mp4"
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-f", "concat", "-safe", "0", "-i", listing,
                 "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-r", FPS, "-movflags", "+faststart", reel])
    sheets, offset = [], 0.0
    rows: list[int] = []
    for mockup in mockups:
        times = sheet_times(mockup)
        rows += [round((offset + t) * FPS) for t in times] + [round((offset + times[-1]) * FPS)] * (
            SHEET_COLUMNS - len(times))
        offset += mockup.duration_s
    per_sheet = 7 * SHEET_COLUMNS
    for number, first in enumerate(range(0, len(rows), per_sheet), 1):
        sheets.append(moments_sheet(ffmpeg, reel, rows[first:first + per_sheet], out_dir / f"sheet_{number}.jpg",
                                    SHEET_COLUMNS, SHEET_WIDTH, font_file))
    return reel, sheets


MOCKUP_TEMPLATE = """<!doctype html>
<html lang="fr">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=$width, height=$height">
<title>maquette</title>
<style>
$base
.mk-harness { position: relative; width: ${width}px; height: ${height}px; overflow: hidden; background: #000; }
.mk-band { position: absolute; left: 0; top: ${band_top}px; width: ${width}px; height: ${band_height}px; overflow: hidden; }
.mk-band .m-stage { left: 0; top: 0; transform: none; }
.mk-backdrop { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover;
  animation: mk-kenburns ${duration}s linear 0s both; }
.mk-upper, .mk-lower { position: absolute; left: 0; width: ${width}px; height: ${half}px; overflow: hidden; }
.mk-upper { top: 0; }
.mk-lower { top: ${half}px; }
.mk-blurred { position: absolute; left: -60px; top: -60px; width: calc(100% + 120px); height: calc(100% + 120px);
  object-fit: cover; filter: blur(26px) brightness(0.5) saturate(1.2); }
.mk-lower img { position: absolute; inset: 0; width: 100%; height: 100%; object-fit: cover;
  animation: mk-kenburns ${duration}s linear 0s both; }
.mk-lot { position: absolute; left: 60px; top: 58px; font: 700 28px "UI"; letter-spacing: 0.14em; color: #8f96a3; }
.mk-name { position: absolute; left: 60px; right: 60px; top: 104px; font: 900 76px/1 "Pop"; color: #fff; }
.mk-hyp { position: absolute; left: 60px; right: 60px; top: 206px; font: 400 30px/1.3 "UIR"; color: rgba(255, 255, 255, 0.8); }
.mk-caption { position: absolute; left: 0; right: 0; top: ${caption_top}px; transform: translateY(-50%); text-align: center;
  font: 900 92px "Pop"; color: #fff; -webkit-text-stroke: 9px #000; paint-order: stroke fill; }
.mk-meta { position: absolute; left: 60px; right: 60px; top: 1530px; font: 700 26px/1.45 "UI"; color: #8f96a3; }
.mk-meta b { color: #2bff6b; font-weight: 700; }
.mk-track { position: absolute; left: ${track_margin}px; width: ${track_width}px; top: 1720px; height: 6px;
  background: #262a31; border-radius: 3px; }
.mk-head { position: absolute; left: 0; top: -5px; width: 4px; height: 16px; background: #fff; border-radius: 2px;
  animation: mk-head ${duration}s linear 0s both; }
.mk-tick { position: absolute; top: -12px; }
.mk-tick i { position: absolute; left: -2px; top: 0; width: 4px; height: 30px; background: var(--c); border-radius: 2px; }
.mk-tick span { position: absolute; top: 38px; left: 0; transform: translateX(-50%); font: 700 22px "UI"; color: var(--c); }
.mk-note { position: absolute; left: 60px; right: 60px; bottom: 40px; font: 400 22px "UIR"; color: #5d6470; }
@keyframes mk-kenburns { from { transform: scale(1); } to { transform: scale(1.04); } }
@keyframes mk-head { from { transform: translateX(0); } to { transform: translateX(${track_width}px); } }
</style>
</head>
<body>
<div id="root" class="mk-harness" data-composition-id="motion-mockup" data-start="0" data-width="$width"
     data-height="$height" data-duration="$duration" data-no-timeline>
  <div class="mk-lot">MAQUETTE · LOT $lot · $index/$total</div>
  <div class="mk-name">$name</div>
  <div class="mk-hyp">$hypothesis</div>
  <div class="mk-band">
$body
  </div>
  $caption
  <div class="mk-meta">déclencheurs : $triggers<br><b>$sounds</b></div>
  <div class="mk-track"><div class="mk-head"></div>$ticks</div>
  <div class="mk-note">Hypothèse à valider : intention visuelle seulement, sons non joués dans la maquette.</div>
</div>
</body>
</html>
"""
