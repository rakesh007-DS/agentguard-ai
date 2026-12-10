import pytest

from backend.app.agents.planner import parse_plan


def test_valid_tool():
    result = parse_plan(
        '{"tool":"calculator","arguments":{"a":5,"b":2}}'
    )
    assert result["tool"] == "calculator"


def test_no_tool():
    result = parse_plan(
        '{"tool":null,"arguments":{}}'
    )
    assert result["tool"] is None


def test_unknown_tool():
    with pytest.raises(ValueError):
        parse_plan(
            '{"tool":"unknown_tool","arguments":{}}'
        )


def test_invalid_json():
    with pytest.raises(ValueError):
        parse_plan("invalid JSON")


def test_invalid_arguments():
    with pytest.raises(ValueError):
        parse_plan(
            '{"tool":"calculator","arguments":[]}'
        )
