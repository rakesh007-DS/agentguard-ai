from unittest.mock import AsyncMock

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import routing
from backend.app.db import database
from backend.app.services.cache import response_cache


@pytest.fixture(autouse=True)
def isolated_cache(monkeypatch, tmp_path):
    monkeypatch.setattr(
        database, "DB_PATH", tmp_path / "test.db"
    )
    database.init_db()
    response_cache.clear()
    yield
    response_cache.clear()


def test_repeated_request_uses_cache(monkeypatch):
    provider = AsyncMock(return_value={
        "provider": "groq",
        "model": "openai/gpt-oss-20b",
        "content": "Rome",
        "usage": {
            "prompt_tokens": 78,
            "completion_tokens": 40,
            "total_tokens": 118
        },
        "fallback_used": False,
        "retry_count": 0,
        "total_latency_ms": 400
    })

    monkeypatch.setattr(
        routing, "execute_with_fallback", provider
    )
    monkeypatch.setattr(
        routing, "get_providers", lambda: {}
    )

    with TestClient(app) as client:
        payload = {
            "prompt": "What is the capital of Italy?"
        }

        first = client.post("/v1/chat/auto", json=payload)
        second = client.post("/v1/chat/auto", json=payload)

        assert first.status_code == 200
        assert second.status_code == 200
        assert first.json()["cache_hit"] is False
        assert second.json()["cache_hit"] is True
        assert second.json()["usage"]["total_tokens"] == 0
        assert first.json()["content"] == second.json()["content"]

        provider.assert_awaited_once()

        analytics = client.get(
            "/v1/monitoring/analytics"
        ).json()["summary"]

        assert analytics["total_requests"] == 2
        assert analytics["cache_hits"] == 1
        assert analytics["cache_hit_rate"] == 50
        assert analytics["total_tokens"] == 118

        cached = next(
            row for row in database.get_requests()
            if row["cache_hit"] == 1
        )

        assert cached["estimated_cost_usd"] == 0
