from clipper.audit import compare_transcripts, format_differences, prompt_from


def words(*items: tuple[str, float, float]) -> list[dict]:
    return [{"id": f"w_{i:06d}", "word": text, "start": start, "end": start + 0.3, "probability": p}
            for i, (text, start, p) in enumerate(items, 1)]


def test_identical_transcripts_report_no_difference_even_with_other_punctuation_and_case() -> None:
    current = words(("Bro,", 0.0, 0.9), ("yeah", 0.4, 0.9))

    assert compare_transcripts(current, [("bro", 0.0), ("Yeah.", 0.4)]) == []


def test_a_replaced_word_is_reported_with_its_probability_and_position() -> None:
    current = words(("the", 0.0, 0.9), ("best", 1.0, 0.9), ("friend", 1.4, 0.13), ("of", 1.8, 0.9), ("league", 2.2, 0.9))
    second = [("the", 0.0), ("best", 1.0), ("player", 1.4), ("in", 1.8), ("league", 2.2)]

    [difference] = compare_transcripts(current, second)

    assert difference.kind == "replace" and difference.current == "friend of" and difference.second == "player in"
    assert difference.word_id == "w_000003" and difference.probability == 0.13


def test_words_heard_only_by_one_pass_are_reported_as_deleted_or_inserted() -> None:
    current = words(("oh", 0.0, 0.9), ("shit", 0.5, 0.06), ("maybe", 1.0, 0.9))

    [deleted] = compare_transcripts(current, [("oh", 0.0), ("maybe", 1.0)])
    [inserted] = compare_transcripts(words(("so", 0.0, 0.9)), [("so", 0.0), ("yeah", 0.4)])

    assert (deleted.kind, deleted.current) == ("delete", "shit")
    assert (inserted.kind, inserted.second) == ("insert", "yeah")


def test_the_report_lines_name_the_clip_and_each_difference() -> None:
    current = words(("a", 0.0, 0.9), ("b", 1.0, 0.2))
    lines = format_differences("clip_001", compare_transcripts(current, [("a", 0.0), ("c", 1.0)]))

    assert lines[0] == "clip_001 : 1 différence(s) avec la seconde passe"
    assert "« b »" in lines[1] and "« c »" in lines[1]
    assert format_differences("clip_002", []) == ["clip_002 : les deux passes concordent"]


def test_the_glossary_becomes_a_prompt_and_an_empty_glossary_none() -> None:
    assert "Wemby" in prompt_from(["Trae Young", "Wemby"])
    assert prompt_from([]) is None
