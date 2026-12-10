import asyncio

from backend.app.providers.client import ProviderError


async def execute_with_retry(
    provider,
    model: str,
    messages: list[dict],
    max_retries: int = 1,
    base_delay: float = 1.0
):
    for attempt in range(max_retries + 1):
        try:
            result = await provider.chat(
                model=model,
                messages=messages
            )

            return {
                **result,
                "retry_count": attempt
            }

        except ProviderError as error:
            if not error.retryable or attempt == max_retries:
                raise

            delay = base_delay * (2 ** attempt)
            await asyncio.sleep(delay)
