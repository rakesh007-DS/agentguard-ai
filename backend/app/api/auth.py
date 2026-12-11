import hmac
import threading
import time
from collections import deque

from fastapi import APIRouter, Request
from pydantic import BaseModel, Field
from starlette.responses import JSONResponse

from backend.app.core.config import get_settings
from backend.app.security.sessions import (
    SESSION_COOKIE,
    SESSION_TTL,
    create_session,
    validate_session,
    revoke_session,
)

router = APIRouter(
    prefix="/v1/auth",
    tags=["Authentication"]
)

_attempts = deque()
_lock = threading.Lock()


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=100)
    password: str = Field(min_length=1, max_length=512)


@router.post("/login")
def login(data: LoginRequest, request: Request):
    now = time.monotonic()

    with _lock:
        while _attempts and now - _attempts[0] >= 60:
            _attempts.popleft()

        if len(_attempts) >= 5:
            return JSONResponse(
                {"detail": "Too many login attempts"},
                status_code=429,
                headers={"Retry-After": "60"}
            )

        _attempts.append(now)

    settings = get_settings()
    expected = settings.agentguard_access_key.get_secret_value()

    if not expected:
        return JSONResponse(
            {"detail": "Authentication unavailable"},
            status_code=503
        )

    valid = (
        data.username == "agentguard"
        and hmac.compare_digest(
            data.password.encode(),
            expected.encode()
        )
    )

    if not valid:
        return JSONResponse(
            {"detail": "Invalid credentials"},
            status_code=401,
            headers={"Cache-Control": "no-store"}
        )

    revoke_session(request.cookies.get(SESSION_COOKIE))

    token = create_session()

    response = JSONResponse(
        {"authenticated": True},
        headers={"Cache-Control": "no-store"}
    )

    response.set_cookie(
        key=SESSION_COOKIE,
        value=token,
        max_age=SESSION_TTL,
        httponly=True,
        secure=True,
        samesite="strict",
        path="/"
    )

    return response


@router.get("/session")
def session(request: Request):
    valid = validate_session(
        request.cookies.get(SESSION_COOKIE)
    )

    return JSONResponse(
        {"authenticated": valid},
        status_code=200 if valid else 401,
        headers={"Cache-Control": "no-store"}
    )


@router.post("/logout")
def logout(request: Request):
    revoke_session(
        request.cookies.get(SESSION_COOKIE)
    )

    response = JSONResponse(
        {"authenticated": False},
        headers={"Cache-Control": "no-store"}
    )

    response.delete_cookie(
        SESSION_COOKIE,
        path="/",
        secure=True,
        httponly=True,
        samesite="strict"
    )

    return response
