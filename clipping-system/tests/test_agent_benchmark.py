from clipper.agent_benchmark import coverage, covers, matches, selection


def test_a_span_covers_a_reference_only_when_it_holds_at_least_half_of_it() -> None:
    assert covers((0, 60), (40, 70)) and not covers((0, 50), (40, 70))


def test_a_clip_matches_a_reference_on_half_of_the_shorter_of_the_two() -> None:
    assert matches((100, 110), (90, 200)) and not matches((100, 120), (115, 140))


def test_coverage_counts_recall_over_references_and_precision_over_spans() -> None:
    result = coverage([(0, 60), (500, 520)], [(10, 40), (100, 130), (505, 515)])

    assert result == {"spans": 2, "recall": round(2 / 3, 3), "precision": 1.0}


def test_selection_measures_precision_recall_and_boundary_errors() -> None:
    refs, chosen = [(100, 130), (300, 340), (600, 630)], [(100, 130), (300, 340)]

    result = selection([(101, 131), (700, 720)], refs, chosen)

    assert result["precision_any"] == 0.5 and result["recall_selected"] == 0.5
    assert result["boundary_start_error_s"] == 1.0 and result["boundary_end_error_s"] == 1.0


def test_empty_inputs_give_none_rather_than_a_fake_score() -> None:
    assert coverage([], [(0, 10)])["precision"] is None
    assert selection([], [(0, 10)], [])["boundary_iou"] is None
