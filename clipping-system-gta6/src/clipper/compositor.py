import subprocess
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

import cv2
import numpy as np

from clipper.camera import SubjectPath, crop_box, zoom_curve
from clipper.motion_layers import (
    AlphaReader,
    CameraCurves,
    alpha_over,
    blurred,
    camera_curves,
    focus_shift,
    glitched,
    half_backdrop,
    split_opacity,
)
from clipper.motion_plan import ACCENT_TYPES
from clipper.render_models import RenderPlan
from clipper.styles import Styles
from clipper.timeline import output_frame_sources

LAYOUT_CODES = {"track_face": 0, "center": 1, "fit_blur": 2,
                # Profil GTA (plan.gta) : deux régions de la même image source, collées selon la mise en page.
                "gameplay_full": 3, "gameplay_pip": 4, "gameplay_facecam_stack": 5, "reaction_stack": 6}
GTA_CODES = frozenset({3, 4, 5, 6})
FLASH_ALPHAS = (0.85, 0.5, 0.2)
KEN_BURNS_ZOOM = 0.06
BACKGROUND_SCALE = 8
BACKGROUND_BLUR_SIGMA = 4.0
HALF_BLUR = 26.0
DECODE_COLOR = "scale=in_color_matrix=bt709:in_range=tv,format=bgr24"
REFERENCE_WIDTH = 1080
# Zones floutées (profil GTA, chat incrusté) : réduction de 24 fois puis flou, le texte devient illisible ; fondu de
# 2 % de la largeur de l'image *autour* de la zone (l'intérieur reste entièrement flou).
ZONE_SCALE = 24
ZONE_FEATHER = 0.02
MOSAIC_CELL = 0.035
# Facecam (profil GTA) : centre du cadrage remonté de 6 % de la hauteur de la région au-dessus du centre du visage
# (le détecteur encadre le visage, pas le haut de la tête).
FACE_HEADROOM = 0.06


def blur_zones(frame: np.ndarray, zones) -> np.ndarray:
    """Floute des zones de l'image source (fractions x, y, w, h) avant toute mise en page."""
    if not zones:
        return frame
    out = frame.copy()
    height, width = frame.shape[:2]
    feather = max(1, round(ZONE_FEATHER * width))
    for zone in zones:
        x0, y0 = round(zone.x * width), round(zone.y * height)
        x1, y1 = min(width, round((zone.x + zone.w) * width)), min(height, round((zone.y + zone.h) * height))
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        ex0, ey0 = max(0, x0 - feather), max(0, y0 - feather)
        ex1, ey1 = min(width, x1 + feather), min(height, y1 + feather)
        part = frame[ey0:ey1, ex0:ex1]
        small = cv2.resize(part, (max(1, (ex1 - ex0) // ZONE_SCALE), max(1, (ey1 - ey0) // ZONE_SCALE)),
                           interpolation=cv2.INTER_AREA)
        soft = cv2.resize(cv2.GaussianBlur(small, (0, 0), 1.0), (ex1 - ex0, ey1 - ey0), interpolation=cv2.INTER_LINEAR)
        # Masque : 1 dans la zone, descend à 0 sur `feather` pixels autour.
        xs, ys = np.arange(ex0, ex1), np.arange(ey0, ey1)
        dx = np.maximum(np.maximum(x0 - xs, xs - (x1 - 1)), 0)
        dy = np.maximum(np.maximum(y0 - ys, ys - (y1 - 1)), 0)
        mask = np.clip(1 - np.maximum(dy[:, None], dx[None, :]) / feather, 0, 1)[:, :, None]
        out[ey0:ey1, ex0:ex1] = (soft * mask + part * (1 - mask)).astype(np.uint8)
    return out


def mosaic_zones(frame: np.ndarray, zones) -> np.ndarray:
    """Gros pixels sur des zones de l'image source (fractions x, y, w, h) : la forme disparaît, pas seulement le détail.
    Cases de MOSAIC_CELL de la largeur de l'image (environ 67 px en 1920), alignées sur la grille de l'image."""
    if not zones:
        return frame
    out = frame.copy()
    height, width = frame.shape[:2]
    cell = max(8, round(MOSAIC_CELL * width))
    for zone in zones:
        x0, y0 = round(zone.x * width), round(zone.y * height)
        x1, y1 = min(width, round((zone.x + zone.w) * width)), min(height, round((zone.y + zone.h) * height))
        if x1 - x0 < 2 or y1 - y0 < 2:
            continue
        part = frame[y0:y1, x0:x1]
        cells = (max(1, -(-(x1 - x0) // cell)), max(1, -(-(y1 - y0) // cell)))
        small = cv2.resize(part, cells, interpolation=cv2.INTER_AREA)
        out[y0:y1, x0:x1] = cv2.resize(small, (x1 - x0, y1 - y0), interpolation=cv2.INTER_NEAREST)
    return out


def pip_on_left(layout: np.ndarray, action_x: np.ndarray) -> np.ndarray:
    """Coin du médaillon, image par image : fixé pour toute une plage gameplay_pip, à l'opposé de la position médiane
    de l'action sur cette plage (un médaillon qui change de coin chaque fois que l'action passe le milieu distrait)."""
    code = LAYOUT_CODES["gameplay_pip"]
    left = np.zeros(len(layout), bool)
    start = 0
    while start < len(layout):
        if layout[start] != code:
            start += 1
            continue
        end = start
        while end < len(layout) and layout[end] == code:
            end += 1
        left[start:end] = float(np.median(action_x[start:end])) >= 0.5
        start = end
    return left


def hex_to_bgr(color: str) -> tuple[int, int, int]:
    return int(color[5:7], 16), int(color[3:5], 16), int(color[1:3], 16)


class Visual(NamedTuple):
    start: float
    end: float
    layout: str
    kind: str
    payload: str


class FramePlan(NamedTuple):
    segment: np.ndarray
    source_frame: np.ndarray
    layout: np.ndarray
    zoom: np.ndarray
    x: np.ndarray
    y: np.ndarray
    visual: np.ndarray
    overlay: np.ndarray
    flash: np.ndarray
    fade: np.ndarray
    camera: CameraCurves | None = None
    main: np.ndarray | None = None
    accent: np.ndarray | None = None
    action_x: np.ndarray | None = None
    action_y: np.ndarray | None = None


def visuals_of(plan: RenderPlan) -> list[Visual]:
    visuals = [Visual(c.start, c.end, c.layout, "card", plan.colors.card) for c in plan.cards]
    visuals += [Visual(b.start, b.end, b.layout, b.kind, b.asset.file) for b in plan.broll]
    return sorted(visuals, key=lambda v: v.start)


def frame_plan(plan: RenderPlan, path: SubjectPath | None, max_zoom: float) -> FramePlan:
    segment, source = output_frame_sources(plan.timeline)
    fps = plan.timeline.fps
    times = np.arange(len(segment)) / fps
    layout = np.full(len(segment), LAYOUT_CODES["center"])
    for span in plan.layouts:
        layout[(times >= span.start - 1e-6) & (times < span.end - 1e-6)] = LAYOUT_CODES[span.layout]
    punch = np.isin(segment, plan.punch_segments)
    camera = camera_curves(plan.motions, times)
    zoom = np.minimum(zoom_curve(times, plan.zooms) * np.where(punch, plan.punch_factor, 1.0) * camera.zoom, max_zoom)
    source_frame = np.round(source * plan.source_fps).astype(int)
    x, y = np.full(len(segment), 0.5), np.full(len(segment), 0.5)
    if path is not None:
        index = np.clip(source_frame, 0, len(path.x) - 1)
        tracked = layout != LAYOUT_CODES["center"]
        x, y = np.where(tracked, path.x[index], 0.5), np.where(tracked, path.y[index], 0.5)
    visual, overlay = np.full(len(segment), -1), np.full(len(segment), -1)
    for position, item in enumerate(visuals_of(plan)):
        shown = overlay if item.layout == "overlay" else visual
        shown[(times >= item.start) & (times < item.end) & (shown < 0)] = position
    flash = np.zeros(len(segment))
    for moment in plan.flashes:
        first = round(moment * fps)
        for offset, alpha in enumerate(FLASH_ALPHAS):
            if 0 <= first + offset < len(flash):
                flash[first + offset] = max(flash[first + offset], alpha)
    fade = np.zeros(len(segment))
    if plan.ending.type == "fade_out":
        fade = np.clip((times - (plan.timeline.duration - plan.ending.duration_s)) / plan.ending.duration_s, 0, 1)
    main, accent = np.full(len(segment), -1), np.full(len(segment), -1)
    for position, motion in enumerate(plan.motions):
        if motion.layer in ("half", "band"):
            shown = accent if motion.type in ACCENT_TYPES else main
            shown[(times >= motion.start) & (times < motion.end) & (shown < 0)] = position
    action_x = action_y = None
    if getattr(plan, "gta", None) is not None:
        points = plan.gta.action
        if points:
            ts = np.array([p.t for p in points])
            action_x = np.interp(times, ts, [p.x for p in points])
            action_y = np.interp(times, ts, [p.y for p in points])
        else:
            action_x, action_y = np.full(len(segment), 0.5), np.full(len(segment), 0.5)
    return FramePlan(segment, source_frame, layout, zoom, x, y, visual, overlay, flash, fade, camera, main, accent,
                     action_x, action_y)


class FrameReader:
    def __init__(self, ffmpeg: Path, video: Path, start_s: float, fps: float, width: int, height: int,
                 extra_filter: str = "") -> None:
        graph = f"fps={fps:g}," + (f"{extra_filter}," if extra_filter else "") + DECODE_COLOR
        command = [str(ffmpeg), "-hide_banner", "-v", "error", "-ss", f"{start_s:.3f}", "-i", str(video),
                   "-an", "-sn", "-vf", graph, "-f", "rawvideo", "pipe:1"]
        self._process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
        self._shape = (height, width, 3)
        self._size = width * height * 3
        self._index = round(start_s * fps) - 1
        self._frame: np.ndarray | None = None

    def frame(self, index: int) -> np.ndarray:
        while self._index < index or self._frame is None:
            data = self._process.stdout.read(self._size)
            if len(data) < self._size:
                if self._frame is None:
                    self._frame = np.zeros(self._shape, np.uint8)
                break
            self._frame = np.frombuffer(data, np.uint8).reshape(self._shape)
            self._index += 1
        return self._frame

    def close(self) -> None:
        self._process.stdout.close()
        self._process.kill()
        self._process.wait()


def warp(frame: np.ndarray, box: tuple[float, float, float, float], width: int, height: int,
         interpolation: int) -> np.ndarray:
    x0, y0, crop_w, crop_h = box
    scale_x, scale_y = width / crop_w, height / crop_h
    matrix = np.float32([[scale_x, 0, -x0 * scale_x], [0, scale_y, -y0 * scale_y]])
    return cv2.warpAffine(frame, matrix, (width, height), flags=interpolation, borderMode=cv2.BORDER_REPLICATE)


class Composer:
    def __init__(self, plan: RenderPlan, styles: Styles, width: int, height: int, interpolation: int,
                 headroom: float, ffmpeg: Path) -> None:
        self._plan, self._styles = plan, styles
        self._width, self._height, self._interpolation = width, height, interpolation
        letterbox = styles.identity.letterbox
        self._top, self._box_height = (0, height) if letterbox is None else letterbox.band(height)
        self._background = None if letterbox is None else hex_to_bgr(letterbox.background)
        self._headroom = headroom
        self._visuals = visuals_of(plan)
        self._images: dict[int, np.ndarray] = {}
        self._videos: dict[int, FrameReader] = {}
        self._motions: dict[int, AlphaReader] = {}
        self._chat: AlphaReader | None = None
        self._pip_sides: tuple[FramePlan, np.ndarray] | None = None
        self._ffmpeg = ffmpeg

    def _fill(self, frame: np.ndarray, x: float, y: float, zoom: float, width: int, height: int) -> np.ndarray:
        source_h, source_w = frame.shape[:2]
        box = crop_box(x, y, zoom, width / height, source_w, source_h, self._headroom)
        return warp(frame, box, width, height, self._interpolation)

    def _fit_blur(self, frame: np.ndarray, x: float, y: float, zoom: float) -> np.ndarray:
        source_h, source_w = frame.shape[:2]
        identity = self._styles.identity
        height = self._box_height
        x0, y0, crop_w, crop_h = crop_box(0.5, 0.5, 1.0, self._width / height, source_w, source_h, 0.5)
        region = frame[int(y0):int(y0 + crop_h), int(x0):int(x0 + crop_w)]
        small = cv2.resize(region, (self._width // BACKGROUND_SCALE, height // BACKGROUND_SCALE),
                           interpolation=cv2.INTER_AREA)
        blurred = cv2.GaussianBlur(small, (0, 0), BACKGROUND_BLUR_SIGMA)
        canvas = cv2.resize(blurred, (self._width, height), interpolation=cv2.INTER_LINEAR)
        canvas = (canvas * identity.fit_background_dim).astype(np.uint8)
        foreground_h = round(self._width * source_h / source_w / 2) * 2
        box = crop_box(x, y, zoom, source_w / source_h, source_w, source_h, self._headroom)
        foreground = warp(frame, box, self._width, foreground_h, self._interpolation)
        top = min(max(round(identity.fit_foreground_y * height - foreground_h / 2), 0), height - foreground_h)
        canvas[top:top + foreground_h] = foreground
        return canvas

    def _visual_image(self, position: int, width: int, height: int, progress: float, index: int) -> np.ndarray:
        visual = self._visuals[position]
        if visual.kind == "card":
            return np.full((height, width, 3), hex_to_bgr(visual.payload), np.uint8)
        if visual.kind == "video":
            if position not in self._videos:
                self._videos[position] = FrameReader(
                    self._ffmpeg, Path(visual.payload), 0.0, self._plan.timeline.fps, width, height,
                    f"scale={width}:{height}:force_original_aspect_ratio=increase,crop={width}:{height}")
            return self._videos[position].frame(index - round(visual.start * self._plan.timeline.fps))
        if position not in self._images:
            image = cv2.imread(visual.payload, cv2.IMREAD_COLOR)
            if image is None:
                raise FileNotFoundError(f"image B-roll illisible : {visual.payload}")
            self._images[position] = image
        image = self._images[position]
        zoom = 1.0 + KEN_BURNS_ZOOM * progress
        return warp(image, crop_box(0.5, 0.5, zoom, width / height, image.shape[1], image.shape[0], 0.5), width,
                    height, self._interpolation)

    def _alpha(self, visual: Visual, time: float) -> float:
        fade = self._styles.card.fade_s
        if fade <= 0:
            return 1.0
        return float(np.clip(min(time - visual.start, visual.end - time) / fade, 0.0, 1.0))

    def _with_visual(self, base: np.ndarray, frame: np.ndarray, position: int, framing: tuple[float, float, float],
                     index: int) -> np.ndarray:
        visual = self._visuals[position]
        time = index / self._plan.timeline.fps
        progress = (time - visual.start) / max(visual.end - visual.start, 1e-6)
        if visual.layout == "full":
            layer = self._visual_image(position, self._width, self._box_height, progress, index)
        else:
            half = self._box_height // 2
            x, y, zoom = framing
            layer = np.vstack([self._visual_image(position, self._width, half, progress, index),
                               self._fill(frame, x, y, zoom, self._width, self._box_height - half)])
        alpha = self._alpha(visual, time)
        return layer if alpha >= 1 else cv2.addWeighted(layer, alpha, base, 1 - alpha, 0)

    def _with_overlay(self, base: np.ndarray, position: int, index: int) -> np.ndarray:
        """Superpose un effet vidéo sur fond noir en mode « écran » : le noir ne change rien, le visage reste visible."""
        visual = self._visuals[position]
        time = index / self._plan.timeline.fps
        progress = (time - visual.start) / max(visual.end - visual.start, 1e-6)
        layer = self._visual_image(position, self._width, self._box_height, progress, index)
        screen = 255 - (255 - base.astype(np.uint16)) * (255 - layer.astype(np.uint16)) // 255
        alpha = self._alpha(visual, time)
        screen = screen.astype(np.uint8)
        return screen if alpha >= 1 else cv2.addWeighted(screen, alpha, base, 1 - alpha, 0)

    def _motion_layer(self, position: int, width: int, height: int, index: int) -> np.ndarray:
        motion = self._plan.motions[position]
        if position not in self._motions:
            self._motions[position] = AlphaReader(self._ffmpeg, Path(motion.asset), self._plan.timeline.fps, width,
                                                  height)
        return self._motions[position].frame(index - round(motion.start * self._plan.timeline.fps))

    def _with_motion(self, out: np.ndarray, frame: np.ndarray, position: int, framing: tuple[float, float, float],
                     index: int) -> np.ndarray:
        """Demi-bande : la motion sur l'image floutée en haut, le présentateur recadré en bas.
        Bande : le calque transparent est posé sur l'image."""
        motion = self._plan.motions[position]
        if motion.layer == "band":
            return alpha_over(out, self._motion_layer(position, self._width, self._box_height, index))
        half = self._box_height // 2
        x, y, zoom = framing
        top = half_backdrop(out, half, self._scaled(HALF_BLUR))
        top = alpha_over(top, self._motion_layer(position, self._width, half, index))
        split = np.vstack([top, self._fill(frame, x, y, zoom, self._width, self._box_height - half)])
        opacity = split_opacity(motion, index / self._plan.timeline.fps)
        return split if opacity >= 1 else cv2.addWeighted(split, opacity, out, 1 - opacity, 0)

    def _scaled(self, pixels: float) -> float:
        return pixels * self._width / REFERENCE_WIDTH

    def _region_fill(self, frame: np.ndarray, region, cx: float, cy: float, zoom: float, width: int,
                     height: int) -> np.ndarray:
        """Recadre une région de l'image source au format voulu, centré au plus près de (cx, cy), sans en sortir."""
        source_h, source_w = frame.shape[:2]
        rx, ry, rw, rh = region.x * source_w, region.y * source_h, region.w * source_w, region.h * source_h
        aspect = width / height
        crop_w, crop_h = (rh * aspect, rh) if rw / rh > aspect else (rw, rw / aspect)
        crop_w, crop_h = crop_w / max(zoom, 1.0), crop_h / max(zoom, 1.0)
        x0 = min(max(cx * source_w - crop_w / 2, rx), rx + rw - crop_w)
        y0 = min(max(cy * source_h - crop_h / 2, ry), ry + rh - crop_h)
        return warp(frame, (x0, y0, crop_w, crop_h), width, height, self._interpolation)

    def _gta_layout(self, frame: np.ndarray, code: int, ax: float, ay: float, zoom: float,
                    pip_left: bool | None = None) -> np.ndarray:
        gta = self._plan.gta
        width, height = self._width, self._box_height
        gameplay, facecam, geometry = gta.gameplay, gta.facecam, gta.geometry
        if code == LAYOUT_CODES["gameplay_full"] or facecam is None:
            return self._region_fill(frame, gameplay, ax, ay, zoom, width, height)
        focus = getattr(gta, "facecam_focus", None)
        # Cadrage de la facecam centré sur le visage, un peu au-dessus (place pour le haut de la tête) ; borné à la
        # région par _region_fill. Sans visage repéré : centre de la région.
        centre = (facecam.x + facecam.w / 2, facecam.y + facecam.h / 2) if focus is None else \
            (focus[0], focus[1] - FACE_HEADROOM * facecam.h)
        if code == LAYOUT_CODES["gameplay_pip"]:
            out = self._region_fill(frame, gameplay, ax, ay, zoom, width, height).copy()
            pip_w = round(width * geometry.pip_width / 2) * 2
            source_h, source_w = frame.shape[:2]
            pip_h = round(pip_w * (facecam.h * source_h) / (facecam.w * source_w) / 2) * 2
            inset = self._region_fill(frame, facecam, *centre, 1.0, pip_w, pip_h)
            margin = round(width * geometry.pip_margin)
            on_left = ax >= 0.5 if pip_left is None else pip_left  # coin opposé à l'action
            left = margin if on_left else width - pip_w - margin
            out[margin:margin + pip_h, left:left + pip_w] = inset
            return out
        share = geometry.stack_facecam_share if code == LAYOUT_CODES["gameplay_facecam_stack"] \
            else geometry.reaction_facecam_share
        top_h = round(height * share / 2) * 2
        top = self._region_fill(frame, facecam, *centre, 1.0, width, top_h)
        bottom = self._region_fill(frame, gameplay, ax, ay, zoom, width, height - top_h)
        return np.vstack([top, bottom])

    def _chat_layer(self, index: int) -> np.ndarray | None:
        gta = getattr(self._plan, "gta", None)
        chat = gta.chat if gta is not None else None
        if chat is None:
            return None
        if self._chat is None:
            self._chat = AlphaReader(self._ffmpeg, Path(chat.asset), self._plan.timeline.fps, self._width,
                                     self._box_height)
        return self._chat.frame(index)

    def compose(self, frame: np.ndarray, plan: FramePlan, index: int) -> np.ndarray:
        gta = getattr(self._plan, "gta", None)
        if gta is not None and getattr(gta, "mosaic", ()):
            frame = mosaic_zones(frame, gta.mosaic)  # nudité : gros pixels, avant toute mise en page
        if gta is not None and getattr(gta, "blurred", ()):
            frame = blur_zones(frame, gta.blurred)  # avant toute mise en page : flou quel que soit le cadrage
        layout, zoom = int(plan.layout[index]), float(plan.zoom[index])
        x, y = float(plan.x[index]), float(plan.y[index])
        camera = plan.camera
        if camera is not None and camera.focus_weight[index] > 0:
            x, y = focus_shift(x, y, zoom, (float(camera.focus_x[index]), float(camera.focus_y[index])),
                               float(camera.focus_weight[index]), self._width / self._box_height,
                               (frame.shape[1], frame.shape[0]))
        if layout in GTA_CODES and getattr(self._plan, "gta", None) is not None:
            if self._pip_sides is None or self._pip_sides[0] is not plan:
                self._pip_sides = (plan, pip_on_left(plan.layout, plan.action_x))
            out = self._gta_layout(frame, layout, float(plan.action_x[index]), float(plan.action_y[index]), zoom,
                                   bool(self._pip_sides[1][index]))
        elif layout == LAYOUT_CODES["fit_blur"]:
            out = self._fit_blur(frame, x, y, zoom)
        else:
            out = self._fill(frame, x, y, zoom, self._width, self._box_height)
        if camera is not None:
            out = glitched(blurred(out, self._scaled(float(camera.blur[index]))), float(camera.glitch[index]))
        if plan.visual[index] >= 0:
            out = self._with_visual(out, frame, int(plan.visual[index]), (x, y, zoom), index)
        if plan.main is not None and plan.main[index] >= 0:
            out = self._with_motion(out, frame, int(plan.main[index]), (x, y, zoom), index)
        if plan.accent is not None and plan.accent[index] >= 0:
            out = alpha_over(out, self._motion_layer(int(plan.accent[index]), self._width, self._box_height, index))
        if plan.overlay[index] >= 0:
            out = self._with_overlay(out, int(plan.overlay[index]), index)
        chat = self._chat_layer(index)
        if chat is not None:
            out = alpha_over(out, chat)
        if plan.flash[index] > 0:
            out = cv2.addWeighted(out, 1 - plan.flash[index], np.full_like(out, 255), plan.flash[index], 0)
        if self._background is not None:
            canvas = np.empty((self._height, self._width, 3), np.uint8)
            canvas[:] = self._background
            canvas[self._top:self._top + self._box_height] = out
            out = canvas
        if plan.fade[index] > 0:
            out = (out * (1 - plan.fade[index])).astype(np.uint8)
        return out

    def close(self) -> None:
        for reader in (*self._videos.values(), *self._motions.values(), *([self._chat] if self._chat else [])):
            reader.close()


def compose_frames(plan: RenderPlan, frame_plan_: FramePlan, composer: Composer, ffmpeg: Path,
                   sink: subprocess.Popen) -> int:
    readers: dict[int, FrameReader] = {}
    written = 0
    try:
        for index in range(len(frame_plan_.segment)):
            segment_index = int(frame_plan_.segment[index])
            segment = plan.timeline.segments[segment_index]
            reader_key = 0 if segment.kind in ("main", "freeze") else segment_index + 1
            if reader_key not in readers:
                start = plan.timeline.keep_start if reader_key == 0 else segment.src_start
                readers[reader_key] = FrameReader(ffmpeg, Path(plan.source), start, plan.source_fps,
                                                  plan.source_width, plan.source_height)
            frame = readers[reader_key].frame(int(frame_plan_.source_frame[index]))
            sink.stdin.write(np.ascontiguousarray(composer.compose(frame, frame_plan_, index)).tobytes())
            written += 1
    finally:
        for reader in readers.values():
            reader.close()
        composer.close()
    return written


def encoder_command(ffmpeg: Path, width: int, height: int, fps: float, inputs: Sequence[str],
                    video_args: Sequence[str], audio_filter: str | None, codec_args: Sequence[str],
                    audio_bitrate: str, sample_rate: int, output: Path) -> list[str]:
    command = [str(ffmpeg), "-y", "-hide_banner", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{width}x{height}", "-r", f"{fps:g}", "-i", "pipe:0", *inputs, *video_args, *codec_args,
               "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv",
               "-c:a", "aac", "-b:a", audio_bitrate, "-ar", str(sample_rate)]
    if audio_filter:
        command += ["-af", audio_filter]
    return [*command, "-movflags", "+faststart", "-shortest", str(output)]
