import asyncio
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from backend.app.agents import multi_engine


def setup_agent(monkeypatch, plans):

    tool = Mock()
    tool.model_dump.return_value = {
        "name": "calculator"
    }

    result = Mock()
    result.isError = False
    result.model_dump.return_value = {
        "result": 100
    }

    session = SimpleNamespace(
        list_tools=AsyncMock(
            return_value=SimpleNamespace(tools=[tool])
        ),
        call_tool=AsyncMock(return_value=result)
    )

    @asynccontextmanager
    async def fake_connection():
        yield session

    monkeypatch.setattr(
        multi_engine, "connect_mcp", fake_connection
    )

    monkeypatch.setattr(
        multi_engine,
        "plan_next_step",
        AsyncMock(side_effect=plans)
    )

    monkeypatch.setattr(
        multi_engine,
        "get_providers",
        lambda: {}
    )

    monkeypatch.setattr(
        multi_engine,
        "execute_with_fallback",
        AsyncMock(return_value={
            "content": "Finished",
            "provider": "groq",
            "model": "test-model"
        })
    )

    return session


def test_multiple_steps(monkeypatch):

    session = setup_agent(monkeypatch, [
        {"tool": "calculator", "arguments": {"a": 25}},
        {"tool": "calculator", "arguments": {"a": 100}},
        {"tool": None, "arguments": {}}
    ])

    result = asyncio.run(
        multi_engine.run_multi_agent("Calculate")
    )

    assert result["steps_executed"] == 2
    assert result["completed"] is True
    assert session.call_tool.await_count == 2


def test_duplicate_prevention(monkeypatch):

    plan = {
        "tool": "calculator",
        "arguments": {"a": 25}
    }

    session = setup_agent(monkeypatch, [plan, plan])

    result = asyncio.run(
        multi_engine.run_multi_agent("Calculate")
    )

    assert result["steps_executed"] == 1
    assert result["completed"] is False
    assert session.call_tool.await_count == 1


def test_step_limit(monkeypatch):

    session = setup_agent(monkeypatch, [
        {
            "tool": "calculator",
            "arguments": {"a": i}
        }
        for i in range(5)
    ])

    result = asyncio.run(
        multi_engine.run_multi_agent("Calculate")
    )

    assert result["steps_executed"] == 5
    assert result["completed"] is False
    assert session.call_tool.await_count == 5
