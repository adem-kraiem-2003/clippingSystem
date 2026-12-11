"""Manifeste de scène : projection déterministe d'un RenderPlan résolu vers une page HyperFrames commune.

Le manifeste ne décide rien : motions, paramètres, textes et instants viennent du plan déjà résolu et contrôlé. Il
regroupe des motions voisines d'une même couche pour les rendre en une seule vidéo transparente, avec des décalages en
images entières (une fraction d'image ferait différer les fondus de sortie du rendu séparé). Les sons ne font
qu'accompagner le manifeste à titre d'information : le mixage reste celui de `audio_mix`."""
from collections.abc import Sequence
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict

from clipper.render_models import MotionSpec, RenderPlan
from clipper.text_fidelity import motion_texts

SCHEMA_VERSION = 1
SCENE_LAYERS = ("half", "band")
EPSILON = 1e-6


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class SceneLayer(_Frozen):
    motion_id: str
    type: str
    z: int
    start: float
    end: float
    offset_frames: int
    frames: int
    params: dict[str, Any]
    texts: tuple[str, ...]


class AudioCue(_Frozen):
    role: str
    at: float
    parent: str


class SceneRender(_Frozen):
    format: Literal["webm"] = "webm"
    quality: str = "high"
    hyperframes_version: str


class SceneManifest(_Frozen):
    schema_version: Literal[1] = 1
    scene_id: str
    clip_id: str
    layer: Literal["half", "band"]
    width: int
    height: int
    fps: float
    start_frame: int
    frames: int
    layers: tuple[SceneLayer, ...]
    visible_windows: tuple[tuple[float, float], ...]
    audio_cues: tuple[AudioCue, ...]
    render: SceneRender
    fallback: Literal["motion_asset"] = "motion_asset"


def _eligible(motion: MotionSpec) -> bool:
    return motion.asset is not None and motion.layer in SCENE_LAYERS


def _breaks_scene(previous: MotionSpec, motion: MotionSpec, max_gap_s: float) -> bool:
    return motion.start < previous.end - EPSILON or motion.start - previous.end > max_gap_s + EPSILON


def group_motions(motions: Sequence[MotionSpec], max_gap_s: float) -> list[tuple[MotionSpec, ...]]:
    """Suites de motions d'une même couche et de même taille, sans chevauchement et séparées d'au plus `max_gap_s`.
    Chaque couche est regroupée à part : une motion d'une autre couche entre deux motions n'interrompt pas la suite.
    Une motion seule n'est pas une scène : elle reste rendue à part."""
    if max_gap_s < 0:
        raise ValueError(f"écart de regroupement négatif : {max_gap_s}")
    groups: list[list[MotionSpec]] = []
    for motion in sorted((m for m in motions if _eligible(m)), key=lambda m: (m.start, m.id)):
        current = next((g for g in reversed(groups) if (g[-1].layer, g[-1].width, g[-1].height)
                        == (motion.layer, motion.width, motion.height)), None)
        if current is not None and not _breaks_scene(current[-1], motion, max_gap_s):
            current.append(motion)
        else:
            groups.append([motion])
    return [tuple(group) for group in groups if len(group) >= 2]


def _layer(index: int, motion: MotionSpec, scene_start: int, fps: float) -> SceneLayer:
    first = round(motion.start * fps)
    return SceneLayer(motion_id=motion.id, type=motion.type, z=index, start=motion.start, end=motion.end,
                      offset_frames=first - scene_start, frames=round(motion.end * fps) - first, params=motion.params,
                      texts=tuple(motion_texts(motion.type, motion.params)))


def build_manifests(plan: RenderPlan, max_gap_s: float, hyperframes_version: str) -> list[SceneManifest]:
    fps = plan.timeline.fps
    manifests = []
    for number, group in enumerate(group_motions(plan.motions, max_gap_s), 1):
        scene_start = round(group[0].start * fps)
        ids = {m.id for m in group}
        cues = tuple(AudioCue(role=e.role, at=e.at, parent=e.origin.removeprefix("motion:")) for e in plan.sfx
                     if e.origin.startswith("motion:") and e.origin.removeprefix("motion:") in ids)
        manifests.append(SceneManifest(
            scene_id=f"{plan.clip_id}_s{number:02d}", clip_id=plan.clip_id, layer=group[0].layer, width=group[0].width,
            height=group[0].height, fps=fps, start_frame=scene_start, frames=round(group[-1].end * fps) - scene_start,
            layers=tuple(_layer(i, m, scene_start, fps) for i, m in enumerate(group, 1)),
            visible_windows=tuple((m.start, m.end) for m in group), audio_cues=cues,
            render=SceneRender(hyperframes_version=hyperframes_version)))
    return manifests


def validate_manifest(manifest: SceneManifest, plan: RenderPlan) -> list[str]:
    """Écarts entre le manifeste et le plan : un manifeste n'est rendu que s'il reste fidèle au plan."""
    known = {m.id: m for m in plan.motions}
    problems = []
    for layer in manifest.layers:
        label = f"scène {manifest.scene_id}, motion {layer.motion_id}"
        motion = known.get(layer.motion_id)
        if motion is None:
            problems.append(f"{label} : absente du plan")
            continue
        if motion.type != layer.type:
            problems.append(f"{label} : type {motion.type} dans le plan, {layer.type} dans le manifeste")
        if (motion.start, motion.end) != (layer.start, layer.end):
            problems.append(f"{label} : temps différents du plan")
        if motion.params != layer.params:
            problems.append(f"{label} : paramètres différents du plan")
        if (motion.width, motion.height) != (manifest.width, manifest.height):
            problems.append(f"{label} : taille {motion.width}x{motion.height}, scène "
                            f"{manifest.width}x{manifest.height}")
        if layer.offset_frames < 0 or layer.offset_frames + layer.frames > manifest.frames:
            problems.append(f"{label} : hors de la fenêtre de la scène")
    return problems
