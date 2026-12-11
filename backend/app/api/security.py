from fastapi import APIRouter, Query

from backend.app.security.events import get_security_events


router = APIRouter(
    prefix="/v1/security",
    tags=["Security"]
)


@router.get("/events")
def security_events(
    limit: int = Query(default=50, ge=1, le=500)
):

    events = get_security_events(limit)

    return {
        "count": len(events),
        "events": events
    }
