import time

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.api import auth
from backend.app.security import authentication, sessions
from backend.app.core.config import Settings


@pytest.fixture
def client(monkeypatch):
    settings = Settings(
        agentguard_auth_required=True,
        agentguard_access_key="test-password-only",
        agentguard_rate_limit_enabled=False
    )

    monkeypatch.setattr(
        authentication, "get_settings", lambda: settings
    )
    monkeypatch.setattr(
        auth, "get_settings", lambda: settings
    )

    auth._attempts.clear()
    sessions._sessions.clear()

    with TestClient(
        app, base_url="https://testserver"
    ) as client:
        yield client

    auth._attempts.clear()
    sessions._sessions.clear()


def login(client):
    return client.post("/v1/auth/login", json={
        "username": "agentguard",
        "password": "test-password-only"
    })


def test_unauthorized_access(client):
    response = client.get("/v1/models")
    assert response.status_code == 401
    assert "www-authenticate" not in response.headers


def test_invalid_login(client):
    response = client.post("/v1/auth/login", json={
        "username": "agentguard",
        "password": "wrong-password"
    })
    assert response.status_code == 401


def test_successful_login(client):
    response = login(client)
    assert response.status_code == 200
    assert client.get("/v1/models").status_code == 200


def test_secure_cookie(client):
    response = login(client)
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "secure" in cookie
    assert "samesite=strict" in cookie


def test_session_verification(client):
    assert client.get("/v1/auth/session").status_code == 401
    login(client)
    assert client.get("/v1/auth/session").status_code == 200


def test_logout(client):
    login(client)
    token = client.cookies.get(sessions.SESSION_COOKIE)

    assert client.post("/v1/auth/logout").status_code == 200
    assert not sessions.validate_session(token)
    assert client.get("/v1/models").status_code == 401


def test_expired_session(client):
    login(client)
    token = client.cookies.get(sessions.SESSION_COOKIE)

    sessions._sessions[sessions.token_hash(token)] = (
        time.monotonic() - 1
    )

    assert client.get("/v1/models").status_code == 401


def test_login_rate_limit(client):
    for _ in range(5):
        response = client.post("/v1/auth/login", json={
            "username": "agentguard",
            "password": "wrong-password"
        })
        assert response.status_code == 401

    assert login(client).status_code == 429
