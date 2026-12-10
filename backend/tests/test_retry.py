import asyncio
from unittest.mock import AsyncMock

import pytest

from backend.app.services.retry import execute_with_retry
from backend.app.providers.client import ProviderError


MESSAGES = [{"role": "user", "content": "Hello"}]


def test_retry_success():
    provider = AsyncMock()

    provider.chat.side_effect = [
        ProviderError("Temporary failure", retryable=True),
        {"content": "Success"}
    ]

    result = asyncio.run(
        execute_with_retry(
            provider, "test-model", MESSAGES,
            base_delay=0
        )
    )

    assert result["content"] == "Success"
    assert result["retry_count"] == 1
    assert provider.chat.await_count == 2


def test_permanent_error():
    provider = AsyncMock()

    provider.chat.side_effect = ProviderError(
        "Unauthorized",
        status_code=401
    )

    with pytest.raises(ProviderError):
        asyncio.run(
            execute_with_retry(
                provider, "test-model", MESSAGES,
                base_delay=0
            )
        )

    assert provider.chat.await_count == 1


def test_retry_exhausted():
    provider = AsyncMock()

    provider.chat.side_effect = ProviderError(
        "Unavailable",
        retryable=True
    )

    with pytest.raises(ProviderError):
        asyncio.run(
            execute_with_retry(
                provider, "test-model", MESSAGES,
                base_delay=0
            )
        )

    assert provider.chat.await_count == 2
