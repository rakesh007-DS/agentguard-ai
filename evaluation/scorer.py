import re
import unicodedata
from decimal import Decimal, InvalidOperation


def normalize_answer(answer):

    text = unicodedata.normalize("NFKC", str(answer))
    text = text.strip().casefold()
    text = re.sub(r"\s+", " ", text)

    return text.rstrip(".!?").strip()


def normalize_numeric(answer, unit=None, variable=None):

    text = normalize_answer(answer)

    if text.startswith(r"\(") and text.endswith(r"\)"):
        text = text[2:-2].strip()

    if text.startswith("$") and text.endswith("$"):
        text = text[1:-1].strip()

    if variable:
        text = re.sub(
            rf"^{re.escape(variable.casefold())}\s*=\s*",
            "",
            text
        )

    if unit:
        text = re.sub(
            rf"\s+{re.escape(unit.casefold())}$",
            "",
            text
        )

    if re.fullmatch(
        r"[+-]?\d{1,3}(,\d{3})+(\.\d+)?",
        text
    ):
        text = text.replace(",", "")

    try:
        number = Decimal(text)

        if number.is_finite():
            return number

    except InvalidOperation:
        pass

    return None


def score_answer(predicted, expected, unit=None, variable=None):

    if predicted is None or expected is None:
        return 0

    predicted_text = normalize_answer(predicted)
    expected_text = normalize_answer(expected)

    if not predicted_text or not expected_text:
        return 0

    if predicted_text == expected_text:
        return 1

    predicted_number = normalize_numeric(
        predicted, unit, variable
    )

    expected_number = normalize_numeric(
        expected, unit, variable
    )

    return int(
        predicted_number is not None
        and expected_number is not None
        and predicted_number == expected_number
    )


def score_question(predicted, question):

    answers = [
        question["expected_answer"],
        *question.get("accepted_answers", [])
    ]

    return max(
        score_answer(
            predicted,
            expected,
            unit=question.get("unit"),
            variable=question.get("variable")
        )
        for expected in answers
    )
