import logging
import sys
from collections.abc import Callable
from datetime import date
from typing import Annotated

import typer

from clipper.cli_agents import register as register_agent_commands
from clipper.cli_campaign import register as register_campaign_commands
from clipper.cli_chat import register as register_chat_commands
from clipper.cli_gta import register as register_gta_commands
from clipper.cli_common import ProjectArg, environment, log_to_project, user_errors
from clipper.cli_edit import register as register_edit_commands
from clipper.cli_motion import register as register_motion_commands
from clipper.extract import extract_project
from clipper.frames import range_sheet, zone_sheets
from clipper.ingest import ingest, reacquire
from clipper.plan import (
    PLAN_FILE,
    ClipPlan,
    approve,
    format_issues,
    format_plan,
    load_plan,
    reject,
    validate_project_plan,
)
from clipper.project import ProjectError, list_project_names, load_project, resolve_project_dir
from clipper.report import project_summary, write_report
from clipper.signals import compute_signals, parse_clock
from clipper.transcribe import transcribe_project

NOISY_LOGGERS = ("httpx", "huggingface_hub")

app = typer.Typer(no_args_is_help=True, add_completion=False,
                  help="Pipeline local : vidéo longue → Shorts. Chaque commande traite une étape.")


def main() -> None:
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    app()


@app.callback()
def _startup() -> None:
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stderr, force=True)
    for name in NOISY_LOGGERS:
        logging.getLogger(name).setLevel(logging.WARNING)


@app.command()
def new(source: Annotated[str, typer.Argument(help="URL ou chemin d'un fichier vidéo local")],
        name: Annotated[str | None, typer.Option(help="Nom du projet (sinon date + titre)")] = None) -> None:
    """Crée un projet et récupère la vidéo (téléchargement, ou simple référence si fichier local)."""
    settings, toolchain = environment()
    with user_errors():
        project_dir, project = ingest(source, settings, toolchain, date.today(), name)
    log_to_project(project_dir)
    media = project.media
    typer.echo(f"Projet : {project.name}\nDossier : {project_dir}")
    typer.echo(f"Vidéo : {media.width}x{media.height} {media.fps} i/s, {media.duration_s:.0f} s, "
               f"{media.video_codec}/{media.audio_codec}")
    typer.echo(f"Droits : {project.rights.status} ({project.rights.notes})")


@app.command()
def acquire(project: Annotated[str, typer.Argument(help="Nom ou chemin du projet")]) -> None:
    """Relance l'acquisition d'un projet existant (reprend un téléchargement interrompu)."""
    settings, toolchain = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        log_to_project(project_dir)
        updated = reacquire(project_dir, settings, toolchain)
    typer.echo(f"Vidéo prête : {updated.media.path}")


@app.command()
def transcribe(project: Annotated[str, typer.Argument(help="Nom ou chemin du projet")],
               force: Annotated[bool, typer.Option(help="Recalculer même si le cache est à jour")] = False) -> None:
    """Transcrit la vidéo (timestamps par mot) et prépare le texte compact pour l'analyse."""
    settings, toolchain = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        log_to_project(project_dir)
        updated = transcribe_project(project_dir, settings, toolchain, force)
    details = updated.stages["transcribed"].details
    typer.echo(f"Transcription : {details['words']} mots, {details['segments']} segments, "
               f"{details['dropped_segments']} écartés, {details['silences']} silences repérés")
    typer.echo(f"Texte pour l'analyse : {project_dir / 'transcript' / 'transcript.txt'}")


@app.command()
def signals(project: Annotated[str, typer.Argument(help="Nom ou chemin du projet")],
            comments: Annotated[bool, typer.Option("--comments/--no-comments",
                                                   help="Lire les commentaires horodatés (source YouTube)")] = True,
            chat: Annotated[bool, typer.Option(help="Lire le chat du live s'il existe (peut être long)")] = False,
            refresh: Annotated[bool, typer.Option(help="Relire commentaires et chat malgré le cache")] = False) -> None:
    """Mesure les signaux d'audience (revisionnage, commentaires, énergie audio, chat) et repère les zones chaudes."""
    settings, _ = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        log_to_project(project_dir)
        compute_signals(project_dir, settings, comments, chat, refresh)
    typer.echo((project_dir / "signals" / "hot_zones.md").read_text(encoding="utf-8"))


@app.command()
def frames(project: Annotated[str, typer.Argument(help="Nom ou chemin du projet")],
           zones: Annotated[list[int] | None, typer.Argument(help="Rangs des zones chaudes")] = None,
           top: Annotated[int, typer.Option(help="Nombre de zones quand aucune n'est précisée")] = 5,
           at: Annotated[str | None, typer.Option("--at", help="Début d'un intervalle libre, ex. 58:17")] = None,
           to: Annotated[str | None, typer.Option("--to", help="Fin de l'intervalle libre, ex. 58:53")] = None) -> None:
    """Planche d'images-clés horodatées d'une zone chaude ou d'un intervalle, pour voir ce qui se passe à l'écran."""
    settings, toolchain = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        if at or to:
            try:
                start, end = parse_clock(at or ""), parse_clock(to or "")
            except ValueError as exc:
                raise ProjectError(f"{exc} (format attendu : 58:17, 1:02:03 ou 3497.8)") from exc
            sheets = [range_sheet(project_dir, settings, toolchain, start, end)]
        else:
            sheets = zone_sheets(project_dir, settings, toolchain, zones, top)
    for sheet in sheets:
        typer.echo(str(sheet))


plan_app = typer.Typer(no_args_is_help=True, help="Clip Plan : valider, approuver, rejeter, afficher.")
app.add_typer(plan_app, name="plan")


def _check_plan(project: str, transform: Callable[[ClipPlan], ClipPlan] | None = None) -> None:
    settings, _ = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        log_to_project(project_dir)
        plan, issues, _ = validate_project_plan(project_dir, settings, transform)
        write_report(project_dir)
    typer.echo(format_plan(plan))
    if issues:
        typer.echo("\n" + format_issues(issues))
    errors = sum(i.level == "error" for i in issues)
    if errors:
        typer.secho(f"\nPlan invalide : {errors} erreur(s). Corriger clip_plan.json puis relancer "
                    "`clipper plan validate`.", err=True, fg=typer.colors.RED)
        raise typer.Exit(1)
    approved = sum(c.status == "approved" for c in plan.clips)
    typer.echo(f"\nPlan valide : {len(plan.clips)} clips, {approved} approuvé(s), {len(issues)} avertissement(s).")


@plan_app.command("validate")
def plan_validate(project: ProjectArg) -> None:
    """Vérifie le plan, cale les bornes sur les mots et les silences, archive la version précédente."""
    _check_plan(project)


@plan_app.command("approve")
def plan_approve(project: ProjectArg,
                 clips: Annotated[list[str] | None, typer.Argument(help="Clips à approuver")] = None,
                 all_clips: Annotated[bool, typer.Option("--all", help="Approuver tous les clips non rejetés")]
                 = False) -> None:
    """Approuve des clips (point de contrôle avant l'extraction)."""
    if not clips and not all_clips:
        typer.secho("Erreur : préciser des clips (ex. clip_001) ou --all", err=True, fg=typer.colors.RED)
        raise typer.Exit(1)
    _check_plan(project, lambda plan: approve(plan, None if all_clips else set(clips)))


@plan_app.command("reject")
def plan_reject(project: ProjectArg,
                clips: Annotated[list[str], typer.Argument(help="Clips à rejeter")]) -> None:
    """Rejette des clips : ils restent dans le plan mais ne seront pas extraits."""
    _check_plan(project, lambda plan: reject(plan, set(clips)))


@plan_app.command("show")
def plan_show(project: ProjectArg) -> None:
    """Affiche le plan tel qu'il est sur le disque, sans le valider."""
    settings, _ = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        typer.echo(format_plan(load_plan(project_dir / "clip-plan" / PLAN_FILE)))


@app.command()
def extract(project: ProjectArg,
            clips: Annotated[list[str] | None, typer.Argument(help="Clips à extraire (défaut : les approuvés)")]
            = None,
            force: Annotated[bool, typer.Option(help="Réextraire même les clips à jour")] = False) -> None:
    """Extrait les clips approuvés dans clips_raw/ (la source n'est jamais modifiée)."""
    settings, toolchain = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        log_to_project(project_dir)
        results = extract_project(project_dir, settings, toolchain, set(clips) if clips else None, force)
        write_report(project_dir)
    for result in results:
        problems = f" ({'; '.join(result.problems)})" if result.problems else ""
        typer.echo(f"{result.clip_id} : {result.status}{problems} -> {result.path}")
    if any(r.status == "failed" for r in results):
        raise typer.Exit(1)


@app.command()
def status(project: ProjectArg) -> None:
    """Affiche l'état des étapes et des clips d'un projet."""
    settings, _ = environment()
    with user_errors():
        typer.echo(project_summary(resolve_project_dir(settings.hardware.paths.projects_dir, project)))


@app.command()
def report(project: ProjectArg) -> None:
    """Régénère REPORT.md (source, droits, étapes, clips)."""
    settings, _ = environment()
    with user_errors():
        path = write_report(resolve_project_dir(settings.hardware.paths.projects_dir, project))
    typer.echo(f"Rapport : {path}")


@app.command()
def projects() -> None:
    """Liste les projets."""
    settings, _ = environment()
    projects_dir = settings.hardware.paths.projects_dir
    names = list_project_names(projects_dir)
    if not names:
        typer.echo(f"Aucun projet dans {projects_dir}")
    for name in names:
        stages = ", ".join(load_project(projects_dir / name).stages) or "aucune étape"
        typer.echo(f"{name}  [{stages}]")


register_edit_commands(app)
register_motion_commands(app)
register_campaign_commands(app)
register_agent_commands(app)
register_chat_commands(app)
register_gta_commands(app)
