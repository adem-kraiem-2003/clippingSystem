"""Vérification réelle des techniques du catalogue (`clipper motion verify`).

Chaque motion des lots 1a, 1b ou 2 est rendue puis composée avec la vraie chaîne de production : gabarit HyperFrames
rendu en WebM alpha en cache partagé (hash des paramètres, comme un rendu de montage), posé sur le plan rendu réel
d'un clip du projet (image d'appui de la maquette, vraie coupe du montage pour le zoom-through, suivi du visage réel,
courbes de caméra du compositeur, encodage h.264 1080x1920), puis mesures image par image (signature des événements,
lisibilité des textes, bon clipping vert, poussée du diagramme, tremblement du dessin, dépassement et remise du
zoom, saut et réception du zoom-through, visage couvert, sous-titres dégagés). Une motion ne passe « verified » que
si rendu et toutes les mesures sont bons ; sinon son statut garde sa valeur, avec la preuve de l'échec enregistrée.
Les motions du lot 2 (famille mask) passent par le détourage réel de la personne (modèle de paths.mask_model, masque
stabilisé et mis en cache) : chaque technique est composée image par image par la chaîne de production, puis mesurée
avec ses propres preuves (débordement de barre, fond remplacé, texte peint et occlusion). Sans modèle ou sans personne
détectable, l'échec est honnête et alimente la preuve enregistrée. Résultats dans assets/motion_cache/verification.json
du projet, webm dans le cache des motions global (une clé = des paramètres exacts, partagé avec la production), masques
en cache dans assets/motion_cache/masks/ et mp4 composés dans assets/motion_cache/verify/ du projet ; le catalogue
config/motions.yaml est ensuite soigneusement remis à jour (status + verified_at)."""
import json
import subprocess
from pathlib import Path
from typing import Any, Callable, NamedTuple, Sequence

import cv2
import numpy as np
from pydantic import ValidationError

from clipper.assets import AssetError
from clipper.camera import SubjectPath, crop_box
from clipper.compositor import Composer, FramePlan, FrameReader
from clipper.compositor import frame_plan as build_frame_plan
from clipper.config import Settings
from clipper.edit_store import clip_context
from clipper.env import Toolchain
from clipper.jsonio import read_json, write_json_atomic
from clipper.motion_assets import asset_problems, cache_path, motion_key, render_motion_assets
from clipper.motion_catalog import CatalogError, load_catalog
from clipper.motion_layers import DIGITAL_RETURN_S, GLITCH_S, AlphaReader, camera_curves, focus_shift
from clipper.motion_mask import (
    BREAK_RAMP_S,
    EFFECT_RAMP_S,
    MaskError,
    MaskModel,
    checks_for,
    compose_couch_wall,
    compose_frame_break,
    compose_green_screen,
    effect_weight,
    green_background,
    param_float,
    prepare_masks,
    quality_report,
    wall_rect,
    caption_rect,
)
from clipper.motion_mockups import (
    FRAME_HEIGHT,
    FRAME_WIDTH,
    MOCKUP_FILE,
    Mockup,
    MockupFile,
    MockupSample,
    assemble,
    load_mockup_file,
)
from clipper.motion_plan import layer_of
from clipper.motion_qc import probe_motion_asset
from clipper.motion_templates import MotionEvent, MotionPage, build_motion
from clipper.project import now_iso
from clipper.render import subject_for
from clipper.render_models import MotionEventSpec, MotionSpec, RenderPlan
from clipper.resolve import ClipContext
from clipper.styles import Tones
from clipper.timeline import frame_time, map_source_time

VERSION = 1
VERIFY_DIR = Path("assets") / "motion_cache" / "verify"
VERIFICATION_FILE = Path("assets") / "motion_cache" / "verification.json"
PRE_TRIGGER_S = 0.4
LEAD_IN_S = 0.2
EXIT_MARGIN_S = 0.05
SNAP_MARGIN_S = 0.25
RETURN_TAIL_S = 0.15
EVENT_EDGE_S = 0.05
STATE_SAMPLES = 5
STATE_DIFF = 3.0
EVENT_PAIR_GAP_S = 0.2
TEXT_SAMPLES = 2
TEXT_THRESHOLD = 200
TEXT_AREA_MIN = 0.008
TEXT_CONTRAST_MIN = 60.0
CHECK_MIN_PX = 60
GROWTH_MIN_PX = 8000
BOIL_SHARE_MIN = 0.8
BOIL_PAIRS = 5
BOIL_GAP_S = 0.08
BOIL_DIFF_MIN = 1.5
ZOOM_SNAP_MIN = 1.2
RETURN_MAX = 1.05
THROUGH_PEAK_MIN = 1.3
GLITCH_MIN = 0.3
THROUGH_BLUR_MIN = 8.0
BLUR_RETURN_MAX = 2.0
CUT_JUMP_MIN = 2.0
FACE_COVERAGE_MIN = 0.6
CAPTION_USE_MAX = 0.6
CAPTION_SAMPLES = 3
ALPHA_MIN = 32


class Outcome(NamedTuple):
    motion_id: str
    status_before: str
    status_after: str
    render: Path | None
    composed: Path | None
    checks: tuple[dict[str, Any], ...]
    failure: str | None
    verified_at: str | None
    window: tuple[float, float]
    events: tuple[tuple[str, float], ...]


def _check(name: str, expected: str, measured: str, ok: bool) -> dict[str, Any]:
    return {"name": name, "expected": expected, "measured": measured, "ok": ok}


def _mean_abs_diff(a: np.ndarray | None, b: np.ndarray | None) -> float:
    if a is None or b is None or a.shape != b.shape:
        return 0.0
    return float(np.mean(np.abs(a.astype(np.int16) - b.astype(np.int16))))


def _read_frames(video: Path, times: Sequence[float], fps: float) -> list[np.ndarray | None]:
    """Images d'un mp4 composé, lues dans l'ordre du plus ancien au plus récent (les instances VideoCapture de
    OpenCV ne gèrent pas le retour en arrière) ; les instants demandés en double sont dédoublés d'abord."""
    ordered = sorted(set(times))
    capture = cv2.VideoCapture(str(video))
    try:
        frames = {}
        for moment in ordered:
            capture.set(cv2.CAP_PROP_POS_FRAMES, round(moment * fps))
            ok, frame = capture.read()
            frames[round(moment * fps)] = frame if ok else None
        result = []
        for moment in times:
            result.append(frames[round(moment * fps)])
        return result
    finally:
        capture.release()


def _local_zone(image: np.ndarray | None, zone: tuple[int, int, int, int]) -> np.ndarray | None:
    if image is None:
        return None
    x0, y0, x1, y1 = zone
    piece = image[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
    return piece if piece.size else None


def _presence(zone: np.ndarray) -> tuple[float, float]:
    """(Surface du texte, contraste) mesurés réellement dans une zone du gabarit à l'écran, quel que soit le sens :
    texte clair sur fond sombre comme texte sombre sur carte claire."""
    grey = cv2.cvtColor(zone, cv2.COLOR_BGR2GRAY)
    low, mid, high = (float(np.percentile(grey, percent)) for percent in (1, 50, 99))
    if high - mid >= mid - low:
        return float(np.mean(grey > TEXT_THRESHOLD)), high - mid
    return float(np.mean(grey < mid - TEXT_CONTRAST_MIN)), mid - low


def _green_pixels(zone: np.ndarray | None) -> int:
    """Pixels d'un vert dessiné (coche du gabarit, hue 35–95, assez saturé) dans une zone de l'image composée."""
    if zone is None:
        return 0
    hsv = cv2.cvtColor(zone, cv2.COLOR_BGR2HSV)
    mask = ((hsv[:, :, 0] >= 35) & (hsv[:, :, 0] <= 95) & (hsv[:, :, 1] > 110) & (hsv[:, :, 2] > 60))
    return int(np.sum(mask))


def _coverage(face: tuple[float, float, float, float], box: tuple[float, float, float, float]) -> float:
    """Partie d'un rectangle (x, y, largeur, hauteur en px) recouverte par un autre rectangle."""
    fx, fy, fw, fh = face
    bx, by, bw, bh = box
    left, top = max(fx, bx), max(fy, by)
    right, bottom = min(fx + fw, bx + bw), min(fy + fh, by + bh)
    if right <= left or bottom <= top or fw <= 0 or fh <= 0:
        return 0.0
    return (right - left) * (bottom - top) / (fw * fh)


def _real_cut(plan: RenderPlan) -> float | None:
    """Première vraie coupe du plan rendu (out_start du 2e segment), assez loin des deux extrémités du montage."""
    duration = plan.timeline.duration
    for segment in plan.timeline.segments[1:]:
        cut = round(segment.out_start, 3)
        if cut - 0.4 >= LEAD_IN_S and cut + 0.7 <= duration - EXIT_MARGIN_S:
            return cut
    return None


def _load_plans(project_dir: Path) -> dict[str, RenderPlan]:
    plans = {}
    for path in sorted((project_dir / "edit").glob("clip_*.render.json")):
        try:
            plan = RenderPlan.model_validate(read_json(path))
        except (OSError, ValueError):
            continue
        plans[plan.clip_id] = plan
    return plans


def _param_float(params: dict, key: str, default: float) -> float:
    try:
        return max(float(params.get(key, default)), 1e-3)
    except (TypeError, ValueError):
        return default


def _pan_window(motion_id: str, motion: Any, sample: MockupSample, plan: RenderPlan, t0: float
                ) -> tuple[tuple[float, float], dict, str | None]:
    """Fenêtre réelle d'une motion de caméra : digital_zoom et pull_back_reveal posent leur événement « start » sur
    l'image d'appui (les paramètres at_s / hold_s de l'échantillon sont rebasés pour tenir dans min_s / max_s)."""
    fps = plan.timeline.fps
    duration = plan.timeline.duration
    at_s = _param_float(sample.params, "at_s", 1.0)
    hold = _param_float(sample.params, "hold_s", 0.9)
    if motion_id == "digital_zoom":
        budget = motion.max_s - DIGITAL_RETURN_S - RETURN_TAIL_S
        at_s = max(EVENT_EDGE_S, min(at_s, max(EVENT_EDGE_S, budget - hold)))
        hold = max(0.2, min(hold, budget - at_s))
        length = min(motion.max_s, at_s + hold + DIGITAL_RETURN_S + RETURN_TAIL_S)
    else:
        budget = motion.max_s - SNAP_MARGIN_S
        at_s = max(EVENT_EDGE_S, min(at_s, max(EVENT_EDGE_S, budget - hold)))
        hold = max(0.3, min(hold, budget - at_s))
        length = min(motion.max_s, at_s + hold + SNAP_MARGIN_S)
    if length < motion.min_s:
        return (0.0, 0.0), dict(sample.params), (
            f"fenêtre de {length:g} s, {motion.name} dure de {motion.min_s:g} à {motion.max_s:g} s")
    start = t0 - at_s
    if start < 0.0 or start + length > duration - EXIT_MARGIN_S:
        return (0.0, 0.0), dict(sample.params), (
            f"{motion.name} : l'image d'appui à {t0:g} s est trop près d'une extrémité du clip ({duration:g} s)")
    params = {**sample.params, "at_s": round(frame_time(at_s, fps), 3), "hold_s": round(hold, 3)}
    return (frame_time(start, fps), frame_time(start + length, fps)), params, None


def _camera_window(motion_id: str, motion: Any, sample: MockupSample, plan: RenderPlan, t0: float
                   ) -> tuple[tuple[float, float], dict, str | None]:
    """Fenêtre du zoom-through : le pic tombe exactement sur la première vraie coupe du plan rendu."""
    if motion_id == "zoom_through":
        cut = _real_cut(plan)
        if cut is None:
            return (0.0, 0.0), dict(sample.params), (
                "aucune coupe réelle dans le plan rendu du projet : le zoom-through demande un plan à 2 segments")
        fps = plan.timeline.fps
        start, end = round(cut - 0.5, 3), round(cut + 0.7, 3)
        params = {**sample.params, "at_s": round(frame_time(cut - start, fps), 3)}
        return (frame_time(start, fps), frame_time(end, fps)), params, None
    return _pan_window(motion_id, motion, sample, plan, t0)


def _stage_window(motion: Any, sample: MockupSample, plan: RenderPlan, t0: float
                  ) -> tuple[tuple[float, float], str | None]:
    """Fenêtre d'une motion half ou band : durée de l'échantillon réduite à max_s, partant juste avant l'image d'appui."""
    duration = plan.timeline.duration
    length = min(sample.duration_s, motion.max_s)
    if length < motion.min_s:
        return (0.0, 0.0), (f"fenêtre de {length:g} s, {motion.name} dure de {motion.min_s:g} à "
                            f"{motion.max_s:g} s (échantillon {sample.duration_s:g} s)")
    fps = plan.timeline.fps
    start = max(LEAD_IN_S, min(t0 - PRE_TRIGGER_S, duration - length - EXIT_MARGIN_S))
    if start >= t0 or start + length > duration - EXIT_MARGIN_S:
        return (0.0, 0.0), (f"{motion.name} : l'image d'appui à {t0:g} s est trop près d'une extrémité du clip "
                            f"({duration:g} s)")
    return (frame_time(start, fps), frame_time(start + length, fps)), None


def _spec_for(motion_id: str, motion: Any, params: dict, window: tuple[float, float],
              band: tuple[int, int], assets_dir: Path, tones: Tones, index: int) -> MotionSpec:
    """MotionSpec de vérification, construite comme une motion de production (même clé de cache, mêmes gabarits),
    avec un identifiant propre à la passe de vérification (v01, v02…)."""
    layer = layer_of(motion_id, motion)
    duration = window[1] - window[0]
    page = build_motion(motion_id, params, duration)
    width, height = FRAME_WIDTH, (band[1] // 2 if layer == "half" else band[1])
    asset = None
    if layer in ("half", "band"):
        asset = str(cache_path(assets_dir, motion_key(motion_id, params, duration, (width, height), tones)))
    events = tuple(MotionEventSpec(at=e.at, t=round(window[0] + e.t, 3)) for e in page.events)
    return MotionSpec(
        id=f"v{index:02d}", type=motion_id, start=round(window[0], 3), end=round(window[1], 3), layer=layer,
        params=dict(params), events=events, asset=asset, asset_hash=Path(asset).stem if asset else None,
        width=width, height=height, beat="check", reason="vérification réelle de la technique", priority=2,
        confidence=1.0, face_cover=motion.face_cover)


def _isolated_plan(plan: RenderPlan, spec: MotionSpec) -> RenderPlan:
    """Plan rendu isolé pour la vérification : la motion testée seule ; B-roll, cartes, textes et flashs enlevés.
    Les zooms de production restent : ils font partie de la vraie chaîne (le suivi et la caméra s'appuient dessus)."""
    return plan.model_copy(update={"motions": (spec,), "broll": (), "cards": (), "overlays": (), "flashes": ()})


def _stage_zone(layer: str, band: tuple[int, int]) -> tuple[int, int, int, int]:
    """Zone du gabarit dans l'image composée : la demi-bande du haut pour half, la bande entière pour band."""
    top, height = band
    return (0, top, FRAME_WIDTH, top + height // 2) if layer == "half" else (0, top, FRAME_WIDTH, top + height)


def _compose_window(ffmpeg: Path, isolated: RenderPlan, frames: FramePlan, composer: Composer,
                    window: tuple[float, float], target: Path,
                    post: Callable[[int, np.ndarray], np.ndarray] | None = None) -> int:
    """Composition réelle d'une fenêtre du plan rendu par le compositeur de production, identique à compose_frames :
    le lecteur de chaque segment part de son src_start (clé 0 = le début gardé du clip), les images sont écrites au
    compositeur avec leurs indices globaux de montage (les courbes de caméra partagent ces indices), puis encodage
    h.264 1080x1920. Rien n'est simulé. post (optionnel) : post-traitement de lot 2 appliqué sur chaque image composée,
    avec l'indice global de montage."""
    fps = isolated.timeline.fps
    command = [str(ffmpeg), "-y", "-hide_banner", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
               "-s", f"{FRAME_WIDTH}x{FRAME_HEIGHT}", "-r", f"{fps:g}", "-i", "pipe:0", "-c:v", "libx264",
               "-crf", "18", "-preset", "fast", "-threads", "1", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(target)]
    sink = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=subprocess.DEVNULL)
    readers: dict[int, FrameReader] = {}
    written = 0
    code = 1
    try:
        first, last = round(window[0] * fps), round(window[1] * fps)
        for index in range(first, last):
            segment_index = int(frames.segment[index])
            segment = isolated.timeline.segments[segment_index]
            reader_key = 0 if segment.kind in ("main", "freeze") else segment_index + 1
            if reader_key not in readers:
                start = isolated.timeline.keep_start if reader_key == 0 else segment.src_start
                readers[reader_key] = FrameReader(ffmpeg, Path(isolated.source), start, isolated.source_fps,
                                                  isolated.source_width, isolated.source_height)
            frame = readers[reader_key].frame(int(frames.source_frame[index]))
            canvas = composer.compose(frame, frames, index)
            if post is not None:
                canvas = post(index, canvas)
            sink.stdin.write(np.ascontiguousarray(canvas).tobytes())
            written += 1
        sink.stdin.close()
        code = sink.wait()
    finally:
        for reader in readers.values():
            reader.close()
        composer.close()
        if not sink.stdin.closed:
            sink.stdin.close()
    if code != 0:
        target.unlink(missing_ok=True)
        raise RuntimeError(f"encodage de la fenêtre en échec : {target.name}")
    return written


def _base_window(ffmpeg: Path, isolated: RenderPlan, frames: FramePlan, composer: Composer,
                 window: tuple[float, float], band: tuple[int, int]) -> list[np.ndarray]:
    """Contenu réel de la bande avant tout effet : le détourage et chaque technique de lot 2 s'appliquent à ce que le
    compositeur de production rend (mêmes lectures et mouvements de caméra que _compose_window), image par image, et
    la bande est gardée en mémoire vive pour les mesures et la référence « avant » des compositors."""
    fps = isolated.timeline.fps
    readers: dict[int, FrameReader] = {}
    bands = []
    top, height = band
    try:
        first, last = round(window[0] * fps), round(window[1] * fps)
        for index in range(first, last):
            segment_index = int(frames.segment[index])
            segment = isolated.timeline.segments[segment_index]
            reader_key = 0 if segment.kind in ("main", "freeze") else segment_index + 1
            if reader_key not in readers:
                start = isolated.timeline.keep_start if reader_key == 0 else segment.src_start
                readers[reader_key] = FrameReader(ffmpeg, Path(isolated.source), start, isolated.source_fps,
                                                  isolated.source_width, isolated.source_height)
            canvas = composer.compose(readers[reader_key].frame(int(frames.source_frame[index])), frames, index)
            bands.append(canvas[top:top + height])
    finally:
        for reader in readers.values():
            reader.close()
        composer.close()
    return bands


def _verify_mask_motion(motion_id: str, motion: Any, mockup: MockupFile, plans: dict[str, RenderPlan],
                        settings: Settings, toolchain: Toolchain, project_dir: Path, band: tuple[int, int],
                        index: int, segmenter: Any) -> Outcome:
    """Vérification réelle d'une technique de lot 2 (famille mask) : détourage de la personne sur la bande rendue par
    le compositeur de production (u2net_human_seg de paths.mask_model, masque stabilisé et mis en cache en PNG),
    composition OpenCV de la technique sur les images, puis mesures dédiées (débordement de barre, fond remplacé,
    texte peint et occlusion). Sans modèle, sans personne détectable ou sans ressource demandée, échec honnête :
    statut inchangé et preuve enregistrée."""
    status = motion.status
    clip_id = mockup.backdrop_a.clip
    try:
        plan = plans[clip_id]
    except KeyError:
        return _failed(motion_id, status, f"plan rendu introuvable pour {clip_id} : lancez « clipper edit » avant "
                                          f"la vérification (edit/clip_XXX.render.json)")
    try:
        t0 = map_source_time(mockup.backdrop_a.at_s, plan.timeline)
        if t0 is None:
            return _failed(motion_id, status,
                           f"l'image d'appui à {mockup.backdrop_a.at_s:g} s tombe dans une partie coupée du clip "
                           f"{clip_id} : changez backdrop_a dans {MOCKUP_FILE.as_posix()}")
        sample = mockup.motions[motion_id]
        window, params, failure = _camera_window(motion_id, motion, sample, plan, t0)
        if failure is not None:
            return _failed(motion_id, status, failure)
    except (AssetError, KeyError, OSError, ValueError) as exc:
        return _failed(motion_id, status, str(exc))
    model_path = settings.hardware.paths.mask_model
    if segmenter is not None:
        segment, sha = segmenter, "injection-de-test"
    else:
        if model_path is None:
            return _failed(motion_id, status, "détourage indisponible : renseignez paths.mask_model dans "
                                              "config/hardware.yaml")
        if not model_path.is_file():
            return _failed(motion_id, status, f"modèle de détourage introuvable à {model_path}")
        try:
            model = MaskModel(model_path)
        except (OSError, ValueError) as exc:
            return _failed(motion_id, status, f"modèle de détourage illisible : {exc}")
        segment, sha = model.masks, model.sha
    try:
        fps = plan.timeline.fps
        duration_s = window[1] - window[0]
        at = param_float(params, "at_s", 1.0)
        hold = param_float(params, "hold_s", 0.9)
        events = (MotionEventSpec(at="start", t=round(window[0], 3)),
                  MotionEventSpec(at="peak", t=round(min(window[0] + at, window[1]), 3)),
                  MotionEventSpec(at="end", t=round(min(window[0] + at + hold, window[1]), 3)))
        spec = MotionSpec(id=f"v{index:02d}", type=motion_id, start=round(window[0], 3), end=round(window[1], 3),
                          layer=layer_of(motion_id, motion), params=dict(params), events=events, asset=None,
                          asset_hash=None, width=FRAME_WIDTH, height=band[1], beat="check",
                          reason="vérification réelle du détourage (lot 2)", priority=2, confidence=1.0,
                          face_cover=motion.face_cover)
        isolated = _isolated_plan(plan, spec)
        frames = build_frame_plan(isolated, None, settings.styles.zoom.max_factor)
        composer = Composer(isolated, settings.styles, FRAME_WIDTH, FRAME_HEIGHT, cv2.INTER_CUBIC,
                            settings.pipeline.edit.tracking.headroom, toolchain.ffmpeg)
        bands = _base_window(toolchain.ffmpeg, isolated, frames, composer, window, band)
        fingerprint = "|".join((plan.edit_hash, plan.styles_hash, motion_id,
                               json.dumps(params, sort_keys=True, default=str), f"{band}", f"{window}"))
        mask_set = prepare_masks(project_dir / "assets" / "motion_cache" / "masks", motion_id, sha, fingerprint,
                                 bands, segment)
        metrics, problems = quality_report(mask_set.masks)
        if problems:
            raise MaskError("; ".join(problems) + f" ({json.dumps(metrics)})")
        background, dim = None, 1.0
        if motion_id == "green_screen":
            background = green_background(params, settings.hardware.paths.assets_dir, band)
            dim = float(settings.styles.identity.fit_background_dim)
        caption = caption_rect(plan, settings, band)
        rect = None
        if motion_id == "couch_wall":
            safe = settings.styles.identity.safe_zone
            rect = wall_rect(mask_set.masks, band, (float(safe.left), float(safe.right)), caption)
        ramp = BREAK_RAMP_S if motion_id == "frame_break" else EFFECT_RAMP_S
        first = round(window[0] * fps)

        def post(position: int, canvas: np.ndarray) -> np.ndarray:
            weight = effect_weight((position - first) / fps, at, hold, duration_s, ramp)
            if weight <= 0.0:
                return canvas
            mask = mask_set.masks[position - first]
            if motion_id == "frame_break":
                return compose_frame_break(canvas, band, mask, params, weight)
            if motion_id == "green_screen":
                return compose_green_screen(canvas, band, mask, background, weight, dim)
            return compose_couch_wall(canvas, band, mask, params, weight, rect)

        composer = Composer(isolated, settings.styles, FRAME_WIDTH, FRAME_HEIGHT, cv2.INTER_CUBIC,
                            settings.pipeline.edit.tracking.headroom, toolchain.ffmpeg)
        target = project_dir / VERIFY_DIR / f"{motion_id}.mp4"
        count = _compose_window(toolchain.ffmpeg, isolated, frames, composer, window, target, post)
    except (AssetError, MaskError, OSError, RuntimeError, ValueError) as exc:
        return _failed(motion_id, status, str(exc))
    checks = [_check("composé", f"fenêtre de {duration_s:.2f} s composée par le compositeur de production avec "
                     "détourage de la personne", f"{count} images", count >= max(round(duration_s * fps) - 1, 1)),
              _check("détourage", "couverture, images vides et stabilité du masque dans les limites",
                     json.dumps(metrics), not problems)]
    try:
        checks.extend(checks_for(motion_id, target, fps, band, mask_set.masks, mask_set.bands, params, caption,
                                 window, rect))
    except (MaskError, OSError, RuntimeError, ValueError) as exc:
        return _failed(motion_id, status, str(exc))
    events_out = tuple((event.at, event.t) for event in spec.events)
    if all(check["ok"] for check in checks):
        after, verified, failure = "verified", now_iso(), None
    else:
        after = "partial" if status == "verified" else status
        verified, failure = None, "; ".join(
            f"{check['name']} : mesuré {check['measured']} sans {check['expected']}" for check in checks
            if not check["ok"])
    return Outcome(motion_id, status, after, None, target, tuple(checks), failure, verified,
                   (round(window[0], 3), round(window[1], 3)), events_out)


def _signature_check(spec: MotionSpec, composed: Path, fps: float, zone: tuple[int, int, int, int]) -> dict[str, Any]:
    """Signature : un changement d'image visible autour de chaque événement marquant du gabarit (temps locaux, diff
    mesurée dans la zone du gabarit : l'arrivée d'un item ne doit pas se noyer dans le plein cadre)."""
    events = [event for event in spec.events if event.at != "end"]
    if not events:
        return _check("signature", "aucun événement marquant", "gabarit sans événement", True)
    pairs = []
    for event in events:
        early = max(1 / fps, event.t - spec.start - EVENT_PAIR_GAP_S)
        late = min(spec.end - spec.start - 1 / fps, event.t - spec.start + EVENT_PAIR_GAP_S)
        pairs.append((early, late))
    frames = _read_frames(composed, [moment for pair in pairs for moment in pair], fps)
    measured = [_mean_abs_diff(_local_zone(frames[position * 2], zone),
                               _local_zone(frames[position * 2 + 1], zone))
                for position in range(len(pairs))]
    detail = ", ".join(f"{value:.1f}" for value in measured)
    return _check("signature", "changement visible à chaque événement marquant", detail,
                  all(value > STATE_DIFF for value in measured))


def _text_check(spec: MotionSpec, composed: Path, fps: float, zone: tuple[int, int, int, int]) -> dict[str, Any]:
    window = spec.end - spec.start
    times = [window * (position + 1) / (TEXT_SAMPLES + 1) for position in range(TEXT_SAMPLES)]
    samples = []
    for time_s in times:
        piece = _local_zone(_read_frames(composed, [time_s], fps)[0], zone)
        samples.append(_presence(piece) if piece is not None else (0.0, 0.0))
    readable = all(bright > TEXT_AREA_MIN and contrast > TEXT_CONTRAST_MIN for bright, contrast in samples)
    detail = " ; ".join(f"surface {bright:.3f}, contraste {contrast:.0f}" for bright, contrast in samples)
    return _check("lisibilité", "texte visible et contrasté dans la zone du gabarit", detail or "aucune image", readable)


def _checklist_check(spec: MotionSpec, composed: Path, fps: float, zone: tuple[int, int, int, int]) -> dict[str, Any]:
    """À chaque élément, une coche verte réellement dessinée dans la zone du gabarit."""
    greens = []
    for event in spec.events:
        if event.at != "item":
            continue
        moment = min(event.t + 0.15, spec.end - 1 / fps) - spec.start
        piece = _local_zone(_read_frames(composed, [moment], fps)[0], zone)
        greens.append(_green_pixels(piece) if piece is not None else 0)
    detail = ", ".join(str(green) for green in (greens or [0])) + " px"
    return _check("cases cochées", f"coche verte à chaque élément ({CHECK_MIN_PX} px minimum)", detail,
                  bool(greens) and min(greens) >= CHECK_MIN_PX)


def _chart_check(spec: MotionSpec, composed: Path, fps: float, zone: tuple[int, int, int, int]) -> dict[str, Any]:
    early = max(0.35, (spec.end - spec.start) * 0.1)
    late = min((spec.end - spec.start) - 0.4, (spec.end - spec.start) * 0.9)
    zones = [_local_zone(frame, zone) for frame in _read_frames(composed, [early, late], fps)]
    light = [int(np.sum(np.max(piece, axis=2) > ALPHA_MIN)) if piece is not None else 0 for piece in zones]
    grown = len(light) == 2 and light[1] >= light[0] + GROWTH_MIN_PX
    detail = f"{light[0]} → {light[1]} px" if len(light) == 2 else "aucune image lue"
    return _check("diagramme", f"l'aire dessinée grandit de {GROWTH_MIN_PX} px minimum", detail, grown)


def _boil_check(spec: MotionSpec, composed: Path, fps: float, zone: tuple[int, int, int, int]) -> dict[str, Any]:
    """Le dessin tremble : entre deux images proches, le calque du dessin diffère (cycle de boil de {BOIL_GAP_S} s)."""
    window = spec.end - spec.start
    pairs = []
    for position in range(BOIL_PAIRS):
        cursor = 0.15 + position * max(window - 0.35, 0.16) / BOIL_PAIRS
        pairs.append((cursor, cursor + BOIL_GAP_S))
    frames = _read_frames(composed, [moment for pair in pairs for moment in pair], fps)
    bumped = total = 0
    for position, (_early, late) in enumerate(pairs):
        zone_early = _local_zone(frames[position * 2], zone)
        zone_late = _local_zone(frames[position * 2 + 1], zone)
        if zone_early is None or zone_late is None:
            continue
        total += 1
        if _mean_abs_diff(zone_early, zone_late) >= BOIL_DIFF_MIN:
            bumped += 1
    share = bumped / total if total else 0.0
    return _check("tremblement", f"le dessin bouge {BOIL_SHARE_MIN:.0%} du temps minimum", f"{share:.0%}",
                  total > 0 and share >= BOIL_SHARE_MIN)


def _through_checks(spec: MotionSpec, composed: Path, frames: FramePlan, fps: float,
                    plan: RenderPlan) -> list[dict[str, Any]]:
    """Le zoom-through : poussée au pic, rendez-vous exact sur la vraie coupe, saut d'image et atterrissage."""
    camera = frames.camera
    first, last = round(spec.start * fps), round(spec.end * fps) - 1
    peak_abs = min((event.t for event in spec.events if event.at == "peak"), default=spec.start)
    peak = peak_abs - spec.start
    cut = min(plan.timeline.segments[1:], key=lambda segment: abs(segment.out_start - peak_abs)).out_start
    peak_zoom = float(np.max(camera.zoom[first:last + 1]))
    landing = max(float(camera.zoom[max(0, last - 2)]), float(camera.zoom[last]))
    blur_peak = float(np.max(camera.blur[first:last + 1]))
    blur_return = max(float(camera.blur[last]), float(camera.blur[max(0, last - 2)]))
    stable = _read_frames(composed, [peak - 0.45, peak - 0.4, peak - 0.35, peak - 0.3], fps)
    baseline = float(np.mean([_mean_abs_diff(a, b) for a, b in zip(stable[:-1], stable[1:])])) if len(stable) > 1 \
        else 0.0
    pair = _read_frames(composed, [max(1 / fps, peak - 1 / fps), peak], fps)
    jump = _mean_abs_diff(pair[0], pair[1])
    return [_check("dépassement", f"poussée du zoom au pic ({THROUGH_PEAK_MIN} minimum)", f"{peak_zoom:.2f}",
                   peak_zoom >= THROUGH_PEAK_MIN),
            _check("rendez-vous", f"le pic tombe sur la vraie coupe de {cut:.2f} s (tolérance de deux images, {2 / fps:.2f} s)",
                   f"{abs(peak_abs - cut):.3f} s", abs(peak_abs - cut) <= 2 / fps),
            _check("atterrissage", f"zoom ramé à {RETURN_MAX:g} maximum après la coupe", f"{landing:.2f}",
                   landing <= RETURN_MAX),
            _check("netteté", f"le flou monte au pic ({THROUGH_BLUR_MIN} minimum) puis revient net en fin de fenêtre",
                   f"{blur_peak:.1f} → {blur_return:.1f}",
                   blur_peak >= THROUGH_BLUR_MIN and blur_return <= BLUR_RETURN_MAX),
            _check("saut de coupe", f"saut d'image de {CUT_JUMP_MIN:g}x la variation normale", f"{jump:.1f}",
                   jump >= CUT_JUMP_MIN * max(baseline, 1e-6))]


def _camera_checks(spec: MotionSpec, composed: Path, frames: FramePlan, fps: float,
                   plan: RenderPlan) -> list[dict[str, Any]]:
    """Les vraies courbes de caméra du compositeur (frames.camera) mesurées aux instants de la fenêtre."""
    camera = frames.camera
    if camera is None:
        return []
    first, last = round(spec.start * fps), round(spec.end * fps) - 1
    if spec.type == "zoom_through":
        return _through_checks(spec, composed, frames, fps, plan)
    if spec.type == "digital_zoom":
        at_s = _param_float(spec.params, "at_s", 1.0)
        snap_idx = round((spec.start + at_s) * fps)
        held = float(np.max(camera.zoom[min(snap_idx, last):min(snap_idx + round(_param_float(
            spec.params, "hold_s", 0.9) * fps), last + 1)]))
        glitch = float(np.max(camera.glitch[min(snap_idx, last):min(snap_idx + round(GLITCH_S * fps), last + 1)]))
        landing = float(camera.zoom[last])
        return [_check("dépassement", f"zoom net posé d'un coup ({ZOOM_SNAP_MIN:g} minimum)", f"{held:.2f}",
                       held >= ZOOM_SNAP_MIN),
                _check("coupure", f"vibration du signal au déclenchement ({GLITCH_MIN})", f"{glitch:.2f}",
                       glitch >= GLITCH_MIN),
                _check("retour", f"zoom ramé à {RETURN_MAX:g} en fin de fenêtre", f"{landing:.2f}",
                       landing <= RETURN_MAX)]
    tight = float(camera.zoom[first])
    landing = float(camera.zoom[last])
    return [_check("dépassement", f"serrage du recadrage au début ({ZOOM_SNAP_MIN:g} minimum)", f"{tight:.2f}",
                   tight >= ZOOM_SNAP_MIN),
            _check("retour", f"recadrage ramé à {RETURN_MAX:g} en fin de fenêtre", f"{landing:.2f}",
                   landing <= RETURN_MAX)]


def _face_check(spec: MotionSpec, frames: FramePlan, subject: SubjectPath, context: ClipContext,
                settings: Settings, band: tuple[int, int], fps: float) -> dict[str, Any] | None:
    """Le vrai suivi du visage et les vraies courbes de recadrage : le visage reste dans le cadre camera motion."""
    if subject is None or spec.face_cover == "none" or frames.camera is None:
        return None
    headroom = settings.pipeline.edit.tracking.headroom
    aspect = FRAME_WIDTH / band[1]
    square_scale = context.height / context.width
    coverage = []
    for position in range(STATE_SAMPLES):
        index = round((spec.start + (spec.end - spec.start) * (position + 0.5) / STATE_SAMPLES) * fps)
        zoom = float(frames.zoom[index])
        x, y = float(frames.x[index]), float(frames.y[index])
        camera = frames.camera
        if camera.focus_weight[index] > 0:
            x, y = focus_shift(x, y, zoom, (float(camera.focus_x[index]), float(camera.focus_y[index])),
                               float(camera.focus_weight[index]), aspect, (context.width, context.height))
        sample = min(max(int(frames.source_frame[index]), 0), len(subject.missing) - 1)
        if subject.missing[sample]:
            continue
        height_px = float(subject.size[sample]) * context.height
        face = (float(subject.x[sample]) * context.width - height_px * square_scale / 2,
                float(subject.y[sample]) * context.height - height_px / 2, height_px * square_scale, height_px)
        coverage.append(_coverage(face, crop_box(x, y, zoom, aspect, context.width, context.height, headroom)))
    if not coverage:
        return None
    measured = min(coverage)
    return _check("visage recadré", f"le visage reste dans le recadrage (au moins {FACE_COVERAGE_MIN:.0%})",
                  f"{measured:.0%}", measured >= FACE_COVERAGE_MIN)


def _caption_check(spec: MotionSpec, asset: Path, ffmpeg: Path, fps: float, plan: RenderPlan, settings: Settings,
                   band: tuple[int, int]) -> dict[str, Any] | None:
    """La motion de bande laisse le sous-titre en bas de bande respirer : alpha au rect des sous-titres."""
    if spec.layer != "band" or spec.asset is None:
        return None
    identity = settings.styles.identity
    preset = settings.styles.caption_presets.get(plan.captions.preset)
    y_local = round(identity.positions[plan.captions.position] * FRAME_HEIGHT) - band[0]
    if preset is None or not 0 < y_local < band[1]:
        return None
    margin = max(round(preset.font_size * 0.75), 8)
    x0 = round(identity.safe_zone.left * FRAME_WIDTH)
    x1 = FRAME_WIDTH - round(identity.safe_zone.right * FRAME_WIDTH)
    uses = []
    reader = AlphaReader(ffmpeg, asset, fps, spec.width, spec.height)
    try:
        for position in range(CAPTION_SAMPLES):
            time_s = spec.start + (spec.end - spec.start) * (position + 1) / (CAPTION_SAMPLES + 1)
            block = reader.frame(round((time_s - spec.start) * fps))[max(0, y_local - margin):min(
                band[1], y_local + margin), x0:x1, 3]
            uses.append(float(np.mean(block > ALPHA_MIN)))
    finally:
        reader.close()
    measured = min(uses) if uses else 0.0
    return _check("sous-titres dégagés", f"la région du sous-titre reste libre (au plus {CAPTION_USE_MAX:.0%})",
                  f"{measured:.0%}", measured <= CAPTION_USE_MAX)


def _failed(motion_id: str, status: str, failure: str) -> Outcome:
    """Échec honnête : le statut ne bouge pas (ou redescend « partial » si la motion était « verified »)."""
    return Outcome(motion_id, status, "partial" if status == "verified" else status, None, None, (), failure,
                   None, (0.0, 0.0), ())


def _verify_motion(motion_id: str, motion: Any, mockup: MockupFile, plans: dict[str, RenderPlan],
                   settings: Settings, toolchain: Toolchain, project_dir: Path, band: tuple[int, int],
                   index: int, segmenter: Any = None) -> Outcome:
    """Vérification réelle d'une motion du catalogue : rendu du gabarit en cache, composition par la chaîne de
    production, mesures sur les images. Chaque échec est honnête : statut inchangé (ou « partial » si la motion
    était « verified ») et preuve enregistrée."""
    status = motion.status
    clip_id = mockup.backdrop_a.clip
    if motion.family == "mask":
        return _verify_mask_motion(motion_id, motion, mockup, plans, settings, toolchain, project_dir, band,
                                   index, segmenter)
    try:
        plan = plans[clip_id]
        context = clip_context(project_dir, plan.clip_id, settings, toolchain)
        t0 = map_source_time(mockup.backdrop_a.at_s, plan.timeline)
        if t0 is None:
            return _failed(motion_id, status,
                           f"l'image d'appui à {mockup.backdrop_a.at_s:g} s tombe dans une partie coupée du clip "
                           f"{clip_id} : changez backdrop_a dans {MOCKUP_FILE.as_posix()}")
        layer = layer_of(motion_id, motion)
        sample = mockup.motions[motion_id]
        if layer == "camera":
            window, params, failure = _camera_window(motion_id, motion, sample, plan, t0)
        else:
            window, failure = _stage_window(motion, sample, plan, t0)
            params = dict(sample.params)
        if failure is not None:
            return _failed(motion_id, status, failure)
        try:
            spec = _spec_for(motion_id, motion, params, window, band,
                             settings.hardware.paths.assets_dir, settings.styles.tones, index)
        except (ValueError, ValidationError) as exc:
            return _failed(motion_id, status, f"paramètres refusés par le gabarit : {exc}")
    except (AssetError, KeyError, OSError, ValueError, ValidationError) as exc:
        return _failed(motion_id, status, str(exc))

    asset = None
    checks: list[dict[str, Any]] = []
    try:
        if spec.asset is not None:
            hyperframes = settings.hardware.paths.hyperframes_bin
            if hyperframes is None:
                return _failed(motion_id, status,
                               "HyperFrames introuvable : renseignez paths.hyperframes_bin dans config/hardware.yaml")
            fonts_dir = settings.hardware.paths.font_file.parent
            try:
                render_motion_assets([spec], hyperframes, fonts_dir, settings.styles.tones)
            except AssetError as exc:
                return _failed(motion_id, status, str(exc))
            problems = asset_problems(probe_motion_asset(toolchain.ffprobe, Path(spec.asset)), spec)
            if problems:
                Path(spec.asset).unlink(missing_ok=True)
                render_motion_assets([spec], hyperframes, fonts_dir, settings.styles.tones)
                problems = asset_problems(probe_motion_asset(toolchain.ffprobe, Path(spec.asset)), spec)
            if problems:
                return _failed(motion_id, status, "; ".join(problems))
            checks.append(_check("rendu", "webm alpha de la maquette, en cache des motions",
                                 Path(spec.asset).name, True))
            asset = Path(spec.asset)

        isolated = _isolated_plan(plan, spec)
        fps = plan.timeline.fps
        subject = subject_for(isolated, context, settings) if layer == "camera" else None
        frames = build_frame_plan(isolated, subject, settings.styles.zoom.max_factor)
        composer = Composer(isolated, settings.styles, FRAME_WIDTH, FRAME_HEIGHT, cv2.INTER_CUBIC,
                            settings.pipeline.edit.tracking.headroom, toolchain.ffmpeg)
        target = project_dir / VERIFY_DIR / f"{motion_id}.mp4"
        count = _compose_window(toolchain.ffmpeg, isolated, frames, composer, window, target)
        duration_s = window[1] - window[0]
        checks.append(_check("composé", f"fenêtre de {duration_s:.2f} s composée par le compositeur de production",
                             f"{count} images", count >= max(round(duration_s * fps) - 1, 1)))
        if layer != "camera":
            zone = _stage_zone(layer, band)
            checks.append(_signature_check(spec, target, fps, zone))
            checks.append(_text_check(spec, target, fps, zone))
            if motion_id == "checklist":
                checks.append(_checklist_check(spec, target, fps, zone))
            elif motion_id == "chart_grow":
                checks.append(_chart_check(spec, target, fps, zone))
            elif motion_id == "doodle_boil":
                checks.append(_boil_check(spec, target, fps, zone))
        else:
            checks.extend(_camera_checks(spec, target, frames, fps, plan))
            face = _face_check(spec, frames, subject, context, settings, band, fps)
            if face is not None:
                checks.append(face)
        caption = _caption_check(spec, asset, toolchain.ffmpeg, fps, plan, settings, band)
        if caption is not None:
            checks.append(caption)
    except (AssetError, OSError, RuntimeError, ValueError, ValidationError) as exc:
        return _failed(motion_id, status, str(exc))

    events = tuple((event.at, round(event.t, 3)) for event in spec.events)
    if checks and all(check["ok"] for check in checks):
        after, verified, failure = "verified", now_iso(), None
    else:
        after = "partial" if status == "verified" else status
        verified, failure = None, "; ".join(f"{check['name']} : mesuré {check['measured']} sans "
                                            f"{check['expected']}" for check in checks if not check["ok"])
    return Outcome(motion_id, status, after, asset, target, tuple(checks), failure, verified,
                   (round(window[0], 3), round(window[1], 3)), events)


def _journal(outcome: Outcome) -> dict[str, Any]:
    """Le bilan JSON d'une motion : statut avant/après, pièces à conviction et détail des mesures."""
    return {"status_before": outcome.status_before, "status_after": outcome.status_after,
            "verified_at": outcome.verified_at,
            "render": str(outcome.render) if outcome.render is not None else None,
            "composed": str(outcome.composed) if outcome.composed is not None else None,
            "window": list(outcome.window), "checks": [dict(check) for check in outcome.checks],
            "failure": outcome.failure}


def run_verify(settings: Settings, toolchain: Toolchain, catalog: Any, project_dir: Path,
               only: tuple[str, ...] = (), file: Path | None = None,
               catalog_file: Path | None = None, segmenter: Any = None) -> dict[str, Any]:
    """Vérifie les motions demandées (lot 1a, 1b et 2 par défaut) sur une maquette réelle, écrit
    assets/motion_cache/verification.json, met à jour le catalogue des motions et fabrique la bobine des essais."""
    letterbox = settings.styles.identity.letterbox
    if letterbox is None:
        raise AssetError("la vérification des motions demande le cadre à barres noires "
                         "(identity.letterbox de styles.yaml)")
    mockup = load_mockup_file(file or project_dir / MOCKUP_FILE)
    wanted = [motion_id for motion_id in catalog.motions if motion_id in mockup.motions
              and (not only or motion_id in only)]
    unknown = sorted(set(only) - set(wanted))
    if unknown:
        raise AssetError(f"motions inconnues ou sans échantillon de maquette : {', '.join(unknown)}")
    plans = _load_plans(project_dir)
    band = letterbox.band(FRAME_HEIGHT)
    (project_dir / VERIFY_DIR).mkdir(parents=True, exist_ok=True)
    outcomes = {}
    for index, motion_id in enumerate(wanted, start=1):
        outcomes[motion_id] = _verify_motion(motion_id, catalog.motions[motion_id], mockup, plans, settings,
                                             toolchain, project_dir, band, index, segmenter)
    report = project_dir / VERIFICATION_FILE
    write_json_atomic(report, {"schema_version": VERSION, "generated_at": now_iso(), "project": str(project_dir),
                               "outcomes": {motion_id: _journal(outcome) for motion_id, outcome in outcomes.items()}})
    changes = {motion_id: (outcome.status_after, outcome.verified_at)
               for motion_id, outcome in outcomes.items() if outcome.status_after != outcome.status_before}
    if catalog_file is not None and changes:
        update_motion_statuses(catalog_file, changes)
    reel: Path | None = None
    sheets: list[Path] = []
    pieces = []
    for motion_id in wanted:
        outcome = outcomes[motion_id]
        if outcome.composed is None:
            continue
        page = MotionPage("", tuple(MotionEvent(at=at, t=t) for at, t in outcome.events))
        pieces.append(Mockup(motion_id, outcome.composed, outcome.window[1] - outcome.window[0], page))
    if pieces:
        (project_dir / VERIFY_DIR / "work").mkdir(parents=True, exist_ok=True)
        reel, sheets = assemble(toolchain.ffmpeg, pieces, project_dir / VERIFY_DIR,
                                settings.hardware.paths.font_file)
    return {"report": report, "outcomes": outcomes, "updated": sorted(changes), "reel": reel, "sheets": sheets}


def update_motion_statuses(catalog_file: Path,
                           updates: dict[str, tuple[str, str | None]]) -> None:
    """Écriture chirurgicale du YAML du catalogue : la ligne « status » de chaque motion demandée, plus une ligne
    « verified_at » pour les motions vérifiées (et jamais un commentaire en moins). La moindre incohérence est
    détectée par une relecture complète du catalogue."""
    text = catalog_file.read_text(encoding="utf-8")
    lines = text.splitlines()
    for motion_id, (status, verified_at) in updates.items():
        head = f"  {motion_id}:"
        start = next((no for no, line in enumerate(lines) if line.rstrip() == head), None)
        if start is None:
            raise CatalogError(f"bloc de motion introuvable dans {catalog_file.name} : {motion_id}")
        end = next((no for no in range(start + 1, len(lines)) if lines[no] and not lines[no].startswith("    ")),
                   len(lines))
        block = []
        for line in lines[start + 1:end]:
            if line.lstrip().startswith("status:"):
                block.append("    status: " + status)
            elif line.lstrip().startswith("verified_at:"):
                continue
            else:
                block.append(line)
        if verified_at is not None:
            anchor = next((no for no, line in enumerate(block) if line.lstrip().startswith("version:")),
                          len(block) - 1)
            block.insert(anchor + 1, f'    verified_at: "{verified_at}"')
        lines[start + 1:end] = block
    updated = "\n".join(lines) + "\n"
    if updated != text:
        catalog_file.write_text(updated, encoding="utf-8")
    load_catalog(catalog_file)
