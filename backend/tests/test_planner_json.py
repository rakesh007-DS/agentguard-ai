import pytest

from backend.app.agents.planner import parse_plan


def test_markdown_json():
    result = parse_plan(
        '```json\n'
        '{"tool":"calculator","arguments":{}}'
        '\n```'
    )
    assert result["tool"] == "calculator"


def test_plain_code_fence():
    result = parse_plan(
        '```\n'
        '{"tool":null,"arguments":{}}'
        '\n```'
    )
    assert result["tool"] is None


def test_json_whitespace():
    result = parse_plan(
        '  {"tool":null,"arguments":{}}  '
    )
    assert result["tool"] is None


def test_unknown_fenced_tool():
    with pytest.raises(ValueError):
        parse_plan(
            '```json\n'
            '{"tool":"execute_shell","arguments":{}}'
            '\n```'
        )


def test_invalid_response():
    with pytest.raises(ValueError):
        parse_plan("This is not JSON")
