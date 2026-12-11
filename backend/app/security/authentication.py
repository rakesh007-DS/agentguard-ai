import hmac
import base64
import binascii

from starlette.responses import JSONResponse
from starlette.requests import Request

from backend.app.security.sessions import (
    SESSION_COOKIE,
    validate_session,
)

from backend.app.core.config import get_settings


class AuthenticationMiddleware:

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):

        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        settings = get_settings()

        if not settings.agentguard_auth_required:
            await self.app(scope, receive, send)
            return

        if (
            scope["path"] == "/health"
            and scope["method"] == "GET"
        ):
            await self.app(scope, receive, send)
            return

        public_auth_routes = {
            ("/v1/auth/login", "POST"),
            ("/v1/auth/session", "GET"),
            ("/v1/auth/logout", "POST"),
        }

        if (scope["path"], scope["method"]) in public_auth_routes:
            await self.app(scope, receive, send)
            return

        request = Request(scope)

        if validate_session(request.cookies.get(SESSION_COOKIE)):
            await self.app(scope, receive, send)
            return

        expected = (
            settings.agentguard_access_key
            .get_secret_value()
            .encode()
        )

        if not expected:
            response = JSONResponse(
                {"detail": "Authentication unavailable"},
                status_code=503
            )
            await response(scope, receive, send)
            return

        headers = dict(scope.get("headers", []))
        authorization = headers.get(b"authorization", b"")

        scheme, _, credentials = authorization.partition(b" ")

        valid = False

        if scheme.lower() == b"bearer":
            valid = hmac.compare_digest(
                credentials, expected
            )

        elif scheme.lower() == b"basic":
            try:
                decoded = base64.b64decode(
                    credentials, validate=True
                )

                username, separator, password = (
                    decoded.partition(b":")
                )

                valid = (
                    separator == b":"
                    and username == b"agentguard"
                    and hmac.compare_digest(
                        password, expected
                    )
                )

            except (ValueError, binascii.Error):
                valid = False

        if not valid:
            response = JSONResponse(
                {"detail": "Authentication required"},
                status_code=401,
                headers={"Cache-Control": "no-store"}
            )

            await response(scope, receive, send)
            return

        await self.app(scope, receive, send)
