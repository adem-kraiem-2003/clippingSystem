"""Résolution des motions d'un plan d'édition, en temps du clip monté.

Chaque motion est vérifiée contre le catalogue (statut, passage servi, durées, énergie), contre les autres motions
(une seule motion principale à la fois plus un accent léger, délai avant de réutiliser une technique, écart minimal et
densité de la stratégie) et contre le reste du montage (B-roll, zooms, sous-titres, campagne). Ses paramètres sont
validés par son gabarit ; les instants internes (apparition, éléments, pic, fin) passent en temps absolu."""
import re
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any, NamedTuple

from pydantic import ValidationError

from clipper.edit_schema import ANCHOR_PATTERN, EditPlan, Motion
from clipper.motion_assets import cache_path, motion_key
from clipper.motion_catalog import Catalog
from clipper.motion_face import CAMERA_FACE_KEYS, FACE_KEYS, FaceAt, place_on_face
from clipper.motion_catalog import Motion as CatalogMotion
from clipper.motion_templates import CAMERA_TEMPLATES, EXIT_S, HALF_TEMPLATES, TEMPLATES, build_motion
from clipper.render_models import BrollSpec, CardSpec, MotionEventSpec, MotionSpec, OverlaySpec, ZoomSpec
from clipper.styles import Strategy, Tones

ANCHOR = re.compile(ANCHOR_PATTERN)
ACCENT_TYPES = frozenset({"doodle_boil"}) | CAMERA_TEMPLATES
HOOK_GRACE_S = 0.8
END_MARGIN_S = 0.5
FAMILY_GAP_S = 6.0
LOW_CONFIDENCE = 0.5
SETTLE_S = 0.4
CALM_EMOTIONS = frozenset({"calm", "sad", "wholesome"})
EPSILON = 1e-6
Anchor = Callable[[str, str], float | None]


class MotionResult(NamedTuple):
    motions: list[MotionSpec]
    errors: list[str]
    warnings: list[str]


class _Window(NamedTuple):
    start: float
    end: float


def _relative_times(value: Any, anchor: Anchor, start: float, label: str) -> Any:
    """Remplace chaque clé `at` (ancre de mot) par `at_s`, instant compté depuis le début de la motion."""
    if isinstance(value, dict):
        result = {}
        for key, item in value.items():
            if key == "at" and isinstance(item, str) and ANCHOR.match(item):
                moment = anchor(item, label)
                if moment is not None:
                    result["at_s"] = round(max(moment - start, 0.0), 3)
            else:
                result[key] = _relative_times(item, anchor, start, label)
        return result
    if isinstance(value, list):
        return [_relative_times(item, anchor, start, label) for item in value]
    return value


def layer_of(motion_id: str, motion: CatalogMotion) -> str:
    if motion_id in CAMERA_TEMPLATES:
        return "camera"
    if motion_id in HALF_TEMPLATES:
        return "half"
    return {"hyperframes": "band", "ass": "text", "library": "library", "compositor": "camera"}[motion.engine]


def _catalog_problems(item: Motion, catalog: Catalog, label: str) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    motion = catalog.motions.get(item.type)
    if motion is None:
        return [f"{label} : motion inconnue du catalogue ({', '.join(sorted(TEMPLATES))})"], []
    if motion.family == "mask":
        errors.append(f"{label} : {motion.name} demande le détourage de la personne (lot 2, pas encore disponible)")
    elif item.type not in TEMPLATES:
        errors.append(f"{label} : {motion.name} se pose par sa propre section du plan (broll, zooms, text_overlays)")
    elif motion.status not in ("available", "verified"):
        errors.append(f"{label} : {motion.name} n'est pas encore branchée (statut {motion.status})")
    if item.beat not in catalog.beat_kinds:
        errors.append(f"{label} : passage « {item.beat} » inconnu (config/motions.yaml, beat_kinds)")
    elif item.beat not in motion.good_for:
        warnings.append(f"{label} : {motion.name} ne sert pas d'habitude un passage « {item.beat} » "
                        f"(prévu pour : {', '.join(motion.good_for)})")
    if item.confidence < LOW_CONFIDENCE:
        warnings.append(f"{label} : confiance faible ({item.confidence:.2f}), à relire")
    return errors, warnings


def _timing_problems(label: str, motion: CatalogMotion, start: float, end: float, duration: float, beat: str
                     ) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    length = end - start
    if not motion.min_s - EPSILON <= length <= motion.max_s + EPSILON:
        errors.append(f"{label} : {length:.1f} s, {motion.name} dure de {motion.min_s:g} à {motion.max_s:g} s")
    if end > duration - END_MARGIN_S + EPSILON:
        warnings.append(f"{label} : finit à moins de {END_MARGIN_S:g} s de la fin du clip")
    if start < HOOK_GRACE_S and beat != "hook":
        warnings.append(f"{label} : commence dans les {HOOK_GRACE_S:g} premières secondes sans être l'accroche")
    return errors, warnings


def _overlap(a: _Window, b: _Window) -> bool:
    return a.start < b.end - EPSILON and b.start < a.end - EPSILON


def _sequence_problems(motions: Sequence[MotionSpec], catalog: Catalog, strategy: Strategy, strategy_name: str,
                       duration: float) -> tuple[list[str], list[str]]:
    errors, warnings = [], []
    ordered = sorted(motions, key=lambda m: m.start)
    for role, group in (("principale", [m for m in ordered if m.type not in ACCENT_TYPES]),
                        ("d'accent", [m for m in ordered if m.type in ACCENT_TYPES])):
        for first, second in zip(group, group[1:]):
            if _overlap(_Window(first.start, first.end), _Window(second.start, second.end)):
                errors.append(f"motions {first.id} et {second.id} : deux motions {role}s en même temps")
            elif second.start - first.end < strategy.motion_min_gap_s - EPSILON:
                errors.append(f"motions {first.id} et {second.id} : {second.start - first.end:.1f} s d'écart, la "
                              f"stratégie {strategy_name} en demande {strategy.motion_min_gap_s:g}")
    for index, motion in enumerate(ordered):
        cooldown = catalog.motions[motion.type].cooldown_s
        family = catalog.motions[motion.type].family
        for earlier in ordered[:index]:
            if earlier.type == motion.type and motion.start - earlier.end < cooldown - EPSILON:
                errors.append(f"motion {motion.id} : {catalog.motions[motion.type].name} déjà utilisée il y a "
                              f"{motion.start - earlier.end:.1f} s (attendre {cooldown:g} s)")
            elif earlier.type != motion.type and catalog.motions[earlier.type].family == family and \
                    motion.type not in ACCENT_TYPES and 0 <= motion.start - earlier.end < FAMILY_GAP_S:
                warnings.append(f"motion {motion.id} : même famille ({family}) que {earlier.id} à moins de "
                                f"{FAMILY_GAP_S:g} s")
    allowed = max(1, int(strategy.max_motions_per_min * duration / 60 + EPSILON)) if strategy.max_motions_per_min \
        else 0
    if len(ordered) > allowed:
        errors.append(f"{len(ordered)} motions : la stratégie {strategy_name} en autorise {allowed} ici")
    return errors, warnings


def _text_problems(motions: Sequence[MotionSpec], overlays: Sequence[OverlaySpec], positions: dict[str, float],
                   band: tuple[float, float]) -> tuple[list[str], list[str]]:
    """Un texte à l'écran posé dans la bande pendant une motion : sous une demi-bande il disparaît (erreur), sur
    une motion de bande il la gêne (avertissement). La barre du haut et les sous-titres ne sont pas concernés."""
    errors, warnings = [], []
    top, height = band
    for motion in motions:
        if motion.layer not in ("half", "band"):
            continue
        limit = top + (height / 2 if motion.layer == "half" else height)
        for overlay in overlays:
            y = positions[overlay.position]
            if top <= y < limit and _overlap(_Window(motion.start, motion.end), _Window(overlay.start, overlay.end)):
                message = (f"motion {motion.id} : le texte « {overlay.text[:24]} » ({overlay.position}) est dans la "
                           f"zone de la motion de {overlay.start:.1f} à {overlay.end:.1f} s")
                (errors if motion.layer == "half" else warnings).append(message)
    return errors, warnings


def _montage_problems(motions: Sequence[MotionSpec], visuals: Sequence[CardSpec | BrollSpec],
                      zooms: Sequence[ZoomSpec]) -> list[str]:
    errors = []
    for motion in motions:
        window = _Window(motion.start, motion.end)
        if motion.layer in ("half", "band"):
            for visual in visuals:
                if visual.layout != "overlay" and _overlap(window, _Window(visual.start, visual.end)):
                    errors.append(f"motion {motion.id} : chevauche un B-roll ou une carte ({visual.start:.1f} s)")
        if motion.layer == "camera":
            for zoom in zooms:
                if _overlap(window, _Window(zoom.start, zoom.end)):
                    errors.append(f"motion {motion.id} : mouvement de caméra pendant un zoom ({zoom.start:.1f} s)")
    # Empilement : au plus une motion principale plus un accent à l'écran ; un B-roll overlay compte dans l'empilement.
    events = [(m.start, m.end, f"motion {m.id} ({m.type})", "accent" if m.type in ACCENT_TYPES else "main")
              for m in motions]
    events += [(v.start, v.end, f"overlay {v.asset.asset_id}", "overlay") for v in visuals
               if v.layout == "overlay" and getattr(v, "asset", None) is not None]
    seen: set[frozenset[str]] = set()
    for start in sorted({event[0] for event in events}):
        active = [label for begin, stop, label, _ in events if begin - EPSILON <= start < stop - EPSILON]
        if len(active) <= 2:
            continue
        present = frozenset(active)
        if present in seen:
            continue
        seen.add(present)
        errors.append(f"empilement à {start:.1f} s : {', '.join(sorted(active))} (au plus une motion principale "
                      f"plus un accent, overlay compris)")
    return errors


def _settled_end(template_id: str, params: dict, start: float, end: float, max_s: float, duration: float,
                 label: str, warnings: list[str]) -> float:
    """Prolonge la motion si son dernier instant interne (dernier élément, succès…) tomberait pendant sa sortie."""
    if template_id in CAMERA_TEMPLATES:
        return end
    probe = build_motion(template_id, params, max_s)
    needed = max(e.t for e in probe.events) + EXIT_S + SETTLE_S
    if end - start >= needed - EPSILON:
        return end
    settled = min(start + needed, duration, start + max_s)
    warnings.append(f"{label} : prolongée jusqu'à {settled:.2f} s pour laisser finir l'animation")
    return settled


def _is_calm(plan: EditPlan) -> bool:
    return plan.analysis.pace == "slow" or plan.analysis.emotion in CALM_EMOTIONS


def resolve_motions(plan: EditPlan, anchor: Anchor, catalog: Catalog | None, strategy: Strategy, duration: float,
                    band_size: tuple[int, int], tones: Tones, assets_dir: Path,
                    visuals: Sequence[CardSpec | BrollSpec], zooms: Sequence[ZoomSpec],
                    allow_graphics: bool = True, overlays: Sequence[OverlaySpec] = (),
                    positions: dict[str, float] | None = None, band: tuple[float, float] = (0.0, 1.0),
                    locate: FaceAt | None = None) -> MotionResult:
    if not plan.motions:
        return MotionResult([], [], [])
    if catalog is None:
        return MotionResult([], ["motions : catalogue config/motions.yaml introuvable"], [])
    errors: list[str] = []
    warnings: list[str] = []
    resolved = []
    for index, item in enumerate(plan.motions, 1):
        label = f"motion m{index:02d} ({item.type})"
        problems, notes = _catalog_problems(item, catalog, label)
        errors += problems
        warnings += notes
        start, end = anchor(item.at, label), anchor(item.until, label)
        if problems or start is None or end is None:
            continue
        motion = catalog.motions[item.type]
        problems, notes = _timing_problems(label, motion, start, end, duration, item.beat)
        errors += problems
        warnings += notes
        if _is_calm(plan) and "calm" not in motion.energy:
            warnings.append(f"{label} : passage calme ({plan.analysis.pace}, {plan.analysis.emotion}), "
                            f"{motion.name} est prévue pour {', '.join(motion.energy)}")
        layer = layer_of(item.type, motion)
        if not allow_graphics and layer in ("half", "band"):
            errors.append(f"{label} : la campagne interdit les B-roll et les graphismes par-dessus l'image")
        params = _relative_times(item.params, anchor, start, label)
        if locate is not None:
            face_notes: list[str] = []
            keys = CAMERA_FACE_KEYS if layer == "camera" else FACE_KEYS
            params = place_on_face(params, locate, start, keys, face_notes)
            warnings += [f"{label} : {note}" for note in sorted(set(face_notes))]
        try:
            end = _settled_end(item.type, params, start, end, motion.max_s, duration, label, warnings)
            page = build_motion(item.type, params, end - start)
        except (ValueError, ValidationError) as exc:
            errors.append(f"{label} : paramètres refusés par le gabarit : {exc}")
            continue
        width, height = band_size[0], band_size[1] // 2 if layer == "half" else band_size[1]
        asset = None
        if layer in ("half", "band"):
            asset = str(cache_path(assets_dir, motion_key(item.type, params, end - start, (width, height), tones)))
        resolved.append(MotionSpec(
            id=f"m{index:02d}", type=item.type, start=round(start, 3), end=round(end, 3), layer=layer, params=params,
            events=tuple(MotionEventSpec(at=e.at, t=round(start + e.t, 3)) for e in page.events), asset=asset,
            asset_hash=Path(asset).stem if asset else None, width=width, height=height, beat=item.beat,
            reason=item.reason, priority=item.priority, confidence=item.confidence, face_cover=motion.face_cover))
    sequence_errors, sequence_warnings = _sequence_problems(resolved, catalog, strategy, plan.style.strategy,
                                                            duration)
    errors += sequence_errors + _montage_problems(resolved, visuals, zooms)
    warnings += sequence_warnings
    if positions is not None:
        text_errors, text_warnings = _text_problems(resolved, overlays, positions, band)
        errors += text_errors
        warnings += text_warnings
    return MotionResult(resolved, errors, warnings)


def half_windows(motions: Sequence[MotionSpec]) -> list[tuple[float, float]]:
    """Fenêtres où la bande est coupée en deux : les sous-titres descendent alors au bas de la bande."""
    return [(m.start, m.end) for m in motions if m.layer == "half"]
