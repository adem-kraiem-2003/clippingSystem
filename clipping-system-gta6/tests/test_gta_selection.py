"""Phase 3 : sélection éditoriale GTA, les 8 scénarios de PLAN_ADAPTATION.md § 10 et les blocages Python."""
from pathlib import Path

import pytest

from clipper.config import load_settings
from clipper.gta_candidates import build_candidates, estimate_chat_delay
from clipper.gta_moment_intelligence.contracts import MomentSet
from clipper.gta_plan import CHECK_FILE
from clipper.gta_predictions import check_predictions
from clipper.chat_models import ChatFeatures
from clipper.jsonio import read_json, write_json_atomic
from clipper.plan import validate_project_plan
from clipper.plan_profiles import GTA_STAGE
from clipper.project import load_project, save_project, without_stages
from tests.agent_project import DURATION
from tests.gta_selection_fixtures import (
    GTA,
    REPO,
    chat_message,
    clip,
    editorial,
    find,
    gta_project,
    moment,
    reaction_assessment,
    write_chat,
    write_cues,
    write_layout,
    write_moments,
    write_plan,
)

SETTINGS = load_settings(REPO / "config")


def errors(project: Path) -> list[str]:
    _, issues, _ = validate_project_plan(project, SETTINGS)
    return [f"{i.clip_id}: {i.message}" for i in issues if i.level == "error"]


def predictions(project: Path):
    features = ChatFeatures.model_validate(read_json(project / "signals" / "chat_features.json"))
    moments = MomentSet.model_validate(read_json(project / "gta" / "moments" / "moments.json")).moments
    return check_predictions(project, features, moments, read_json(project / "transcript" / "words.json"), GTA)


# 1. Gameplay drôle sans chat (et sans parole)
def test_funny_gameplay_without_chat_or_speech_qualifies_and_validates(tmp_path: Path) -> None:
    project = gta_project(tmp_path, silent=(95.0, 130.0))
    write_moments(project, [moment(1, "funny_situation", 100, 112, 125)])

    candidates = build_candidates(project, GTA).candidates

    assert len(candidates) == 1 and candidates[0].qualified and candidates[0].scores.speech_words == 0
    assert candidates[0].qualify_reasons[0].startswith("moment de jeu fort")
    write_plan(project, [clip(1, 100, 125)], [editorial(1, "FUNNY_MOMENT", 100, 102, 120,
                                                        candidate_id=candidates[0].candidate_id)])
    assert errors(project) == []
    report = read_json(project / "clip-plan" / CHECK_FILE)
    assert report["ok"] and report["clips"][0]["clip_score"] == pytest.approx(0.79, abs=0.01)


def test_the_same_silent_clip_is_still_refused_on_a_podcast_project(tmp_path: Path) -> None:
    project = gta_project(tmp_path, silent=(95.0, 130.0))
    save_project(project, without_stages(load_project(project), GTA_STAGE))
    write_plan(project, [clip(1, 100, 125)], [])

    assert any("seulement 0 mots" in e for e in errors(project))


# 2 et 6. Forte réaction du streamer ; gameplay sans facecam (mises en page avec facecam refusées)
@pytest.mark.parametrize("facecam", [True, False])
def test_a_strong_streamer_reaction_needs_a_validated_facecam_to_be_shown(tmp_path: Path, facecam: bool) -> None:
    project = gta_project(tmp_path)
    write_cues(project, [("rc_0001", 300.0, 305.0, 302.0, 3.0, 2)], [reaction_assessment("rc_0001")])
    write_layout(project, facecam=facecam, approved=facecam)

    candidates = build_candidates(project, GTA).candidates
    assert any("réaction du streamer" in r for c in candidates for r in c.qualify_reasons)

    write_plan(project, [clip(1, 292, 312)], [editorial(1, "STREAMER_REACTION", 292, 300, 305, needs_facecam=True)])
    problems = errors(project)
    assert (problems == []) is facecam
    if not facecam:
        assert any("facecam" in p for p in problems)


def test_an_unapproved_facecam_is_not_enough(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    write_cues(project, [("rc_0001", 300.0, 305.0, 302.0, 3.0, 2)], [reaction_assessment("rc_0001")])
    write_layout(project, facecam=True, approved=False)
    write_plan(project, [clip(1, 292, 312)], [editorial(1, "STREAMER_REACTION", 292, 300, 305, needs_facecam=True)])

    assert any("validée" in p for p in errors(project))


# 3. Prédiction du chat suivie de l'événement
def _prediction_project(tmp_path: Path, lines, moments) -> Path:
    project = gta_project(tmp_path)
    write_moments(project, moments)
    write_chat(project, lines)
    return project


def test_a_confirmed_prediction_can_carry_a_chat_prediction_clip(tmp_path: Path) -> None:
    project = _prediction_project(tmp_path, [(200.0, 1, "he's gonna crash into that truck")],
                                  [moment(1, "crash_explosion", 205, 212, 222)])
    checks = predictions(project).checks
    assert [(c.verdict, c.event.moment_id) for c in checks] == [("confirmed", "gtam_0001")]
    message = find(build_messages(project), "he's gonna crash into that truck")

    candidates = build_candidates(project, GTA).candidates
    carrier = next(c for c in candidates if any("prédiction du chat confirmée" in r for r in c.qualify_reasons))
    assert carrier.start <= message.t <= carrier.end  # le message prédit est dans les bornes proposées
    write_plan(project, [clip(1, 196, 224)], [editorial(
        1, "CHAT_PREDICTION", 196, 207, 220, prediction={"message_id": message.id, "moment_id": "gtam_0001"},
        chat_quotes=[{"message_id": message.id, "text": message.text}], show_chat=True)])
    assert errors(project) == []


@pytest.mark.parametrize(("lines", "moments", "verdict"), [
    # la même idée tournait en boucle avant : pas spécifique
    ([(150.0 + i, 10 + i, "crash crash") for i in range(5)] + [(200.0, 1, "he's gonna crash into that truck")],
     [moment(1, "crash_explosion", 205, 212, 222)], "ambiguous"),
    # aucun événement correspondant dans l'horizon
    ([(200.0, 1, "he's gonna crash into that truck")], [moment(1, "discovery", 205, 212, 222)], "unconfirmed"),
    # moment correspondant mais pas encore regardé : pas de confirmation indépendante
    ([(200.0, 1, "he's gonna crash into that truck")], [moment(1, "crash_explosion", 205, 212, 222, assessor="none")],
     "ambiguous"),
    # événement après l'horizon de 60 s
    ([(200.0, 1, "he's gonna crash into that truck")], [moment(1, "crash_explosion", 270, 275, 285)], "unconfirmed"),
])
def test_an_unconfirmed_prediction_never_gives_a_chat_prediction_clip(tmp_path: Path, lines, moments,
                                                                      verdict: str) -> None:
    project = _prediction_project(tmp_path, lines, moments)
    check = next(c for c in predictions(project).checks if c.text == "he's gonna crash into that truck")
    assert check.verdict == verdict

    message = find(build_messages(project), "he's gonna crash into that truck")
    write_plan(project, [clip(1, 196, 224)], [editorial(
        1, "CHAT_PREDICTION", 196, 207, 220, prediction={"message_id": message.id, "moment_id": "gtam_0001"},
        chat_quotes=[{"message_id": message.id, "text": message.text}])])
    assert any("seule une prédiction confirmée" in p for p in errors(project))


def test_chat_prediction_without_a_checked_prediction_is_refused(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    write_plan(project, [clip(1, 196, 224)], [editorial(1, "CHAT_PREDICTION", 196, 207, 220)])

    assert any("CHAT_PREDICTION sans prédiction" in p for p in errors(project))


# 4. Réaction collective (et le même volume en spam, qui doit perdre)
def test_a_collective_reaction_qualifies_and_spam_does_not(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    lines = [(400.0 + i * 0.3, 100 + i, "LMAO no way") for i in range(12)]
    lines += [(450.0 + i * 0.02, 1, "LMAO no way") for i in range(200)]
    messages = write_chat(project, lines)

    candidates = build_candidates(project, GTA).candidates
    chat = [c for c in candidates if c.anchor == "chat"]
    assert len(chat) == 1 and chat[0].start <= 400 <= chat[0].end and chat[0].qualified
    assert not any(c.start <= 450 <= c.end for c in candidates if c is not chat[0])

    collective = find(messages, "LMAO no way", 400.0)
    spam = find(messages, "LMAO no way", 450.0)
    write_plan(project, [clip(1, 385, 410)], [editorial(1, "COMMUNITY_MOMENT", 385, 398, 405, show_chat=True,
                                                        chat_quotes=[{"message_id": collective.id,
                                                                      "text": collective.text}])])
    assert errors(project) == []
    write_plan(project, [clip(1, 445, 470)], [editorial(1, "COMMUNITY_MOMENT", 445, 449, 455, show_chat=True,
                                                        chat_quotes=[{"message_id": spam.id, "text": spam.text}])])
    assert any("chat sans valeur" in p for p in errors(project))


# 5. Message drôle auquel le streamer répond
def test_a_chat_question_the_streamer_answers_is_quoted_exactly(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    messages = write_chat(project, [(290.0, 7, "did your uncle really sell you a car?")])
    question = find(messages, "did your uncle really sell you a car?")

    candidates = build_candidates(project, GTA).candidates
    assert any(corr.kind == "question" and corr.ref == question.id for c in candidates for corr in c.correlations)

    exact = {"message_id": question.id, "text": question.text}
    write_plan(project, [clip(1, 286, 316)], [editorial(1, "CHAT_VS_STREAMER", 286, 300, 312, show_chat=True,
                                                        chat_quotes=[exact])])
    assert errors(project) == []
    rewritten = {"message_id": question.id, "text": "Did your uncle really sell you a car?"}
    write_plan(project, [clip(1, 286, 316)], [editorial(1, "CHAT_VS_STREAMER", 286, 300, 312, show_chat=True,
                                                        chat_quotes=[rewritten])])
    assert any("réécrite" in p for p in errors(project))


# 7. Facecam sans chat utile : aucun chat affiché
def test_useless_chat_is_never_shown_even_with_a_facecam(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    write_layout(project, facecam=True, approved=True)
    messages = write_chat(project, [])
    filler = find(messages, "just chatting here", 100.0)
    write_moments(project, [moment(1, "vehicle_stunt", 95, 105, 118)])

    quote = {"message_id": filler.id, "text": filler.text}
    write_plan(project, [clip(1, 95, 118)], [editorial(1, "CRAZY_GAMEPLAY", 95, 97, 110, show_chat=True,
                                                       chat_quotes=[quote])])
    assert any("chat sans valeur" in p for p in errors(project))
    write_plan(project, [clip(1, 95, 118)], [editorial(1, "CRAZY_GAMEPLAY", 95, 97, 110, needs_facecam=True)])
    assert errors(project) == []


# 8. Longue séquence à plusieurs moments : pas de chevauchement, le meilleur est retenu
def test_a_long_sequence_gives_non_overlapping_candidates_and_overlapping_clips_are_refused(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    write_moments(project, [moment(1, "police_chase", 500, 520, 540, interest=0.75),
                            moment(2, "crash_explosion", 530, 536, 548, interest=0.95),
                            moment(3, "vehicle_stunt", 552, 556, 566, interest=0.8)])

    result = build_candidates(project, GTA)

    spans = sorted((c.start, c.end) for c in result.candidates)
    assert all(a[1] <= b[0] for a, b in zip(spans, spans[1:]))
    best = next(c for c in result.candidates if "gtam_0002" in c.moment_ids)
    assert best.moment_ids[0] == "gtam_0002" and any("gtam_0001" in s for s in result.skipped)
    write_plan(project, [clip(1, 528, 550), clip(2, 545, 566)],
               [editorial(1, "CRAZY_GAMEPLAY", 528, 532, 548), editorial(2, "CRAZY_GAMEPLAY", 552, 554, 564)])
    assert any("chevauche" in p for p in errors(project))


# Autres blocages
def test_every_kept_clip_needs_an_editorial_entry_with_a_reason(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    write_plan(project, [clip(1, 100, 125), clip(2, 200, 225)], [editorial(1, "CRAZY_GAMEPLAY", 100, 102, 120)])
    assert any("clip_002: aucune entrée éditoriale" in p for p in errors(project))

    write_plan(project, [clip(1, 100, 125)], [editorial(1, "CRAZY_GAMEPLAY", 100, 102, 120, reason="")])
    assert any("reason" in p for p in errors(project))


def test_a_teaser_and_a_forbidden_claim_are_refused(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    write_plan(project, [clip(1, 100, 125, title="LEAKED GTA 6 footage")],
               [editorial(1, "CRAZY_GAMEPLAY", 100, 102, 120)])
    (project / "edit").mkdir(exist_ok=True)
    write_json_atomic(project / "edit" / "clip_001.edit.json", {"structure": {"teaser": {"start": "w_000010"}}})

    problems = errors(project)
    assert any("teaser" in p for p in problems) and any("allégation interdite" in p for p in problems)


def test_the_payoff_must_be_inside_the_clip(tmp_path: Path) -> None:
    project = gta_project(tmp_path)
    write_plan(project, [clip(1, 100, 115)], [editorial(1, "CRAZY_GAMEPLAY", 100, 102, 124)])
    assert any("payoff_end" in p for p in errors(project))


def test_the_natural_chat_delay_is_measured_not_assumed() -> None:
    events = [100.0, 200.0, 300.0, 400.0]
    messages = [chat_message(i, t, 900 + (i % 3), "chatting") for i, t in enumerate(range(0, 600, 7), start=1)]
    number = len(messages)
    for event in events:
        for author in range(10):
            number += 1
            messages.append(chat_message(number, event + 6 + author * 0.1, 100 + author, "LMAO"))

    delay = estimate_chat_delay(messages, events, DURATION, GTA.selection)

    assert delay.method == "cross_correlation" and delay.seconds == 6.0
    assert estimate_chat_delay(messages, events[:1], DURATION, GTA.selection).method == "default"


def build_messages(project: Path):
    from clipper.chat_ingest import load_messages
    return load_messages(project / "signals")
