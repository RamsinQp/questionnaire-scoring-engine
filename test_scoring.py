"""Small repeatable checks for the scoring functions."""

from scoring import (
    apply_reverse_scoring,
    calculate_subscale_scores,
    calculate_total,
    parse_answer,
    reverse_score,
    validate_answer,
)


def test_calculate_total_adds_all_answers():
    answers = {
        "item_1": 3,
        "item_2": 1,
        "item_3": 4,
        "item_4": 0,
        "item_5": 2,
    }

    assert calculate_total(answers) == 10


def test_parse_answer_rejects_non_numeric_text():
    assert parse_answer("hello") is None


def test_parse_answer_rejects_blank_text():
    assert parse_answer("") is None


def test_calculate_total_returns_zero_for_empty_answers():
    assert calculate_total({}) == 0


def test_validate_answer_rejects_number_outside_range():
    try:
        validate_answer(5, 0, 4)
    except ValueError:
        return
    raise AssertionError("Expected an out-of-range answer to raise ValueError.")


def test_reverse_score_flips_answer_in_range():
    assert reverse_score(1, 0, 4) == 3


def test_subscale_scores_after_reverse_scoring():
    answers = {"item_1": 3, "item_2": 1, "item_3": 4, "item_4": 0, "item_5": 2}
    scored_answers = apply_reverse_scoring(answers, ["item_5"], 0, 4)
    subscales = {"planning": ["item_1", "item_2"], "review": ["item_3", "item_4", "item_5"]}

    assert calculate_subscale_scores(scored_answers, subscales) == {
        "planning": 4,
        "review": 6,
    }


if __name__ == "__main__":
    test_calculate_total_adds_all_answers()
    test_parse_answer_rejects_non_numeric_text()
    test_parse_answer_rejects_blank_text()
    test_calculate_total_returns_zero_for_empty_answers()
    test_validate_answer_rejects_number_outside_range()
    test_reverse_score_flips_answer_in_range()
    test_subscale_scores_after_reverse_scoring()
    print("Scoring and validation checks passed.")
