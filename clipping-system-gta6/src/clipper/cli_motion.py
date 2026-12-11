from pathlib import Path
from typing import Annotated

import typer

from clipper.assets import AssetError, load_library
from clipper.cli_common import ProjectArg, config_dir, environment, user_errors
from clipper.motion_catalog import CATALOG_FILE, format_catalog, load_catalog, missing_roles, unknown_sound_roles
from clipper.motion_mockups import MOCKUP_FILE, OUTPUT_DIR, assemble, load_mockup_file, render_mockups
from clipper.motion_verify import run_verify
from clipper.project import resolve_project_dir

motion_app = typer.Typer(no_args_is_help=True,
                         help="Motion design : catalogue des techniques, rôles sonores et maquettes.")


@motion_app.command("list")
def motion_list() -> None:
    """Affiche le catalogue des motions (statut, famille, hypothèse) et les rôles sonores sans son."""
    settings, _ = environment()
    with user_errors():
        catalog = load_catalog(config_dir() / CATALOG_FILE)
        library = load_library(settings.hardware.paths.assets_dir)
    typer.echo(format_catalog(catalog))
    unknown = unknown_sound_roles(catalog, library)
    if unknown:
        typer.secho(f"\nrôles inconnus dans assets/sfx/library.yaml : {', '.join(unknown)}", fg=typer.colors.RED)
    missing = missing_roles(catalog, library)
    typer.echo(f"\nrôles sans son ({len(missing)}/{len(catalog.sound_roles)}) : {', '.join(missing) or 'aucun'}")


@motion_app.command("mockups")
def motion_mockups(project: ProjectArg,
                   file: Annotated[Path | None, typer.Option(
                       help="Exemples des maquettes (défaut : edit/motion_mockups.yaml)")] = None,
                   only: Annotated[list[str] | None, typer.Option("--only", help="Motion à rendre")] = None) -> None:
    """Rend une maquette vidéo par motion sur des images du projet, puis une bobine et des planches à relire."""
    settings, toolchain = environment()
    paths = settings.hardware.paths
    with user_errors():
        letterbox = settings.styles.identity.letterbox
        if letterbox is None:
            raise AssetError("les maquettes demandent le cadre à barres noires (identity.letterbox de styles.yaml)")
        project_dir = resolve_project_dir(paths.projects_dir, project)
        spec = load_mockup_file(file or project_dir / MOCKUP_FILE)
        catalog = load_catalog(config_dir() / CATALOG_FILE)
        mockups = render_mockups(project_dir, spec, catalog, only, paths.hyperframes_bin, toolchain.ffmpeg,
                                 toolchain.ffprobe, paths.font_file.parent, settings.styles.tones, letterbox)
        reel, sheets = assemble(toolchain.ffmpeg, mockups, project_dir / OUTPUT_DIR, paths.font_file)
    for mockup in mockups:
        typer.echo(f"{mockup.motion_id} : {mockup.video} ({mockup.duration_s:g} s)")
    typer.echo(f"bobine : {reel}\nplanches : {', '.join(str(s) for s in sheets)}")


@motion_app.command("verify")
def motion_verify(project: ProjectArg,
                  file: Annotated[Path | None, typer.Option(
                      help="Maquette à utiliser (défaut : edit/motion_mockups.yaml)")] = None,
                  motion: Annotated[list[str] | None, typer.Option(
                      "--motion", help="Motion à vérifier (sinon toutes les motions du lot 1a, 1b et 2)")] = None,
                  catalog: Annotated[bool, typer.Option(
                      "--catalog-update/--no-catalog",
                      help="Écrire le statut des motions dans config/motions.yaml (l'expérimentation ne doit pas "
                           "toucher le catalogue)")] = False) -> None:
    """Vérifie chaque motion par un rendu et une composition réels, puis met à jour son statut dans le catalogue."""
    settings, toolchain = environment()
    paths = settings.hardware.paths
    with user_errors():
        catalog_file = config_dir() / CATALOG_FILE
        loaded = load_catalog(catalog_file)
        project_dir = resolve_project_dir(paths.projects_dir, project)
        result = run_verify(settings, toolchain, loaded, project_dir, tuple(motion or ()), file,
                            catalog_file if catalog else None)
    for outcome in result["outcomes"].values():
        line = f"{outcome.motion_id} : {outcome.status_before} → {outcome.status_after}"
        if outcome.failure:
            typer.secho(f"{line} ({outcome.failure})", fg=typer.colors.RED)
        else:
            typer.echo(line)
    typer.echo(f"rapport : {result['report']}")
    if result["reel"] is not None:
        typer.echo(f"bobine : {result['reel']}\nplanches : {', '.join(str(s) for s in result['sheets'])}")
    if result["updated"] and catalog:
        typer.echo(f"catalogue mis à jour : {', '.join(result['updated'])}")


def register(app: typer.Typer) -> None:
    app.add_typer(motion_app, name="motion")
