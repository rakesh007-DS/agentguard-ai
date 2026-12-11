import pytest

from fastapi.testclient import TestClient
from pydantic import SecretStr

from backend.app.main import app
from backend.app.core.config import Settings
from backend.app.security import authentication


@pytest.fixture
def client(monkeypatch):
    settings = Settings(
        agentguard_auth_required=True,
        agentguard_access_key=SecretStr("test-key")
    )

    monkeypatch.setattr(
        authentication,
        "get_settings",
        lambda: settings
    )

    with TestClient(app) as client:
        yield client


def test_public_health(client):
    assert client.get("/health").status_code == 200


def test_missing_credentials(client):
    assert client.get("/v1/models").status_code == 401


def test_invalid_credentials(client):
    response = client.get(
        "/v1/models",
        headers={"Authorization": "Bearer wrong-key"}
    )
    assert response.status_code == 401


def test_valid_bearer_token(client):
    response = client.get(
        "/v1/models",
        headers={"Authorization": "Bearer test-key"}
    )
    assert response.status_code == 200


def test_valid_basic_auth(client):
    response = client.get(
        "/v1/models",
        auth=("agentguard", "test-key")
    )
    assert response.status_code == 200


def test_monitoring_protected(client):
    response = client.get("/v1/monitoring/analytics")
    assert response.status_code == 401


def test_agent_execution_protected(client):
    response = client.post(
        "/v1/agents/multi",
        json={"prompt": "Hello"}
    )
    assert response.status_code == 401


def test_missing_server_key(client, monkeypatch):
    settings = Settings(
        agentguard_auth_required=True,
        agentguard_access_key=SecretStr("")
    )

    monkeypatch.setattr(
        authentication,
        "get_settings",
        lambda: settings
    )

    assert client.get("/v1/models").status_code == 503
