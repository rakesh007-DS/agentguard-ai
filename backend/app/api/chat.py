from fastapi import APIRouter, HTTPException

from backend.app.schemas.chat import ChatRequest
from backend.app.providers.registry import get_providers
from backend.app.providers.client import ProviderError


router = APIRouter(prefix="/v1", tags=["Chat"])


@router.post("/chat/completions")
async def chat_completion(request: ChatRequest):

    providers = get_providers()
    provider = providers[request.provider]

    try:
        result = await provider.chat(
            model=request.model,
            messages=[
                message.model_dump()
                for message in request.messages
            ]
        )

        return result

    except ProviderError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from None
