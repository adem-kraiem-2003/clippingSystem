from pathlib import Path

from clipper.agent_benchmark import STAGE_AGENTS
from clipper.agent_contracts import CandidateMap
from clipper.jsonio import read_json
from clipper.transcribe import format_timestamp

REPORT_FILE = "report.md"


def _score(value: float | None) -> str:
    return f"{value:.2f}" if value is not None else "-"


def _span(start: float, end: float) -> str:
    return f"{format_timestamp(start)}-{format_timestamp(end)}"


def _run_lines(run: dict) -> list[str]:
    lines = ["## Exécution", "", "| Étape | Statut | Durée | Appels LLM | Cache | Nouvelles tentatives | Échecs | Jetons "
             "(entrée / sortie) |", "|---|---|---|---|---|---|---|---|"]
    for name, stage in run.get("stages", {}).items():
        llm = {agent: values for agent, values in stage.get("llm", {}).items() if agent in STAGE_AGENTS.get(name, ())}
        total = {key: sum(agent.get(key, 0) for agent in llm.values())
                 for key in ("calls", "cache_hits", "retries", "failures", "prompt_tokens", "output_tokens",
                             "reused_llm_seconds", "reused_unmeasured")}
        reused = (f"{total['cache_hits']} ({total['reused_llm_seconds']:.0f} s d'origine"
                  + (f", {total['reused_unmeasured']} sans mesure" if total["reused_unmeasured"] else "") + ")"
                  if total["cache_hits"] else "0")
        lines.append(f"| {name} | {stage['status']} | {stage['seconds']:.0f} s | {total['calls']} | {reused} | "
                     f"{total['retries']} | {total['failures']} | {total['prompt_tokens']} / "
                     f"{total['output_tokens']} |")
    return [*lines, "", f"Coût cloud : {run.get('cloud_cost_usd', 0.0):.2f} $ (Ollama local seulement)."]


def _map_lines(candidate_map: CandidateMap) -> list[str]:
    lines = ["## Carte des candidats", "", f"Modèle : {candidate_map.model}. Profil : {candidate_map.profile}. Scores "
             "bruts, jamais combinés en un score unique.", "",
             "| Candidat | Fenêtre | Catégories | Chaleur | Audience | Audio | Humour | Business | Histoire | Retenu |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    for entry in candidate_map.entries:
        s = entry.scores
        lines.append(f"| {entry.candidate_id} | {_span(entry.start, entry.end)} | {', '.join(entry.categories)} | "
                     f"{_score(s.hot_zone_score)} | {_score(s.audience_score)} | {_score(s.audio_score)} | "
                     f"{_score(s.humor_score)} | {_score(s.business_value_score)} | {_score(s.story_score)} | "
                     f"{'oui' if entry.shortlisted else 'non'} : {entry.shortlist_reason} |")
    errors = [f"- {e.candidate_id} : {message}" for e in candidate_map.entries for message in e.agent_errors]
    return [*lines, *(["", "Échecs d'agents (sorties écartées, jamais injectées dans le pipeline) :", *errors]
                      if errors else [])]


def _selection_lines(folder: Path) -> list[str]:
    selections = read_json(folder / "selections.json") if (folder / "selections.json").is_file() else None
    if selections is None:
        return []
    reviews = read_json(folder / "reviews.json")
    run = read_json(folder / "run.json").get("stages", {}).get("selection", {}).get("details", {})
    lines = ["## Sélection", "", f"Profil : {selections['profile']}.", "",
             "| Sélection | Candidat | Bornes | Catégorie | clip_score | Accroche |", "|---|---|---|---|---|---|"]
    for s in selections["selections"]:
        lines.append(f"| {s['selection_id']} | {s['candidate_id']} | {_span(s['start'], s['end'])} | {s['category']} | "
                     f"{s['clip_score']:.2f} | {s['hook']} |")
    lines += ["", "Candidats écartés par le Clip Strategist :", *[f"- {c} : {why}" for c, why in
                                                                  sorted(selections["rejections"].items())]]
    lines += ["", "## Clip Critic", "", *[f"- {r['selection_id']} examen {r['round']} : {r['decision']}"
                                          + (f" ({'; '.join(p['kind'] + ' : ' + p['detail'] for p in r['problems'])})"
                                             if r["problems"] else "")
                                          + (f" → {', '.join(r['applied'])}" if r["applied"] else "")
                                          for r in reviews["reviews"]]]
    lines += [*[f"- {sid} écarté : {why}" for sid, why in sorted(reviews["dropped"].items())]]
    lines += ["", "## Validation Python (contraintes bloquantes)", "",
              *[f"- {sid} exclu : {'; '.join(why)}" for sid, why in sorted(selections["excluded_by_validation"].items())],
              *[f"- {clip} ← {sid}" for clip, sid in selections["kept"].items()],
              *[f"- attention {warning}" for warning in selections["plan_warnings"]]]
    lines += ["", "## Contrôles non vérifiés par le système", "", *[f"- {item}" for item in run.get("unverified", [])],
              "", "## Contraintes de montage (profil)", "", *[f"- {item}" for item in run.get("execution_constraints", [])]]
    return lines


def write_agents_report(folder: Path) -> Path:
    sections = [["# Sélection multi-agents", ""]]
    if (folder / "run.json").is_file():
        sections.append(_run_lines(read_json(folder / "run.json")))
    if (folder / "candidate_map.json").is_file():
        sections.append(_map_lines(CandidateMap.model_validate(read_json(folder / "candidate_map.json"))))
    sections.append(_selection_lines(folder))
    if (folder / "clip_plan.json").is_file():
        plan = read_json(folder / "clip_plan.json")
        sections.append(["## Plan proposé (agents/clip_plan.json)", "", *[
            f"- {c['id']} {_span(c['start'], c['end'])} q{c['estimated_quality']} : {c['title']}" for c in plan["clips"]],
            "", "Ce plan n'écrase pas clip-plan/clip_plan.json : `clipper agents adopt <projet>` le reprend."])
    path = folder / REPORT_FILE
    path.write_text("\n\n".join("\n".join(section) for section in sections if section) + "\n", encoding="utf-8")
    return path
