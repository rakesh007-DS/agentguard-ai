from fastapi import FastAPI

from backend.app.api.chat import router as chat_router
from backend.app.core.models import MODEL_CATALOG


app = FastAPI(
    title="AgentGuard AI",
    description="Intelligent Control Plane for AI Agents",
    version="0.1.0"
)


@app.get("/", tags=["System"])
def root():
    return {
        "name": "AgentGuard AI",
        "version": "0.1.0",
        "status": "running",
        "description": "AI Agent Control Plane"
    }


@app.get("/health", tags=["System"])
def health():
    return {
        "status": "healthy",
        "service": "agentguard-api"
    }


@app.get("/v1/models", tags=["Models"])
def list_models():
    return {
        "object": "list",
        "data": MODEL_CATALOG
    }


app.include_router(chat_router)


from backend.app.api.routing import router as routing_router

app.include_router(routing_router)


from backend.app.api.monitoring import router as monitoring_router

app.include_router(monitoring_router)


from backend.app.api.provider_health import (
    router as provider_health_router
)

app.include_router(provider_health_router)


from backend.app.api.agents import router as agents_router

app.include_router(agents_router)


from backend.app.api.multi_agents import router as multi_agents_router

app.include_router(multi_agents_router)


# AgentGuard security integration
from backend.app.security.middleware import SecurityMiddleware
from backend.app.api.security import router as security_router

app.add_middleware(SecurityMiddleware)
app.include_router(security_router)


# Human approval workflow
from backend.app.api.approvals import router as approvals_router

app.include_router(approvals_router)


# API access protection
from backend.app.security.authentication import (
    AuthenticationMiddleware
)

from backend.app.security.rate_limit import RateLimitMiddleware

app.add_middleware(RateLimitMiddleware)
app.add_middleware(AuthenticationMiddleware)


# Administrator session authentication
from backend.app.api.auth import router as auth_router

app.include_router(auth_router)


from backend.app.security.csrf import CSRFProtectionMiddleware

app.add_middleware(CSRFProtectionMiddleware)
