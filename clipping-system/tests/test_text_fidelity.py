from clipper.text_fidelity import check_texts, motion_texts

SPOKEN = ["So we go up there and we fly. And nobody believed me, that is 9,700 views in one day."]


def test_the_exact_words_are_accepted():
    errors, warnings = check_texts("t", ["We fly"], SPOKEN)

    assert not errors and not warnings


def test_case_contraction_and_plural_are_secondary():
    errors, _ = check_texts("t", ["that's believes"], SPOKEN)

    assert not errors


def test_fuzzy_alone_covers_a_light_truncation():
    errors, _ = check_texts("t", ["one view"], SPOKEN)

    assert not errors
    assert not errors


def test_numbers_say_the_same_thing_written_differently():
    for shown, said in [("$9,700", "nine thousand seven hundred"), ("700", "seven hundred"),
                        ("twenty thousand people", "twenty thousand people")]:
        assert not check_texts("t", [shown], [said])[0]


def test_a_real_omission_is_an_error_that_names_the_words():
    errors, warnings = check_texts("carte c01", ["WE FLY HIGH"], SPOKEN)

    assert warnings == [] and errors and "high" in errors[0] and "paraphrase" in errors[0]
    assert "carte c01" in errors[0]


def test_a_declared_paraphrase_stays_a_warning():
    errors, warnings = check_texts("carte c01", ["WE FLY HIGH"], SPOKEN, paraphrase=True)

    assert not errors and warnings and "high" in warnings[0]


def test_two_wrong_words_are_reported_together():
    errors, _ = check_texts("t", ["hello there, sailors"], ["we fly and we fall"])

    assert errors and "hello" in errors[0] and "sailors" in errors[0]


def test_motion_texts_picks_the_strict_fields_only():
    params = {"title": "Plan", "items": [{"label": "Go up", "at_s": 0.2}, {"label": "Fly", "at_s": 1.5}]}

    assert motion_texts("checklist", params) == ["Go up", "Fly"]
    assert motion_texts("headline_wipe", {"lines": ["WE FLY"], "kicker": "VLOG"}) == ["WE FLY"]
    assert motion_texts("paper_cut", {"title": "WE FLY", "subtitle": "and me"}) == ["WE FLY", "and me"]
    assert motion_texts("laser_show", {"text": "nope"}) == []
    assert motion_texts("unknown_motion", {"items": [{"label": "x"}]}) == []
