from fastapi import APIRouter

from backend.app.services.circuit_breaker import breakers


router = APIRouter(
    prefix="/v1/monitoring",
    tags=["Monitoring"]
)


@router.get("/providers")
def provider_status():
    return {
        name: breaker.status()
        for name, breaker in breakers.items()
    }
