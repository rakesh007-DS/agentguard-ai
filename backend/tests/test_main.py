from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["name"] == "AgentGuard AI"


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_list_models():
    response = client.get("/v1/models")
    assert response.status_code == 200
    assert isinstance(response.json()["data"], list)


def test_unknown_endpoint():
    response = client.get("/unknown")
    assert response.status_code == 404
