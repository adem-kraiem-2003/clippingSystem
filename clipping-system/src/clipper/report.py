from pathlib import Path

from clipper.edit_report import edit_sections
from clipper.jsonio import read_json
from clipper.plan import PLAN_FILE, STATUS_LABELS, ClipPlan, PlanError, load_plan, plan_hash
from clipper.project import Project, load_project
from clipper.transcribe import format_timestamp

REPORT_FILE = "REPORT.md"
STAGES = (("acquired", "Acquisition"), ("transcribed", "Transcription"),
          ("plan_validated", "Plan validé"), ("extracted", "Extraction"))
RIGHTS_WARNING = (
    "> **⚠ Droits non vérifiés.** La source n'appartient pas, à notre connaissance, à l'utilisateur.\n"
    "> Recadrer, sous-titrer, accélérer ou ajouter des effets ne rend pas une vidéo libre de droits.\n"
    "> Avant publication : obtenir l'accord de l'ayant droit, ou bâtir un contenu réellement transformateur\n"
    "> (commentaire, contexte, analyse, narration) et vérifier les règles de la plateforme et du créateur.\n"
    "> Ce rapport n'est pas un avis juridique.")


def _optional_plan(project_dir: Path) -> ClipPlan | None:
    try:
        return load_plan(project_dir / "clip-plan" / PLAN_FILE)
    except PlanError:
        return None


def _raw_status(project_dir: Path, clip_id: str) -> str:
    meta_path = project_dir / "clips_raw" / f"{clip_id}.meta.json"
    return read_json(meta_path).get("status", "?") if meta_path.is_file() else "-"


def _plan_is_stale(project: Project, plan: ClipPlan) -> bool:
    validated = project.stages.get("plan_validated")
    return validated is not None and validated.details.get("plan_hash") != plan_hash(plan)


def project_summary(project_dir: Path) -> str:
    project = load_project(project_dir)
    lines = [f"Projet : {project.name}", f"Source : {project.source.title} ({project.source.kind})",
             f"Droits : {project.rights.status}"]
    if project.campaign:
        lines.append(f"Campagne : {project.campaign}")
    lines += [f"  [{'x' if key in project.stages else ' '}] {label}"
              + (f" ({project.stages[key].completed_at})" if key in project.stages else "")
              for key, label in STAGES]
    plan = _optional_plan(project_dir)
    if plan is None:
        return "\n".join(lines + ["Aucun Clip Plan pour l'instant."])
    if _plan_is_stale(project, plan):
        lines.append("⚠ Plan modifié depuis la validation : lancer `clipper plan validate`.")
    for clip in plan.clips:
        bounds = clip.snapped
        times = f"{format_timestamp(bounds.start)}-{format_timestamp(bounds.end)}" if bounds else "non calé"
        lines.append(f"  {clip.id}  {STATUS_LABELS[clip.status]:<9} {times}  brut : "
                     f"{_raw_status(project_dir, clip.id)}  {clip.title}")
    return "\n".join(lines)


def _source_section(project: Project) -> list[str]:
    source, media = project.source, project.media
    lines = ["## Source", "", f"- Type : {'URL' if source.kind == 'url' else 'fichier local'}",
             f"- Référence : {source.reference}", f"- Titre : {source.title}"]
    if source.channel:
        lines.append(f"- Chaîne : {source.channel}")
    if media:
        lines.append(f"- Fichier : `{media.path}` ({media.width}x{media.height}, {media.fps} i/s, "
                     f"{format_timestamp(media.duration_s)}, {media.video_codec}/{media.audio_codec})")
    return lines


def _rights_section(project: Project) -> list[str]:
    rights = project.rights
    lines = ["## Droits", ""]
    if rights.status == "unknown":
        lines += [RIGHTS_WARNING, ""]
    lines += [f"- Statut : {rights.status}", f"- Licence détectée : {rights.license_detected or 'aucune'}"]
    return lines + ([f"- Notes : {rights.notes}"] if rights.notes else [])


def _clips_section(project_dir: Path, plan: ClipPlan | None) -> list[str]:
    lines = ["## Clips", ""]
    if plan is None:
        return lines + ["Aucun Clip Plan pour l'instant."]
    lines += ["| Clip | Statut | Début | Fin | Durée | Qualité | Brut | Titre |",
              "|---|---|---|---|---|---|---|---|"]
    for clip in plan.clips:
        start, end = (clip.snapped.start, clip.snapped.end) if clip.snapped else (clip.start, clip.end)
        duration = f"{clip.duration:.1f} s" if clip.duration is not None else "-"
        lines.append(f"| {clip.id} | {STATUS_LABELS[clip.status]} | {format_timestamp(start)} | "
                     f"{format_timestamp(end)} | {duration} | {clip.estimated_quality}/10 | "
                     f"{_raw_status(project_dir, clip.id)} | {clip.title} |")
    for clip in plan.clips:
        lines += ["", f"### {clip.id} : {clip.title}", "", f"- Hook : {clip.hook}", f"- Sujet : {clip.topic}",
                  f"- Pourquoi : {clip.reason}", f"- Contexte nécessaire : {clip.context_needed}",
                  f"- Texte à l'écran : {clip.text_overlay}", f"- Légende : {clip.caption}"]
    return lines


def write_report(project_dir: Path) -> Path:
    project = load_project(project_dir)
    plan = _optional_plan(project_dir)
    stages = ["## Étapes", ""] + [f"- {label} : {project.stages[key].completed_at if key in project.stages else '-'}"
                                  for key, label in STAGES]
    sections = [[f"# Rapport : {project.source.title}", ""], _source_section(project), _rights_section(project),
                stages, _clips_section(project_dir, plan), *edit_sections(project_dir, project)]
    path = project_dir / REPORT_FILE
    path.write_text("\n\n".join("\n".join(section) for section in sections) + "\n", encoding="utf-8")
    return path
