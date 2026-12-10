import asyncio
from contextlib import asynccontextmanager
from unittest.mock import AsyncMock, MagicMock

from backend.app.agents import multi_engine
from backend.app.providers.client import ProviderError


def test_preserve_results_when_summary_fails(monkeypatch):

    tool = MagicMock()
    tool.model_dump.return_value = {"name": "calculator"}

    session = AsyncMock()
    session.list_tools.return_value = MagicMock(
        tools=[tool]
    )

    output = MagicMock()
    output.isError = False
    output.model_dump.return_value = {"result": 100}

    session.call_tool.return_value = output

    @asynccontextmanager
    async def fake_mcp():
        yield session

    planner = AsyncMock(side_effect=[
        {
            "tool": "calculator",
            "arguments": {
                "a": 25,
                "b": 4,
                "operation": "multiply"
            }
        },
        {"tool": None, "arguments": {}}
    ])

    monkeypatch.setattr(
        multi_engine, "connect_mcp", fake_mcp
    )

    monkeypatch.setattr(
        multi_engine, "plan_next_step", planner
    )

    monkeypatch.setattr(
        multi_engine, "get_providers", lambda: {}
    )

    monkeypatch.setattr(
        multi_engine,
        "execute_with_fallback",
        AsyncMock(
            side_effect=ProviderError("Provider unavailable")
        )
    )

    result = asyncio.run(
        multi_engine.run_multi_agent("Calculate 25 * 4")
    )

    assert result["completed"] is False
    assert result["steps_executed"] == 1
    assert result["trace"][0]["output"]["result"] == 100
    assert result["provider"] is None
