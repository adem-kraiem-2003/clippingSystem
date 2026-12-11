"""Projets GTA synthétiques pour la sélection éditoriale (phase 3) : fichiers des étapes précédentes écrits en JSON."""
from pathlib import Path

from clipper.chat_features import FEATURES_FILE, analyse_messages
from clipper.chat_ingest import CHAT_FILE
from clipper.chat_models import ChatMessage
from clipper.gta_config import load_gta_config
from clipper.gta_moment_intelligence.contracts import (
    AssessedFactors,
    GtaMoment,
    MomentSet,
    NarrativeContext,
    RankingFactors,
    SignalEvidence,
    VisualEvidence,
)
from clipper.jsonio import read_json, write_json_atomic
from clipper.plan_profiles import GTA_STAGE
from clipper.project import load_project, save_project, with_stage
from clipper.reaction_signals import CUES_FILE, ReactionCue, ReactionCues
from tests.agent_project import DURATION, build_project

REPO = Path(__file__).resolve().parents[1]
GTA = load_gta_config(REPO / "config")


def gta_project(root: Path, silent: tuple[float, float] | None = None) -> Path:
    project = build_project(root)
    if silent:
        words = [w for w in read_json(project / "transcript" / "words.json")
                 if not silent[0] <= w["start"] < silent[1]]
        segments = [s for s in read_json(project / "transcript" / "segments.json")
                    if s["end"] <= silent[0] or s["start"] >= silent[1]]
        write_json_atomic(project / "transcript" / "words.json", words)
        write_json_atomic(project / "transcript" / "segments.json", segments)
    save_project(project, with_stage(load_project(project), GTA_STAGE, {"profile": "GTA6_LIVESTREAM"}))
    return project


def moment(number: int, category: str, start: float, peak: float, end: float, interest: float = 0.85,
           confidence: float = 0.8, assessor: str = "fake", description: str = "Visible game event.") -> GtaMoment:
    factors = dict(unexpectedness=0.7, visual_clarity=0.7, intensity=0.8, narrative_completeness=0.7,
                   standalone_value=0.7)
    evidence = (VisualEvidence(t=peak, frame="frame_06.jpg", observation="Visible event."),) if assessor != "none" else ()
    return GtaMoment(
        moment_id=f"gtam_{number:04d}", window_id=f"gtw_{number:04d}", rank=number, start_time=start, end_time=end,
        category=category if assessor != "none" else "unclassified", description=description,
        visual_evidence=evidence, signal_evidence=(SignalEvidence(signal="local_motion", t=peak, value=9.0, z=6.0),),
        gameplay_interest_score=interest, visual_potential_score=0.7,
        confidence=confidence if assessor != "none" else min(confidence, 0.4),
        ranking_factors=RankingFactors(**factors, rarity=0.5),
        narrative_context=NarrativeContext(setup_start=start, event_start=start + 2, peak_time=peak, resolution_end=end),
        recommended_clip_format=None, reason="r", assessor=assessor)


def write_moments(project: Path, moments: list[GtaMoment]) -> None:
    folder = project / "gta" / "moments"
    folder.mkdir(parents=True, exist_ok=True)
    write_json_atomic(folder / "moments.json", MomentSet(
        source_fingerprint="test", duration_s=DURATION, rules_version="test", assessor="fake",
        windows_detected=len(moments), shortlisted=tuple(m.window_id for m in moments), pending=(), rejected=(),
        moments=tuple(moments)).model_dump(mode="json"))


def chat_message(number: int, t: float, author: int, text: str) -> ChatMessage:
    return ChatMessage(id=f"c_{number:06d}", t=t, t_precision_s=0.001, author=f"viewer_{author:010x}", text=text,
                       platform="youtube")


def write_chat(project: Path, lines: list[tuple[float, int, str]], background: bool = True) -> list[ChatMessage]:
    rows = list(lines)
    if background:
        rows += [(float(t), 900 + (t // 10) % 3, "just chatting here") for t in range(0, int(DURATION), 10)]
    rows.sort(key=lambda r: r[0])
    messages = [chat_message(i, t, a, text) for i, (t, a, text) in enumerate(rows, start=1)]
    (project / "signals" / CHAT_FILE).write_text("\n".join(m.model_dump_json() for m in messages) + "\n",
                                                  encoding="utf-8")
    features = analyse_messages(messages, DURATION, GTA.chat, read_json(project / "transcript" / "words.json"))
    write_json_atomic(project / "signals" / FEATURES_FILE, features.model_dump(mode="json"))
    return messages


def find(messages: list[ChatMessage], text: str, t: float | None = None) -> ChatMessage:
    return next(m for m in messages if m.text == text and (t is None or abs(m.t - t) < 0.01))


def write_cues(project: Path, cues: list[tuple[str, float, float, float, float, int]],
               assessments: list[dict] | None = None) -> None:
    items = tuple(ReactionCue(cue_id=cid, start=s, end=e, peak=p, markers=("no way",), loud_words=loud, energy_z=z,
                              words_per_s=3.0, first_word="w_000001", last_word="w_000002")
                  for cid, s, e, p, z, loud in cues)
    write_json_atomic(project / "signals" / CUES_FILE, ReactionCues(available=True, cues=items).model_dump(mode="json"))
    if assessments is not None:
        (project / "agents").mkdir(exist_ok=True)
        write_json_atomic(project / "agents" / "reaction_assessments.json",
                          {"schema_version": 1, "model": "fake", "assessments": assessments, "failures": []})


def reaction_assessment(cue_id: str, kind: str = "laugh", score: float = 0.9) -> dict:
    return {"assessment_id": "react_0001", "cue_id": cue_id, "reaction_type": kind, "streamer_reaction_score": score,
            "confidence": 0.8, "reaction_start": None, "reaction_end": None, "evidence_quote": "no way",
            "reason": "Voice only."}


def write_layout(project: Path, facecam: bool, approved: bool) -> None:
    candidate = {"face_box": [0.8, 0.7, 0.08, 0.14], "region": [0.75, 0.6, 0.2, 0.3], "hits": 100, "central": False,
                 "criteria": {}, "confidence": 0.9, "accepted": True}
    (project / "layout").mkdir(exist_ok=True)
    write_json_atomic(project / "layout" / "source_layout.json", {
        "schema_version": 1, "samples": 120, "sample_times": [], "facecam": candidate if facecam else None,
        "candidates": [candidate] if facecam else [], "confidence": 0.9 if facecam else 0.0, "sheet": None,
        "extra_masks": [], "approved": approved, "approved_at": "2026-11-19T10:00:00" if approved else None})


def clip(number: int, start: float, end: float, **changes) -> dict:
    return {"id": f"clip_{number:03d}", "start": start, "end": end, "hook": "Watch this", "topic": "GTA moment",
            "reason": "Strong visible moment.", "context_needed": "none", "estimated_quality": 8, "title": "GTA 6 moment",
            "caption": "", "text_overlay": "", **changes}


def editorial(number: int, clip_format: str, setup: float, event: float, payoff: float, **changes) -> dict:
    return {"clip_id": f"clip_{number:03d}", "clip_format": clip_format, "editorial_objective": "Show the moment.",
            "narrative": {"setup_start": setup, "event_start": event, "payoff_end": payoff},
            "criteria": {"hook": 0.8, "narrative_completeness": 0.8, "standalone_clarity": 0.7, "payoff": 0.9,
                         "visual_readability": 0.7},
            "reason": "A complete, clearly visible moment.", **changes}


def write_plan(project: Path, clips: list[dict], editorials: list[dict]) -> None:
    folder = project / "clip-plan"
    folder.mkdir(exist_ok=True)
    write_json_atomic(folder / "clip_plan.json", {"schema_version": 1, "source": "x.mp4", "clips": clips})
    write_json_atomic(folder / "gta_plan.json", {"schema_version": 1, "profile": "GTA6_LIVESTREAM",
                                                 "clips": editorials})
