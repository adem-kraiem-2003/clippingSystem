"""Plan de clips GTA : informations éditoriales (fichier annexe) et blocages vérifiés par Python.

`clip-plan/clip_plan.json` reste au format du pipeline existant (son empreinte, donc les validations podcast, ne
changent pas). Le GTA Strategist (Claude, skill clip-analyze) écrit à côté `clip-plan/gta_plan.json` : format
éditorial, objectif, structure narrative, critères, citations du chat, prédiction utilisée. Le `clip_score` GTA est
calculé ici, à partir des critères, et nulle part ailleurs.

Blocages (une erreur empêche la validation du plan, quel que soit le score) :
- chaque clip retenu a une entrée éditoriale et une raison écrite ;
- structure narrative dans l'ordre et dans les bornes du clip (mise en place, événement et chute inclus) ;
- chat cité exactement (identifiant et texte identiques à `signals/chat.jsonl`), message dans le clip ;
- prédiction : seulement si la vérification R4 l'a confirmée, et pour ce moment ;
- chat affiché seulement s'il apporte quelque chose (réaction collective, question qui a une réponse, prédiction
  confirmée) ;
- facecam demandée seulement si une facecam a été trouvée **et validée** ;
- pas de chevauchement entre clips, pas de teaser dans un plan d'édition, durée dans les bornes du profil ;
- allégations interdites du profil éditorial absentes des textes publics.
"""
from pathlib import Path
from typing import Annotated, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, ValidationError, model_validator

from clipper.chat_features import FEATURES_FILE
from clipper.chat_ingest import load_messages
from clipper.chat_models import ChatFeatures
from clipper.editorial import EDITORIAL_FILE, claim_violations, load_editorial
from clipper.gta_candidates import CANDIDATES_FILE, GtaCandidateSet
from clipper.gta_config import ClipFormatName, CriteriaWeights, GtaConfig
from clipper.gta_predictions import CHECKS_FILE, PredictionChecks
from clipper.jsonio import read_json, write_json_atomic
from clipper.plan import ClipPlan, Issue
from clipper.reaction_signals import CUES_FILE, ReactionCues
from clipper.source_layout import LAYOUT_FILE

GTA_PLAN_FILE = "gta_plan.json"
CHECK_FILE = "gta_plan_check.json"
Score = Annotated[float, Field(ge=0, le=1)]
EPSILON = 1e-6


class _Strict(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid")


class ChatQuote(_Strict):
    message_id: Annotated[str, Field(pattern=r"^c_\d{6}$")]
    text: str


class PredictionRef(_Strict):
    message_id: Annotated[str, Field(pattern=r"^c_\d{6}$")]
    moment_id: Annotated[str, Field(pattern=r"^gtam_\d{4}$")] | None = None


class Narrative(_Strict):
    setup_start: float = Field(ge=0)
    event_start: float = Field(ge=0)
    payoff_end: float = Field(ge=0)
    reaction_end: float | None = None
    audience_reaction_end: float | None = None

    @model_validator(mode="after")
    def _ordered(self) -> Self:
        times = [t for t in (self.setup_start, self.event_start, self.payoff_end, self.reaction_end) if t is not None]
        if any(a > b + EPSILON for a, b in zip(times, times[1:])):
            raise ValueError("ordre attendu : setup_start ≤ event_start ≤ payoff_end ≤ reaction_end")
        return self


class Criteria(_Strict):
    hook: Score
    narrative_completeness: Score
    standalone_clarity: Score
    payoff: Score
    visual_readability: Score


class GtaClipEditorial(_Strict):
    clip_id: Annotated[str, Field(pattern=r"^clip_\d{3}$")]
    candidate_id: Annotated[str, Field(pattern=r"^gtc_\d{4}$")] | None = None
    clip_format: ClipFormatName
    editorial_objective: Annotated[str, Field(min_length=1, max_length=200)]
    moment_ids: tuple[Annotated[str, Field(pattern=r"^gtam_\d{4}$")], ...] = ()
    prediction: PredictionRef | None = None
    chat_quotes: tuple[ChatQuote, ...] = ()
    narrative: Narrative
    criteria: Criteria
    needs_facecam: bool = False
    show_chat: bool = False
    reason: Annotated[str, Field(min_length=1, max_length=300)]


class GtaPlan(_Strict):
    schema_version: Literal[1] = 1
    profile: Literal["GTA6_LIVESTREAM"] = "GTA6_LIVESTREAM"
    clips: tuple[GtaClipEditorial, ...]


def clip_score(criteria: Criteria, weights: CriteriaWeights) -> float:
    """Score de sélection GTA : moyenne pondérée des critères du Strategist. Les scores de détection n'y entrent pas."""
    values, w = criteria.model_dump(), weights.model_dump()
    total = sum(w.values()) or 1.0
    return round(sum(w[name] * values[name] for name in w) / total, 3)


def load_gta_plan(path: Path) -> tuple[GtaPlan | None, list[str]]:
    if not path.is_file():
        return None, [f"{GTA_PLAN_FILE} absent : le GTA Strategist doit l'écrire à côté de clip_plan.json"]
    try:
        return GtaPlan.model_validate(read_json(path)), []
    except ValidationError as exc:
        return None, [f"{GTA_PLAN_FILE} : {'.'.join(str(p) for p in e['loc'])} : {e['msg']}" for e in exc.errors()]


class _Context:
    def __init__(self, project_dir: Path) -> None:
        signals = project_dir / "signals"
        self.messages = {m.id: m for m in (load_messages(signals) or [])}
        features = signals / FEATURES_FILE
        self.features = ChatFeatures.model_validate(read_json(features)) if features.is_file() else None
        checks = signals / CHECKS_FILE
        self.checks = {c.message_id: c for c in PredictionChecks.model_validate(read_json(checks)).checks} \
            if checks.is_file() else {}
        cues = signals / CUES_FILE
        self.cues = ReactionCues.model_validate(read_json(cues)).cues if cues.is_file() else ()
        reactions = project_dir / "agents" / "reaction_assessments.json"
        self.reactions = {a["cue_id"]: a for a in read_json(reactions)["assessments"]} if reactions.is_file() else {}
        chat_doc = project_dir / "agents" / "chat_assessments.json"
        self.chat_assessments = {a["window_id"]: a for a in read_json(chat_doc)["assessments"]} \
            if chat_doc.is_file() else {}
        layout = project_dir / LAYOUT_FILE
        self.layout = read_json(layout) if layout.is_file() else {}
        candidates = project_dir / CANDIDATES_FILE
        self.candidates = {c.candidate_id: c for c in GtaCandidateSet.model_validate(read_json(candidates)).candidates} \
            if candidates.is_file() else {}
        self.edit_dir = project_dir / "edit"


def _bounds(clip) -> tuple[float, float]:
    return (clip.snapped.start, clip.snapped.end) if clip.snapped else (clip.start, clip.end)


def _valuable_chat(message_id: str, context: _Context, config: GtaConfig) -> bool:
    features, selection = context.features, config.selection
    if features is None:
        return False
    if any(q.message_id == message_id for q in features.answered_questions):
        return True
    check = context.checks.get(message_id)
    if check is not None and check.verdict == "confirmed":
        return True
    for peak in features.peaks:
        if message_id in peak.message_ids:
            assessment = context.chat_assessments.get(peak.window_id)
            if assessment is not None:
                return assessment["collective"] and assessment["reaction_type"] != "none"
            return peak.unique_authors >= selection.chat_min_unique_authors and \
                peak.convergence >= selection.chat_min_convergence
    return False


def _reaction_inside(start: float, end: float, context: _Context, config: GtaConfig) -> bool:
    for cue in context.cues:
        if start <= cue.peak <= end:
            assessment = context.reactions.get(cue.cue_id)
            if assessment is None or (assessment["reaction_type"] != "none"
                                      and assessment["streamer_reaction_score"] >= config.selection.reaction_min_score):
                return True
    return False


def reaction_in(project_dir: Path, start: float, end: float, config: GtaConfig) -> bool:
    """Une réaction du streamer mesurée (indice net ou agent au-dessus du seuil) entre start et end (temps du VOD)."""
    return _reaction_inside(start, end, _Context(project_dir), config)


def _clip_issues(clip, entry: GtaClipEditorial, context: _Context, config: GtaConfig) -> list[str]:
    selection, tolerance = config.selection, config.selection.bounds_tolerance_s
    start, end = _bounds(clip)
    errors = []
    narrative = entry.narrative
    for name in ("setup_start", "event_start", "payoff_end", "reaction_end"):
        value = getattr(narrative, name)
        if value is not None and not start - tolerance <= value <= end + tolerance:
            errors.append(f"{name} = {value:.1f} s hors du clip ({start:.1f}-{end:.1f} s) : mise en place, événement "
                          "et chute doivent être dans le clip")
    duration = end - start
    if duration > selection.max_duration_s:
        errors.append(f"{duration:.1f} s : au-delà de la durée maximale du profil ({selection.max_duration_s:.0f} s)")
    for quote in entry.chat_quotes:
        message = context.messages.get(quote.message_id)
        if message is None:
            errors.append(f"message {quote.message_id} absent de chat.jsonl")
        elif message.text != quote.text:
            errors.append(f"citation de {quote.message_id} réécrite : « {quote.text} » au lieu de « {message.text} »")
        elif not start - tolerance <= message.t <= end + tolerance:
            errors.append(f"message {quote.message_id} à {message.t:.1f} s, hors du clip")
    if entry.prediction is not None:
        check = context.checks.get(entry.prediction.message_id)
        if check is None:
            errors.append(f"prédiction {entry.prediction.message_id} non vérifiée (`clipper gta predictions`)")
        elif check.verdict != "confirmed":
            errors.append(f"prédiction {entry.prediction.message_id} « {check.verdict} » : seule une prédiction "
                          "confirmée peut être présentée")
        elif check.event and check.event.moment_id and entry.prediction.moment_id != check.event.moment_id:
            errors.append(f"prédiction confirmée par {check.event.moment_id}, pas par {entry.prediction.moment_id}")
        elif not (start - tolerance <= check.t <= end + tolerance and check.event
                  and start - tolerance <= check.event.event_start <= end + tolerance):
            errors.append("le message et l'événement prédit doivent être tous deux dans le clip")
    if entry.clip_format == "CHAT_PREDICTION" and entry.prediction is None:
        errors.append("CHAT_PREDICTION sans prédiction vérifiée et confirmée")
    if entry.clip_format in selection.formats_need_chat and not entry.chat_quotes:
        errors.append(f"{entry.clip_format} demande au moins un message du chat cité")
    if entry.clip_format in selection.formats_need_reaction and not _reaction_inside(start, end, context, config):
        errors.append(f"{entry.clip_format} sans réaction du streamer mesurée dans le clip")
    if entry.show_chat:
        if not entry.chat_quotes:
            errors.append("chat affiché sans message cité")
        useless = [q.message_id for q in entry.chat_quotes if not _valuable_chat(q.message_id, context, config)]
        if useless:
            errors.append(f"chat sans valeur éditoriale ({', '.join(useless)}) : ni réaction collective, ni question "
                          "qui a une réponse, ni prédiction confirmée")
    if entry.needs_facecam and not (context.layout.get("facecam") and context.layout.get("approved")):
        errors.append("mise en page avec facecam demandée sans facecam trouvée et validée (`clipper gta layout`, "
                      "puis `layout-approve`)")
    if entry.candidate_id is not None and entry.candidate_id not in context.candidates:
        errors.append(f"candidat {entry.candidate_id} inconnu (`clipper gta candidates`)")
    edit = context.edit_dir / f"{clip.id}.edit.json"
    if edit.is_file() and (read_json(edit).get("structure") or {}).get("teaser"):
        errors.append(f"{edit.name} : pas de teaser dans le profil GTA (le moment se raconte dans l'ordre)")
    return errors


def verify_gta_plan(project_dir: Path, plan: ClipPlan, config: GtaConfig, config_dir: Path
                    ) -> tuple[list[Issue], dict]:
    gta_plan, problems = load_gta_plan(project_dir / "clip-plan" / GTA_PLAN_FILE)
    issues = [Issue("error", None, p) for p in problems]
    report: dict = {"profile": "GTA6_LIVESTREAM", "clips": []}
    if gta_plan is None:
        return issues, report
    context = _Context(project_dir)
    entries = {e.clip_id: e for e in gta_plan.clips}
    kept = [c for c in plan.clips if c.status != "rejected"]
    profile = load_editorial(config_dir / EDITORIAL_FILE).get(config.selection.profile)
    if profile is None:
        issues.append(Issue("error", None, f"profil éditorial « {config.selection.profile} » absent de {EDITORIAL_FILE}"))
    for clip in kept:
        entry = entries.get(clip.id)
        if entry is None:
            issues.append(Issue("error", clip.id, f"aucune entrée éditoriale dans {GTA_PLAN_FILE}"))
            continue
        errors = _clip_issues(clip, entry, context, config)
        if profile is not None:
            errors += [f"allégation interdite : {v}" for v in claim_violations(
                profile, [clip.hook, clip.title, clip.caption, clip.text_overlay])]
        issues += [Issue("error", clip.id, e) for e in errors]
        start, end = _bounds(clip)
        if end - start < config.selection.min_duration_s:
            issues.append(Issue("warning", clip.id, f"clip court ({end - start:.1f} s)"))
        report["clips"].append({"clip_id": clip.id, "clip_format": entry.clip_format,
                                "clip_score": clip_score(entry.criteria, config.selection.criteria_weights),
                                "reason": entry.reason, "errors": errors})
    unknown = sorted(set(entries) - {c.id for c in plan.clips})
    issues += [Issue("error", clip_id, f"entrée éditoriale sans clip dans clip_plan.json") for clip_id in unknown]
    ordered = sorted(kept, key=lambda c: _bounds(c)[0])
    issues += [Issue("error", later.id, f"chevauche {earlier.id} (interdit dans le profil GTA)")
               for earlier, later in zip(ordered, ordered[1:]) if _bounds(later)[0] < _bounds(earlier)[1] - EPSILON]
    report["ok"] = not any(i.level == "error" for i in issues)
    write_json_atomic(project_dir / "clip-plan" / CHECK_FILE, report)
    return issues, report
