from pathlib import Path

import pytest
from typer.testing import CliRunner

from clipper.chat_features import FEATURES_FILE, analyse_messages, compute_chat_features, lexicon_regex
from clipper.chat_models import PredictionCandidate
from clipper.cli import app
from clipper.gta_config import load_gta_config
from clipper.jsonio import read_json
from clipper.project import load_project
from tests.agent_project import DURATION, build_project, segments, words_of
from tests.chat_fixtures import Builder

REPO = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def config():
    return load_gta_config(REPO / "config").chat


def test_one_spammer_never_outweighs_a_collective_reaction(config) -> None:
    chat = Builder()
    chat.background(0, DURATION)
    for i in range(200):
        chat.add(100 + i * 0.02, 1, "LOL")
    for author in range(12):
        chat.add(300 + author * 0.3, 100 + author, "lol")

    features = analyse_messages(chat.sorted(), DURATION, config)

    # 12 rieurs + 1 auteur du bavardage de fond ; le spammeur (200 messages) ne fait aucun pic
    assert [(p.start, p.unique_authors) for p in features.peaks] == [(300.0, 13)]
    assert features.peaks[0].reaction_authors.laugh == 12 and features.peaks[0].dominant_reaction == "laugh"
    assert features.stats.spam_messages >= 198


def test_reactions_count_viewers_not_messages(config) -> None:
    chat = Builder()
    chat.background(0, DURATION)
    for i in range(50):
        chat.add(400 + i * 0.05, 1, "LOOOOL")
    for author in range(6):
        chat.add(401 + author * 0.4, 200 + author, "WTF no way")

    peak = analyse_messages(chat.sorted(), DURATION, config).peaks[0]

    assert peak.reaction_authors.laugh == 1 and peak.reaction_authors.shock == 6
    assert peak.dominant_reaction == "shock" and peak.unique_authors == 8  # + 1 auteur du bavardage de fond
    assert peak.top_author_share > 0.8


def test_a_steadily_busy_chat_has_no_peak(config) -> None:
    chat = Builder()
    for window in range(int(DURATION / 5)):
        for author in range(8):
            chat.add(window * 5 + author * 0.5, author, "lol nice")

    assert analyse_messages(chat.sorted(), DURATION, config).peaks == ()


def test_a_question_counts_as_answered_only_when_the_streamer_echoes_it(config) -> None:
    chat = Builder()
    asked = chat.add(290, 1, "did your uncle really sell you a car?")
    ignored = chat.add(291, 2, "what graphics settings are you using?")
    chat.add(292, 3, "???")

    features = analyse_messages(chat.sorted(), DURATION, config, words_of(segments()))

    assert features.stats.questions == 2
    assert [q.text for q in features.answered_questions] == [asked.text]
    answer = features.answered_questions[0]
    assert 290 < answer.answered_at <= 350 and answer.answer_word_id.startswith("w_")
    assert set(answer.shared_terms) >= {"uncle", "sell"} and ignored.text not in {q.text for q in
                                                                                  features.answered_questions}


def test_prediction_candidates_need_an_anticipation_and_a_game_action(config) -> None:
    chat = Builder()
    chat.add(10, 1, "he crashed again lol")
    chat.add(20, 2, "he's gonna crash into that truck")
    chat.add(25, 3, "watch him get arrested")
    chat.add(30, 4, "nice car")
    chat.add(35, 5, "crash crash crash")

    predictions = analyse_messages(chat.sorted(), DURATION, config).predictions

    assert [(p.text, p.actions) for p in predictions] == [("he's gonna crash into that truck", ("crash",)),
                                                          ("watch him get arrested", ("arrest",))]
    assert predictions[0].prior_similar == 1 and predictions[0].horizon_end == 80.0
    assert "verdict" not in PredictionCandidate.model_fields


@pytest.mark.parametrize(("text", "found"), [("loooool", True), ("LMAOOO", True), ("lollipop", False),
                                             ("ooof", True), ("of course", False)])
def test_lexicon_tolerates_repeated_letters_but_not_other_words(text: str, found: bool) -> None:
    assert bool(lexicon_regex(["lol", "lmao", "oof"]).search(text)) is found


def test_without_chat_the_chain_continues(tmp_path: Path, config) -> None:
    project = build_project(tmp_path)

    features = compute_chat_features(project, config)

    assert not features.available and "chat import" in features.reason
    assert read_json(project / "signals" / FEATURES_FILE)["available"] is False
    assert load_project(project).stages["chat_features"].details["available"] is False
    result = CliRunner().invoke(app, ["chat", "analyze", str(project)])
    assert result.exit_code == 0 and "continue sans chat" in result.output
