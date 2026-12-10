import logging
from time import perf_counter

from backend.app.providers.client import ProviderError
from backend.app.services.retry import execute_with_retry
from backend.app.services.circuit_breaker import breakers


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

        breaker = breakers[provider_name]

        if not breaker.allow_request():
            attempts.append({
                "provider": provider_name,
                "model": model,
                "status": "skipped",
                "reason": "Circuit breaker open"
            })
            continue

        try:
            result = await execute_with_retry(
                provider=providers[provider_name],
                model=model,
                messages=messages,
                max_retries=1
            )

            breaker.record_success()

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

            if error.retryable:
                breaker.record_failure()
            else:
                breaker.release_probe()

            attempts.append({
                "provider": provider_name,
                "model": model,
                "status": "failed",
                "error": str(error)
            })

            if error.status_code in {400, 413, 422}:
                raise

        finally:
            breaker.release_probe()

    logging.getLogger(__name__).error(
        "Provider execution failed: %s", attempts
    )
    raise ProviderError("All available providers failed")
