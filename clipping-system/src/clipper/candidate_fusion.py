from collections.abc import Sequence

from clipper.agent_contracts import (
    BusinessAssessment,
    CandidateMap,
    CandidateScores,
    CandidateSet,
    HumorCandidate,
    HumorEvent,
    MapEntry,
    Span,
    StoryAssessment,
)
from clipper.config import ShortlistConfig


class FusionError(Exception):
    def __init__(self, messages: Sequence[str]) -> None:
        self.messages = list(messages)
        super().__init__(" ; ".join(self.messages))


def _by_candidate(items: Sequence, label: str, known: set[str], errors: list[str]) -> dict:
    found: dict = {}
    for item in items:
        if item.candidate_id not in known:
            errors.append(f"{label} {item.assessment_id if hasattr(item, 'assessment_id') else item.event_id} : "
                          f"candidat inconnu {item.candidate_id}")
        elif item.candidate_id in found:
            errors.append(f"{label} : deux évaluations pour {item.candidate_id}")
        else:
            found[item.candidate_id] = item
    return found


def _duplicates(ids: Sequence[str], label: str) -> list[str]:
    return [f"{label} : identifiant en double {i}" for i in sorted({i for i in ids if ids.count(i) > 1})]


def _suggested_span(candidate: HumorCandidate, event: HumorEvent | None, business: BusinessAssessment | None,
                    story: StoryAssessment | None) -> Span | None:
    times = []
    if event is not None and event.is_humorous:
        times += [event.structure.setup_start, event.structure.payoff_start, event.structure.payoff_end,
                  event.structure.reaction_end]
    if business is not None and business.topics != ("none",):
        times += [business.key_start, business.key_end]
    if story is not None and story.kind != "none":
        times += [story.arc_start, story.arc_end]
    known = [min(max(t, candidate.start), candidate.end) for t in times if t is not None]
    if len(known) < 2 or max(known) - min(known) <= 0:
        return None
    return Span(start=round(min(known), 3), end=round(max(known), 3))


def _strengths(scores: CandidateScores, config: ShortlistConfig, funny: bool) -> list[tuple[str, float]]:
    pairs = [("humour", scores.humor_score if funny else None, scores.humor_confidence),
             ("business", scores.business_value_score, scores.business_confidence),
             ("histoire", scores.story_score, scores.story_confidence)]
    return [(name, score) for name, score, confidence in pairs
            if score is not None and confidence is not None and score >= config.min_agent_score
            and confidence >= config.min_confidence]


def _round_robin(entries: Sequence[tuple[MapEntry, list[tuple[str, float]]]], limit: int) -> set[str]:
    queues = {}
    for entry, strengths in entries:
        for name, score in strengths:
            queues.setdefault(name, []).append((score, entry.candidate_id))
    for queue in queues.values():
        queue.sort(reverse=True)
    kept: list[str] = []
    while len(kept) < limit and any(queues.values()):
        for queue in queues.values():
            while queue and queue[0][1] in kept:
                queue.pop(0)
            if queue and len(kept) < limit:
                kept.append(queue.pop(0)[1])
    return set(kept)


def fuse(project: str, candidate_set: CandidateSet, events: Sequence[HumorEvent],
         business: Sequence[BusinessAssessment], story: Sequence[StoryAssessment], failures: dict[str, list[str]],
         model: str, profile: str, config: ShortlistConfig) -> CandidateMap:
    known = {c.candidate_id for c in candidate_set.candidates}
    errors = [*_duplicates([e.event_id for e in events], "humour"), *_duplicates([b.assessment_id for b in business],
                                                                                 "business"),
              *_duplicates([s.assessment_id for s in story], "histoire"),
              *_duplicates([c.candidate_id for c in candidate_set.candidates], "candidats")]
    humor_by = _by_candidate(events, "humour", known, errors)
    business_by = _by_candidate(business, "business", known, errors)
    story_by = _by_candidate(story, "histoire", known, errors)
    if errors:
        raise FusionError(errors)
    drafts = []
    for candidate in candidate_set.candidates:
        event, value, arc = (humor_by.get(candidate.candidate_id), business_by.get(candidate.candidate_id),
                             story_by.get(candidate.candidate_id))
        signals = candidate.signals
        scores = CandidateScores(
            hot_zone_score=signals.hot_zone_score, audience_score=signals.audience_score,
            audio_score=signals.audio_score, laughter_score=signals.laughter_score,
            humor_score=event.humor_score if event else None, humor_confidence=event.confidence if event else None,
            business_value_score=value.business_value_score if value else None,
            business_confidence=value.confidence if value else None,
            story_score=arc.story_score if arc else None, story_confidence=arc.confidence if arc else None)
        strengths = _strengths(scores, config, bool(event and event.is_humorous))
        entry = MapEntry(candidate_id=candidate.candidate_id, start=candidate.start, end=candidate.end,
                         focus_start=candidate.focus_start, focus_end=candidate.focus_end,
                         categories=candidate.categories, scores=scores,
                         humor_event_id=event.event_id if event else None,
                         business_id=value.assessment_id if value else None, story_id=arc.assessment_id if arc else None,
                         suggested_span=_suggested_span(candidate, event, value, arc), shortlisted=False,
                         shortlist_reason="", agent_errors=tuple(failures.get(candidate.candidate_id, ())))
        drafts.append((entry, strengths))
    kept = _round_robin(drafts, config.max_candidates)
    entries = []
    for entry, strengths in drafts:
        reason = (", ".join(f"{name} {score:.2f}" for name, score in strengths) if strengths
                  else "aucun agent au-dessus du seuil")
        if strengths and entry.candidate_id not in kept:
            reason += " (hors des max_candidates meilleurs de sa catégorie)"
        entries.append(entry.model_copy(update={"shortlisted": entry.candidate_id in kept,
                                                "shortlist_reason": reason[:200]}))
    return CandidateMap(project=project, duration_s=candidate_set.duration_s, model=model, profile=profile,
                        humor_events=tuple(events), business=tuple(business), story=tuple(story),
                        entries=tuple(entries))


def reference_problems(candidate_map: CandidateMap) -> list[str]:
    entries = {e.candidate_id: e for e in candidate_map.entries}
    problems = _duplicates([e.candidate_id for e in candidate_map.entries], "entrées")
    targets = {**{e.event_id: e.candidate_id for e in candidate_map.humor_events},
               **{b.assessment_id: b.candidate_id for b in candidate_map.business},
               **{s.assessment_id: s.candidate_id for s in candidate_map.story}}
    for entry in candidate_map.entries:
        for ref in (entry.humor_event_id, entry.business_id, entry.story_id):
            if ref is not None and targets.get(ref) != entry.candidate_id:
                problems.append(f"{entry.candidate_id} : référence {ref} inconnue ou rattachée à un autre candidat")
    problems += [f"{ref} : candidat inconnu {candidate}" for ref, candidate in targets.items()
                 if candidate not in entries]
    return problems
