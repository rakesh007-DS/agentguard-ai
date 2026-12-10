import asyncio
import logging

from fastapi import APIRouter, HTTPException

from backend.app.schemas.chat import AutoChatRequest
from backend.app.agents.engine import run_agent


router = APIRouter(
    prefix="/v1/agents",
    tags=["Agents"]
)

logger = logging.getLogger(__name__)


@router.post("/run")
async def execute_agent(request: AutoChatRequest):
    try:
        return await asyncio.wait_for(
            run_agent(request.prompt),
            timeout=150
        )

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Agent execution timed out"
        ) from None

    except Exception:
        logger.exception("Agent execution failed")

        raise HTTPException(
            status_code=502,
            detail="Agent execution failed"
        ) from None
