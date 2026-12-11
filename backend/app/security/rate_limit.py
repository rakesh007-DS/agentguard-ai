from collections import deque
from threading import Lock
from time import monotonic
from math import ceil

from starlette.responses import JSONResponse

from backend.app.core.config import get_settings


LIMITED_PATHS = {
    "/v1/chat/completions",
    "/v1/chat/auto",
    "/v1/agents/run",
    "/v1/agents/multi",
}


class SlidingWindowLimiter:

    def __init__(self):
        self.requests = deque()
        self.lock = Lock()

    def allow(self, limit, window=60):

        with self.lock:
            now = monotonic()

            while (
                self.requests
                and now - self.requests[0] >= window
            ):
                self.requests.popleft()

            if len(self.requests) >= limit:
                retry_after = ceil(
                    window - (now - self.requests[0])
                )
                return False, max(1, retry_after)

            self.requests.append(now)

            return True, 0


class RateLimitMiddleware:

    def __init__(self, app):
        self.app = app
        self.limiter = SlidingWindowLimiter()

    async def __call__(self, scope, receive, send):

        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"].rstrip("/") not in LIMITED_PATHS
        ):
            await self.app(scope, receive, send)
            return

        settings = get_settings()

        if not settings.agentguard_rate_limit_enabled:
            await self.app(scope, receive, send)
            return

        limit = settings.agentguard_rate_limit_requests

        if limit < 1:
            response = JSONResponse(
                {"detail": "Invalid rate limit configuration"},
                status_code=503
            )
            await response(scope, receive, send)
            return

        allowed, retry_after = self.limiter.allow(limit)

        if not allowed:
            response = JSONResponse(
                {"detail": "Rate limit exceeded"},
                status_code=429,
                headers={"Retry-After": str(retry_after)}
            )

            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
