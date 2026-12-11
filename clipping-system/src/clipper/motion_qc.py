"""Contrôles qualité des motions et des effets sonores d'un rendu : voix masquée, sons répétés ou empilés, son décalé
de son animation, vidéo de motion manquante ou incorrecte."""
import json
from collections.abc import Sequence
from pathlib import Path

from clipper.motion_assets import asset_problems, video_problems
from clipper.proc import run
from clipper.qc import Check
from clipper.render_models import RenderPlan
from clipper.sfx_cues import MAX_SIMULTANEOUS, REUSE_GAP_S

EPSILON = 1e-6


def masking_check(report: dict | None, max_over_s: float) -> Check:
    """Échec si les effets dépassent la voix moins le plafond (-6 dB) plus de `max_over_s` pendant la parole ;
    avertissement pour un dépassement plus court."""
    if report is None:
        return Check("voix et effets", "warn", "mesure absente (mixage non refait)")
    detail = (f"pire écart effets/voix {report['worst_excess_db']:+.1f} dB, au-dessus du plafond "
              f"({report['cap_db']:g} dB) {report['over_cap_s']:.2f} s, au-dessus de la voix "
              f"{report['over_voice_s']:.2f} s")
    if report["over_cap_s"] > max_over_s:
        return Check("voix et effets", "fail", detail + " : un effet gêne la parole")
    if report["over_cap_s"] > 0:
        return Check("voix et effets", "warn", detail)
    return Check("voix et effets", "ok", detail)


def sound_checks(plan: RenderPlan) -> list[Check]:
    repeats = []
    by_file: dict[str, float] = {}
    for effect in sorted(plan.sfx, key=lambda e: e.at):
        last = by_file.get(effect.asset.file)
        if last is not None and effect.at - last < REUSE_GAP_S - EPSILON:
            repeats.append(f"{effect.asset.asset_id} à {effect.at:.1f} s")
        by_file[effect.asset.file] = effect.at
    stacks = []
    for effect in plan.sfx:
        end = effect.at + (effect.duration_s or 0.3)
        together = [e for e in plan.sfx if e.at < end - EPSILON and effect.at < e.at + (e.duration_s or 0.3) - EPSILON]
        if len(together) > MAX_SIMULTANEOUS:
            stacks.append(f"{effect.at:.1f} s")
    events = {round(e.t, 2) for m in plan.motions for e in m.events}
    tolerance = 1 / plan.timeline.fps
    late = [f"{e.asset.asset_id} à {e.at + e.impact_s:.2f} s" for e in plan.sfx if e.origin.startswith("motion:")
            and e.at > 0 and min((abs(e.at + e.impact_s - t) for t in events), default=0) > tolerance + EPSILON]
    return [Check("sons répétés", "warn" if repeats else "ok",
                  "même fichier à moins de 10 s : " + ", ".join(repeats) if repeats else "aucun"),
            Check("sons empilés", "warn" if stacks else "ok",
                  f"plus de {MAX_SIMULTANEOUS} sons à " + ", ".join(sorted(set(stacks))) if stacks else "aucun"),
            Check("synchro des sons", "fail" if late else "ok",
                  "décalés de leur animation : " + ", ".join(late) if late else
                  f"{sum(e.origin.startswith('motion:') for e in plan.sfx)} son(s) de motion calés à l'image près")]


def probe_motion_asset(ffprobe: Path, path: Path | str) -> dict:
    """Sonde une vidéo de motion (décodage VP9 forcé pour lire l'alpha, comptage des images)."""
    result = run([ffprobe, "-v", "error", "-c:v", "libvpx-vp9", "-count_frames", "-show_streams", "-of", "json",
                  str(path)])
    return json.loads(result.stdout or "{}")


def _probe(ffprobe: Path, path: str) -> dict:
    return probe_motion_asset(ffprobe, path)


def load_scene_report(path: Path | None) -> dict | None:
    return json.loads(path.read_text(encoding="utf-8")) if path is not None and path.is_file() else None


def _scenes_rendered(scenes: dict | None) -> list[dict]:
    return [s for s in (scenes or {}).get("scenes", []) if s["fallback"] is None]


def motion_asset_checks(plan: RenderPlan, ffprobe: Path, scenes: dict | None = None) -> list[Check]:
    """Les motions d'une scène réussie se lisent dans la vidéo de la scène, contrôlée une fois ; les autres ont chacune
    leur vidéo (une scène en repli aussi)."""
    videos = _scenes_rendered(scenes)
    in_scene = {motion_id for scene in videos for motion_id in scene["motions"]}
    rendered = [m for m in plan.motions if m.asset and m.id not in in_scene]
    if not rendered and not videos:
        return []
    problems = []
    for motion in rendered:
        if not Path(motion.asset).is_file():
            problems.append(f"{motion.id} : vidéo absente {motion.asset}")
            continue
        problems += asset_problems(_probe(ffprobe, motion.asset), motion)
    for scene in videos:
        path, label = Path(scene["video"]), f"scène {scene['scene_id']}"
        if not path.is_file():
            problems.append(f"{label} : vidéo absente {path}")
            continue
        problems += video_problems(_probe(ffprobe, str(path)), label, str(path), tuple(scene["size"]), scene["frames"])
    counted = f"{len(rendered)} vidéo(s) de motion" + (f" et {len(videos)} scène(s)" if videos else "")
    return [Check("vidéos des motions", "fail" if problems else "ok",
                  "; ".join(problems) if problems else f"{counted} transparentes conformes")]


def scene_check(path: Path | None) -> Check | None:
    """Mode scène : combien de scènes ont été rendues, en combien de temps, et lesquelles sont revenues au rendu séparé."""
    scenes = (load_scene_report(path) or {}).get("scenes", [])
    if not scenes:
        return None
    done, fallen = _scenes_rendered({"scenes": scenes}), [s for s in scenes if s["fallback"] is not None]
    detail = (f"{len(done)} scène(s) regroupant {sum(len(s['motions']) for s in done)} motions, "
              f"{sum(s['render_s'] for s in done):.1f} s de rendu, {sum(s['cached'] for s in done)} en cache")
    if fallen:
        reasons = "; ".join(f"{s['scene_id']} : {s['fallback'][:120]}" for s in fallen)
        return Check("mode scène", "warn", f"{detail} ; repli sur les motions séparées : {reasons}")
    return Check("mode scène", "ok", detail)


def motion_report_checks(plan: RenderPlan, mix_report: Path, ffprobe: Path, max_over_s: float,
                         scene_report: Path | None = None) -> list[Check]:
    report = json.loads(mix_report.read_text(encoding="utf-8")) if mix_report.is_file() else None
    checks: Sequence[Check] = [masking_check(report, max_over_s) if plan.sfx else Check("voix et effets", "ok",
                                                                                       "aucun effet")]
    scene = scene_check(scene_report)
    return [*checks, *(sound_checks(plan) if plan.sfx else []),
            *motion_asset_checks(plan, ffprobe, load_scene_report(scene_report)), *([scene] if scene else [])]
