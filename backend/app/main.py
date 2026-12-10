from fastapi import FastAPI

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
        "data": []
    }
