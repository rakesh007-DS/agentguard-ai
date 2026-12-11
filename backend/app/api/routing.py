from time import perf_counter
from backend.app.services.cache import response_cache
import logging
import sqlite3

from fastapi import APIRouter, HTTPException
from starlette.concurrency import run_in_threadpool

from backend.app.schemas.chat import AutoChatRequest
from backend.app.services.router import route_prompt
from backend.app.ml.inference import predict_difficulty
from backend.app.services.fallback import execute_with_fallback
from backend.app.providers.registry import get_providers
from backend.app.providers.client import ProviderError
from backend.app.db.database import log_request

router = APIRouter(prefix="/v1", tags=["Routing"])
logger = logging.getLogger(__name__)


async def record_request(result, decision, status):
    try:
        return await run_in_threadpool(
            log_request, result, decision, status
        )
    except sqlite3.Error:
        logger.exception("Request logging failed")
        return None


@router.post("/route")
def preview_route(request: AutoChatRequest):
    decision = route_prompt(request.prompt)
    decision["ml_prediction"] = predict_difficulty(
        request.prompt
    )
    return decision


@router.post("/chat/auto")
async def automatic_chat(request: AutoChatRequest):
    start = perf_counter()
    decision = route_prompt(request.prompt)

    decision["ml_prediction"] = await run_in_threadpool(
        predict_difficulty, request.prompt
    )

    messages = [
        {"role": "user", "content": request.prompt}
    ]

    key = response_cache.make_key(
        decision["provider"],
        decision["model"],
        messages
    )

    cached = response_cache.get(key)

    if cached is not None:
        latency = round((perf_counter() - start) * 1000, 2)

        result = {
            **cached,
            "cache_hit": True,
            "usage": {
                "prompt_tokens": 0,
                "completion_tokens": 0,
                "total_tokens": 0
            },
            "latency_ms": latency,
            "total_latency_ms": latency,
            "fallback_used": False,
            "retry_count": 0,
            "attempts": []
        }

        request_id = await record_request(
            result, decision, "success"
        )

        return {
            **result,
            "request_id": request_id,
            "routing": decision
        }

    try:
        result = await execute_with_fallback(
            providers=get_providers(),
            decision=decision,
            messages=[
                {
                    "role": "user",
                    "content": request.prompt
                }
            ]
        )

    except ProviderError as error:
        await record_request(
            {
                "total_latency_ms": round(
                    (perf_counter() - start) * 1000, 2
                )
            },
            decision,
            "failed"
        )

        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from None

    result["cache_hit"] = False

    if (
        not result.get("fallback_used")
        and result.get("provider") == decision["provider"]
        and result.get("model") == decision["model"]
    ):
        response_cache.set(key, {
            "content": result["content"],
            "provider": result["provider"],
            "model": result["model"]
        })

    request_id = await record_request(
        result, decision, "success"
    )

    return {
        **result,
        "request_id": request_id,
        "routing": decision
    }
