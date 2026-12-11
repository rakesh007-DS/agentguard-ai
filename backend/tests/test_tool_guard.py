import asyncio
from unittest.mock import patch

import pytest

from backend.app.security.tool_guard import (
    enforce_tool_permission,
    ToolPermissionError
)


def test_allowed_tool_execution():

    result = asyncio.run(
        enforce_tool_permission("calculator")
    )

    assert result["allowed"] is True


def test_blocked_tool_execution():

    with patch(
        "backend.app.security.tool_guard.log_security_event"
    ) as log:

        with pytest.raises(ToolPermissionError):

            asyncio.run(
                enforce_tool_permission("delete_database")
            )

        log.assert_called_once()


def test_approval_required_tool():

    with patch(
        "backend.app.security.tool_guard.log_security_event"
    ) as log:

        with pytest.raises(
            ToolPermissionError,
            match="Human approval required"
        ):

            asyncio.run(
                enforce_tool_permission(
                    "github_create_pull_request"
                )
            )

        log.assert_called_once()


def test_logging_failure_still_blocks_tool():

    with patch(
        "backend.app.security.tool_guard.log_security_event",
        side_effect=RuntimeError("Database unavailable")
    ):

        with pytest.raises(ToolPermissionError):

            asyncio.run(
                enforce_tool_permission("delete_database")
            )
