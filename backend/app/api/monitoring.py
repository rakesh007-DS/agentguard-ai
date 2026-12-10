from fastapi import APIRouter, Query

from backend.app.db.database import get_requests

router = APIRouter(
    prefix="/v1/monitoring",
    tags=["Monitoring"]
)


@router.get("/requests")
def request_history(
    limit: int = Query(default=50, ge=1, le=500)
):
    requests = get_requests(limit)

    return {
        "count": len(requests),
        "data": requests
    }


from backend.app.services.analytics import get_analytics


@router.get("/analytics")
def analytics():
    return get_analytics()
