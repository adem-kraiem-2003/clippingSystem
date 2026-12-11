from pathlib import Path

from pydantic import ValidationError

from clipper.edit_store import EDIT_DIR, load_approvals, output_file, render_hash
from clipper.jsonio import read_json
from clipper.project import Project
from clipper.render_models import RenderPlan

EDITORIAL_PURPOSES = ("context", "commentary", "stat", "question")
TECHNICAL_ONLY_WARNING = (
    "> **⚠ Transformation surtout technique** (recadrage, sous-titres, accroche) : aucun commentaire, contexte ou "
    "analyse ajouté.\n> Cela ne rend pas la vidéo libre de droits ; seule l'autorisation de la source compte.")


def load_render_plans(project_dir: Path) -> list[RenderPlan]:
    plans = []
    for path in sorted((project_dir / EDIT_DIR).glob("clip_*.render.json")):
        try:
            plans.append(RenderPlan.model_validate(read_json(path)))
        except ValidationError:
            continue
    return plans


def _is_transformative(plan: RenderPlan) -> bool:
    return (any(o.purpose in EDITORIAL_PURPOSES for o in plan.overlays) or bool(plan.cards or plan.broll)
            or any(s.kind == "teaser" for s in plan.timeline.segments))


def _render_status(project_dir: Path, plan: RenderPlan, mode: str) -> str:
    meta_path = output_file(project_dir, plan.clip_id, mode, ".meta.json")
    if not meta_path.is_file():
        return "-"
    meta = read_json(meta_path)
    if meta.get("key", {}).get("render") != render_hash(plan):
        return "périmé"
    return f"{meta.get('status')} (QC {meta.get('qc') or '-'})"


def _montage_table(project_dir: Path, plans: list[RenderPlan]) -> list[str]:
    approvals = load_approvals(project_dir)
    lines = ["## Montage", "", "| Clip | Stratégie / profil | Durée | Aperçu | Approuvé | Final |",
             "|---|---|---|---|---|---|"]
    for plan in plans:
        approved = approvals.get(plan.clip_id, {}).get("render_hash") == render_hash(plan)
        lines.append(f"| {plan.clip_id} | {plan.strategy} / {plan.profile} | {plan.timeline.duration:.1f} s "
                     f"(brut {plan.source_duration:.1f} s) | {_render_status(project_dir, plan, 'preview')} | "
                     f"{'oui' if approved else 'non'} | {_render_status(project_dir, plan, 'final')} |")
    return lines


def _assets_line(plan: RenderPlan) -> str:
    used = [f"{s.asset.asset_id} ({s.asset.license})" for s in plan.sfx]
    used += [f"{plan.music.asset.asset_id} ({plan.music.asset.license})"] if plan.music else []
    used += [f"{b.asset.asset_id} ({b.asset.license})" for b in plan.broll]
    return "- Assets : " + (", ".join(used) if used else "aucun (audio et image du podcast seuls)")


def _clip_details(plan: RenderPlan) -> list[str]:
    lines = ["", f"### {plan.clip_id} : transformation", "", f"- Source : {plan.original}",
             f"- Apport du montage : {plan.added_value}", *[f"- {fact}" for fact in plan.transformation_facts],
             _assets_line(plan)]
    if not _is_transformative(plan):
        lines += ["", TECHNICAL_ONLY_WARNING]
    return lines


def _campaign_section(project: Project, plans: list[RenderPlan]) -> list[str]:
    lines = ["## Campagne", "", f"- Campagne : {project.campaign}", ""]
    if not any(p.watermark is not None for p in plans):
        return [*lines, "| Clip | Durée |", "|---|---|",
                *[f"| {p.clip_id} | {p.timeline.duration:.1f} s |" for p in plans]]
    lines += ["| Clip | Durée | Filigrane | Emplacement |", "|---|---|---|---|"]
    for plan in plans:
        mark = plan.watermark
        where = (f"x {mark.left:.0%}-{mark.right:.0%}, y {mark.top:.0%}-{mark.bottom:.0%}" if mark else "-")
        lines.append(f"| {plan.clip_id} | {plan.timeline.duration:.1f} s | "
                     f"{mark.origin if mark else 'ABSENT'} | {where} |")
    if any(p.watermark is None or p.watermark.origin != "official" for p in plans):
        lines += ["", "> **⚠ Filigrane non officiel** : le rendu final est refusé tant que le fichier fourni par la "
                      "campagne n'est pas installé (`clipper campaign watermark`)."]
    return lines


def edit_sections(project_dir: Path, project: Project) -> list[list[str]]:
    plans = load_render_plans(project_dir)
    if not plans:
        return []
    details = [line for plan in plans for line in _clip_details(plan)]
    sections = [[*_montage_table(project_dir, plans), *details]]
    if project.campaign:
        sections.append(_campaign_section(project, plans))
    return sections
