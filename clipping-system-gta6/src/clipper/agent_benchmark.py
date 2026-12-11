from collections.abc import Sequence
from pathlib import Path
from typing import Literal

from pydantic import BaseModel, ConfigDict

from clipper.agent_contracts import CandidateMap, CandidateSet
from clipper.jsonio import read_json
from clipper.plan import ClipPlan

COVER_SHARE = 0.5
STAGE_AGENTS = {"analysis": ("humor", "business", "story"), "selection": ("strategy", "critic")}
Span = tuple[float, float]


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ReferenceMoment(_Frozen):
    id: str
    start: float
    end: float
    tier: Literal["selected", "candidate"]
    title: str


class Reference(_Frozen):
    project: str
    stream_type: str
    label_origin: str
    limits: str
    moments: tuple[ReferenceMoment, ...]


def _inter(a: Span, b: Span) -> float:
    return max(0.0, min(a[1], b[1]) - max(a[0], b[0]))


def covers(span: Span, ref: Span) -> bool:
    return _inter(span, ref) >= COVER_SHARE * (ref[1] - ref[0])


def matches(clip: Span, ref: Span) -> bool:
    return _inter(clip, ref) >= COVER_SHARE * min(clip[1] - clip[0], ref[1] - ref[0])


def _ratio(part: int, whole: int) -> float | None:
    return round(part / whole, 3) if whole else None


def coverage(spans: Sequence[Span], refs: Sequence[Span]) -> dict:
    return {"spans": len(spans), "recall": _ratio(sum(any(covers(s, r) for s in spans) for r in refs), len(refs)),
            "precision": _ratio(sum(any(_inter(s, r) > 0 for r in refs) for s in spans), len(spans))}


def selection(clips: Sequence[Span], refs: Sequence[Span], selected: Sequence[Span]) -> dict:
    pairs = [(c, max(refs, key=lambda r: _inter(c, r))) for c in clips if any(matches(c, r) for r in refs)]
    starts = [abs(c[0] - r[0]) for c, r in pairs]
    ends = [abs(c[1] - r[1]) for c, r in pairs]
    ious = [_inter(c, r) / (max(c[1], r[1]) - min(c[0], r[0])) for c, r in pairs]
    return {"clips": len(clips), "precision_any": _ratio(len(pairs), len(clips)),
            "precision_selected": _ratio(sum(any(matches(c, r) for r in selected) for c in clips), len(clips)),
            "recall_selected": _ratio(sum(any(matches(c, r) for c in clips) for r in selected), len(selected)),
            "boundary_start_error_s": round(sum(starts) / len(starts), 2) if starts else None,
            "boundary_end_error_s": round(sum(ends) / len(ends), 2) if ends else None,
            "boundary_iou": round(sum(ious) / len(ious), 3) if ious else None}


def _llm_totals(run: dict) -> dict:
    totals = {"calls": 0, "cache_hits": 0, "retries": 0, "failures": 0, "prompt_tokens": 0, "output_tokens": 0,
              "llm_seconds": 0.0, "reused_calls": 0, "reused_prompt_tokens": 0, "reused_output_tokens": 0,
              "reused_llm_seconds": 0.0, "reused_unmeasured": 0}
    for name, stage in run.get("stages", {}).items():
        for agent_name, agent in stage.get("llm", {}).items():
            if agent_name not in STAGE_AGENTS.get(name, ()):
                continue
            for key in totals:
                totals[key] += agent.get(key, 0)
    return {key: round(value, 1) if isinstance(value, float) else value for key, value in totals.items()}


def benchmark(project_dir: Path, reference: Reference) -> dict:
    folder = project_dir / "agents"
    candidates = CandidateSet.model_validate(read_json(folder / "candidates.json"))
    candidate_map = CandidateMap.model_validate(read_json(folder / "candidate_map.json"))
    plan = ClipPlan.model_validate(read_json(folder / "clip_plan.json"))
    run = read_json(folder / "run.json")
    signals = read_json(project_dir / "signals" / "signals.json")
    refs = [(m.start, m.end) for m in reference.moments]
    selected = [(m.start, m.end) for m in reference.moments if m.tier == "selected"]
    clips = [(c.snapped.start, c.snapped.end) for c in plan.clips if c.snapped]
    selection_stage = run["stages"].get("selection", {}).get("details", {})
    reviewed = selection_stage.get("critic_reviewed", 0)
    return {
        "project": reference.project, "stream_type": reference.stream_type, "label_origin": reference.label_origin,
        "references": {"moments": len(refs), "selected": len(selected)},
        "baseline_hot_zones": coverage([(z["start"], z["end"]) for z in signals["hot_zones"]], refs),
        "poi_focus": coverage([(c.focus_start, c.focus_end) for c in candidates.candidates], refs),
        "candidate_windows": coverage([(c.start, c.end) for c in candidates.candidates], refs),
        "shortlist": coverage([(e.start, e.end) for e in candidate_map.entries if e.shortlisted], refs),
        "selection": selection(clips, refs, selected),
        "critic": {"reviewed": reviewed, "approval_rate": _ratio(selection_stage.get("critic_approved", 0), reviewed),
                   "revision_rate": _ratio(selection_stage.get("critic_revised", 0), reviewed)},
        "cost": {"seconds": round(sum(s.get("seconds", 0) for s in run["stages"].values()), 1), **_llm_totals(run),
                 "ollama_loaded": run.get("ollama_loaded", []), "python_peak_mib": run.get("python_peak_mib"),
                 "cloud_cost_usd": run.get("cloud_cost_usd", 0.0)},
    }


def format_benchmark(result: dict) -> str:
    def pct(value: float | None) -> str:
        return f"{value:.0%}" if value is not None else "-"
    lines = [f"{result['project']} ({result['stream_type']})",
             f"références : {result['references']['moments']} moments dont {result['references']['selected']} "
             f"retenus ; origine : {result['label_origin']}"]
    for key, label in (("baseline_hot_zones", "zones chaudes (système actuel)"), ("poi_focus", "POI"),
                       ("candidate_windows", "fenêtres analysées"), ("shortlist", "présélection")):
        item = result[key]
        lines.append(f"  {label:<32} {item['spans']:>3} zones  rappel {pct(item['recall']):>5}  "
                     f"précision {pct(item['precision']):>5}")
    s, c, k = result["selection"], result["critic"], result["cost"]
    lines += [f"  sélection finale : {s['clips']} clips, précision {pct(s['precision_any'])} (tous moments), "
              f"{pct(s['precision_selected'])} (retenus), rappel des retenus {pct(s['recall_selected'])}",
              f"  bornes : écart début {s['boundary_start_error_s']} s, fin {s['boundary_end_error_s']} s, "
              f"IoU {s['boundary_iou']}",
              f"  Clip Critic : {c['reviewed']} examinés, approbation {pct(c['approval_rate'])}, "
              f"révision {pct(c['revision_rate'])}",
              f"  coût de cette exécution : {k['seconds']:.0f} s, {k['calls']} appels LLM ({k['cache_hits']} repris du "
              f"cache, {k['retries']} nouvelles tentatives, {k['failures']} échecs), jetons {k['prompt_tokens']} / "
              f"{k['output_tokens']}, cloud {k['cloud_cost_usd']:.2f} $"]
    if k["cache_hits"]:
        lines.append(f"  réponses reprises du cache : {k['reused_calls']} appels d'origine mesurés "
                     f"({k['reused_llm_seconds']:.0f} s LLM, jetons {k['reused_prompt_tokens']} / "
                     f"{k['reused_output_tokens']}), {k['reused_unmeasured']} sans mesure (exécution interrompue)")
    return "\n".join(lines)
