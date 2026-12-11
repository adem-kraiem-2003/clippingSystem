import hashlib
import json
from collections.abc import Callable, Sequence
from datetime import datetime
from pathlib import Path
from typing import Literal, NamedTuple

from pydantic import BaseModel, ConfigDict, Field, ValidationError

from clipper.config import PlanConfig, Settings
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import Project, ProjectError, load_project, save_project, with_stage, without_stages
from clipper.signals import evidence_for
from clipper.transcribe import format_timestamp

PLAN_FILE = "clip_plan.json"
SHORTS_MAX_S = 180.0
PREVIEW_WORDS = 10
HISTORY_HASH_CHARS = 12
STATUS_LABELS = {"proposed": "proposé", "approved": "approuvé", "rejected": "rejeté"}

Gap = tuple[float, float]
SnapMethod = Literal["gap", "margin", "requested"]


class PlanError(Exception):
    pass


class _Frozen(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class SnappedBounds(_Frozen):
    start: float
    end: float
    first_word: str
    last_word: str
    start_method: SnapMethod
    end_method: SnapMethod
    first_words: str
    last_words: str


class Clip(_Frozen):
    id: str = Field(pattern=r"^clip_\d{3}$")
    status: Literal["proposed", "approved", "rejected"] = "proposed"
    start: float = Field(ge=0)
    end: float = Field(gt=0)
    duration: float | None = None
    hook: str = Field(min_length=1)
    topic: str = Field(min_length=1)
    reason: str = Field(min_length=1)
    context_needed: str
    estimated_quality: int = Field(ge=1, le=10)
    title: str = Field(min_length=1)
    caption: str
    text_overlay: str
    snapped: SnappedBounds | None = None
    evidence: dict[str, float | None] | None = None


class ClipPlan(_Frozen):
    schema_version: Literal[1] = 1
    source: str
    clips: tuple[Clip, ...]


class Issue(NamedTuple):
    level: Literal["error", "warning"]
    clip_id: str | None
    message: str


def snap_start(first: dict, previous: dict | None, gaps: Sequence[Gap], config: PlanConfig
                ) -> tuple[float, Literal["gap", "margin"]]:
    candidates = [g for g in gaps
                  if first["start"] - config.snap_window_s <= g[1] < first["end"] and g[0] < first["start"]
                  and (previous is None or g[1] > previous["end"])]
    if candidates:
        gap = min(candidates, key=lambda g: abs(g[1] - first["start"]))
        return max(gap[0], gap[1] - config.pre_roll_s), "gap"
    floor = (previous["end"] + first["start"]) / 2 if previous else 0.0
    return min(max(first["start"] - config.fallback_margin_s, floor), first["start"]), "margin"


def snap_end(last: dict, following: dict | None, gaps: Sequence[Gap], config: PlanConfig
              ) -> tuple[float, Literal["gap", "margin"]]:
    candidates = [g for g in gaps
                  if last["start"] < g[0] <= last["end"] + config.snap_window_s and g[1] > last["end"]
                  and (following is None or g[0] < following["start"])]
    if candidates:
        gap = min(candidates, key=lambda g: abs(g[0] - last["end"]))
        return min(gap[1], gap[0] + config.post_roll_s), "gap"
    ceiling = (last["end"] + following["start"]) / 2 if following else float("inf")
    return max(min(last["end"] + config.fallback_margin_s, ceiling), last["end"]), "margin"


def snap_clip(start: float, end: float, words: Sequence[dict], gaps: Sequence[Gap], media_duration: float,
              config: PlanConfig) -> tuple[SnappedBounds | None, list[str]]:
    inside = [i for i, word in enumerate(words) if word["end"] > start and word["start"] < end]
    if not inside and config.min_words == 0:
        # Profil sans minimum de mots (GTA : moment de jeu muet) : bornes demandées, sans mot d'ancrage.
        return SnappedBounds(start=round(max(start, 0.0), 3), end=round(min(end, media_duration), 3), first_word="",
                             last_word="", start_method="requested", end_method="requested", first_words="",
                             last_words=""), []
    if len(inside) < config.min_words:
        return None, [f"seulement {len(inside)} mots entre {format_timestamp(start)} et "
                      f"{format_timestamp(end)} (minimum {config.min_words})"]
    first_index, last_index = inside[0], inside[-1]
    previous = words[first_index - 1] if first_index > 0 else None
    following = words[last_index + 1] if last_index + 1 < len(words) else None
    cut_in, in_method = snap_start(words[first_index], previous, gaps, config)
    if start < words[first_index]["start"] - config.snap_window_s:
        cut_in, in_method = start, "requested"
    cut_out, out_method = snap_end(words[last_index], following, gaps, config)
    if end > words[last_index]["end"] + config.snap_window_s:
        cut_out, out_method = end, "requested"
    texts = [words[i]["word"] for i in inside]
    return SnappedBounds(start=round(max(cut_in, 0.0), 3), end=round(min(cut_out, media_duration), 3),
                         first_word=words[first_index]["id"], last_word=words[last_index]["id"],
                         start_method=in_method, end_method=out_method,
                         first_words=" ".join(texts[:PREVIEW_WORDS]),
                         last_words=" ".join(texts[-PREVIEW_WORDS:])), []


def _bounds_errors(clip: Clip, media_duration: float) -> list[str]:
    if clip.end <= clip.start:
        return [f"fin ({clip.end:.1f} s) avant le début ({clip.start:.1f} s)"]
    if clip.end > media_duration:
        return [f"fin ({clip.end:.1f} s) au-delà de la durée de la vidéo ({media_duration:.1f} s)"]
    return []


def _duration_issues(clip_id: str, duration: float, config: PlanConfig) -> list[Issue]:
    target = f"cible {config.target_min_s:.0f} à {config.target_max_s:.0f} s"
    if duration > SHORTS_MAX_S:
        return [Issue("error", clip_id, f"{duration:.1f} s : au-delà de 3 min, ce n'est plus un Short")]
    if duration < config.target_min_s:
        return [Issue("warning", clip_id, f"clip court ({duration:.1f} s, {target})")]
    if duration > config.target_max_s:
        return [Issue("warning", clip_id, f"clip long ({duration:.1f} s, {target})")]
    return []


def _overlap_issues(clips: Sequence[Clip]) -> list[Issue]:
    ordered = sorted((c for c in clips if c.snapped), key=lambda c: c.snapped.start)
    return [Issue("warning", later.id, f"chevauche {earlier.id}")
            for earlier, later in zip(ordered, ordered[1:]) if later.snapped.start < earlier.snapped.end]


def _validate_clip(clip: Clip, words: Sequence[dict], gaps: Sequence[Gap], media_duration: float,
                   config: PlanConfig) -> tuple[Clip, list[Issue]]:
    errors = _bounds_errors(clip, media_duration)
    snapped = None
    if not errors:
        snapped, errors = snap_clip(clip.start, clip.end, words, gaps, media_duration, config)
    if errors:
        return clip.model_copy(update={"snapped": None, "duration": None}), [
            Issue("error", clip.id, message) for message in errors]
    duration = round(snapped.end - snapped.start, 3)
    return (clip.model_copy(update={"snapped": snapped, "duration": duration}),
            _duration_issues(clip.id, duration, config))


def validate_plan(plan: ClipPlan, words: Sequence[dict], gaps: Sequence[Gap], media_duration: float,
                  config: PlanConfig) -> tuple[ClipPlan, list[Issue]]:
    ids = [c.id for c in plan.clips]
    issues = [Issue("error", clip_id, f"identifiant en double : {clip_id}")
              for clip_id in sorted({i for i in ids if ids.count(i) > 1})]
    validated: list[Clip] = []
    for clip in plan.clips:
        if clip.status == "rejected":
            validated.append(clip)
            continue
        checked, clip_issues = _validate_clip(clip, words, gaps, media_duration, config)
        validated.append(checked)
        issues.extend(clip_issues)
    issues.extend(_overlap_issues([c for c in validated if c.status != "rejected"]))
    return plan.model_copy(update={"clips": tuple(validated)}), issues


def approve(plan: ClipPlan, clip_ids: set[str] | None) -> ClipPlan:
    known = {c.id for c in plan.clips}
    unknown = sorted((clip_ids or set()) - known)
    if unknown:
        raise PlanError(f"clips inconnus : {', '.join(unknown)}")
    clips = tuple(c.model_copy(update={"status": "approved"})
                  if (c.id in clip_ids if clip_ids is not None else c.status != "rejected") else c
                  for c in plan.clips)
    return plan.model_copy(update={"clips": clips})


def reject(plan: ClipPlan, clip_ids: set[str]) -> ClipPlan:
    unknown = sorted(clip_ids - {c.id for c in plan.clips})
    if unknown:
        raise PlanError(f"clips inconnus : {', '.join(unknown)}")
    clips = tuple(c.model_copy(update={"status": "rejected"}) if c.id in clip_ids else c for c in plan.clips)
    return plan.model_copy(update={"clips": clips})


def load_plan(path: Path) -> ClipPlan:
    if not path.is_file():
        raise PlanError(f"plan introuvable : {path}")
    try:
        return ClipPlan.model_validate_json(path.read_text(encoding="utf-8"))
    except ValidationError as exc:
        problems = "; ".join(f"{'.'.join(str(p) for p in err['loc'])} : {err['msg']}" for err in exc.errors())
        raise PlanError(f"plan invalide ({path.name}) : {problems}") from exc


def plan_hash(plan: ClipPlan) -> str:
    canonical = json.dumps(plan.model_dump(mode="json"), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def save_plan(plan_dir: Path, plan: ClipPlan) -> str:
    digest = plan_hash(plan)
    data = plan.model_dump(mode="json")
    write_json_atomic(plan_dir / PLAN_FILE, data)
    history = plan_dir / "history"
    history.mkdir(exist_ok=True)
    if not any(history.glob(f"clip_plan.*.{digest[:HISTORY_HASH_CHARS]}.json")):
        write_json_atomic(history / f"clip_plan.{datetime.now():%Y%m%d-%H%M%S}.{digest[:HISTORY_HASH_CHARS]}.json",
                          data)
    return digest


def _evidence_label(evidence: dict[str, float | None] | None) -> str:
    if not evidence:
        return ""
    replay = evidence.get("replay_max")
    return f"  chaleur {evidence['heat_max']:.2f}" + (f" revu {replay:.2f}" if replay is not None else "")


def _with_evidence(plan: ClipPlan, document: dict | None) -> ClipPlan:
    clips = tuple(c.model_copy(update={"evidence": evidence_for(document, c.snapped.start, c.snapped.end)
                                       if c.snapped else None}) for c in plan.clips)
    return plan.model_copy(update={"clips": clips})


def format_plan(plan: ClipPlan) -> str:
    lines = []
    for clip in plan.clips:
        bounds = clip.snapped or SnappedBounds(start=clip.start, end=clip.end, first_word="", last_word="",
                                               start_method="margin", end_method="margin",
                                               first_words="", last_words="")
        duration = f"{clip.duration:.1f} s" if clip.duration is not None else "?"
        lines.append(f"{clip.id}  {STATUS_LABELS[clip.status]:<9} {format_timestamp(bounds.start)}"
                     f"-{format_timestamp(bounds.end)}  {duration:>8}  q{clip.estimated_quality}"
                     f"{_evidence_label(clip.evidence)}  {clip.title}")
        if clip.snapped:
            lines.append(f"          début : « {bounds.first_words} »")
            lines.append(f"          fin   : « {bounds.last_words} »")
    return "\n".join(lines)


def format_issues(issues: Sequence[Issue]) -> str:
    labels = {"error": "ERREUR", "warning": "attention"}
    return "\n".join(f"{labels[i.level]} {i.clip_id or ''} : {i.message}" for i in issues)


def validate_project_plan(project_dir: Path, settings: Settings,
                          transform: Callable[[ClipPlan], ClipPlan] | None = None
                          ) -> tuple[ClipPlan, list[Issue], Project]:
    project = load_project(project_dir)
    if "transcribed" not in project.stages:
        raise ProjectError("transcription absente : lancer d'abord `clipper transcribe`")
    plan_dir = project_dir / "clip-plan"
    plan = load_plan(plan_dir / PLAN_FILE)
    plan = transform(plan) if transform else plan
    transcript_dir = project_dir / "transcript"
    words = read_json(transcript_dir / "words.json")
    gaps = [(g["start"], g["end"]) for g in read_json(transcript_dir / "gaps.json")]
    source = Path(project.media.path)
    label = source.relative_to(project_dir).as_posix() if source.is_relative_to(project_dir) else str(source)
    from clipper.plan_profiles import plan_config_for, profile_issues

    validated, issues = validate_plan(plan.model_copy(update={"source": label}), words, gaps,
                                      project.media.duration_s, plan_config_for(project, settings))
    issues = issues + profile_issues(project_dir, project, validated, settings)
    signals_path = project_dir / "signals" / "signals.json"
    validated = _with_evidence(validated, read_json(signals_path) if signals_path.is_file() else None)
    digest = save_plan(plan_dir, validated)
    if any(i.level == "error" for i in issues):
        project = without_stages(project, "plan_validated")
    else:
        approved = sum(c.status == "approved" for c in validated.clips)
        project = with_stage(project, "plan_validated", {
            "plan_hash": digest, "clips": len(validated.clips), "approved": approved,
            "warnings": len(issues)})
    save_project(project_dir, project)
    return validated, issues, project
