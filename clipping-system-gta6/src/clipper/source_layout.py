"""Repérage de la facecam d'un live (révision R1 : ne jamais prendre un visage de PNJ pour la facecam).

Une facecam n'est retenue que si **tous** les critères tiennent, mesurés sur des images réparties sur tout le VOD :
1. persistance : un visage au même endroit sur la plupart des images ;
2. persistance à travers les changements de plan du gameplay (un PNJ disparaît quand le jeu change de plan) ;
3. stabilité géométrique : centre et taille du visage peu dispersés ;
4. fond stable autour du visage (une caméra fixe), alors que le gameplay varie ;
5. position plausible : un visage central doit passer des seuils plus stricts ;
6. contrôle par clip (`clip_facecam_presence`) avant toute mise en page avec facecam.
Sous le seuil de confiance : aucune facecam. Le résultat est une proposition à valider par un humain, avec sa planche.
"""
import subprocess
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Literal

import cv2
import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from clipper.gta_config import SourceLayoutConfig
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import now_iso

LAYOUT_FILE = Path("layout") / "source_layout.json"
SHEET_FILE = Path("layout") / "source_layout_sheet.jpg"
CLUSTER_IOU = 0.3
CLUSTER_DISTANCE = 0.6
OVERLAY_WIDTH = 160
STABLE_STD = 14.0
MAX_OVERLAY_SHARE = 0.35
SNAP_EDGE = 0.03
THUMB = (64, 36)
UNKNOWN_SCORE = 0.75
FAILED_CAP = 0.5
Box = tuple[float, float, float, float]
Face = tuple[float, float, float, float, float]
Detect = Callable[[np.ndarray], Sequence[Face]]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Criterion(_Strict):
    value: float | None
    threshold: float
    passed: bool
    note: str = ""


class FacecamCandidate(_Strict):
    face_box: Box
    region: Box
    hits: int = Field(ge=0)
    central: bool
    criteria: dict[Literal["persistence", "cut_persistence", "position_std", "background_ratio"], Criterion]
    confidence: float = Field(ge=0, le=1)
    accepted: bool


class SourceLayout(_Strict):
    schema_version: Literal[1] = 1
    samples: int = Field(ge=1)
    sample_times: tuple[float, ...]
    facecam: FacecamCandidate | None
    candidates: tuple[FacecamCandidate, ...]
    confidence: float = Field(ge=0, le=1)
    sheet: str | None
    extra_masks: tuple[Box, ...] = ()
    approved: bool = False
    approved_at: str | None = None


def _iou(a: Box, b: Box) -> float:
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    inter = max(0.0, x1 - x0) * max(0.0, y1 - y0)
    union = a[2] * a[3] + b[2] * b[3] - inter
    return inter / union if union > 0 else 0.0


def _likeness(a: Box, b: Box) -> float:
    """Même visage au même endroit : boîtes qui se recouvrent, ou centres à moins de 0,6 taille de visage.
    (Mesuré sur un vrai live : un streamer qui bouge la tête fait varier une petite boîte au point de casser le seul
    recouvrement, et son visage se retrouvait éclaté en trois groupes dont aucun n'atteignait 60 %.)"""
    size = max(a[2], a[3], b[2], b[3])
    distance = float(np.hypot(a[0] + a[2] / 2 - b[0] - b[2] / 2, a[1] + a[3] / 2 - b[1] - b[3] / 2))
    return max(_iou(a, b) / CLUSTER_IOU, (CLUSTER_DISTANCE * size) / max(distance, 1e-9))


def cluster_faces(faces_per_sample: Sequence[Sequence[Face]]) -> list[dict[int, Box]]:
    """Regroupe les visages par position : un groupe = {indice d'image: boîte}."""
    clusters: list[dict[int, Box]] = []
    for index, faces in enumerate(faces_per_sample):
        for face in sorted(faces, key=lambda f: -f[4]):
            box = tuple(float(v) for v in face[:4])
            best = max(clusters, key=lambda c: _likeness(_mean_box(c), box), default=None)
            if best is not None and _likeness(_mean_box(best), box) >= 1.0:
                if index not in best:
                    best[index] = box
            else:
                clusters.append({index: box})
    return clusters


def _mean_box(cluster: dict[int, Box]) -> Box:
    return tuple(float(v) for v in np.mean(np.asarray(list(cluster.values())), axis=0))


def facecam_region(face: Box, scale: tuple[float, float]) -> Box:
    cx, cy = face[0] + face[2] / 2, face[1] + face[3] / 2
    w, h = min(1.0, face[2] * scale[0]), min(1.0, face[3] * scale[1])
    x, y = min(max(0.0, cx - w / 2), 1 - w), min(max(0.0, cy - h / 2), 1 - h)
    return round(x, 4), round(y, 4), round(w, 4), round(h, 4)


def overlay_rectangle(frames: Sequence[np.ndarray], face: Box) -> Box | None:
    """Fenêtre de la webcam incrustée : zone **stable dans le temps** (la pièce filmée) qui entoure le visage, alors que
    le gameplay autour change sans cesse. Renvoie None si la zone trouvée n'est pas plausible (on garde alors
    l'estimation à partir de la taille du visage)."""
    if len(frames) < 4:
        return None
    source_h, source_w = frames[0].shape[:2]
    width, height = OVERLAY_WIDTH, max(2, round(OVERLAY_WIDTH * source_h / source_w))
    stack = np.stack([cv2.cvtColor(cv2.resize(f, (width, height), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
                      for f in frames]).astype(np.float32)
    stable = (stack.std(axis=0) < STABLE_STD).astype(np.uint8)
    # La personne bouge : son visage et son buste comptent comme la webcam.
    fx, fy, fw, fh = (face[0] * width, face[1] * height, face[2] * width, face[3] * height)
    x0, x1 = int(max(0, fx - fw)), int(min(width, fx + 2 * fw))
    y0, y1 = int(max(0, fy - 0.5 * fh)), int(min(height, fy + 3 * fh))
    stable[y0:y1, x0:x1] = 1
    stable = cv2.morphologyEx(stable, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))
    _, labels = cv2.connectedComponents(stable, connectivity=4)
    seed = labels[min(height - 1, int(fy + fh / 2)), min(width - 1, int(fx + fw / 2))]
    if seed == 0:
        return None
    ys, xs = np.nonzero(labels == seed)
    left, right, top, bottom = xs.min() / width, (xs.max() + 1) / width, ys.min() / height, (ys.max() + 1) / height
    left, top = (0.0 if left < SNAP_EDGE else left), (0.0 if top < SNAP_EDGE else top)
    right, bottom = (1.0 if right > 1 - SNAP_EDGE else right), (1.0 if bottom > 1 - SNAP_EDGE else bottom)
    w, h = right - left, bottom - top
    plausible = (w * h <= MAX_OVERLAY_SHARE and w >= 1.5 * face[2] and h >= 1.5 * face[3]
                 and left <= face[0] and top <= face[1] and right >= face[0] + face[2] and bottom >= face[1] + face[3])
    return (round(left, 4), round(top, 4), round(w, 4), round(h, 4)) if plausible else None


def _box_mask(box: Box, shape: tuple[int, int]) -> np.ndarray:
    height, width = shape
    mask = np.zeros(shape, bool)
    mask[int(box[1] * height):int(np.ceil((box[1] + box[3]) * height)),
         int(box[0] * width):int(np.ceil((box[0] + box[2]) * width))] = True
    return mask


def _thumbs(frames: Sequence[np.ndarray]) -> list[np.ndarray]:
    return [cv2.resize(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), THUMB, interpolation=cv2.INTER_AREA).astype(np.float32)
            for f in frames]


def assess_candidate(cluster: dict[int, Box], thumbs: Sequence[np.ndarray], config: SourceLayoutConfig
                     ) -> FacecamCandidate:
    count = len(thumbs)
    face = _mean_box(cluster)
    region = facecam_region(face, config.facecam_scale)
    boxes = np.asarray(list(cluster.values()))
    centres = np.column_stack([boxes[:, 0] + boxes[:, 2] / 2, boxes[:, 1] + boxes[:, 3] / 2, boxes[:, 2]])
    position_std = float(centres.std(axis=0).max()) if len(boxes) > 1 else 0.0
    distance = float(np.hypot(face[0] + face[2] / 2 - 0.5, face[1] + face[3] / 2 - 0.5))
    central = distance < config.central_radius
    region_mask = _box_mask(region, THUMB[::-1])
    ring = region_mask & ~_box_mask(face, THUMB[::-1])
    outside = ~region_mask
    cut_pairs = present_pairs = 0
    ring_diffs, outside_diffs = [], []
    for i in range(count - 1):
        diff = np.abs(thumbs[i + 1] - thumbs[i])
        gameplay_change = float(diff[outside].mean()) if outside.any() else 0.0
        both = i in cluster and i + 1 in cluster
        if gameplay_change >= config.cut_threshold:
            cut_pairs += 1
            present_pairs += both
        if both and ring.any() and outside.any():
            ring_diffs.append(float(diff[ring].mean()))
            outside_diffs.append(gameplay_change)
    persistence = len(cluster) / count
    cut_persistence = present_pairs / cut_pairs if cut_pairs else None
    gameplay = float(np.median(outside_diffs)) if outside_diffs else 0.0
    background = float(np.median(ring_diffs)) / gameplay if outside_diffs and gameplay >= 1.0 else None
    min_p = config.central_min_persistence if central else config.min_persistence
    max_std = config.central_max_position_std if central else config.max_position_std
    max_bg = config.central_max_background_ratio if central else config.max_background_ratio
    criteria = {
        "persistence": Criterion(value=round(persistence, 3), threshold=min_p, passed=persistence >= min_p),
        "cut_persistence": Criterion(value=None if cut_persistence is None else round(cut_persistence, 3),
                                     threshold=config.min_cut_persistence,
                                     passed=cut_persistence is None or cut_persistence >= config.min_cut_persistence,
                                     note="aucun changement de plan mesuré" if cut_persistence is None else ""),
        "position_std": Criterion(value=round(position_std, 4), threshold=max_std, passed=position_std <= max_std),
        "background_ratio": Criterion(value=None if background is None else round(background, 3), threshold=max_bg,
                                      passed=background is None or background <= max_bg,
                                      note="gameplay trop stable pour comparer" if background is None else ""),
    }
    scores = [min(1.0, persistence / min_p),
              UNKNOWN_SCORE if cut_persistence is None else min(1.0, cut_persistence / config.min_cut_persistence),
              float(np.clip(1 - position_std / (2 * max_std), 0, 1)),
              UNKNOWN_SCORE if background is None else float(np.clip(1 - background / (2 * max_bg), 0, 1))]
    passed = all(c.passed for c in criteria.values())
    confidence = float(np.mean(scores)) if passed else min(FAILED_CAP, float(np.mean(scores)))
    return FacecamCandidate(face_box=tuple(round(v, 4) for v in face), region=region, hits=len(cluster),
                            central=central, criteria=criteria, confidence=round(confidence, 3),
                            accepted=passed and confidence >= config.min_confidence)


def detect_layout(frames: Sequence[tuple[float, np.ndarray]], detect: Detect, config: SourceLayoutConfig
                  ) -> SourceLayout:
    faces = [tuple(detect(frame)) for _, frame in frames]
    thumbs = _thumbs([frame for _, frame in frames])
    clusters = sorted(cluster_faces(faces), key=len, reverse=True)[:5]
    candidates = tuple(assess_candidate(c, thumbs, config) for c in clusters)
    accepted = [c for c in candidates if c.accepted]
    best = max(accepted, key=lambda c: c.confidence, default=None)
    if best is not None:
        overlay = overlay_rectangle([frame for _, frame in frames], best.face_box)
        if overlay is not None:
            best = best.model_copy(update={"region": overlay})
            candidates = tuple(best if c.face_box == best.face_box else c for c in candidates)
    return SourceLayout(samples=len(frames), sample_times=tuple(round(t, 3) for t, _ in frames), facecam=best,
                        candidates=candidates, confidence=best.confidence if best else 0.0, sheet=None)


def grab_frame(ffmpeg: Path, video: Path, t: float, width: int, height: int) -> np.ndarray | None:
    command = [str(ffmpeg), "-hide_banner", "-v", "error", "-ss", f"{t:.3f}", "-i", str(video), "-frames:v", "1",
               "-vf", f"scale={width}:{height}", "-f", "rawvideo", "-pix_fmt", "bgr24", "pipe:1"]
    data = subprocess.run(command, capture_output=True).stdout
    return np.frombuffer(data, np.uint8).reshape(height, width, 3).copy() if len(data) == width * height * 3 else None


def sample_frames(ffmpeg: Path, video: Path, duration: float, source_size: tuple[int, int], count: int,
                  width: int) -> list[tuple[float, np.ndarray]]:
    height = max(2, round(width * source_size[1] / source_size[0] / 2) * 2)
    times = np.linspace(duration * 0.02, duration * 0.98, count)
    frames = [(float(t), grab_frame(ffmpeg, video, float(t), width, height)) for t in times]
    return [(t, f) for t, f in frames if f is not None]


def write_sheet(frames: Sequence[tuple[float, np.ndarray]], layout: SourceLayout, path: Path, count: int = 6) -> None:
    picks = [frames[i] for i in np.linspace(0, len(frames) - 1, min(count, len(frames))).astype(int)]
    tiles = []
    for t, frame in picks:
        image = frame.copy()
        height, width = image.shape[:2]
        for candidate in layout.candidates:
            x, y, w, h = candidate.region
            colour = (0, 200, 0) if candidate.accepted else (0, 0, 230)
            cv2.rectangle(image, (int(x * width), int(y * height)), (int((x + w) * width), int((y + h) * height)),
                          colour, 2)
        cv2.putText(image, f"{t:.1f}s", (8, 22), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)
        tiles.append(image)
    blank = np.zeros_like(tiles[0])
    rows = [tiles[i:i + 3] + [blank] * (3 - len(tiles[i:i + 3])) for i in range(0, len(tiles), 3)]
    path.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(path), np.vstack([np.hstack(row) for row in rows]))


def analyse_source_layout(project_dir: Path, ffmpeg: Path, video: Path, duration: float,
                          source_size: tuple[int, int], detect: Detect, config: SourceLayoutConfig) -> SourceLayout:
    frames = sample_frames(ffmpeg, video, duration, source_size, config.samples, config.detect_width)
    layout = detect_layout(frames, detect, config)
    if frames:
        write_sheet(frames, layout, project_dir / SHEET_FILE)
        layout = layout.model_copy(update={"sheet": SHEET_FILE.as_posix()})
    path = project_dir / LAYOUT_FILE
    if path.is_file():
        previous = SourceLayout.model_validate(read_json(path))
        backup = path.with_name(f"source_layout.avant_{now_iso().replace(':', '-')}.json")
        path.replace(backup)
        layout = layout.model_copy(update={"extra_masks": previous.extra_masks})
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(path, layout.model_dump(mode="json"))
    return layout


def approve_layout(project_dir: Path) -> SourceLayout:
    """Validation humaine (commande de l'utilisateur, jamais lancée par Claude à sa place)."""
    path = project_dir / LAYOUT_FILE
    layout = SourceLayout.model_validate(read_json(path)).model_copy(update={"approved": True, "approved_at": now_iso()})
    write_json_atomic(path, layout.model_dump(mode="json"))
    return layout


def clip_facecam_presence(frames: Sequence[np.ndarray], detect: Detect, layout: SourceLayout,
                          config: SourceLayoutConfig) -> tuple[float, bool]:
    """R1.6 : dans un clip, la région facecam doit encore contenir un visage la plupart du temps."""
    if layout.facecam is None or not frames:
        return 0.0, False
    x, y, w, h = layout.facecam.region

    def inside(face: Face) -> bool:
        cx, cy = face[0] + face[2] / 2, face[1] + face[3] / 2
        return x <= cx <= x + w and y <= cy <= y + h

    share = sum(any(inside(f) for f in detect(frame)) for frame in frames) / len(frames)
    return round(share, 3), share >= config.clip_min_presence
