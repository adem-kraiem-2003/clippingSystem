import json
from pathlib import Path
from typing import Annotated

import typer

from clipper.assets import generate_missing, library_report, load_library
from clipper.audit import audit_clips, format_differences
from clipper.broll_cut import cut_broll
from clipper.beats import load_beats_config
from clipper.beats_project import write_beats
from clipper.cli_common import ClipsArg, ProjectArg, config_dir, environment, error_text, log_to_project, user_errors
from clipper.edit_builder import build_project, load_specs
from clipper.edit_schema import edit_json_schema
from clipper.edit_store import (
    edit_file,
    output_file,
    record_approval,
    render_hash,
    select_clips,
)
from clipper.edit_summary import format_render_summary
from clipper.edit_timeline import timeline_json_schema
from clipper.jsonio import read_json
from clipper.motion_image import load_halo_file, render_halo_image
from clipper.motion_catalog import CATALOG_FILE, load_catalog
from clipper.motion_list import band_height, load_motion_file, render_motion_list
from clipper.motion_money import load_money_file, render_money_burst
from clipper.prepare import prepare_clip
from clipper.project import PROJECT_FILE, ProjectError, load_project, resolve_project_dir
from clipper.render import render_clip, run_qc, validate_clip
from clipper.report import write_report
from clipper.resolve import ResolveError
from clipper.sfx_import import import_sounds, load_import_file
from clipper.signals import parse_clock
from clipper.vocab import ProfileName, StrategyName

REPO_SCHEMA = Path(__file__).resolve().parents[2] / "schemas" / "edit.schema.json"
BEATS_FILE = "beats.yaml"

edit_app = typer.Typer(no_args_is_help=True,
                       help="Phase 2 : plans d'édition (analyse, validation, style, approbation).")
assets_app = typer.Typer(no_args_is_help=True,
                         help="Bibliothèque locale : effets sonores, musiques, B-roll et leurs licences.")


def _project(project: str):
    settings, toolchain = environment()
    project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
    log_to_project(project_dir)
    return settings, toolchain, project_dir, load_library(settings.hardware.paths.assets_dir)


@assets_app.command("init")
def assets_init() -> None:
    """Génère les effets sonores et fonds musicaux originaux manquants, puis liste la bibliothèque."""
    settings, _ = environment()
    with user_errors():
        library = load_library(settings.hardware.paths.assets_dir)
        written = generate_missing(library, settings.pipeline.edit.render.audio_sample_rate)
    typer.echo(f"{len(written)} fichier(s) généré(s).\n{library_report(library)}")


@assets_app.command("list")
def assets_list() -> None:
    """Liste les assets disponibles, leur licence et les fichiers manquants."""
    settings, _ = environment()
    with user_errors():
        typer.echo(library_report(load_library(settings.hardware.paths.assets_dir)))


@assets_app.command("broll-cut")
def assets_broll_cut(project: ProjectArg,
                     at: Annotated[str, typer.Option("--at", help="Début dans la source, ex. 3:12")],
                     to: Annotated[str, typer.Option("--to", help="Fin dans la source, ex. 3:18")],
                     asset_id: Annotated[str, typer.Option("--id", help="Identifiant (a-z, 0-9, _ et -)")],
                     description: Annotated[str, typer.Option(help="Ce que montre le plan")]) -> None:
    """Coupe un plan muet dans la source du projet et le déclare dans la bibliothèque de B-roll."""
    settings, toolchain = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        try:
            start, end = parse_clock(at), parse_clock(to)
        except ValueError as exc:
            raise ProjectError(f"{exc} (format attendu : 58:17, 1:02:03 ou 3497.8)") from exc
        asset = cut_broll(project_dir, settings, toolchain, settings.hardware.paths.assets_dir, start, end, asset_id,
                          description)
    typer.echo(f"B-roll {asset.id} : {end - start:.1f} s, licence {asset.license}\n{asset.source}")


def _render_motion_assets(specs, only: list[str] | None, replace: bool, file: Path, assets_dir: Path, render) -> None:
    """Rend chaque spécification demandée (`render(spec)`), en sautant celles déjà déclarées sans --replace."""
    unknown = sorted(set(only or ()) - {spec.id for spec in specs})
    if unknown:
        raise ProjectError(f"absents de {file} : {', '.join(unknown)}")
    known = {asset.id for asset in load_library(assets_dir).broll}
    for spec in specs:
        if only and spec.id not in only:
            continue
        if spec.id in known and not replace:
            typer.echo(f"{spec.id} : déjà déclarée (--replace pour refaire la vidéo)")
            continue
        typer.echo(f"{spec.id} : {render(spec)} ({spec.duration_s:g} s)")


@assets_app.command("sfx-import")
def assets_sfx_import(file: Annotated[Path, typer.Argument(help="Sélection de sons (YAML : root, license, packs)")]
                      ) -> None:
    """Convertit et déclare des sons tiers à licence vérifiée (packs déjà téléchargés dans assets/sfx/<root>)."""
    settings, toolchain = environment()
    with user_errors():
        entries = import_sounds(load_import_file(file), settings.hardware.paths.assets_dir, toolchain.ffmpeg)
    for entry in entries:
        typer.echo(f"{entry['id']:<20} {', '.join(entry['roles']):<40} attaque {entry['impact_s']:.3f} s")
    typer.echo(f"{len(entries)} son(s) ajouté(s)" if entries else "rien à ajouter : tous les sons sont déjà déclarés")


@assets_app.command("motion-list")
def assets_motion_list(file: Annotated[Path, typer.Argument(help="Fichier YAML des listes (clé lists)")],
                       only: Annotated[list[str] | None, typer.Option("--only", help="Identifiant à rendre")] = None,
                       replace: Annotated[bool, typer.Option(help="Refaire la vidéo d'une liste déjà déclarée")]
                       = False) -> None:
    """Rend des listes numérotées animées (HyperFrames, en local) et les déclare comme B-roll « original »."""
    settings, _ = environment()
    paths = settings.hardware.paths
    box_height = band_height(settings.styles.identity.letterbox)
    with user_errors():
        motion = load_motion_file(file)
        _render_motion_assets(
            motion.lists, only, replace, file, paths.assets_dir,
            lambda spec: render_motion_list(spec, paths.hyperframes_bin, paths.assets_dir, paths.font_file.parent,
                                            settings.styles.tones, box_height, replace))


@assets_app.command("motion-image")
def assets_motion_image(file: Annotated[Path, typer.Argument(help="Fichier YAML des images (clé images)")],
                        only: Annotated[list[str] | None, typer.Option("--only", help="Identifiant à rendre")] = None,
                        replace: Annotated[bool, typer.Option(help="Refaire la vidéo d'une image déjà déclarée")]
                        = False) -> None:
    """Rend des images de la bibliothèque en cartes à halo vert (HyperFrames, en local) et les déclare en B-roll."""
    settings, _ = environment()
    paths = settings.hardware.paths
    box_height = band_height(settings.styles.identity.letterbox)
    with user_errors():
        halo = load_halo_file(file)
        _render_motion_assets(
            halo.images, only, replace, file, paths.assets_dir,
            lambda spec: render_halo_image(spec, paths.hyperframes_bin, paths.assets_dir, box_height, replace))


@assets_app.command("motion-money")
def assets_motion_money(file: Annotated[Path, typer.Argument(help="Fichier YAML des effets (clé bursts)")],
                        only: Annotated[list[str] | None, typer.Option("--only", help="Identifiant à rendre")] = None,
                        replace: Annotated[bool, typer.Option(help="Refaire la vidéo d'un effet déjà déclaré")]
                        = False) -> None:
    """Rend des effets « argent » sur fond noir (HyperFrames, en local) à poser en `layout: overlay`."""
    settings, _ = environment()
    paths = settings.hardware.paths
    box_height = band_height(settings.styles.identity.letterbox)
    with user_errors():
        money = load_money_file(file)
        _render_motion_assets(
            money.bursts, only, replace, file, paths.assets_dir,
            lambda spec: render_money_burst(spec, paths.hyperframes_bin, paths.assets_dir, paths.font_file.parent,
                                            box_height, replace))


@edit_app.command("prepare")
def edit_prepare(project: ProjectArg, clips: ClipsArg = None,
                 force: Annotated[bool, typer.Option(help="Refaire le suivi du visage et la planche")] = False) -> None:
    """Prépare l'analyse de chaque clip brut (visage, rythme, pauses, transcription, planche d'images)."""
    with user_errors():
        settings, toolchain, project_dir, _ = _project(project)
        for clip_id in select_clips(project_dir, clips):
            path = prepare_clip(project_dir, clip_id, settings, toolchain, force)
            typer.echo(f"{clip_id} : {path}")


def _validate_all(project_dir: Path, clip_ids: list[str], settings, toolchain, library) -> bool:
    failed = False
    for clip_id in clip_ids:
        try:
            plan, warnings, _ = validate_clip(project_dir, clip_id, settings, toolchain, library)
        except (ResolveError, ProjectError) as exc:
            failed = True
            typer.secho(f"{clip_id} : ERREUR {error_text(exc)}", fg=typer.colors.RED)
            continue
        typer.echo(format_render_summary(plan, warnings) + "\n")
    return not failed


@edit_app.command("build")
def edit_build(project: ProjectArg, specs: Annotated[Path, typer.Argument(help="Fichier YAML de spécifications")],
               clips: ClipsArg = None,
               force: Annotated[bool, typer.Option(help="Remplacer un plan d'édition existant (archivé avant)")] = False
               ) -> None:
    """Écrit les plans d'édition à partir de spécifications par phrases (ancres et plans larges calculés)."""
    with user_errors():
        settings, toolchain, project_dir, _ = _project(project)
        parsed = load_specs(specs)
        ids = clips or [c for c in select_clips(project_dir, None) if c in parsed]
        meta = load_project(project_dir) if (project_dir / PROJECT_FILE).is_file() else None
        for path in build_project(project_dir, parsed, ids, settings, toolchain, meta, force):
            typer.echo(f"{path.name} écrit")


@edit_app.command("beats")
def edit_beats(project: ProjectArg, clips: ClipsArg = None) -> None:
    """Repère les passages candidats à une motion (chiffres, listes, applis, blagues…) : edit/analysis/<clip>.beats.md."""
    with user_errors():
        settings, toolchain, project_dir, _ = _project(project)
        config = load_beats_config(config_dir() / BEATS_FILE)
        catalog = load_catalog(config_dir() / CATALOG_FILE)
        for clip_id in select_clips(project_dir, clips):
            path = write_beats(project_dir, clip_id, toolchain.ffmpeg, config, catalog, settings.styles.tones)
            typer.echo(f"{clip_id} : {path}")


@edit_app.command("audit")
def edit_audit(project: ProjectArg, clips: ClipsArg = None) -> None:
    """Seconde passe Whisper (faisceau large, noms propres) : liste les mots où elle diverge des sous-titres."""
    with user_errors():
        settings, toolchain, project_dir, _ = _project(project)
        campaign = load_project(project_dir).campaign if (project_dir / PROJECT_FILE).is_file() else None
        glossary = settings.campaigns[campaign].glossary if campaign in settings.campaigns else ()
        results = audit_clips(project_dir, select_clips(project_dir, clips), settings, toolchain, glossary)
    for clip_id, differences in results.items():
        typer.echo("\n".join(format_differences(clip_id, differences)))


@edit_app.command("validate")
def edit_validate(project: ProjectArg, clips: ClipsArg = None) -> None:
    """Valide les plans d'édition, les résout en plans de rendu explicites et affiche les décisions."""
    with user_errors():
        settings, toolchain, project_dir, library = _project(project)
        clip_ids = [c for c in select_clips(project_dir, clips) if clips or edit_file(project_dir, c).is_file()]
        if not clip_ids:
            raise ProjectError("aucun plan d'édition : utiliser le skill /clip-edit")
        ok = _validate_all(project_dir, clip_ids, settings, toolchain, library)
        write_report(project_dir)
    if not ok:
        raise typer.Exit(1)


@edit_app.command("style")
def edit_style(project: ProjectArg, clips: ClipsArg = None,
               strategy: Annotated[StrategyName | None, typer.Option(help="Nouvelle stratégie de montage")] = None,
               profile: Annotated[ProfileName | None, typer.Option(help="Nouveau profil de couleur")] = None) -> None:
    """Change la stratégie et/ou le profil de couleur de plusieurs clips, puis revalide."""
    if strategy is None and profile is None:
        typer.secho("Erreur : préciser --strategy et/ou --profile", err=True, fg=typer.colors.RED)
        raise typer.Exit(1)
    with user_errors():
        settings, toolchain, project_dir, library = _project(project)
        clip_ids = [c for c in select_clips(project_dir, clips) if edit_file(project_dir, c).is_file()]
        for clip_id in clip_ids:
            path = edit_file(project_dir, clip_id)
            data = json.loads(path.read_text(encoding="utf-8"))
            changes = {k: v for k, v in (("strategy", strategy), ("profile", profile)) if v is not None}
            data["style"] = {**data["style"], **changes, "reason": f"{data['style']['reason']} (style changé : "
                                                                 f"{', '.join(changes.values())})"}
            path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
        ok = _validate_all(project_dir, clip_ids, settings, toolchain, library)
    if not ok:
        raise typer.Exit(1)


@edit_app.command("approve")
def edit_approve(project: ProjectArg, clips: ClipsArg = None,
                 all_clips: Annotated[bool, typer.Option("--all", help="Tous les clips prévisualisés")] = False) -> None:
    """Approuve la version prévisualisée d'un plan d'édition (point de contrôle avant le rendu final)."""
    if not clips and not all_clips:
        typer.secho("Erreur : préciser des clips (ex. clip_001) ou --all", err=True, fg=typer.colors.RED)
        raise typer.Exit(1)
    with user_errors():
        settings, toolchain, project_dir, library = _project(project)
        for clip_id in select_clips(project_dir, clips or None):
            if not edit_file(project_dir, clip_id).is_file():
                continue
            plan, _, _ = validate_clip(project_dir, clip_id, settings, toolchain, library)
            meta_path = output_file(project_dir, clip_id, "preview", ".meta.json")
            meta = read_json(meta_path) if meta_path.is_file() else {}
            if meta.get("status") != "ok" or meta.get("key", {}).get("render") != render_hash(plan):
                raise ProjectError(f"{clip_id} : pas d'aperçu à jour de cette version (`clipper preview`)")
            record_approval(project_dir, clip_id, render_hash(plan))
            typer.echo(f"{clip_id} : approuvé")
        write_report(project_dir)


@edit_app.command("schema")
def edit_schema(out: Annotated[Path, typer.Option(help="Fichier de sortie")] = REPO_SCHEMA) -> None:
    """Écrit le schéma JSON du plan d'édition et celui de la timeline unifiée (générés depuis les modèles Pydantic)."""
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(edit_json_schema(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    timeline = out.with_name("timeline.schema.json")
    timeline.write_text(json.dumps(timeline_json_schema(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    typer.echo(f"Schémas : {out}, {timeline}")


def _render_many(project: str, clips: list[str] | None, mode: str, force: bool, sync: bool | None) -> None:
    with user_errors():
        settings, toolchain, project_dir, library = _project(project)
        clip_ids = [c for c in select_clips(project_dir, clips) if clips or edit_file(project_dir, c).is_file()]
        failed = False
        for clip_id in clip_ids:
            try:
                result = render_clip(project_dir, clip_id, mode, settings, toolchain, library, force, sync)
            except (ResolveError, ProjectError) as exc:
                failed = True
                typer.secho(f"{clip_id} : ERREUR {error_text(exc)}", fg=typer.colors.RED)
                continue
            failed |= result.status == "failed"
            qc_path = project_dir / "qc" / f"{clip_id}_{mode}.qc.json"
            qc = read_json(qc_path)["status"] if qc_path.is_file() and result.status != "skipped" else "-"
            details = f" ({'; '.join(result.problems)})" if result.problems else ""
            typer.echo(f"{clip_id} : {result.status} en {result.elapsed_s:.1f} s, QC {qc}{details} -> {result.path}")
        write_report(project_dir)
    if failed:
        raise typer.Exit(1)


def preview(project: ProjectArg, clips: ClipsArg = None,
            force: Annotated[bool, typer.Option(help="Refaire même les aperçus à jour")] = False,
            sync: Annotated[bool, typer.Option(help="Vérifier la synchro des sous-titres à l'oreille (Whisper)")]
            = False) -> None:
    """Aperçus basse résolution (540x960) des plans d'édition, avec planche et comparaison brut/édité."""
    _render_many(project, clips, "preview", force, sync)


def render(project: ProjectArg, clips: ClipsArg = None,
           force: Annotated[bool, typer.Option(help="Refaire même les rendus à jour")] = False,
           sync: Annotated[bool, typer.Option(help="Vérifier la synchro des sous-titres (Whisper)")] = True) -> None:
    """Rendu final 1080x1920 des clips approuvés, puis contrôle qualité complet."""
    _render_many(project, clips, "final", force, sync)


def qc(project: ProjectArg, clips: ClipsArg = None,
       mode: Annotated[str, typer.Option(help="final ou preview")] = "final",
       sync: Annotated[bool, typer.Option(help="Vérifier la synchro des sous-titres (Whisper)")] = False) -> None:
    """Relance le contrôle qualité sur des rendus existants."""
    with user_errors():
        settings, toolchain, project_dir, library = _project(project)
        for clip_id in select_clips(project_dir, clips):
            if not output_file(project_dir, clip_id, mode).is_file():
                continue
            plan, _, context = validate_clip(project_dir, clip_id, settings, toolchain, library)
            report = run_qc(project_dir, clip_id, mode, plan, context, settings, toolchain, sync)
            typer.echo(f"{clip_id} : QC {report['status']}")
            for check in report["checks"]:
                typer.echo(f"  [{check['status']}] {check['name']} : {check['detail']}")


def register(app: typer.Typer) -> None:
    app.add_typer(edit_app, name="edit")
    app.add_typer(assets_app, name="assets")
    app.command("preview")(preview)
    app.command("render")(render)
    app.command("qc")(qc)
