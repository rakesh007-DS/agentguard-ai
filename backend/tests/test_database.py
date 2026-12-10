import pytest

from backend.app.db import database
from backend.app.services.analytics import get_analytics


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    monkeypatch.setattr(
        database,
        "DB_PATH",
        tmp_path / "test.db"
    )
    database.init_db()


def test_empty_database(test_db):
    assert database.get_requests() == []


def test_log_request(test_db):
    request_id = database.log_request(
        {
            "provider": "groq",
            "model": "test-model",
            "usage": {"total_tokens": 100},
            "total_latency_ms": 400,
            "fallback_used": False,
            "retry_count": 0
        },
        {"complexity": "simple"}
    )

    rows = database.get_requests()

    assert len(rows) == 1
    assert rows[0]["id"] == request_id
    assert rows[0]["total_tokens"] == 100


def test_empty_analytics(test_db):
    result = get_analytics()

    assert result["summary"]["total_requests"] == 0
    assert result["summary"]["success_rate"] is None


def test_analytics(test_db):
    database.log_request(
        {
            "provider": "groq",
            "model": "test-model",
            "usage": {"total_tokens": 100},
            "total_latency_ms": 400
        },
        {"complexity": "simple"}
    )

    database.log_request(
        {},
        {"complexity": "complex"},
        status="failed"
    )

    result = get_analytics()

    assert result["summary"]["total_requests"] == 2
    assert result["summary"]["success_rate"] == 50
    assert result["summary"]["total_tokens"] == 100
    assert len(result["model_usage"]) == 1
