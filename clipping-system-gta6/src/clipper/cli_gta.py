from collections import Counter
from pathlib import Path
from typing import Annotated

import typer

from clipper.action_track import track_action
from clipper.agent_orchestrator import agents_config
from clipper.agent_runtime import AgentRuntime
from clipper.chat_features import FEATURES_FILE
from clipper.chat_models import ChatFeatures
from clipper.cli_common import ProjectArg, config_dir, environment, log_to_project, user_errors
from clipper.assets import load_library
from clipper.gta_candidates import CANDIDATES_FILE, SUMMARY_FILE, build_candidates
from clipper.gta_compare import compare_strategies
from clipper.gta_qc import summary as qc_summary
from clipper.gta_config import load_gta_config
from clipper.gta_moment_intelligence import ClaudeSkillAssessor, MomentSet, analyze_moments
from clipper.gta_moment_intelligence.pipeline import MOMENTS_DIR, MOMENTS_FILE, load_signals, source_fingerprint
from clipper.gta_plan import verify_gta_plan
from clipper.gta_predictions import CHECKS_FILE, check_predictions
from clipper.jsonio import read_json, write_json_atomic
from clipper.llm import LlmError, OllamaClient
from clipper.plan import PLAN_FILE, load_plan
from clipper.plan_profiles import GTA_STAGE
from clipper.project import ProjectError, load_project, resolve_project_dir, save_project, with_stage
from clipper.reaction_agent import ASSESSMENTS_FILE, assess_reactions
from clipper.reaction_signals import CUES_FILE, compute_reaction_cues
from clipper.source_layout import LAYOUT_FILE, analyse_source_layout, approve_layout
from clipper.tracking import FaceDetector
from clipper.transcribe import format_timestamp

gta_app = typer.Typer(no_args_is_help=True, help="Profil GTA6_LIVESTREAM : facecam, moments de gameplay, suivi de "
                                                 "l'action, réactions du streamer.")


def _project(project: str):
    settings, toolchain = environment()
    project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
    (project_dir / "logs").mkdir(exist_ok=True)
    log_to_project(project_dir)
    return settings, toolchain, project_dir


@gta_app.command("layout")
def gta_layout(project: ProjectArg) -> None:
    """Cherche la facecam (garde-fous R1) et écrit layout/source_layout.json avec sa planche, à valider."""
    with user_errors():
        settings, toolchain, project_dir = _project(project)
        config = load_gta_config(config_dir()).source_layout
        try:
            detector = FaceDetector(settings.hardware.paths.face_model, config.min_score)
        except FileNotFoundError as exc:
            raise ProjectError(str(exc)) from exc
        media = load_project(project_dir).media
        layout = analyse_source_layout(project_dir, toolchain.ffmpeg, Path(media.path), media.duration_s,
                                       (media.width, media.height), detector.detect, config)
        if layout.facecam:
            x, y, w, h = layout.facecam.region
            typer.echo(f"Facecam proposée (confiance {layout.confidence:.2f}) : x {x:.2f}, y {y:.2f}, "
                       f"largeur {w:.2f}, hauteur {h:.2f}.")
        else:
            typer.echo("Aucune facecam retenue : seules les mises en page gameplay seront possibles.")
        for candidate in layout.candidates:
            failed = [name for name, c in candidate.criteria.items() if not c.passed]
            typer.echo(f"  candidat {candidate.face_box} : {candidate.hits}/{layout.samples} images, confiance "
                       f"{candidate.confidence:.2f}" + (f", refusé ({', '.join(failed)})" if failed else ""))
        typer.echo(f"Écrit : {LAYOUT_FILE.as_posix()} et {layout.sheet}. À vérifier sur la planche, puis à valider "
                   f"vous-même : `clipper gta layout-approve {project_dir.name}`.")


@gta_app.command("layout-approve")
def gta_layout_approve(project: ProjectArg) -> None:
    """Valide la facecam proposée (décision humaine)."""
    with user_errors():
        _, _, project_dir = _project(project)
        layout = approve_layout(project_dir)
        typer.echo(f"Facecam validée le {layout.approved_at}." if layout.facecam else "Absence de facecam validée.")


@gta_app.command("moments")
def gta_moments(project: ProjectArg) -> None:
    """Module gta_moment_intelligence : signaux, présélection, dossiers à regarder, moments classés."""
    with user_errors():
        _, toolchain, project_dir = _project(project)
        config = load_gta_config(config_dir()).moments
        result = analyze_moments(project_dir, config, toolchain, ClaudeSkillAssessor())
        typer.echo(f"{result.windows_detected} fenêtres détectées, {len(result.shortlisted)} présélectionnées, "
                   f"{len(result.moments)} moments ; {len(result.pending)} à regarder, {len(result.rejected)} refusés.")
        for moment in result.moments[:12]:
            typer.echo(f"  {moment.rank:>2}. {moment.moment_id} {format_timestamp(moment.start_time)}-"
                       f"{format_timestamp(moment.end_time)} | {moment.category} | intérêt "
                       f"{moment.gameplay_interest_score:.2f} | confiance {moment.confidence:.2f} | {moment.assessor}")
        if result.pending:
            typer.echo(f"Dossiers à regarder (skill /gta-moments) : {(MOMENTS_DIR / 'dossiers').as_posix()}/"
                       f"{{{', '.join(result.pending[:5])}{'…' if len(result.pending) > 5 else ''}}}")


@gta_app.command("track")
def gta_track(project: ProjectArg, start: Annotated[float, typer.Argument(help="Début (s)")],
              end: Annotated[float, typer.Argument(help="Fin (s)")]) -> None:
    """Suivi de l'action (R2) sur un intervalle : plages suivies et plages en fit_blur."""
    with user_errors():
        _, toolchain, project_dir = _project(project)
        gta = load_gta_config(config_dir())
        media = load_project(project_dir).media
        signals, _ = load_signals(project_dir, gta.moments, toolchain,
                                  source_fingerprint(Path(media.path), media.duration_s))
        track = track_action(signals, start, end, gta.action, gta.moments.sample_fps)
        out = project_dir / "gta" / "action" / f"track_{start:.1f}_{end:.1f}.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        write_json_atomic(out, track.model_dump(mode="json"))
        for span in track.spans:
            typer.echo(f"  {format_timestamp(span.start)}-{format_timestamp(span.end)} {span.mode}")
        typer.echo(f"Part en fit_blur : {track.fallback_share:.0%}. Écrit : {out.relative_to(project_dir).as_posix()}")


@gta_app.command("reactions")
def gta_reactions(
    project: ProjectArg,
    agent: Annotated[bool, typer.Option("--agent", help="Qualifier les indices avec l'agent local (Ollama)")] = False,
    model: Annotated[str | None, typer.Option("--model", help="Modèle Ollama")] = None,
    limit: Annotated[int | None, typer.Option("--limit", help="Nombre d'indices soumis à l'agent")] = None,
) -> None:
    """Indices de réaction du streamer (voix, marqueurs), puis agent `reaction` en option."""
    with user_errors():
        settings, _, project_dir = _project(project)
        config = load_gta_config(config_dir()).reaction
        cues = compute_reaction_cues(project_dir, config)
        if not cues.available:
            typer.echo(f"Réactions indisponibles : {cues.reason}.")
            return
        typer.echo(f"{len(cues.cues)} indices de réaction. Écrit : signals/{CUES_FILE}")
        if not agent:
            return
        llm = agents_config(settings).llm
        client = OllamaClient(llm.model_copy(update={"model": model}) if model else llm)
        installed = client.installed_models()
        if client.model not in installed:
            raise LlmError(f"modèle {client.model} absent d'Ollama (installés : {', '.join(installed) or 'aucun'}). "
                           f"L'installer demande un téléchargement : `ollama pull {client.model}`")
        runtime = AgentRuntime(client, project_dir / "agents" / "cache", llm.max_retries, llm.max_concurrent)
        document = assess_reactions(project_dir, cues, runtime, config, load_project(project_dir).media.duration_s,
                                    limit)
        typer.echo(f"Agent reaction : {len(document['assessments'])} réactions qualifiées, "
                   f"{len(document['failures'])} échecs. Écrit : agents/{ASSESSMENTS_FILE}")


@gta_app.command("use")
def gta_use(project: ProjectArg) -> None:
    """Passe le projet au profil GTA6_LIVESTREAM (clips muets acceptés, blocages GTA à la validation du plan)."""
    with user_errors():
        _, _, project_dir = _project(project)
        save_project(project_dir, with_stage(load_project(project_dir), GTA_STAGE, {"profile": "GTA6_LIVESTREAM"}))
        typer.echo("Profil GTA6_LIVESTREAM activé pour ce projet.")


@gta_app.command("predictions")
def gta_predictions(project: ProjectArg) -> None:
    """Vérification sémantique des prédictions du chat (R4) : confirmed, unconfirmed, contradicted, ambiguous."""
    with user_errors():
        _, _, project_dir = _project(project)
        result = _run_predictions(project_dir, load_gta_config(config_dir()))
        if not result.available:
            typer.echo(f"Prédictions indisponibles : {result.reason}.")
            return
        counts = Counter(c.verdict for c in result.checks)
        typer.echo(f"{len(result.checks)} prédictions vérifiées : " + ", ".join(f"{v} {n}" for v, n in counts.items()))
        for check in [c for c in result.checks if c.verdict == "confirmed"][:10]:
            typer.echo(f"  {check.message_id} {format_timestamp(check.t)} « {check.text} » → {check.event.evidence}")
        typer.echo(f"Écrit : signals/{CHECKS_FILE}")


def _run_predictions(project_dir: Path, config):
    features_path = project_dir / "signals" / FEATURES_FILE
    if not features_path.is_file():
        raise ProjectError("mesures du chat absentes : lancer d'abord `clipper chat analyze`")
    features = ChatFeatures.model_validate(read_json(features_path))
    moments_path = project_dir / MOMENTS_DIR / MOMENTS_FILE
    moments = MomentSet.model_validate(read_json(moments_path)).moments if moments_path.is_file() else ()
    words_path = project_dir / "transcript" / "words.json"
    return check_predictions(project_dir, features, moments, read_json(words_path) if words_path.is_file() else [],
                             config)


@gta_app.command("candidates")
def gta_candidates(project: ProjectArg) -> None:
    """Fusion GTA : moments, réactions, chat, prédictions, transcription, heatmap ; candidats qualifiés et preuves."""
    with user_errors():
        _, _, project_dir = _project(project)
        config = load_gta_config(config_dir())
        if (project_dir / "signals" / FEATURES_FILE).is_file():
            _run_predictions(project_dir, config)
        result = build_candidates(project_dir, config)
        qualified = [c for c in result.candidates if c.qualified]
        typer.echo(f"{len(result.candidates)} candidats, {len(qualified)} qualifiés ; retard du chat : "
                   f"{result.chat_delay.seconds if result.chat_delay.seconds is not None else '-'} s "
                   f"({result.chat_delay.note}).")
        review = [c.candidate_id for c in qualified if c.needs_visual_review]
        if review:
            typer.echo(f"À regarder d'abord avec /gta-moments : {', '.join(review)}")
        typer.echo(f"Écrit : {CANDIDATES_FILE.as_posix()} et {SUMMARY_FILE.as_posix()} (à lire avant d'écrire le plan)")


@gta_app.command("plan-check")
def gta_plan_check(project: ProjectArg) -> None:
    """Blocages GTA du plan de clips (clip_plan.json + gta_plan.json) et clip_score de chaque clip."""
    with user_errors():
        _, _, project_dir = _project(project)
        plan = load_plan(project_dir / "clip-plan" / PLAN_FILE)
        issues, report = verify_gta_plan(project_dir, plan, load_gta_config(config_dir()), config_dir())
        for clip in report["clips"]:
            state = "OK" if not clip["errors"] else f"{len(clip['errors'])} erreurs"
            typer.echo(f"  {clip['clip_id']} {clip['clip_format']} | clip_score {clip['clip_score']:.2f} | {state}")
        for issue in issues:
            typer.secho(f"  [{issue.level}] {issue.clip_id or '-'} : {issue.message}",
                        fg=typer.colors.RED if issue.level == "error" else typer.colors.YELLOW)
        typer.echo("Plan GTA conforme." if report.get("ok") else "Plan GTA refusé : corriger les erreurs ci-dessus.")
        if not report.get("ok"):
            raise typer.Exit(1)


@gta_app.command("qc")
def gta_qc_report(project: ProjectArg) -> None:
    """Rapport des contrôles qualité GTA de tous les clips rendus (gta/qc_report.md). Mesures, pas une note."""
    with user_errors():
        _, _, project_dir = _project(project)
        rows = [read_json(p) for p in sorted((project_dir / "qc").glob("clip_*.qc.json"))]
        rows = [r for r in rows if any(c["name"].startswith("gta_") for c in r["checks"])]
        if not rows:
            typer.echo("Aucun rendu GTA contrôlé : lancer d'abord `clipper preview` sur les clips.")
            return
        out = project_dir / "gta" / "qc_report.md"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(qc_summary(rows), encoding="utf-8")
        for row in rows:
            flagged = sum(c["name"].startswith("gta_") and c["status"] != "ok" for c in row["checks"])
            typer.echo(f"  {row['clip_id']} {row['mode']} : {row['status']} ({flagged} contrôles GTA à regarder)")
        typer.echo(f"Écrit : {out.relative_to(project_dir).as_posix()}")


@gta_app.command("compare")
def gta_compare(project: ProjectArg, clip: Annotated[str, typer.Argument(help="Clip, ex. clip_001")]) -> None:
    """Rend le clip en GTA_RAW, GTA_STANDARD et GTA_ADVANCED : planche côte à côte et tableau des différences."""
    with user_errors():
        settings, toolchain, project_dir = _project(project)
        document = compare_strategies(project_dir, clip, settings, toolchain,
                                      load_library(settings.hardware.paths.assets_dir))
        for row in document["variants"]:
            typer.echo(f"  {row['strategy']} : {row['status']}" + (f" ({'; '.join(row['problems'])})"
                                                                    if row.get("problems") else ""))
        typer.echo(f"Écrit : gta/compare/{clip}_compare.md" + (" et la planche" if document["sheet"] else ""))


def register(app: typer.Typer) -> None:
    app.add_typer(gta_app, name="gta")
