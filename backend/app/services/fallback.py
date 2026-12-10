from time import perf_counter

from backend.app.providers.client import ProviderError


async def execute_with_fallback(
    providers: dict,
    decision: dict,
    messages: list[dict]
):
    start = perf_counter()

    candidates = [
        (
            decision["provider"],
            decision["model"]
        ),
        (
            "openrouter",
            "recursive/flint-v1.1:free"
        )
    ]

    attempts = []

    for provider_name, model in candidates:
        try:
            result = await providers[provider_name].chat(
                model=model,
                messages=messages
            )

            attempts.append({
                "provider": provider_name,
                "model": model,
                "status": "success"
            })

            return {
                **result,
                "fallback_used": len(attempts) > 1,
                "attempts": attempts,
                "total_latency_ms": round(
                    (perf_counter() - start) * 1000, 2
                )
            }

        except ProviderError:
            attempts.append({
                "provider": provider_name,
                "model": model,
                "status": "failed"
            })

    raise ProviderError("All available providers failed")
