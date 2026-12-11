import re
import statistics
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

from clipper.config import ShotsConfig
from clipper.proc import run
from clipper.tracking import TrackingSample

CUT_MATCH_WINDOW_S = 0.35
CLOSE_UP, WIDE = "track_face", "fit_blur"


class ShotSpan(NamedTuple):
    start: float
    end: float
    layout: str


def scene_cuts(ffmpeg: Path, video: Path, threshold: float) -> list[float]:
    result = run([ffmpeg, "-hide_banner", "-nostats", "-i", video, "-vf",
                  f"select='gte(scene,{threshold})',metadata=print:file=-", "-an", "-f", "null", "-"])
    return [float(value) for value in re.findall(r"pts_time:([\d.]+)", result.stdout + result.stderr)]


def _layout_of(group: Sequence[TrackingSample], config: ShotsConfig) -> str:
    widths = [max(face[2] for face in sample.faces) for sample in group if sample.faces]
    return CLOSE_UP if widths and statistics.median(widths) >= config.wide_face_width else WIDE


def _exact_start(start: float, cuts: Sequence[float]) -> float:
    near = [cut for cut in cuts if abs(cut - start) <= CUT_MATCH_WINDOW_S]
    return min(near, key=lambda cut: abs(cut - start)) if near else start


def shot_spans(samples: Sequence[TrackingSample], duration: float, cuts: Sequence[float],
               config: ShotsConfig) -> list[ShotSpan]:
    groups: list[list[TrackingSample]] = []
    for sample in samples:
        if sample.shot_change or not groups:
            groups.append([])
        groups[-1].append(sample)
    starts = [0.0] + [_exact_start(group[0].t, cuts) for group in groups[1:]]
    spans: list[list] = []
    for group, start in zip(groups, starts):
        layout = _layout_of(group, config)
        if spans and spans[-1][2] == layout:
            continue
        spans.append([start, duration, layout])
    for span, following in zip(spans, spans[1:]):
        span[1] = following[0]
    return [ShotSpan(*span) for span in spans]


def cut_anchor(moment: float, fps: float) -> str:
    frame = round(moment * fps)
    return f"t={(frame - 0.5) / fps:.4f}"


def reframe_suggestion(spans: Sequence[ShotSpan], fps: float) -> dict:
    shots = [{"at": cut_anchor(span.start, fps), "layout": span.layout,
              "reason": "plan large : les deux personnes à l'image" if span.layout == WIDE else "retour au gros plan"}
             for span in spans[1:]]
    return {"layout": spans[0].layout, "no_face": WIDE, "shots": shots}
