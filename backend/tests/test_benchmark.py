import asyncio
from unittest.mock import AsyncMock

from evaluation.runner import evaluate_question
from evaluation.metrics import summarize_results
from backend.app.providers.client import ProviderError


QUESTION = {
    "id": "Q001",
    "category": "general",
    "difficulty": "easy",
    "prompt": "What is the capital of France?",
    "expected_answer": "Paris"
}


def test_correct_prediction():

    provider = AsyncMock()

    provider.chat.return_value = {
        "content": "Paris",
        "usage": {}
    }

    result = asyncio.run(
        evaluate_question(
            QUESTION,
            "always_cheap",
            {"groq": provider}
        )
    )

    assert result["score"] == 1
    assert result["status"] == "success"


def test_incorrect_prediction():

    provider = AsyncMock()

    provider.chat.return_value = {
        "content": "London",
        "usage": {}
    }

    result = asyncio.run(
        evaluate_question(
            QUESTION,
            "always_cheap",
            {"groq": provider}
        )
    )

    assert result["score"] == 0


def test_provider_failure():

    provider = AsyncMock()

    provider.chat.side_effect = ProviderError(
        "Provider unavailable"
    )

    result = asyncio.run(
        evaluate_question(
            QUESTION,
            "always_cheap",
            {"groq": provider}
        )
    )

    assert result["score"] == 0
    assert result["status"] == "failed"


def test_summary_metrics():

    results = [
        {
            "strategy": "always_cheap",
            "score": 1,
            "status": "success",
            "latency_ms": 200,
            "estimated_cost_usd": 0.001
        },
        {
            "strategy": "always_cheap",
            "score": 0,
            "status": "success",
            "latency_ms": 400,
            "estimated_cost_usd": 0.002
        }
    ]

    summary = summarize_results(
        results
    )["always_cheap"]

    assert summary["accuracy_percent"] == 50
    assert summary["average_latency_ms"] == 300
    assert summary["total_estimated_cost_usd"] == 0.003


def test_empty_results():

    assert summarize_results([]) == {}
