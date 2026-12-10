from time import perf_counter

from backend.app.providers.client import ProviderError
from backend.app.services.retry import execute_with_retry


async def execute_with_fallback(
    providers: dict,
    decision: dict,
    messages: list[dict]
):
    start = perf_counter()

    candidates = [
        (decision["provider"], decision["model"]),
        ("openrouter", "recursive/flint-v1.1:free")
    ]

    candidates = list(dict.fromkeys(candidates))
    attempts = []

    for provider_name, model in candidates:
        try:
            result = await execute_with_retry(
                provider=providers[provider_name],
                model=model,
                messages=messages,
                max_retries=1
            )

            attempts.append({
                "provider": provider_name,
                "model": model,
                "status": "success",
                "retry_count": result["retry_count"]
            })

            return {
                **result,
                "fallback_used": len(attempts) > 1,
                "attempts": attempts,
                "total_latency_ms": round(
                    (perf_counter() - start) * 1000, 2
                )
            }

        except ProviderError as error:
            attempts.append({
                "provider": provider_name,
                "model": model,
                "status": "failed",
                "error": str(error)
            })

            if error.status_code in {400, 413, 422}:
                raise

    raise ProviderError("All available providers failed")
