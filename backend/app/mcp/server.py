from mcp.server.fastmcp import FastMCP

from backend.app.mcp.tools import (
    calculate,
    system_information,
    request_analytics
)

mcp = FastMCP("AgentGuard AI")


@mcp.tool()
def calculator(
    a: float,
    b: float,
    operation: str
) -> dict:
    """Perform add, subtract, multiply or divide."""
    return calculate(a, b, operation)


@mcp.tool()
def get_system_information() -> dict:
    """Return AgentGuard application information."""
    return system_information()


@mcp.tool()
def get_request_analytics() -> dict:
    """Return AgentGuard request monitoring statistics."""
    return request_analytics()



from backend.app.integrations.github import (
    repository_info,
    repository_files,
    repository_issues
)


@mcp.tool()
async def github_repository_info(
    owner: str, repo: str
) -> dict:
    """Retrieve public GitHub repository metadata."""
    return await repository_info(owner, repo)


@mcp.tool()
async def github_repository_files(
    owner: str, repo: str, path: str = ""
) -> list:
    """List files and directories in a public repository."""
    return await repository_files(owner, repo, path)


@mcp.tool()
async def github_repository_issues(
    owner: str, repo: str
) -> list:
    """Retrieve recent open issues from a public repository."""
    return await repository_issues(owner, repo)



from backend.app.integrations.github import repository_read_file


@mcp.tool()
async def github_read_file(
    owner: str,
    repo: str,
    path: str
) -> dict:
    """Read a small text file from a public GitHub repository."""
    return await repository_read_file(owner, repo, path)


if __name__ == "__main__":
    mcp.run(transport="stdio")
