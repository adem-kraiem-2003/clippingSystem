import subprocess
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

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

if TYPE_CHECKING:
    from clipper.scene_render import SceneEntry

LAYOUT_CODES = {"track_face": 0, "center": 1, "fit_blur": 2}
FLASH_ALPHAS = (0.85, 0.5, 0.2)
KEN_BURNS_ZOOM = 0.06
BACKGROUND_SCALE = 8
BACKGROUND_BLUR_SIGMA = 4.0
HALF_BLUR = 26.0
DECODE_COLOR = "scale=in_color_matrix=bt709:in_range=tv,format=bgr24"
REFERENCE_WIDTH = 1080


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
    return FramePlan(segment, source_frame, layout, zoom, x, y, visual, overlay, flash, fade, camera, main, accent)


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
                 headroom: float, ffmpeg: Path, scenes: "Mapping[str, SceneEntry] | None" = None) -> None:
        self._plan, self._styles = plan, styles
        self._scenes = scenes or {}
        self._width, self._height, self._interpolation = width, height, interpolation
        letterbox = styles.identity.letterbox
        self._top, self._box_height = (0, height) if letterbox is None else letterbox.band(height)
        self._background = None if letterbox is None else hex_to_bgr(letterbox.background)
        self._headroom = headroom
        self._visuals = visuals_of(plan)
        self._images: dict[int, np.ndarray] = {}
        self._videos: dict[int, FrameReader] = {}
        self._motions: dict[int, AlphaReader] = {}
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
        scene = self._scenes.get(motion.id)
        if position not in self._motions:
            video = scene.video if scene is not None else Path(motion.asset)
            self._motions[position] = AlphaReader(self._ffmpeg, video, self._plan.timeline.fps, width, height)
        offset = scene.offset_frames if scene is not None else 0
        return self._motions[position].frame(index - round(motion.start * self._plan.timeline.fps) + offset)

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

    def compose(self, frame: np.ndarray, plan: FramePlan, index: int) -> np.ndarray:
        layout, zoom = int(plan.layout[index]), float(plan.zoom[index])
        x, y = float(plan.x[index]), float(plan.y[index])
        camera = plan.camera
        if camera is not None and camera.focus_weight[index] > 0:
            x, y = focus_shift(x, y, zoom, (float(camera.focus_x[index]), float(camera.focus_y[index])),
                               float(camera.focus_weight[index]), self._width / self._box_height,
                               (frame.shape[1], frame.shape[0]))
        if layout == LAYOUT_CODES["fit_blur"]:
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
        for reader in (*self._videos.values(), *self._motions.values()):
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
