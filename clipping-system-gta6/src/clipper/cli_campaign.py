from pathlib import Path
from typing import Annotated

import typer

from clipper.campaign_check import project_context, source_problems
from clipper.cli_common import ProjectArg, environment, user_errors
from clipper.config import Settings
from clipper.edit_report import load_render_plans
from clipper.posts import POSTS_FILE, post_lines
from clipper.project import ProjectError, load_project, resolve_project_dir, save_project
from clipper.watermark import (
    WatermarkError,
    install_watermark,
    load_watermark,
    placement,
    placement_problems,
    write_placeholder,
)

campaign_app = typer.Typer(no_args_is_help=True,
                           help="Campagnes de clipping : règles, filigrane obligatoire, contrôles du plan et du rendu.")
NameArg = Annotated[str, typer.Argument(help="Nom de la campagne (config/campaigns.yaml)")]


def _campaign(settings: Settings, name: str):
    if name not in settings.campaigns:
        raise ProjectError(f"campagne inconnue : {name} (campagnes définies : {', '.join(settings.campaigns)})")
    return settings.campaigns[name]


def _rules_lines(settings: Settings, name: str) -> list[str]:
    campaign = _campaign(settings, name)
    duration, audio, hook = campaign.duration, campaign.audio, campaign.hook
    lines = [f"{name} : {campaign.title}",
             f"  règles : {campaign.rules_source}",
             f"  sources autorisées : {', '.join(campaign.allowed_sources)} ; droits acceptés : "
             f"{', '.join(campaign.allowed_rights)}",
             f"  durée : {duration.min_s:g} à {duration.max_s:g} s (viser {duration.aim_min_s:g} à "
             f"{duration.aim_max_s:g}) ; audio du podcast seul : "
             f"{'oui' if not (audio.allow_music or audio.allow_sfx) else 'non'} ; "
             f"B-roll : {'autorisé' if campaign.allow_broll else 'interdit'}",
             f"  sous-titres : {' ou '.join(campaign.caption_presets)}"
             + (f" ; accroche dans les {hook.max_start_s:g} premières secondes, {hook.min_visible_s:g} s au moins"
                if hook else ""),
             f"  filigrane : {_watermark_state(settings, name)}"]
    if campaign.subject:
        lines.append(f"  visage à l'écran : au moins {campaign.subject.min_share:.0%} du temps")
    if campaign.post:
        mentions = ", ".join(dict.fromkeys(campaign.post.mentions.values()))
        lines.append(f"  légendes : mention obligatoire {mentions} ; bio « {campaign.post.bio} »")
    return lines


def _watermark_state(settings: Settings, name: str) -> str:
    rule = _campaign(settings, name).watermark
    if rule is None:
        return "aucun (non exigé par la campagne)"
    try:
        asset = load_watermark(settings.hardware.paths.assets_dir, rule)
    except WatermarkError as exc:
        return str(exc)
    height, width = asset.image.shape[:2]
    box = placement(rule, width / height)
    problems = placement_problems(rule, box)
    return (f"{asset.origin} ({asset.path.name}, {width}x{height}), x {box.left:.0%}-{box.right:.0%}, "
            f"y {box.top:.0%}-{box.bottom:.0%} de l'image" + (f" ; {'; '.join(problems)}" if problems else ""))


@campaign_app.command("list")
def campaign_list() -> None:
    """Liste les campagnes, leurs règles et l'état de leur filigrane."""
    settings, _ = environment()
    with user_errors():
        for name in settings.campaigns:
            typer.echo("\n".join(_rules_lines(settings, name)) + "\n")


@campaign_app.command("use")
def campaign_use(project: ProjectArg, name: Annotated[str | None, typer.Argument(help="Campagne à activer")] = None,
                 off: Annotated[bool, typer.Option("--off", help="Désactiver la campagne du projet")] = False) -> None:
    """Active (ou désactive) une campagne sur un projet : la validation et le QC appliquent alors ses règles."""
    settings, _ = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        current = load_project(project_dir)
        if off:
            save_project(project_dir, current.model_copy(update={"campaign": None}))
            typer.echo(f"{current.name} : campagne désactivée")
            return
        if name is None:
            typer.echo(f"{current.name} : campagne {current.campaign or 'aucune'}")
            return
        campaign = _campaign(settings, name)
        problems = source_problems(project_context(name, campaign, current, settings.hardware.paths.assets_dir))
        if problems:
            raise ProjectError(f"campagne {name} refusée pour {current.name} : " + " ; ".join(problems))
        save_project(project_dir, current.model_copy(update={"campaign": name}))
        typer.echo("\n".join([f"{current.name} : campagne {name} activée", *_rules_lines(settings, name)]))


@campaign_app.command("watermark")
def campaign_watermark(name: NameArg,
                       file: Annotated[Path | None, typer.Option("--file", help="PNG officiel de la campagne")] = None,
                       placeholder: Annotated[bool, typer.Option("--placeholder", help="Générer un filigrane de "
                                              "substitution pour les aperçus (jamais pour le rendu final)")] = False
                       ) -> None:
    """Installe le filigrane officiel, ou un substitut d'aperçu, puis affiche son état."""
    if file is not None and placeholder:
        typer.secho("Erreur : --file et --placeholder s'excluent", err=True, fg=typer.colors.RED)
        raise typer.Exit(1)
    settings, toolchain = environment()
    with user_errors():
        rule = _campaign(settings, name).watermark
        if rule is None:
            raise ProjectError(f"la campagne {name} n'exige pas de filigrane")
        assets_dir = settings.hardware.paths.assets_dir
        if file is not None:
            install_watermark(assets_dir, rule, file)
            typer.echo("Filigrane officiel installé.")
        elif placeholder:
            write_placeholder(toolchain.ffmpeg, toolchain.font_file, assets_dir, rule)
            typer.echo("Filigrane de substitution généré : utilisable pour les aperçus seulement.")
        typer.echo(_watermark_state(settings, name))


@campaign_app.command("posts")
def campaign_posts(project: ProjectArg) -> None:
    """Écrit POSTS.md : une légende par clip et par plateforme avec la mention obligatoire, et le texte de bio."""
    settings, _ = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        current = load_project(project_dir)
        if current.campaign is None:
            raise ProjectError(f"{current.name} : aucune campagne active (`clipper campaign use`)")
        rule = _campaign(settings, current.campaign).post
        if rule is None:
            raise ProjectError(f"la campagne {current.campaign} n'impose pas de légende")
        plans = load_render_plans(project_dir)
        if not plans:
            raise ProjectError(f"{current.name} : aucun plan résolu (lancer `clipper edit validate`)")
        text = "\n".join(post_lines(current.campaign, rule, plans)) + "\n"
        (project_dir / POSTS_FILE).write_text(text, encoding="utf-8")
        typer.echo(text + f"Écrit dans {project_dir / POSTS_FILE}")


def register(app: typer.Typer) -> None:
    app.add_typer(campaign_app, name="campaign")
