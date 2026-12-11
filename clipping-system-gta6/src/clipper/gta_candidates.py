"""Fusion GTA des candidats : moments de jeu, réactions du streamer, chat, prédictions, transcription, heatmap.

Lit les sorties des étapes précédentes (fichiers, pas d'import des agents), rapproche chaque moment de ce qui
l'entoure dans le temps, avec les preuves (`correlations`), et dit pourquoi un candidat est qualifié. Les scores de
détection restent séparés ; aucun `clip_score` ici (il vient des critères du GTA Strategist, `gta_plan.py`).
Un moment de jeu fort sans chat ni réaction verbale est qualifié : c'est une voie à part entière.
"""
import math
from collections.abc import Sequence
from pathlib import Path
from typing import Annotated, Literal

import numpy as np
from pydantic import BaseModel, ConfigDict, Field

from clipper.chat_features import FEATURES_FILE
from clipper.chat_ingest import load_messages
from clipper.chat_models import ChatFeatures, ChatMessage, ChatWindow
from clipper.gta_config import GtaConfig, SelectionConfig
from clipper.gta_moment_intelligence.contracts import GtaMoment, MomentSet
from clipper.gta_moment_intelligence.pipeline import MOMENTS_DIR, MOMENTS_FILE
from clipper.gta_predictions import CHECKS_FILE, PredictionChecks
from clipper.jsonio import read_json, write_json_atomic
from clipper.project import load_project, save_project, with_stage
from clipper.reaction_signals import CUES_FILE, ReactionCue, ReactionCues
from clipper.source_layout import LAYOUT_FILE

CANDIDATES_FILE = Path("gta") / "candidates.json"
SUMMARY_FILE = Path("gta") / "candidates.md"
DELAY_MIN_Z = 2.0
DELAY_SPAN_S = 1
REACTION_CONTEXT = (10.0, 5.0)
QUESTION_CONTEXT = (5.0, 15.0)
Score = Annotated[float, Field(ge=0, le=1)]


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class Correlation(_Strict):
    kind: Literal["reaction", "chat_peak", "prediction", "question", "transcript", "heatmap", "moment"]
    ref: str
    t: float
    delay_s: float | None
    evidence: Annotated[str, Field(max_length=300)]


class DetectionScores(_Strict):
    gameplay_interest_score: Score | None = None
    visual_potential_score: Score | None = None
    moment_confidence: Score | None = None
    streamer_reaction_score: Score | None = None
    collective_reaction_score: Score | None = None
    chat_relevance_score: Score | None = None
    heatmap_score: Score | None = None
    speech_words: int = Field(ge=0, default=0)


class CandidateNarrative(_Strict):
    setup_start: float = Field(ge=0)
    event_start: float = Field(ge=0)
    payoff_end: float = Field(ge=0)
    reaction_end: float | None = None
    audience_reaction_end: float | None = None


class CandidatePrediction(_Strict):
    message_id: str
    verdict: Literal["confirmed", "unconfirmed", "contradicted", "ambiguous"]
    moment_id: str | None


class GtaCandidate(_Strict):
    candidate_id: Annotated[str, Field(pattern=r"^gtc_\d{4}$")]
    start: float = Field(ge=0)
    end: float = Field(gt=0)
    anchor: Literal["moment", "reaction", "chat", "question"]
    moment_ids: tuple[str, ...]
    category: str | None
    narrative: CandidateNarrative
    scores: DetectionScores
    predictions: tuple[CandidatePrediction, ...]
    correlations: tuple[Correlation, ...]
    qualified: bool
    qualify_reasons: tuple[str, ...]
    needs_visual_review: bool


class ChatDelay(_Strict):
    seconds: float | None
    events: int = Field(ge=0)
    method: Literal["cross_correlation", "default"]
    strength: float | None
    note: str


class GtaCandidateSet(_Strict):
    schema_version: Literal[1] = 1
    duration_s: float = Field(gt=0)
    chat_delay: ChatDelay
    facecam: bool
    facecam_approved: bool
    candidates: tuple[GtaCandidate, ...]
    skipped: tuple[str, ...]


def _optional(path: Path, model):
    return model.model_validate(read_json(path)) if path.is_file() else None


def estimate_chat_delay(messages: Sequence[ChatMessage], events: Sequence[float], duration: float,
                        config: SelectionConfig) -> ChatDelay:
    """Retard naturel du chat (R3.3) : décalage qui maximise l'afflux d'auteurs après les réactions du streamer.
    Mesuré et rapporté ; jamais utilisé pour avancer un message."""
    default = ChatDelay(seconds=None, events=len(events), method="default", strength=None,
                        note=f"pas assez d'événements ou de chat : {config.default_chat_delay_s:.0f} s par défaut")
    if len(events) < config.chat_delay_min_events or not messages:
        return default
    seconds = int(math.ceil(duration)) + 1
    authors: list[set[str]] = [set() for _ in range(seconds)]
    for message in messages:
        authors[min(int(message.t), seconds - 1)].add(message.author)
    series = np.array([len(a) for a in authors], float)
    max_lag = int(config.chat_delay_max_s)
    scores = []
    for lag in range(max_lag + 1):
        values = [series[int(e) + lag:int(e) + lag + DELAY_SPAN_S].sum() for e in events if int(e) + lag < seconds]
        scores.append(float(np.mean(values)) if values else 0.0)
    scores_array = np.array(scores)
    spread = float(scores_array.std())
    best = int(np.argmax(scores_array))
    strength = (scores_array[best] - float(np.median(scores_array))) / spread if spread > 0 else 0.0
    if strength < DELAY_MIN_Z:
        return default.model_copy(update={"strength": round(strength, 2),
                                          "note": "pic d'afflux trop faible : retard par défaut"})
    return ChatDelay(seconds=float(best), events=len(events), method="cross_correlation", strength=round(strength, 2),
                     note=f"afflux maximal du chat {best} s après {len(events)} réactions")


def _collective(peak: ChatWindow, config: SelectionConfig) -> float:
    share = min(1.0, peak.unique_authors / (2 * config.chat_min_unique_authors))
    return round(0.5 * share + 0.5 * peak.convergence, 3)


def _chat_qualifies(peak: ChatWindow, assessment: dict | None, config: SelectionConfig) -> bool:
    if assessment is not None and (assessment["reaction_type"] == "none" or not assessment["collective"]):
        return False
    return peak.unique_authors >= config.chat_min_unique_authors and peak.convergence >= config.chat_min_convergence


def _cue_qualifies(cue: ReactionCue, assessment: dict | None, config: SelectionConfig) -> bool:
    if assessment is not None:
        return assessment["reaction_type"] != "none" and assessment["streamer_reaction_score"] >= config.reaction_min_score
    return cue.energy_z >= config.cue_min_energy_z and cue.loud_words >= config.cue_min_loud_words


class _Inputs:
    def __init__(self, project_dir: Path) -> None:
        signals = project_dir / "signals"
        moments = _optional(project_dir / MOMENTS_DIR / MOMENTS_FILE, MomentSet)
        self.moments: list[GtaMoment] = list(moments.moments) if moments else []
        self.features: ChatFeatures | None = _optional(signals / FEATURES_FILE, ChatFeatures)
        self.messages = {m.id: m for m in (load_messages(signals) or [])}
        chat_doc = project_dir / "agents" / "chat_assessments.json"
        self.chat_assessments = {a["window_id"]: a for a in read_json(chat_doc)["assessments"]} \
            if chat_doc.is_file() else {}
        cues = _optional(signals / CUES_FILE, ReactionCues)
        self.cues: list[ReactionCue] = list(cues.cues) if cues and cues.available else []
        reaction_doc = project_dir / "agents" / "reaction_assessments.json"
        self.reaction_assessments = {a["cue_id"]: a for a in read_json(reaction_doc)["assessments"]} \
            if reaction_doc.is_file() else {}
        checks = _optional(signals / CHECKS_FILE, PredictionChecks)
        self.predictions = list(checks.checks) if checks and checks.available else []
        transcript = project_dir / "transcript"
        self.words = read_json(transcript / "words.json") if (transcript / "words.json").is_file() else []
        self.segments = read_json(transcript / "segments.json") if (transcript / "segments.json").is_file() else []
        heat = signals / "signals.json"
        self.heat = read_json(heat) if heat.is_file() else None
        layout = project_dir / LAYOUT_FILE
        self.layout = read_json(layout) if layout.is_file() else None


def _heatmap(document: dict | None, start: float, end: float) -> tuple[float | None, float | None]:
    if not document:
        return None, None
    inside = [w for w in document["windows"] if w["end"] > start and w["start"] < end and w.get("replay") is not None]
    if not inside:
        return None, None
    best = max(inside, key=lambda w: w["replay"])
    return round(float(best["replay"]), 3), best["start"]


class _Draft:
    def __init__(self, anchor: str, start: float, end: float, narrative: dict, moment: GtaMoment | None = None):
        self.anchor, self.start, self.end, self.narrative, self.moment = anchor, start, end, narrative, moment
        self.correlations: list[Correlation] = []
        self.scores: dict = {}
        self.reasons: list[str] = []
        self.predictions: list[CandidatePrediction] = []
        self.moment_ids: list[str] = [moment.moment_id] if moment else []


def _attach(draft: _Draft, data: _Inputs, delay: float, config: SelectionConfig, used: dict[str, set]) -> None:
    reference = draft.narrative["event_start"]
    peak = draft.moment.narrative_context.peak_time if draft.moment else reference
    for cue in data.cues:
        if peak - config.reaction_before_s <= cue.peak <= peak + config.reaction_after_s or \
                (draft.anchor == "reaction" and cue.cue_id in used["anchor"]):
            assessment = data.reaction_assessments.get(cue.cue_id)
            used["cues"].add(cue.cue_id)
            score = assessment["streamer_reaction_score"] if assessment else None
            draft.correlations.append(Correlation(
                kind="reaction", ref=cue.cue_id, t=cue.peak, delay_s=round(cue.peak - peak, 2),
                evidence=(f"{assessment['reaction_type']} ({score:.2f}) : « {assessment['evidence_quote']} »"
                          if assessment else f"voix +{cue.energy_z:.1f} écarts, {cue.loud_words} mots forts, "
                                             f"marqueurs {', '.join(cue.markers) or 'aucun'}")[:300]))
            if score is not None:
                draft.scores["streamer_reaction_score"] = max(score, draft.scores.get("streamer_reaction_score", 0))
            draft.narrative["reaction_end"] = max(draft.narrative.get("reaction_end") or 0, cue.end)
            if _cue_qualifies(cue, assessment, config):
                draft.reasons.append(f"réaction du streamer ({cue.cue_id})")
    if data.features and data.features.available:
        for window in data.features.peaks:
            if reference <= window.start <= draft.end + delay + config.chat_after_s or window.window_id in used["anchor"]:
                assessment = data.chat_assessments.get(window.window_id)
                used["peaks"].add(window.window_id)
                collective = _collective(window, config)
                draft.scores["collective_reaction_score"] = max(collective,
                                                                draft.scores.get("collective_reaction_score", 0))
                if assessment:
                    draft.scores["chat_relevance_score"] = max(assessment["chat_reaction_score"],
                                                               draft.scores.get("chat_relevance_score", 0))
                draft.correlations.append(Correlation(
                    kind="chat_peak", ref=window.window_id, t=window.start, delay_s=round(window.start - reference, 2),
                    evidence=(f"{window.unique_authors} spectateurs, {window.dominant_reaction}, convergence "
                              f"{window.convergence:.2f}" + (f" ; agent : {assessment['summary']}" if assessment else ""))[:300]))
                draft.narrative["audience_reaction_end"] = max(draft.narrative.get("audience_reaction_end") or 0,
                                                               window.end)
                if _chat_qualifies(window, assessment, config):
                    draft.reasons.append(f"réaction collective du chat ({window.window_id})")
        for question in data.features.answered_questions:
            if draft.start - QUESTION_CONTEXT[0] <= question.t <= draft.end and \
                    draft.start <= (question.answered_at or 0) <= draft.end + QUESTION_CONTEXT[1]:
                used["questions"].add(question.message_id)
                draft.correlations.append(Correlation(
                    kind="question", ref=question.message_id, t=question.t,
                    delay_s=round((question.answered_at or question.t) - question.t, 2),
                    evidence=f"« {question.text} » ; réponse vers {question.answered_at:.1f} s "
                             f"({', '.join(question.shared_terms)})"[:300]))
                draft.reasons.append(f"question du chat à laquelle le streamer répond ({question.message_id})")
    for check in data.predictions:
        event = check.event
        linked = event is not None and ((event.moment_id and event.moment_id in draft.moment_ids)
                                        or (event.moment_id is None and draft.start <= event.event_start <= draft.end))
        if linked:
            draft.predictions.append(CandidatePrediction(message_id=check.message_id, verdict=check.verdict,
                                                         moment_id=event.moment_id))
            draft.correlations.append(Correlation(kind="prediction", ref=check.message_id, t=check.t,
                                                  delay_s=round(event.event_start - check.t, 2),
                                                  evidence=f"{check.verdict} : « {check.text} »"[:300]))
            if check.verdict == "confirmed":
                draft.reasons.append(f"prédiction du chat confirmée ({check.message_id})")
                # Le message prédit doit être dans le clip : la mise en place commence juste avant lui.
                lead = max(0.0, check.t - config.bounds_tolerance_s - 1.0)
                draft.start = min(draft.start, lead)
                draft.narrative["setup_start"] = min(draft.narrative["setup_start"], lead)


def _finish(draft: _Draft, number: int, data: _Inputs, config: SelectionConfig, duration: float) -> GtaCandidate:
    narrative = draft.narrative
    end = max(draft.end, narrative.get("reaction_end") or 0, narrative.get("audience_reaction_end") or 0)
    start = draft.start
    end = min(end, start + config.max_duration_s, duration)
    if end - start < config.min_duration_s:
        end = min(duration, start + config.min_duration_s)
    words = [w for w in data.words if start <= w["start"] < end]
    draft.scores["speech_words"] = len(words)
    if words:
        first = next((s for s in data.segments if s["end"] > start), None)
        draft.correlations.append(Correlation(kind="transcript", ref=words[0]["id"], t=words[0]["start"], delay_s=None,
                                              evidence=f"{len(words)} mots ; « {first['text'] if first else ''} »"[:300]))
    heat, heat_t = _heatmap(data.heat, start, end)
    if heat is not None:
        draft.scores["heatmap_score"] = heat
        draft.correlations.append(Correlation(kind="heatmap", ref=f"replay@{heat_t:.0f}", t=heat_t, delay_s=None,
                                              evidence=f"pic de revisionnage YouTube {heat:.2f}"))
    moment = draft.moment
    if moment is not None:
        draft.scores.update(gameplay_interest_score=moment.gameplay_interest_score,
                            visual_potential_score=moment.visual_potential_score, moment_confidence=moment.confidence)
        if moment.gameplay_interest_score >= config.gameplay_min_interest and \
                moment.confidence >= config.gameplay_min_confidence:
            draft.reasons.insert(0, f"moment de jeu fort ({moment.category}, intérêt "
                                    f"{moment.gameplay_interest_score:.2f}, confiance {moment.confidence:.2f})")
    clamp = {key: (min(max(value, start), end) if value is not None else None) for key, value in narrative.items()}
    payoff = max(clamp["payoff_end"], clamp["event_start"])
    return GtaCandidate(
        candidate_id=f"gtc_{number:04d}", start=round(start, 3), end=round(end, 3), anchor=draft.anchor,
        moment_ids=tuple(draft.moment_ids), category=moment.category if moment else None,
        narrative=CandidateNarrative(setup_start=round(clamp["setup_start"], 3), event_start=round(clamp["event_start"], 3),
                                     payoff_end=round(payoff, 3),
                                     reaction_end=None if clamp.get("reaction_end") is None else round(clamp["reaction_end"], 3),
                                     audience_reaction_end=None if clamp.get("audience_reaction_end") is None
                                     else round(clamp["audience_reaction_end"], 3)),
        scores=DetectionScores(**{k: (round(v, 3) if isinstance(v, float) else v) for k, v in draft.scores.items()}),
        predictions=tuple(draft.predictions), correlations=tuple(sorted(draft.correlations, key=lambda c: c.t)),
        qualified=bool(draft.reasons), qualify_reasons=tuple(dict.fromkeys(draft.reasons)),
        needs_visual_review=moment is not None and moment.assessor == "none")


def _overlaps(a: tuple[float, float], b: tuple[float, float]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def _moment_strength(moment: GtaMoment) -> float:
    return moment.gameplay_interest_score * moment.confidence


def build_candidates(project_dir: Path, config: GtaConfig) -> GtaCandidateSet:
    project = load_project(project_dir)
    duration, selection = project.media.duration_s, config.selection
    data = _Inputs(project_dir)
    events = [c.peak for c in data.cues] + [m.narrative_context.peak_time for m in data.moments if m.assessor != "none"]
    delay_info = estimate_chat_delay(list(data.messages.values()), events, duration, selection)
    delay = delay_info.seconds if delay_info.seconds is not None else selection.default_chat_delay_s
    used: dict[str, set] = {"cues": set(), "peaks": set(), "questions": set(), "anchor": set()}
    drafts: list[_Draft] = []
    skipped: list[str] = []
    for moment in sorted(data.moments, key=_moment_strength, reverse=True):
        context = moment.narrative_context
        bounds = (context.setup_start, min(context.resolution_end, context.setup_start + selection.max_duration_s))
        rival = next((d for d in drafts if _overlaps((d.start, d.end), bounds)), None)
        if rival is not None:
            skipped.append(f"{moment.moment_id} chevauche un moment plus fort ({rival.moment_ids[0]}) : regroupé")
            rival.moment_ids.append(moment.moment_id)
            continue
        drafts.append(_Draft("moment", bounds[0], bounds[1], {
            "setup_start": context.setup_start, "event_start": context.event_start,
            "payoff_end": max(context.peak_time, min(context.resolution_end, bounds[1]))}, moment))
    for draft in drafts:
        _attach(draft, data, delay, selection, used)
    taken = [(d.start, d.end) for d in drafts]
    extra: list[_Draft] = []
    for cue in data.cues:
        bounds = (max(0.0, cue.start - REACTION_CONTEXT[0]), min(duration, cue.end + REACTION_CONTEXT[1]))
        if cue.cue_id in used["cues"] or any(_overlaps(bounds, t) for t in taken):
            continue
        draft = _Draft("reaction", *bounds, {"setup_start": bounds[0], "event_start": cue.start, "payoff_end": cue.peak})
        used["anchor"] = {cue.cue_id}
        _attach(draft, data, delay, selection, used)
        if draft.reasons:
            extra.append(draft)
            taken.append(bounds)
    if data.features and data.features.available:
        for window in data.features.peaks:
            lead = delay + REACTION_CONTEXT[0]
            bounds = (max(0.0, window.start - lead), min(duration, window.end + 3.0))
            if window.window_id in used["peaks"] or any(_overlaps(bounds, t) for t in taken):
                continue
            draft = _Draft("chat", *bounds, {"setup_start": bounds[0], "event_start": max(bounds[0], window.start - delay),
                                             "payoff_end": window.start})
            used["anchor"] = {window.window_id}
            _attach(draft, data, delay, selection, used)
            if draft.reasons:
                extra.append(draft)
                taken.append(bounds)
        for question in data.features.answered_questions:
            bounds = (max(0.0, question.t - QUESTION_CONTEXT[0]),
                      min(duration, (question.answered_at or question.t) + QUESTION_CONTEXT[1]))
            if question.message_id in used["questions"] or any(_overlaps(bounds, t) for t in taken):
                continue
            draft = _Draft("question", *bounds, {"setup_start": bounds[0], "event_start": question.t,
                                                 "payoff_end": question.answered_at or question.t})
            used["anchor"] = set()
            _attach(draft, data, delay, selection, used)
            extra.append(draft)
            taken.append(bounds)
    ordered = sorted(drafts + extra, key=lambda d: d.start)
    candidates = [_finish(d, i, data, selection, duration) for i, d in enumerate(ordered, start=1)]
    candidates = _without_overlap(candidates, skipped)
    layout = data.layout or {}
    result = GtaCandidateSet(duration_s=duration, chat_delay=delay_info, facecam=bool(layout.get("facecam")),
                             facecam_approved=bool(layout.get("approved")), candidates=tuple(candidates),
                             skipped=tuple(skipped))
    out = project_dir / CANDIDATES_FILE
    out.parent.mkdir(parents=True, exist_ok=True)
    write_json_atomic(out, result.model_dump(mode="json"))
    (project_dir / SUMMARY_FILE).write_text(summary(result), encoding="utf-8")
    save_project(project_dir, with_stage(project, "gta_candidates", {
        "candidates": len(candidates), "qualified": sum(c.qualified for c in candidates),
        "chat_delay_s": delay_info.seconds}))
    return result


def _without_overlap(candidates: list[GtaCandidate], skipped: list[str]) -> list[GtaCandidate]:
    """Après l'extension par les réactions, deux candidats ne se chevauchent jamais : le plus fort garde sa place."""
    def strength(c: GtaCandidate) -> tuple:
        s = c.scores
        return (c.qualified, (s.gameplay_interest_score or 0) * (s.moment_confidence or 0),
                s.streamer_reaction_score or 0, s.collective_reaction_score or 0)

    kept: list[GtaCandidate] = []
    for candidate in sorted(candidates, key=strength, reverse=True):
        rival = next((k for k in kept if _overlaps((k.start, k.end), (candidate.start, candidate.end))), None)
        if rival is None:
            kept.append(candidate)
        elif candidate.start < rival.start and candidate.narrative.payoff_end <= rival.start:
            kept.append(candidate.model_copy(update={"end": rival.start}))
        else:
            skipped.append(f"{candidate.candidate_id} chevauche {rival.candidate_id}, plus fort : écarté")
    return sorted(kept, key=lambda c: c.start)


def summary(result: GtaCandidateSet) -> str:
    delay = result.chat_delay
    lines = ["# Candidats GTA (détection : aucun clip choisi)", "",
             f"Facecam : {'oui' if result.facecam else 'non'}{' (validée)' if result.facecam_approved else ''} ; "
             f"retard du chat : {delay.seconds if delay.seconds is not None else '-'} s ({delay.note}).", ""]
    for c in result.candidates:
        s = c.scores
        flag = "QUALIFIÉ" if c.qualified else "non qualifié"
        review = " | À REGARDER (/gta-moments)" if c.needs_visual_review else ""
        lines.append(f"- {c.candidate_id} {c.start:.1f}-{c.end:.1f} s | {c.anchor} {c.category or ''} | {flag}{review}")
        lines.append(f"  jeu {s.gameplay_interest_score} (conf. {s.moment_confidence}) | réaction "
                     f"{s.streamer_reaction_score} | chat {s.collective_reaction_score} | mots {s.speech_words}")
        lines += [f"  · {reason}" for reason in c.qualify_reasons]
        lines += [f"  > {corr.kind} {corr.ref} @ {corr.t:.1f} s : {corr.evidence}" for corr in c.correlations]
    return "\n".join(lines) + "\n"
