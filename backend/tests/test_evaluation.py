import pytest

from evaluation.scorer import score_answer


@pytest.mark.parametrize(
    "predicted, expected, score",
    [
        ("Paris", "Paris", 1),
        ("paris", "Paris", 1),
        (" Paris. ", "Paris", 1),
        ("London", "Paris", 0),
        ("100", "100", 1),
        ("100.0", "100", 1),
        ("101", "100", 0),
        ("O(log n)", "O(log n)", 1),
        ("O(n)", "O(log n)", 0),
        ("", "Paris", 0),
        (None, "Paris", 0),
        ("6000", "600", 0),
        ("NaN", "100", 0)
    ]
)
def test_score_answer(predicted, expected, score):

    assert score_answer(predicted, expected) == score


@pytest.mark.parametrize(
    "predicted, expected, unit, variable, score",
    [
        ("3 minutes", "3", "minutes", None, 1),
        ("96 euros", "96", "euros", None, 1),
        ("x = 5", "5", None, "x", 1),
        (r"\(x = 5\)", "5", None, "x", 1),
        ("4 minutes", "3", "minutes", None, 0),
        ("3 hours", "3", "minutes", None, 0),
        ("y = 5", "5", None, "x", 0),
        ("96 dollars", "96", "euros", None, 0),
        ("The answer is not 5", "5", None, "x", 0),
        ("35", "5", None, None, 0)
    ]
)
def test_numeric_answer_formats(
    predicted, expected, unit, variable, score
):

    assert score_answer(
        predicted,
        expected,
        unit=unit,
        variable=variable
    ) == score


@pytest.mark.parametrize(
    "predicted, expected, score",
    [
        ("184,756", "184756", 1),
        ("1,000", "1000", 1),
        ("184,755", "184756", 0),
        ("18,4756", "184756", 0)
    ]
)
def test_formatted_numbers(predicted, expected, score):

    assert score_answer(predicted, expected) == score


def test_accepted_answers():

    from evaluation.scorer import score_question

    question = {
        "expected_answer": "Moon",
        "accepted_answers": ["The Moon"]
    }

    assert score_question("The Moon.", question) == 1
    assert score_question("Mars", question) == 0


def test_bits_unit():

    from evaluation.scorer import score_question

    question = {
        "expected_answer": "8",
        "unit": "bits"
    }

    assert score_question("8 bits", question) == 1
    assert score_question("8 bytes", question) == 0
