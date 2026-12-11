from starlette.responses import JSONResponse

TRUSTED_ORIGINS = {
    "https://agentguard-ai.com",
    "http://localhost:3002",
    "http://127.0.0.1:3002",
}


class CSRFProtectionMiddleware:
    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope.get("headers", []))
            method = scope.get("method", "GET")
            origin = headers.get(b"origin", b"").decode(
                "latin-1"
            )

            if method not in {"GET", "HEAD", "OPTIONS"}:
                if (
                    origin and origin not in TRUSTED_ORIGINS
                ) or headers.get(b"sec-fetch-site") == b"cross-site":
                    response = JSONResponse(
                        {"detail": "Cross-origin request blocked"},
                        status_code=403
                    )
                    await response(scope, receive, send)
                    return

        await self.app(scope, receive, send)
