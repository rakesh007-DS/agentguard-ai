import pytest

from backend.app.mcp.tools import (
    calculate,
    system_information
)


def test_addition():
    assert calculate(10, 5, "add")["result"] == 15


def test_subtraction():
    assert calculate(10, 5, "subtract")["result"] == 5


def test_multiplication():
    assert calculate(10, 5, "multiply")["result"] == 50


def test_division():
    assert calculate(10, 5, "divide")["result"] == 2


def test_division_by_zero():
    with pytest.raises(ValueError):
        calculate(10, 0, "divide")


def test_invalid_operation():
    with pytest.raises(ValueError):
        calculate(10, 5, "invalid")


def test_system_information():
    result = system_information()
    assert result["name"] == "AgentGuard AI"
    assert result["status"] == "running"
