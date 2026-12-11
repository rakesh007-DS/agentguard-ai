import json
import logging

from starlette.responses import JSONResponse
from starlette.concurrency import run_in_threadpool

from backend.app.security.firewall import inspect_prompt
from backend.app.security.events import log_security_event


logger = logging.getLogger(__name__)


PROTECTED_PATHS = {
    "/v1/chat/completions",
    "/v1/chat/auto",
    "/v1/agents/run",
    "/v1/agents/multi",
    "/v1/route"
}


class SecurityMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if (
            scope["type"] != "http"
            or scope["method"] != "POST"
            or scope["path"] not in PROTECTED_PATHS
        ):
            await self.app(scope, receive, send)
            return

        body = bytearray()

        while True:

            message = await receive()

            if message["type"] == "http.disconnect":
                return

            body.extend(message.get("body", b""))

            if len(body) > 5_000_000:

                response = JSONResponse(
                    {"detail": "Request too large"},
                    status_code=413
                )

                await response(scope, receive, send)
                return

            if not message.get("more_body", False):
                break

        findings = []

        try:
            payload = json.loads(body)
        except (ValueError, UnicodeError):
            payload = None

        def inspect(value):

            if isinstance(value, str):
                findings.extend(
                    inspect_prompt(value)["findings"]
                )

            elif isinstance(value, list):
                for item in value:
                    inspect(item)

            elif isinstance(value, dict):
                for item in value.values():
                    inspect(item)

        inspect(payload)

        if findings:

            findings = sorted(set(findings))

            try:
                await run_in_threadpool(
                    log_security_event,
                    "blocked_request",
                    scope["path"],
                    findings
                )
            except Exception:
                logger.error("Security event logging failed")

            response = JSONResponse(
                {
                    "detail": "Blocked by AgentGuard security policy",
                    "findings": findings
                },
                status_code=403
            )

            await response(scope, receive, send)
            return

        replayed = False

        async def replay():

            nonlocal replayed

            if not replayed:

                replayed = True

                return {
                    "type": "http.request",
                    "body": bytes(body),
                    "more_body": False
                }

            return await receive()

        await self.app(scope, replay, send)
