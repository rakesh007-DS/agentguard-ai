import asyncio
from unittest.mock import AsyncMock

import pytest

from backend.app.services.fallback import execute_with_fallback
from backend.app.providers.client import ProviderError


DECISION = {
    "provider": "groq",
    "model": "openai/gpt-oss-20b"
}

MESSAGES = [
    {"role": "user", "content": "Hello"}
]


def test_primary_success():
    groq = AsyncMock()
    backup = AsyncMock()

    groq.chat.return_value = {
        "provider": "groq",
        "content": "Hello!"
    }

    result = asyncio.run(
        execute_with_fallback(
            {"groq": groq, "openrouter": backup},
            DECISION,
            MESSAGES
        )
    )

    assert result["fallback_used"] is False
    assert len(result["attempts"]) == 1
    backup.chat.assert_not_awaited()


def test_fallback_success():
    groq = AsyncMock()
    backup = AsyncMock()

    groq.chat.side_effect = ProviderError("Unavailable")

    backup.chat.return_value = {
        "provider": "openrouter",
        "content": "Hello from backup!"
    }

    result = asyncio.run(
        execute_with_fallback(
            {"groq": groq, "openrouter": backup},
            DECISION,
            MESSAGES
        )
    )

    assert result["fallback_used"] is True
    assert result["provider"] == "openrouter"
    assert len(result["attempts"]) == 2


def test_all_providers_fail():
    groq = AsyncMock()
    backup = AsyncMock()

    groq.chat.side_effect = ProviderError("Unavailable")
    backup.chat.side_effect = ProviderError("Unavailable")

    with pytest.raises(ProviderError):
        asyncio.run(
            execute_with_fallback(
                {"groq": groq, "openrouter": backup},
                DECISION,
                MESSAGES
            )
        )
