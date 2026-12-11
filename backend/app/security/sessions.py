import hashlib
import secrets
import threading
import time

SESSION_COOKIE = "agentguard_session"
SESSION_TTL = 3600

_sessions = {}
_lock = threading.Lock()


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def create_session():
    token = secrets.token_urlsafe(32)
    now = time.monotonic()

    with _lock:
        expired = [
            key for key, expiry in _sessions.items()
            if expiry <= now
        ]

        for key in expired:
            _sessions.pop(key, None)

        _sessions[token_hash(token)] = now + SESSION_TTL

    return token


def validate_session(token):
    if not token or len(token) > 256:
        return False

    key = token_hash(token)

    with _lock:
        expiry = _sessions.get(key, 0)

        if expiry <= time.monotonic():
            _sessions.pop(key, None)
            return False

        return True


def revoke_session(token):
    if token:
        with _lock:
            _sessions.pop(token_hash(token), None)
