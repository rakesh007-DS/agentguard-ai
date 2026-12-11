import logging

from starlette.concurrency import run_in_threadpool

from backend.app.security.permissions import (
    check_tool_permission
)
from backend.app.security.events import (
    log_security_event
)


logger = logging.getLogger(__name__)


class ToolPermissionError(Exception):
    pass


async def enforce_tool_permission(tool_name):

    decision = check_tool_permission(tool_name)

    if decision["allowed"]:
        return decision

    event_type = (
        "approval_required"
        if decision["approval_required"]
        else "blocked_tool"
    )

    try:
        await run_in_threadpool(
            log_security_event,
            event_type,
            "agent_tool_execution",
            [decision["reason"]]
        )

    except Exception:
        logger.error("Security event logging failed")

    raise ToolPermissionError(decision["reason"])
