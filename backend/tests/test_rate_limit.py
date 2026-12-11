from fastapi.testclient import TestClient
from backend.app.core.config import Settings
from backend.app.main import app
from backend.app.security import rate_limit


def test_request_limit():
    limiter = rate_limit.SlidingWindowLimiter()

    for _ in range(10):
        assert limiter.allow(10)[0] is True

    allowed, retry = limiter.allow(10)

    assert allowed is False
    assert retry > 0


def test_window_reset(monkeypatch):
    clock = [100.0]

    monkeypatch.setattr(
        rate_limit, "monotonic", lambda: clock[0]
    )

    limiter = rate_limit.SlidingWindowLimiter()

    assert limiter.allow(1)[0] is True
    assert limiter.allow(1)[0] is False

    clock[0] += 61

    assert limiter.allow(1)[0] is True


def test_api_rate_limit(monkeypatch):
    settings = Settings(
        agentguard_rate_limit_enabled=True,
        agentguard_rate_limit_requests=2
    )

    monkeypatch.setattr(
        rate_limit, "get_settings", lambda: settings
    )

    with TestClient(app) as client:
        for _ in range(2):
            response = client.post(
                "/v1/chat/auto", json={}
            )
            assert response.status_code == 422

        response = client.post(
            "/v1/chat/auto", json={}
        )

        assert response.status_code == 429
        assert "Retry-After" in response.headers

        assert client.get("/health").status_code == 200
