import pytest

from backend.app.ml.classifier import (
    build_classifier,
    train_classifier,
    predict_success
)


def test_build_classifier():

    model = build_classifier()

    assert "tfidf" in model.named_steps
    assert "classifier" in model.named_steps


def test_train_classifier():

    model = train_classifier(
        [
            "simple addition",
            "basic multiplication",
            "complex algorithm",
            "advanced reasoning"
        ],
        [1, 1, 0, 0]
    )

    assert set(model.classes_) == {0, 1}


def test_predict_probability():

    model = train_classifier(
        [
            "simple addition",
            "basic multiplication",
            "complex algorithm",
            "advanced reasoning"
        ],
        [1, 1, 0, 0]
    )

    probability = predict_success(
        model, "simple multiplication"
    )

    assert 0 <= probability <= 1


def test_reject_single_class():

    with pytest.raises(ValueError):

        train_classifier(
            ["Question one", "Question two"],
            [1, 1]
        )


def test_reject_mismatched_data():

    with pytest.raises(ValueError):

        train_classifier(
            ["Question one", "Question two"],
            [1]
        )
