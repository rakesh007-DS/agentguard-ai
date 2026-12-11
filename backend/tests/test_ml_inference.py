from unittest.mock import Mock

from fastapi.testclient import TestClient

from backend.app.ml import inference
from backend.app.api import routing
from backend.app.main import app


def test_difficulty_prediction(monkeypatch):
    model = Mock()
    model.classes_ = [0, 1, 2]

    encoder = Mock()
    encoder.inverse_transform.return_value = [
        "easy", "hard", "medium"
    ]
    model.predict_proba.return_value = [
        [0.8, 0.1, 0.1]
    ]

    monkeypatch.setattr(
        inference, "load_model", lambda: {"model": model, "encoder": encoder}
    )

    result = inference.predict_difficulty(
        "What is the capital of France?"
    )

    assert result["available"] is True
    assert result["difficulty"] == "easy"
    assert result["confidence"] == 0.8
    assert result["mode"] == "shadow"


def test_missing_model(monkeypatch):
    def unavailable():
        raise FileNotFoundError()

    monkeypatch.setattr(
        inference, "load_model", unavailable
    )

    result = inference.predict_difficulty("Hello")

    assert result["available"] is False


def test_shadow_does_not_override_router(monkeypatch):
    monkeypatch.setattr(
        routing,
        "predict_difficulty",
        lambda prompt: {
            "available": True,
            "mode": "shadow",
            "difficulty": "hard",
            "suggested_model": "openai/gpt-oss-120b"
        }
    )

    with TestClient(app) as client:
        response = client.post(
            "/v1/route",
            json={"prompt": "Hello"}
        )

    assert response.status_code == 200

    result = response.json()

    assert result["model"] == "openai/gpt-oss-20b"
    assert result["ml_prediction"]["difficulty"] == "hard"
