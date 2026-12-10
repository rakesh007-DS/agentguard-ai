import pytest

from backend.app.services.pricing import estimate_cost


def test_cost_calculation(monkeypatch):
    monkeypatch.setenv("GPT_OSS_20B_INPUT_PRICE", "0.10")
    monkeypatch.setenv("GPT_OSS_20B_OUTPUT_PRICE", "0.50")

    cost = estimate_cost(
        "groq",
        "openai/gpt-oss-20b",
        1000,
        500
    )

    assert cost == pytest.approx(0.00035)


def test_unknown_model():
    assert estimate_cost(
        "unknown", "unknown", 100, 100
    ) is None


def test_missing_pricing(monkeypatch):
    monkeypatch.delenv(
        "GPT_OSS_20B_INPUT_PRICE", raising=False
    )
    monkeypatch.delenv(
        "GPT_OSS_20B_OUTPUT_PRICE", raising=False
    )

    assert estimate_cost(
        "groq", "openai/gpt-oss-20b", 100, 100
    ) is None


def test_free_model(monkeypatch):
    monkeypatch.setenv("FLINT_INPUT_PRICE", "0")
    monkeypatch.setenv("FLINT_OUTPUT_PRICE", "0")

    assert estimate_cost(
        "openrouter",
        "recursive/flint-v1.1:free",
        100,
        100
    ) == 0


@pytest.fixture(autouse=True)
def isolate_pricing_config(monkeypatch):
    monkeypatch.setattr(
        "backend.app.services.pricing.dotenv_values",
        lambda *args, **kwargs: {}
    )
