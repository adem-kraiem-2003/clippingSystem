"""Contrôles qualité des motions et des effets sonores d'un rendu : voix masquée, sons répétés ou empilés, son décalé
de son animation, vidéo de motion manquante ou incorrecte."""
import json
from collections.abc import Sequence
from pathlib import Path

from clipper.motion_assets import asset_problems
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


def motion_asset_checks(plan: RenderPlan, ffprobe: Path) -> list[Check]:
    rendered = [m for m in plan.motions if m.asset]
    if not rendered:
        return []
    problems = []
    for motion in rendered:
        if not Path(motion.asset).is_file():
            problems.append(f"{motion.id} : vidéo absente {motion.asset}")
            continue
        problems += asset_problems(_probe(ffprobe, motion.asset), motion)
    return [Check("vidéos des motions", "fail" if problems else "ok",
                  "; ".join(problems) if problems else f"{len(rendered)} vidéo(s) transparentes conformes")]


def motion_report_checks(plan: RenderPlan, mix_report: Path, ffprobe: Path, max_over_s: float) -> list[Check]:
    report = json.loads(mix_report.read_text(encoding="utf-8")) if mix_report.is_file() else None
    checks: Sequence[Check] = [masking_check(report, max_over_s) if plan.sfx else Check("voix et effets", "ok",
                                                                                       "aucun effet")]
    return [*checks, *(sound_checks(plan) if plan.sfx else []), *motion_asset_checks(plan, ffprobe)]
