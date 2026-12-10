from unittest.mock import AsyncMock, patch

from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.providers.client import ProviderError


client = TestClient(app)

PAYLOAD = {
    "provider": "groq",
    "model": "openai/gpt-oss-20b",
    "messages": [
        {
            "role": "user",
            "content": "Hello"
        }
    ]
}


def test_chat_success():
    provider = AsyncMock()

    provider.chat.return_value = {
        "provider": "groq",
        "model": "openai/gpt-oss-20b",
        "content": "Hello!",
        "usage": {"total_tokens": 10},
        "latency_ms": 100
    }

    with patch(
        "backend.app.api.chat.get_providers",
        return_value={"groq": provider}
    ):
        response = client.post(
            "/v1/chat/completions",
            json=PAYLOAD
        )

    assert response.status_code == 200
    assert response.json()["content"] == "Hello!"
    provider.chat.assert_awaited_once()


def test_invalid_provider():
    payload = {**PAYLOAD, "provider": "unknown"}

    response = client.post(
        "/v1/chat/completions",
        json=payload
    )

    assert response.status_code == 422


def test_empty_messages():
    payload = {**PAYLOAD, "messages": []}

    response = client.post(
        "/v1/chat/completions",
        json=payload
    )

    assert response.status_code == 422


def test_provider_failure():
    provider = AsyncMock()
    provider.chat.side_effect = ProviderError(
        "Provider unavailable"
    )

    with patch(
        "backend.app.api.chat.get_providers",
        return_value={"groq": provider}
    ):
        response = client.post(
            "/v1/chat/completions",
            json=PAYLOAD
        )

    assert response.status_code == 502
