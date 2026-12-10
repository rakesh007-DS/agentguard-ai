from backend.app.services.router import route_prompt


def test_simple_prompt():
    result = route_prompt("Hello")
    assert result["complexity"] == "simple"
    assert result["model"] == "openai/gpt-oss-20b"


def test_complex_prompt():
    result = route_prompt("Debug this Python algorithm")
    assert result["complexity"] == "complex"
    assert result["model"] == "openai/gpt-oss-120b"


def test_long_prompt():
    result = route_prompt("word " * 160)
    assert result["complexity"] == "complex"


def test_case_insensitive():
    result = route_prompt("DEBUG my code")
    assert result["complexity"] == "complex"


def test_code_prompt():
    result = route_prompt("```python\nprint(1)\n```")
    assert result["complexity"] == "complex"


def test_keyword_boundary():
    result = route_prompt("improve my English")
    assert result["complexity"] == "simple"
