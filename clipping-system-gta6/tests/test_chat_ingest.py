import json
from pathlib import Path

import pytest

from clipper.chat_ingest import AUTHOR_TABLE, CHAT_FILE, REPORT_FILE, ChatError, import_chat, load_messages, precision_of
from clipper.project import load_project
from tests.agent_project import build_project
from tests.chat_fixtures import (
    MEMBERSHIP,
    PAID,
    emoji_run,
    text_run,
    ticker_line,
    twitch_comment,
    write_twitch,
    write_youtube,
    youtube_line,
)

TRICKY = ["  LOOOL  ", "Ça va ? 😂", "<b>not html</b> & \"quotes\"", "tab\there", "WAIT…WHAT", "l", "日本語のコメント"]


@pytest.fixture
def project(tmp_path: Path) -> Path:
    return build_project(tmp_path)


def youtube_source(tmp_path: Path) -> Path:
    lines = [
        youtube_line(12_345, "Alice Real", "UC_alice", [text_run("he's gonna crash "), emoji_run("😂", ":joy:")]),
        youtube_line(5_000, "Bob Real", "UC_bob", [text_run("first!")]),
        youtube_line(13_000, "Alice Real", "UC_alice", [text_run("told you "), emoji_run("UCx/abc", ":yt-pog:", True)]),
        youtube_line(14_000, "Carol Real", "UC_carol", [text_run("thanks for the stream")], renderer=PAID),
        youtube_line(15_000, "Dan Real", "UC_dan", None, renderer=MEMBERSHIP),
        ticker_line(16_000),
        youtube_line(-2_000, "Early Real", "UC_early", [text_run("waiting room")]),
        youtube_line(700_000, "Late Real", "UC_late", [text_run("after the end")]),
        youtube_line(13_000, "Alice Real", "UC_alice", [text_run("told you ")], message_id="id-13000-UC_alice"),
        "{not json",
    ]
    return write_youtube(tmp_path / "chat.live_chat.json", lines)


def test_a_youtube_replay_imports_as_valid_anonymised_messages_in_time_order(project: Path, tmp_path: Path) -> None:
    report = import_chat(project, youtube_source(tmp_path))

    messages = load_messages(project / "signals")
    assert [m.id for m in messages] == ["c_000001", "c_000002", "c_000003", "c_000004"]
    assert [m.t for m in messages] == [5.0, 12.345, 13.0, 14.0]
    assert {m.t_precision_s for m in messages} == {0.001}
    assert messages[1].text == "he's gonna crash 😂" and messages[1].emotes == ("😂",)
    assert messages[2].text == "told you :yt-pog:" and messages[3].kind == "paid"
    assert messages[1].author == messages[2].author != messages[0].author
    assert report.source_format == "youtube_live_chat" and report.platform == "youtube"
    assert report.messages == 4 and report.authors == 3
    assert report.skipped == {"action_sans_message": 1, "apres_la_fin": 1, "avant_le_debut": 1, "doublon": 1,
                              "ligne_illisible": 1, "membership_sans_texte": 1}
    assert "chat_imported" in load_project(project).stages


def test_real_names_and_channel_ids_stay_in_the_private_table_only(project: Path, tmp_path: Path) -> None:
    import_chat(project, youtube_source(tmp_path))

    public = (project / "signals" / CHAT_FILE).read_text(encoding="utf-8") + \
        (project / "signals" / REPORT_FILE).read_text(encoding="utf-8")
    assert not any(secret in public for secret in ("Alice", "Bob", "Carol", "UC_alice", "UC_bob"))
    table = json.loads((project / "signals" / AUTHOR_TABLE).read_text(encoding="utf-8"))
    assert {entry["name"] for entry in table["authors"].values()} == {"Alice Real", "Bob Real", "Carol Real"}


def test_aliases_are_stable_across_imports_and_differ_with_another_salt(project: Path, tmp_path: Path) -> None:
    source = youtube_source(tmp_path)
    import_chat(project, source)
    first = [m.author for m in load_messages(project / "signals")]
    import_chat(project, source)
    assert [m.author for m in load_messages(project / "signals")] == first

    other = build_project(tmp_path / "other")
    import_chat(other, source, salt="another-salt")
    assert [m.author for m in load_messages(other / "signals")] != first


@pytest.mark.parametrize("fmt", ["youtube", "twitch", "csv"])
def test_message_text_is_never_rewritten(project: Path, tmp_path: Path, fmt: str) -> None:
    if fmt == "youtube":
        source = write_youtube(tmp_path / "c.live_chat.json",
                               [youtube_line(1000 * (i + 1), f"u{i}", f"UC{i}", [text_run(text)])
                                for i, text in enumerate(TRICKY)])
    elif fmt == "twitch":
        source = write_twitch(tmp_path / "c.json", [twitch_comment(str(i + 1), f"u{i}", str(i), text)
                                                    for i, text in enumerate(TRICKY)])
    else:
        rows = ["time,author,text"] + [f'{i + 1},u{i},"{text.replace(chr(34), chr(34) * 2)}"'
                                       for i, text in enumerate(TRICKY)]
        source = tmp_path / "c.csv"
        source.write_text("\n".join(rows) + "\n", encoding="utf-8")

    import_chat(project, source)

    assert [m.text for m in load_messages(project / "signals")] == TRICKY


def test_twitch_comments_keep_their_measured_timestamp_precision(project: Path, tmp_path: Path) -> None:
    source = write_twitch(tmp_path / "vod.json", [
        twitch_comment("12", "Kappa_Fan", "11", "KEKW he fell", [{"text": "KEKW", "emoticon": {"emoticon_id": "1"}},
                                                                  {"text": " he fell", "emoticon": None}]),
        twitch_comment("12.5", "Other", "22", None, [{"text": "no ", "emoticon": None},
                                                       {"text": "way", "emoticon": None}]),
        twitch_comment("12.345", "Third", "33", "W"),
    ])

    report = import_chat(project, source)

    messages = load_messages(project / "signals")
    assert report.source_format == "twitch_comments" and report.platform == "twitch"
    assert [(m.t, m.t_precision_s) for m in messages] == [(12.0, 1.0), (12.345, 0.001), (12.5, 0.1)]
    assert messages[0].emotes == ("KEKW",) and messages[2].text == "no way"
    assert report.precision_counts == {"0.001": 1, "0.1": 1, "1": 1}


def test_csv_and_json_files_import_with_clock_or_seconds(project: Path, tmp_path: Path) -> None:
    csv_file = tmp_path / "chat.csv"
    csv_file.write_text("Timestamp,Username,Message\n0:01:02,ann,first\n62.25,bob,second\n", encoding="utf-8")
    import_chat(project, csv_file)
    assert [(m.t, m.t_precision_s, m.platform) for m in load_messages(project / "signals")] == [
        (62.0, 1.0, "file"), (62.25, 0.01, "file")]

    json_file = tmp_path / "chat_export.json"
    json_file.write_text('[{"time": 3.5, "user": "ann", "text": "hey"}, {"time": 4, "user": "bob", "text": "yo"}]',
                         encoding="utf-8")
    report = import_chat(project, json_file)
    assert report.source_format == "json"
    assert [(m.t, m.t_precision_s) for m in load_messages(project / "signals")] == [(3.5, 0.1), (4.0, 1.0)]


def test_a_file_without_the_needed_columns_is_refused(project: Path, tmp_path: Path) -> None:
    bad = tmp_path / "bad.csv"
    bad.write_text("when,who\n1,ann\n", encoding="utf-8")
    with pytest.raises(ChatError, match="colonnes introuvables"):
        import_chat(project, bad)


def test_without_a_chat_source_the_import_explains_what_to_do(project: Path) -> None:
    with pytest.raises(ChatError, match="--file"):
        import_chat(project)


def test_the_downloaded_youtube_replay_is_found_without_a_path(project: Path) -> None:
    write_youtube(project / "signals" / "chat.live_chat.json", [youtube_line(2000, "A", "UCa", [text_run("hi")])])
    assert import_chat(project).messages == 1


@pytest.mark.parametrize(("text", "expected"), [("12", 1.0), ("12.5", 0.1), ("12.345", 0.001), ("12.34567", 0.001),
                                                ("03", 1.0)])
def test_precision_is_read_from_the_written_timestamp(text: str, expected: float) -> None:
    assert precision_of(text) == expected
