import json
from pathlib import Path
from typing import Annotated

import typer

from clipper.agent_benchmark import Reference, benchmark, format_benchmark
from clipper.agent_contracts import contract_schemas
from clipper.agent_orchestrator import (
    PLAN,
    RUN,
    agents_config,
    agents_dir,
    record_memory,
    stage_analysis,
    stage_poi,
    stage_selection,
)
from clipper.agent_runtime import AgentRuntime
from clipper.agents_report import write_agents_report
from clipper.cli_common import REPO_ROOT, ProjectArg, config_dir, environment, log_to_project, user_errors
from clipper.config import Settings
from clipper.editorial import EDITORIAL_FILE, editorial_profile, load_editorial
from clipper.jsonio import read_json
from clipper.llm import LlmError, OllamaClient
from clipper.plan import format_issues, format_plan, load_plan, save_plan, validate_project_plan
from clipper.project import ProjectError, resolve_project_dir

agents_app = typer.Typer(no_args_is_help=True, help="Sélection multi-agents locale (Ollama) : POI, détection, "
                                                    "Clip Strategist, Clip Critic, validation, plan proposé.")
AGENT_NAMES = ("humor", "business", "story")
ModelOption = Annotated[str | None, typer.Option("--model", help="Modèle Ollama (défaut : config/pipeline.yaml)")]
ProfileOption = Annotated[str | None, typer.Option("--profile", help="Profil éditorial (config/editorial.yaml)")]
OnlyOption = Annotated[str | None, typer.Option("--only", help="Agents à lancer, ex. humor ou humor,business")]


def _project(settings: Settings, project: str) -> Path:
    project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
    (project_dir / "logs").mkdir(exist_ok=True)
    log_to_project(project_dir)
    return project_dir


def _client(settings: Settings, model: str | None) -> OllamaClient:
    llm = agents_config(settings).llm
    client = OllamaClient(llm.model_copy(update={"model": model}) if model else llm)
    installed = client.installed_models()
    if client.model not in installed:
        raise LlmError(f"modèle {client.model} absent d'Ollama (installés : {', '.join(installed) or 'aucun'}). "
                       f"L'installer demande un téléchargement : `ollama pull {client.model}`")
    return client


def _runtime(project_dir: Path, settings: Settings, client: OllamaClient) -> AgentRuntime:
    llm = agents_config(settings).llm
    return AgentRuntime(client, agents_dir(project_dir) / "cache", llm.max_retries, llm.max_concurrent)


def _only(only: str | None) -> tuple[str, ...] | None:
    if only is None:
        return None
    names = tuple(name.strip() for name in only.split(",") if name.strip())
    unknown = sorted(set(names) - set(AGENT_NAMES))
    if unknown:
        raise ProjectError(f"agents inconnus : {', '.join(unknown)} (agents : {', '.join(AGENT_NAMES)})")
    return names


def _profile(settings: Settings, name: str | None):
    chosen = name or agents_config(settings).default_profile
    return chosen, editorial_profile(load_editorial(config_dir() / EDITORIAL_FILE), chosen)


def _finish(project_dir: Path, client: OllamaClient) -> None:
    record_memory(project_dir, client.loaded_models())
    typer.echo(f"Rapport : {write_agents_report(agents_dir(project_dir))}")


@agents_app.command("schema")
def agents_schema(out_dir: Annotated[Path, typer.Option(help="Dossier de sortie")] = REPO_ROOT / "schemas") -> None:
    """Écrit les schémas JSON (Draft 2020-12) des contrats des agents."""
    out_dir.mkdir(parents=True, exist_ok=True)
    for file, schema in contract_schemas().items():
        (out_dir / file).write_text(json.dumps(schema, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        typer.echo(f"Écrit : {out_dir / file}")


@agents_app.command("poi")
def agents_poi(project: ProjectArg) -> None:
    """Points d'intérêt et candidats avec leur contexte (aucun appel au modèle)."""
    settings, _ = environment()
    with user_errors():
        project_dir = _project(settings, project)
        candidate_set = stage_poi(project_dir, settings)
        for c in candidate_set.candidates:
            typer.echo(f"{c.candidate_id} {c.start:7.1f}-{c.end:7.1f} s  {', '.join(c.categories):<45} "
                       f"agents : {', '.join(c.agents) or 'aucun'}{'  (contexte réduit)' if c.context_truncated else ''}")
        for s in candidate_set.skipped:
            typer.echo(f"ignoré {', '.join(s.poi_ids)} : {s.reason}")
        typer.echo(f"{len(candidate_set.pois)} POI, {len(candidate_set.candidates)} candidats, "
                   f"{sum(len(c.agents) for c in candidate_set.candidates)} appels d'analyse prévus")


@agents_app.command("analyze")
def agents_analyze(project: ProjectArg, only: OnlyOption = None, model: ModelOption = None,
                   profile: ProfileOption = None) -> None:
    """Agents d'analyse (humour, business, histoire) puis carte des candidats. Reprend là où il s'était arrêté."""
    settings, _ = environment()
    with user_errors():
        project_dir = _project(settings, project)
        profile_name, _ = _profile(settings, profile)
        if not (agents_dir(project_dir) / "candidates.json").is_file():
            stage_poi(project_dir, settings)
        client = _client(settings, model)
        candidate_map = stage_analysis(project_dir, settings, _runtime(project_dir, settings, client), profile_name,
                                       _only(only))
        typer.echo(f"{sum(e.shortlisted for e in candidate_map.entries)} candidats soumis au Clip Strategist sur "
                   f"{len(candidate_map.entries)}")
        _finish(project_dir, client)


@agents_app.command("select")
def agents_select(project: ProjectArg, profile: ProfileOption = None, model: ModelOption = None) -> None:
    """Clip Strategist, Clip Critic et validation Python : écrit agents/clip_plan.json (format du pipeline)."""
    settings, _ = environment()
    with user_errors():
        project_dir = _project(settings, project)
        profile_name, chosen = _profile(settings, profile)
        client = _client(settings, model)
        outcome = stage_selection(project_dir, settings, _runtime(project_dir, settings, client), profile_name, chosen)
        typer.echo(format_plan(outcome.plan) or "Aucun clip retenu.")
        _finish(project_dir, client)


@agents_app.command("run")
def agents_run(project: ProjectArg, profile: ProfileOption = None, model: ModelOption = None,
               only: OnlyOption = None) -> None:
    """Toutes les étapes : POI, analyse, sélection, critique, validation. Les appels déjà faits sont repris du cache."""
    settings, _ = environment()
    with user_errors():
        project_dir = _project(settings, project)
        profile_name, chosen = _profile(settings, profile)
        client = _client(settings, model)
        runtime = _runtime(project_dir, settings, client)
        stage_poi(project_dir, settings)
        stage_analysis(project_dir, settings, runtime, profile_name, _only(only))
        outcome = stage_selection(project_dir, settings, runtime, profile_name, chosen)
        typer.echo(format_plan(outcome.plan) or "Aucun clip retenu.")
        _finish(project_dir, client)


@agents_app.command("status")
def agents_status(project: ProjectArg) -> None:
    """Diagnostic : étapes, appels, erreurs et fichiers intermédiaires, sans rien relancer."""
    settings, _ = environment()
    with user_errors():
        folder = agents_dir(resolve_project_dir(settings.hardware.paths.projects_dir, project))
        if not (folder / RUN).is_file():
            raise ProjectError("aucune analyse multi-agents pour ce projet (`clipper agents run`)")
        run = read_json(folder / RUN)
        for name, stage in run["stages"].items():
            calls = sum(a.get("calls", 0) for a in stage.get("llm", {}).values())
            hits = sum(a.get("cache_hits", 0) for a in stage.get("llm", {}).values())
            typer.echo(f"{name:<10} {stage['status']:<7} {stage['seconds']:>7.1f} s  appels {calls}, cache {hits}  "
                       f"{json.dumps(stage['details'], ensure_ascii=False)[:200]}"
                       + (f"\n           erreur : {stage['error']}" if stage.get("error") else ""))
        for item in run.get("ollama_loaded", []):
            typer.echo(f"modèle chargé : {item['model']} {item['size_gib']} Gio dont {item['vram_gib']} en VRAM")
        typer.echo(f"Coût cloud : {run.get('cloud_cost_usd', 0.0):.2f} $")
        typer.echo("Fichiers : " + ", ".join(sorted(p.name for p in folder.iterdir() if p.is_file())))


@agents_app.command("adopt")
def agents_adopt(project: ProjectArg,
                 force: Annotated[bool, typer.Option("--force", help="Remplacer un plan qui a des clips approuvés")]
                 = False) -> None:
    """Reprend agents/clip_plan.json comme clip-plan/clip_plan.json (l'ancien plan reste dans l'historique)."""
    settings, _ = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        proposal = load_plan(agents_dir(project_dir) / PLAN)
        plan_dir = project_dir / "clip-plan"
        current_path = plan_dir / "clip_plan.json"
        if current_path.is_file():
            current = load_plan(current_path)
            approved = sum(c.status == "approved" for c in current.clips)
            if approved and not force:
                raise ProjectError(f"le plan actuel a {approved} clip(s) approuvé(s) : --force pour le remplacer "
                                   "(il reste dans clip-plan/history/)")
            save_plan(plan_dir, current)
        plan_dir.mkdir(exist_ok=True)
        save_plan(plan_dir, proposal)
        validated, issues, _ = validate_project_plan(project_dir, settings)
        typer.echo(format_plan(validated))
        if issues:
            typer.echo(format_issues(issues))


@agents_app.command("bench")
def agents_bench(project: ProjectArg,
                 reference: Annotated[Path | None, typer.Option(help="Annotations de référence (défaut : "
                                                                     "benchmark/references/<projet>.json)")] = None
                 ) -> None:
    """Mesure la détection, la sélection, le Critic et le coût d'une analyse terminée face à des références."""
    settings, _ = environment()
    with user_errors():
        project_dir = resolve_project_dir(settings.hardware.paths.projects_dir, project)
        path = reference or REPO_ROOT / "benchmark" / "references" / f"{project_dir.name}.json"
        if not path.is_file():
            raise ProjectError(f"références introuvables : {path}")
        if not (agents_dir(project_dir) / PLAN).is_file():
            raise ProjectError("analyse multi-agents incomplète : lancer `clipper agents run` d'abord")
        result = benchmark(project_dir, Reference.model_validate(read_json(path)))
        (agents_dir(project_dir) / "benchmark.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n",
                                                                encoding="utf-8")
        typer.echo(format_benchmark(result))


@agents_app.command("models")
def agents_models() -> None:
    """Modèles Ollama installés et chargés, et modèle configuré."""
    settings, _ = environment()
    with user_errors():
        llm = agents_config(settings).llm
        client = OllamaClient(llm)
        installed = client.installed_models()
        typer.echo(f"Configuré : {llm.model} ({'installé' if llm.model in installed else 'ABSENT'})")
        typer.echo(f"Installés : {', '.join(installed) or 'aucun'}")
        for m in client.loaded_models():
            typer.echo(f"Chargé : {m['name']} {m['size'] / 2**30:.2f} Gio dont {m['size_vram'] / 2**30:.2f} en VRAM")


def register(app: typer.Typer) -> None:
    app.add_typer(agents_app, name="agents")
