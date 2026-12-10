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


if __name__ == "__main__":
    mcp.run(transport="stdio")
