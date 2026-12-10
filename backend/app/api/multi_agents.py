import asyncio
import logging

from fastapi import APIRouter, HTTPException
from backend.app.schemas.chat import AutoChatRequest
from backend.app.agents.multi_engine import run_multi_agent


router = APIRouter(
    prefix="/v1/agents",
    tags=["Agents"]
)

logger = logging.getLogger(__name__)


@router.post("/multi")
async def execute_multi_agent(request: AutoChatRequest):

    try:
        return await asyncio.wait_for(
            run_multi_agent(request.prompt),
            timeout=150
        )

    except TimeoutError:
        raise HTTPException(
            status_code=504,
            detail="Agent execution timed out"
        ) from None

    except Exception:
        logger.exception("Multi-step agent failed")

        raise HTTPException(
            status_code=502,
            detail="Multi-step agent execution failed"
        ) from None
