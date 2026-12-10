import re
from urllib.parse import quote

import httpx


BASE_URL = "https://api.github.com"


def validate_repository(owner, repo):
    for value in (owner, repo):
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", value):
            raise ValueError("Invalid repository name")

        if value in {".", ".."}:
            raise ValueError("Invalid repository name")


async def github_get(path, params=None):
    async with httpx.AsyncClient(timeout=15.0) as client:
        response = await client.get(
            f"{BASE_URL}/{path}",
            params=params,
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "AgentGuard-AI"
            }
        )

        response.raise_for_status()
        return response.json()


async def repository_info(owner, repo):
    validate_repository(owner, repo)

    data = await github_get(f"repos/{owner}/{repo}")

    return {
        "name": data["full_name"],
        "description": data.get("description"),
        "language": data.get("language"),
        "stars": data.get("stargazers_count"),
        "forks": data.get("forks_count"),
        "default_branch": data.get("default_branch"),
        "open_issues": data.get("open_issues_count"),
        "url": data.get("html_url")
    }


async def repository_files(owner, repo, path=""):
    validate_repository(owner, repo)

    if any(part in {".", ".."} for part in path.split("/")):
        raise ValueError("Invalid file path")

    data = await github_get(
        f"repos/{owner}/{repo}/contents/{quote(path, safe='/')}"
    )

    if not isinstance(data, list):
        raise ValueError("Path must be a directory")

    return [
        {
            "name": item["name"],
            "path": item["path"],
            "type": item["type"],
            "size": item.get("size")
        }
        for item in data[:100]
    ]


async def repository_issues(owner, repo):
    validate_repository(owner, repo)

    data = await github_get(
        f"repos/{owner}/{repo}/issues",
        params={"state": "open", "per_page": 20}
    )

    return [
        {
            "number": issue["number"],
            "title": issue["title"],
            "state": issue["state"],
            "url": issue["html_url"]
        }
        for issue in data
        if "pull_request" not in issue
    ]


async def repository_read_file(owner, repo, path):
    import base64

    validate_repository(owner, repo)

    if not path or any(
        part in {"", ".", ".."}
        for part in path.split("/")
    ):
        raise ValueError("Invalid file path")

    if path.split("/")[-1].startswith(".env"):
        raise ValueError("Sensitive file blocked")

    data = await github_get(
        f"repos/{owner}/{repo}/contents/{quote(path, safe='/')}"
    )

    if not isinstance(data, dict):
        raise ValueError("Expected a file")

    if data.get("type") != "file":
        raise ValueError("Expected a regular file")

    if data.get("size", 0) > 20000:
        raise ValueError("File exceeds size limit")

    if data.get("encoding") != "base64":
        raise ValueError("Unsupported encoding")

    content = base64.b64decode(
        data["content"]
    ).decode("utf-8")

    return {
        "path": path,
        "sha": data.get("sha"),
        "content": content
    }
