import asyncio
from unittest.mock import AsyncMock

import pytest

from backend.app.agents import structured
from backend.app.providers.client import ProviderError


def test_valid_structured_plan(monkeypatch):
    provider = AsyncMock()

    provider.chat.return_value = {
        "content": '{"tool":null,"arguments":{}}'
    }

    monkeypatch.setattr(
        structured,
        "get_providers",
        lambda: {"groq": provider}
    )

    result = asyncio.run(
        structured.generate_structured_plan([])
    )

    assert result["tool"] is None
    assert provider.chat.await_count == 1


def test_invalid_json_recovery(monkeypatch):
    provider = AsyncMock()

    provider.chat.side_effect = [
        {"content": "Invalid JSON"},
        {"content": '{"tool":null,"arguments":{}}'}
    ]

    monkeypatch.setattr(
        structured,
        "get_providers",
        lambda: {"groq": provider}
    )

    result = asyncio.run(
        structured.generate_structured_plan([])
    )

    assert result["tool"] is None
    assert provider.chat.await_count == 2


def test_provider_fallback(monkeypatch):
    groq = AsyncMock()
    openrouter = AsyncMock()

    groq.chat.side_effect = ProviderError(
        "Provider unavailable"
    )

    openrouter.chat.return_value = {
        "content": '{"tool":null,"arguments":{}}'
    }

    monkeypatch.setattr(
        structured,
        "get_providers",
        lambda: {
            "groq": groq,
            "openrouter": openrouter
        }
    )

    result = asyncio.run(
        structured.generate_structured_plan([])
    )

    assert result["tool"] is None
    assert openrouter.chat.await_count == 1


def test_all_planners_fail(monkeypatch):
    provider = AsyncMock()

    provider.chat.return_value = {
        "content": "Invalid JSON"
    }

    monkeypatch.setattr(
        structured,
        "get_providers",
        lambda: {
            "groq": provider,
            "openrouter": provider
        }
    )

    with pytest.raises(ProviderError):
        asyncio.run(
            structured.generate_structured_plan([])
        )

    assert provider.chat.await_count == 6
