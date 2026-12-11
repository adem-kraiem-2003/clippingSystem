from pathlib import Path
from typing import Annotated

import typer

from clipper.agent_orchestrator import agents_config
from clipper.agent_runtime import AgentRuntime
from clipper.chat_agent import ASSESSMENTS_FILE, assess_chat
from clipper.chat_features import FEATURES_FILE, compute_chat_features
from clipper.chat_ingest import CHAT_FILE, FORMATS, REPORT_FILE, ChatError, import_chat
from clipper.cli_common import ProjectArg, config_dir, environment, log_to_project, user_errors
from clipper.gta_config import load_gta_config
from clipper.llm import LlmError, OllamaClient
from clipper.project import load_project, resolve_project_dir
from clipper.signals import fetch_chat
from clipper.transcribe import format_timestamp

chat_app = typer.Typer(no_args_is_help=True, help="Chat du live (profil GTA6_LIVESTREAM) : import anonymisé, "
                                                  "mesures sans modèle, agent chat local.")


def _project(project: str) -> Path:
    settings, _ = environment()
    project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
    (project_dir / "logs").mkdir(exist_ok=True)
    log_to_project(project_dir)
    return project_dir


@chat_app.command("import")
def chat_import(
    project: ProjectArg,
    file: Annotated[Path | None, typer.Option("--file", help="Fichier de chat : replay YouTube (.live_chat.json), "
                                                             "commentaires Twitch (JSON), CSV ou JSON")] = None,
    fmt: Annotated[str, typer.Option("--format", help=f"Format ({', '.join(FORMATS)})")] = "auto",
    fetch: Annotated[bool, typer.Option("--fetch", help="Télécharger d'abord le chat YouTube du live avec yt-dlp "
                                                        "(téléchargement)")] = False,
) -> None:
    """Importe le chat en signals/chat.jsonl (horodaté, anonymisé, texte intact)."""
    with user_errors():
        project_dir = _project(project)
        if fetch and file is None:
            source = load_project(project_dir).source
            if source.kind != "url":
                raise ChatError("--fetch demande une source YouTube (URL) ; pour un fichier, utiliser --file")
            typer.echo("Téléchargement du chat du live…")
            file = fetch_chat(source.reference, project_dir / "signals")
            if file is None:
                typer.echo("Aucun chat disponible pour cette vidéo.")
                raise typer.Exit(0)
        report = import_chat(project_dir, file, fmt)
        precision = ", ".join(f"{count} à {value} s" for value, count in report.precision_counts.items()) or "-"
        skipped = ", ".join(f"{name} {count}" for name, count in report.skipped.items()) or "aucun"
        typer.echo(f"Chat importé ({report.source_format}) : {report.messages} messages, {report.authors} "
                   f"spectateurs anonymisés.")
        if report.first_t is not None:
            typer.echo(f"De {format_timestamp(report.first_t)} à {format_timestamp(report.last_t or 0)} ; "
                       f"précision des horodatages : {precision}.")
        typer.echo(f"Écartés : {skipped}.")
        typer.echo(f"Écrit : signals/{CHAT_FILE}, signals/{REPORT_FILE} (vrais pseudos : signals/{report.author_table},"
                   f" fichier privé).")


@chat_app.command("analyze")
def chat_analyze(
    project: ProjectArg,
    agent: Annotated[bool, typer.Option("--agent", help="Qualifier aussi les pics avec l'agent chat local "
                                                        "(Ollama)")] = False,
    model: Annotated[str | None, typer.Option("--model", help="Modèle Ollama (défaut : config/pipeline.yaml)")] = None,
    limit: Annotated[int | None, typer.Option("--limit", help="Nombre de pics soumis à l'agent")] = None,
) -> None:
    """Mesure le chat (pics, anti-spam, questions, candidats prédictions) ; agent chat en option."""
    with user_errors():
        project_dir = _project(project)
        config = load_gta_config(config_dir()).chat
        features = compute_chat_features(project_dir, config)
        if not features.available:
            typer.echo(f"Chat indisponible : {features.reason}. La chaîne continue sans chat.")
            return
        stats = features.stats
        assert stats is not None
        typer.echo(f"{stats.messages} messages, {stats.authors} spectateurs, {stats.spam_messages} messages de spam, "
                   f"{stats.questions} questions.")
        typer.echo(f"{len(features.peaks)} pics de réaction collective, {len(features.answered_questions)} questions "
                   f"auxquelles le streamer semble répondre, {len(features.predictions)} candidats prédictions "
                   "(sans verdict).")
        for peak in sorted(features.peaks, key=lambda w: -w.unique_authors)[:10]:
            typer.echo(f"  {peak.window_id} {format_timestamp(peak.start)}-{format_timestamp(peak.end)} | "
                       f"{peak.unique_authors} spectateurs ({peak.surge:.1f}× la normale) | {peak.dominant_reaction} | "
                       f"convergence {peak.convergence:.2f}")
        typer.echo(f"Écrit : signals/{FEATURES_FILE}")
        if not agent:
            return
        settings, _ = environment()
        llm = agents_config(settings).llm
        client = OllamaClient(llm.model_copy(update={"model": model}) if model else llm)
        installed = client.installed_models()
        if client.model not in installed:
            raise LlmError(f"modèle {client.model} absent d'Ollama (installés : {', '.join(installed) or 'aucun'}). "
                           f"L'installer demande un téléchargement : `ollama pull {client.model}`")
        runtime = AgentRuntime(client, project_dir / "agents" / "cache", llm.max_retries, llm.max_concurrent)
        document = assess_chat(project_dir, features, runtime, config, limit)
        typer.echo(f"Agent chat : {len(document['assessments'])} pics qualifiés, {len(document['failures'])} échecs. "
                   f"Écrit : agents/{ASSESSMENTS_FILE}")


def register(app: typer.Typer) -> None:
    app.add_typer(chat_app, name="chat")
