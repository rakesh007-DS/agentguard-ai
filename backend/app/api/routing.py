from fastapi import APIRouter, HTTPException

from backend.app.schemas.chat import AutoChatRequest
from backend.app.services.router import route_prompt
from backend.app.providers.registry import get_providers
from backend.app.providers.client import ProviderError


router = APIRouter(prefix="/v1", tags=["Routing"])


@router.post("/route")
def preview_route(request: AutoChatRequest):
    return route_prompt(request.prompt)


@router.post("/chat/auto")
async def automatic_chat(request: AutoChatRequest):

    decision = route_prompt(request.prompt)

    providers = get_providers()
    provider = providers[decision["provider"]]

    try:
        result = await provider.chat(
            model=decision["model"],
            messages=[
                {
                    "role": "user",
                    "content": request.prompt
                }
            ]
        )

        return {
            **result,
            "routing": decision
        }

    except ProviderError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error)
        ) from None
