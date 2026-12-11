import ctypes
import sys
import time
from collections.abc import Collection, Sequence
from pathlib import Path
from typing import NamedTuple

from clipper.agent_contracts import (
    BusinessAssessment,
    CandidateMap,
    CandidateSet,
    ClipReview,
    HumorCandidate,
    HumorEvent,
    Selection,
    StoryAssessment,
)
from clipper.agent_runtime import AgentFailure, AgentRuntime, RunMetrics
from clipper.candidate_fusion import FusionError, fuse, reference_problems
from clipper.clip_critic import critique
from clipper.clip_strategy import choose, strategy_task
from clipper.clip_verifier import UNVERIFIED, verify
from clipper.config import AgentsConfig, LlmConfig, Settings
from clipper.editorial import EditorialProfile
from clipper.humor import humor_event, humor_task
from clipper.jsonio import read_json, write_json_atomic
from clipper.plan import ClipPlan
from clipper.poi import build_candidates
from clipper.project import Project, ProjectError, load_project, now_iso
from clipper.value_agents import business_assessment, business_task, story_assessment, story_task

AGENTS_DIR = "agents"
CANDIDATES, MAP, SELECTIONS, REVIEWS, PLAN, RUN = ("candidates.json", "candidate_map.json", "selections.json",
                                                   "reviews.json", "clip_plan.json", "run.json")
TASK_BUILDERS = {"humor": humor_task, "business": business_task, "story": story_task}


class AnalysisOutcome(NamedTuple):
    events: list[HumorEvent]
    business: list[BusinessAssessment]
    story: list[StoryAssessment]
    failures: dict[str, list[str]]


class SelectionOutcome(NamedTuple):
    selections: list[Selection]
    rejections: dict[str, str]
    reviews: list[ClipReview]
    dropped: dict[str, str]
    plan: ClipPlan
    kept: dict[str, str]
    excluded: dict[str, list[str]]
    warnings: list[str]


class ProjectInputs(NamedTuple):
    project: Project
    document: dict
    segments: list[dict]
    words: list[dict]
    gaps: list[tuple[float, float]]
    source: str


def agents_config(settings: Settings) -> AgentsConfig:
    if settings.pipeline.agents is None:
        raise ProjectError("section « agents » absente de config/pipeline.yaml")
    return settings.pipeline.agents


def agents_dir(project_dir: Path) -> Path:
    return project_dir / AGENTS_DIR


def load_inputs(project_dir: Path) -> ProjectInputs:
    project = load_project(project_dir)
    if "transcribed" not in project.stages:
        raise ProjectError("transcription absente : lancer d'abord `clipper transcribe`")
    signals = project_dir / "signals" / "signals.json"
    if not signals.is_file():
        raise ProjectError("signaux absents : lancer d'abord `clipper signals`")
    transcript = project_dir / "transcript"
    media = Path(project.media.path)
    source = media.relative_to(project_dir).as_posix() if media.is_relative_to(project_dir) else str(media)
    return ProjectInputs(project, read_json(signals), read_json(transcript / "segments.json"),
                         read_json(transcript / "words.json"),
                         [(g["start"], g["end"]) for g in read_json(transcript / "gaps.json")], source)


def record_stage(project_dir: Path, stage: str, status: str, seconds: float, details: dict,
                 metrics: RunMetrics | None = None, error: str | None = None) -> None:
    path = agents_dir(project_dir) / RUN
    run = read_json(path) if path.is_file() else {"stages": {}, "cloud_cost_usd": 0.0}
    run["stages"][stage] = {"status": status, "finished_at": now_iso(), "seconds": round(seconds, 1),
                            "details": details, "llm": metrics.as_dict() if metrics else {}, "error": error}
    path.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(path, run)


def peak_memory_mib() -> float | None:
    if sys.platform != "win32":
        import resource
        return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024, 1)

    class Counters(ctypes.Structure):
        _fields_ = [("cb", ctypes.c_ulong), ("PageFaultCount", ctypes.c_ulong), ("PeakWorkingSetSize", ctypes.c_size_t),
                    *[(name, ctypes.c_size_t) for name in ("WorkingSetSize", "QuotaPeakPagedPoolUsage",
                                                           "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                                                           "QuotaNonPagedPoolUsage", "PagefileUsage",
                                                           "PeakPagefileUsage")]]
    counters = Counters()
    counters.cb = ctypes.sizeof(Counters)
    kernel32, psapi = ctypes.WinDLL("kernel32"), ctypes.WinDLL("psapi")
    kernel32.GetCurrentProcess.restype = ctypes.c_void_p
    psapi.GetProcessMemoryInfo.argtypes = [ctypes.c_void_p, ctypes.POINTER(Counters), ctypes.c_ulong]
    if not psapi.GetProcessMemoryInfo(kernel32.GetCurrentProcess(), ctypes.byref(counters), counters.cb):
        return None
    return round(counters.PeakWorkingSetSize / 2**20, 1)


def record_memory(project_dir: Path, loaded: list[dict]) -> None:
    path = agents_dir(project_dir) / RUN
    run = read_json(path) if path.is_file() else {"stages": {}, "cloud_cost_usd": 0.0}
    run["ollama_loaded"] = [{"model": m.get("name"), "size_gib": round(m.get("size", 0) / 2**30, 2),
                             "vram_gib": round(m.get("size_vram", 0) / 2**30, 2)} for m in loaded]
    run["python_peak_mib"] = peak_memory_mib()
    write_json_atomic(path, run)


def stage_poi(project_dir: Path, settings: Settings) -> CandidateSet:
    started, inputs = time.perf_counter(), load_inputs(project_dir)
    candidate_set = build_candidates(inputs.document, inputs.segments, agents_config(settings))
    agents_dir(project_dir).mkdir(exist_ok=True)
    write_json_atomic(agents_dir(project_dir) / CANDIDATES, candidate_set.model_dump(mode="json"))
    planned = sum(len(c.agents) for c in candidate_set.candidates)
    record_stage(project_dir, "poi", "ok", time.perf_counter() - started,
                 {"pois": len(candidate_set.pois), "candidates": len(candidate_set.candidates),
                  "skipped": len(candidate_set.skipped), "truncated": sum(c.context_truncated
                                                                          for c in candidate_set.candidates),
                  "planned_agent_calls": planned})
    return candidate_set


def load_candidates(project_dir: Path) -> CandidateSet:
    path = agents_dir(project_dir) / CANDIDATES
    if not path.is_file():
        raise ProjectError("candidats absents : lancer `clipper agents poi`")
    return CandidateSet.model_validate(read_json(path))


def analyse_candidates(candidates: Sequence[HumorCandidate], duration: float, runtime: AgentRuntime,
                       llm: LlmConfig, only: Collection[str] | None = None) -> AnalysisOutcome:
    jobs = [(candidate, agent) for candidate in candidates for agent in candidate.agents
            if only is None or agent in only]
    results = runtime.ask_many([TASK_BUILDERS[agent](candidate, duration, llm.max_output_tokens[agent])
                                for candidate, agent in jobs])
    outcome = AnalysisOutcome([], [], [], {})
    for (candidate, agent), result in zip(jobs, results):
        if isinstance(result, AgentFailure):
            outcome.failures.setdefault(candidate.candidate_id, []).append(
                f"{agent} : sortie invalide après nouvelle tentative ({'; '.join(result.errors)[:300]})")
        elif agent == "humor":
            outcome.events.append(humor_event(result, candidate, len(outcome.events) + 1))
        elif agent == "business":
            outcome.business.append(business_assessment(result, candidate, len(outcome.business) + 1))
        else:
            outcome.story.append(story_assessment(result, candidate, len(outcome.story) + 1))
    return outcome


def stage_analysis(project_dir: Path, settings: Settings, runtime: AgentRuntime, profile: str,
                   only: Collection[str] | None = None) -> CandidateMap:
    started, config = time.perf_counter(), agents_config(settings)
    candidate_set = load_candidates(project_dir)
    runtime.metrics = RunMetrics()
    try:
        outcome = analyse_candidates(candidate_set.candidates, candidate_set.duration_s, runtime, config.llm, only)
        candidate_map = fuse(load_project(project_dir).name, candidate_set, outcome.events, outcome.business,
                             outcome.story, outcome.failures, runtime.client.model, profile, config.shortlist)
        problems = reference_problems(candidate_map)
        if problems:
            raise FusionError(problems)
    except Exception as exc:
        record_stage(project_dir, "analysis", "failed", time.perf_counter() - started, {}, runtime.metrics, str(exc))
        raise
    write_json_atomic(agents_dir(project_dir) / MAP, candidate_map.model_dump(mode="json"))
    record_stage(project_dir, "analysis", "ok", time.perf_counter() - started,
                 {"humor_events": len(outcome.events), "business": len(outcome.business), "story": len(outcome.story),
                  "failures": sum(len(v) for v in outcome.failures.values()),
                  "shortlisted": sum(e.shortlisted for e in candidate_map.entries)}, runtime.metrics)
    return candidate_map


def load_map(project_dir: Path) -> CandidateMap:
    path = agents_dir(project_dir) / MAP
    if not path.is_file():
        raise ProjectError("carte des candidats absente : lancer `clipper agents analyze`")
    candidate_map = CandidateMap.model_validate(read_json(path))
    problems = reference_problems(candidate_map)
    if problems:
        raise FusionError(problems)
    return candidate_map


def _select(project_dir: Path, settings: Settings, runtime: AgentRuntime, profile: EditorialProfile
            ) -> SelectionOutcome:
    config, inputs = agents_config(settings), load_inputs(project_dir)
    candidate_map, candidates = load_map(project_dir), {c.candidate_id: c for c in load_candidates(project_dir).candidates}
    missing = [e.candidate_id for e in candidate_map.entries if e.candidate_id not in candidates]
    if missing:
        raise FusionError([f"la carte cite des candidats absents de {CANDIDATES} : {', '.join(missing)} "
                           "(relancer `clipper agents analyze`)"])
    shortlist = [e for e in candidate_map.entries if e.shortlisted]
    tasks = [strategy_task(e, candidates[e.candidate_id], candidate_map, config.strategy, profile,
                           config.llm.max_output_tokens["strategy"]) for e in shortlist]
    results = runtime.ask_many(tasks)
    judged = [(e, r) for e, r in zip(shortlist, results) if not isinstance(r, AgentFailure)]
    choice = choose(judged, config.strategy, profile)
    rejections = {**choice.rejections, **{e.candidate_id: "Clip Strategist : sortie invalide après nouvelle tentative"
                                          for e, r in zip(shortlist, results) if isinstance(r, AgentFailure)}}
    review = critique(choice.selections, candidates, runtime, config.strategy, profile, config.critic_max_revisions,
                      config.llm.max_output_tokens["critic"])
    checked = verify(review.approved, inputs.source, inputs.words, inputs.gaps, inputs.project.media.duration_s,
                     settings.pipeline.plan, config.strategy, profile)
    return SelectionOutcome(choice.selections, rejections, review.reviews, review.dropped, checked.plan, checked.kept,
                            checked.excluded, checked.warnings)


def stage_selection(project_dir: Path, settings: Settings, runtime: AgentRuntime, profile_name: str,
                    profile: EditorialProfile) -> SelectionOutcome:
    started = time.perf_counter()
    runtime.metrics = RunMetrics()
    try:
        outcome = _select(project_dir, settings, runtime, profile)
    except Exception as exc:
        record_stage(project_dir, "selection", "failed", time.perf_counter() - started, {}, runtime.metrics, str(exc))
        raise
    folder = agents_dir(project_dir)
    write_json_atomic(folder / SELECTIONS, {"profile": profile_name,
                                            "selections": [s.model_dump(mode="json") for s in outcome.selections],
                                            "rejections": outcome.rejections, "kept": outcome.kept,
                                            "excluded_by_validation": outcome.excluded,
                                            "plan_warnings": outcome.warnings})
    write_json_atomic(folder / REVIEWS, {"reviews": [r.model_dump(mode="json") for r in outcome.reviews],
                                         "dropped": outcome.dropped})
    write_json_atomic(folder / PLAN, outcome.plan.model_dump(mode="json"))
    reviewed = {r.selection_id for r in outcome.reviews}
    revised = {r.selection_id for r in outcome.reviews if r.decision == "REVISE"}
    approved = {r.selection_id for r in outcome.reviews if r.decision == "APPROVE"}
    record_stage(project_dir, "selection", "ok", time.perf_counter() - started,
                 {"profile": profile_name, "selected": len(outcome.selections), "critic_reviewed": len(reviewed),
                  "critic_revised": len(revised), "critic_approved": len(approved),
                  "plan_clips": len(outcome.plan.clips), "excluded_by_validation": len(outcome.excluded),
                  "unverified": list(UNVERIFIED), "execution_constraints": list(profile.execution)}, runtime.metrics)
    return outcome
