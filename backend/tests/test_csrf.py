from fastapi.testclient import TestClient
from backend.app.main import app

client = TestClient(app)


def test_untrusted_origin():
    response = client.post(
        "/v1/route",
        headers={"Origin": "https://untrusted.example"},
        json={"prompt": "Hello"}
    )
    assert response.status_code == 403


def test_cross_site_request():
    response = client.post(
        "/v1/auth/logout",
        headers={"Sec-Fetch-Site": "cross-site"}
    )
    assert response.status_code == 403


def test_trusted_origin():
    response = client.post(
        "/v1/route",
        headers={"Origin": "https://agentguard-ai.com"},
        json={"prompt": "Hello"}
    )
    assert response.status_code == 200
