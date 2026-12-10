import asyncio
import base64

import pytest

from unittest.mock import AsyncMock
from backend.app.integrations import github
from backend.app.agents.planner import parse_plan


def test_invalid_repository():
    with pytest.raises(ValueError):
        github.validate_repository("../bad", "repo")


def test_repository_info(monkeypatch):
    monkeypatch.setattr(
        github,
        "github_get",
        AsyncMock(return_value={
            "full_name": "owner/repo",
            "language": "Python",
            "stargazers_count": 10
        })
    )

    result = asyncio.run(
        github.repository_info("owner", "repo")
    )

    assert result["name"] == "owner/repo"
    assert result["stars"] == 10


def test_repository_files(monkeypatch):
    monkeypatch.setattr(
        github,
        "github_get",
        AsyncMock(return_value=[{
            "name": "README.md",
            "path": "README.md",
            "type": "file",
            "size": 100
        }])
    )

    result = asyncio.run(
        github.repository_files("owner", "repo")
    )

    assert result[0]["name"] == "README.md"


def test_read_file(monkeypatch):
    content = base64.b64encode(
        b"print('Hello')"
    ).decode()

    monkeypatch.setattr(
        github,
        "github_get",
        AsyncMock(return_value={
            "type": "file",
            "size": 14,
            "encoding": "base64",
            "content": content
        })
    )

    result = asyncio.run(
        github.repository_read_file(
            "owner", "repo", "main.py"
        )
    )

    assert result["content"] == "print('Hello')"


def test_sensitive_file_blocked():
    with pytest.raises(ValueError):
        asyncio.run(
            github.repository_read_file(
                "owner", "repo", ".env"
            )
        )


def test_github_tool_allowed():
    result = parse_plan(
        '{"tool":"github_read_file","arguments":{}}'
    )

    assert result["tool"] == "github_read_file"


def test_large_file_blocked(monkeypatch):
    monkeypatch.setattr(
        github,
        "github_get",
        AsyncMock(return_value={
            "type": "file",
            "size": 50000
        })
    )

    with pytest.raises(ValueError):
        asyncio.run(
            github.repository_read_file(
                "owner", "repo", "large.py"
            )
        )
