import math
from collections.abc import Sequence
from pathlib import Path

import numpy as np

from clipper.frames import filter_path
from clipper.proc import run_checked
from clipper.render_models import RenderPlan

HOOK_TIME_S = 0.5
MIN_SPACING_S = 0.8
COMPARE_HEIGHT = 320


def _spaced(chosen: list[float], moments: Sequence[float], spacing: float) -> list[float]:
    for moment in moments:
        if all(abs(moment - other) >= spacing for other in chosen):
            chosen.append(moment)
    return chosen


def key_moments(plan: RenderPlan, count: int) -> list[float]:
    """Images de la planche : le milieu de chaque motion d'abord (on veut les voir), puis l'accroche, les textes, zooms,
    cartes, B-roll, flashs et la fin ; des images régulières complètent."""
    duration = plan.timeline.duration
    clamp = lambda moments: sorted(min(max(m, 0.0), duration - 0.05) for m in moments)  # noqa: E731
    motions = clamp((m.start + m.end) / 2 for m in plan.motions)
    others = clamp([HOOK_TIME_S, *((o.start + o.end) / 2 for o in plan.overlays),
                    *((z.peak_start + z.peak_end) / 2 for z in plan.zooms), *((c.start + c.end) / 2 for c in plan.cards),
                    *((b.start + b.end) / 2 for b in plan.broll), *(f + 0.05 for f in plan.flashes),
                    duration - HOOK_TIME_S])
    chosen = _spaced([], motions, MIN_SPACING_S)
    if len(chosen) > count:
        chosen = [chosen[round(i * (len(chosen) - 1) / (count - 1))] for i in range(count)]
    room = count - len(chosen)
    extra = _spaced(list(chosen), others, MIN_SPACING_S)[len(chosen):]
    if len(extra) > room:
        extra = [extra[round(i * (len(extra) - 1) / (room - 1))] for i in range(room)] if room > 1 else extra[:room]
    chosen += extra
    for filler in np.linspace(0, duration, count + 2)[1:-1].tolist():
        if len(chosen) >= count:
            break
        if all(abs(filler - other) >= MIN_SPACING_S / 2 for other in chosen):
            chosen.append(filler)
    return sorted(chosen)[:count]


def _select(frames: Sequence[int]) -> str:
    return "select='" + "+".join(f"eq(n\\,{f})" for f in frames) + "'"


def _label(font_file: Path, prefix: str, size: int) -> str:
    return (f"drawtext=fontfile='{filter_path(font_file)}':text='{prefix} %{{pts\\:hms}}':x=6:y=6:fontsize={size}"
            ":fontcolor=white:box=1:boxcolor=black@0.6")


def moments_sheet(ffmpeg: Path, video: Path, frames: Sequence[int], out_path: Path, columns: int, width: int,
                  font_file: Path) -> Path:
    rows = math.ceil(len(frames) / columns)
    graph = f"{_select(frames)},scale={width}:-2,{_label(font_file, '', 18)},tile={columns}x{rows}"
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", video, "-vf", graph, "-frames:v", "1",
                 "-q:v", "4", out_path])
    return out_path


def compare_sheet(ffmpeg: Path, raw: Path, raw_frames: Sequence[int], edited: Path, edited_frames: Sequence[int],
                  out_path: Path, font_file: Path) -> Path:
    count = len(raw_frames)
    graph = (f"[0:v]{_select(raw_frames)},scale=-2:{COMPARE_HEIGHT},{_label(font_file, 'BRUT', 20)},"
             f"tile=1x{count}[raw];"
             f"[1:v]{_select(edited_frames)},scale=-2:{COMPARE_HEIGHT},{_label(font_file, 'EDITE', 20)},"
             f"tile=1x{count}[edited];[raw][edited]hstack=inputs=2")
    run_checked([ffmpeg, "-y", "-hide_banner", "-v", "error", "-i", raw, "-i", edited, "-filter_complex", graph,
                 "-frames:v", "1", "-q:v", "4", out_path])
    return out_path
