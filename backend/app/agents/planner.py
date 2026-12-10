import json
import re

from backend.app.providers.registry import get_providers
from backend.app.services.fallback import execute_with_fallback


ALLOWED_TOOLS = {
    "calculator",
    "get_system_information",
    "get_request_analytics",
    "github_repository_info",
    "github_repository_files",
    "github_repository_issues",
    "github_read_file"
}


def parse_plan(content):
    if not isinstance(content, str):
        raise ValueError("Invalid planner response")

    content = content.strip()

    fenced = re.fullmatch(
        r"```(?:json)?\s*(.*?)\s*```",
        content,
        flags=re.DOTALL | re.IGNORECASE
    )

    if fenced:
        content = fenced.group(1).strip()

    plan = json.loads(content)

    if not isinstance(plan, dict):
        raise ValueError("Invalid agent plan")

    tool = plan.get("tool")
    arguments = plan.get("arguments", {})

    if tool is not None and tool not in ALLOWED_TOOLS:
        raise ValueError("Tool not allowed")

    if not isinstance(arguments, dict):
        raise ValueError("Invalid tool arguments")

    return {
        "tool": tool,
        "arguments": arguments
    }


async def create_plan(prompt, tools):
    instructions = """
Return raw JSON only. Do not include Markdown, code fences, explanations or additional text.
You are the AgentGuard AI tool planner.

Select one available tool if necessary.

Return only a valid JSON object:
{"tool": "tool_name", "arguments": {}}

If no tool is necessary, return:
{"tool": null, "arguments": {}}

Never invent tool names or arguments.
Use the provided tool schemas.
"""

    result = await execute_with_fallback(
        providers=get_providers(),
        decision={
            "provider": "groq",
            "model": "openai/gpt-oss-120b"
        },
        messages=[
            {
                "role": "system",
                "content": instructions
            },
            {
                "role": "user",
                "content": json.dumps({
                    "request": prompt,
                    "available_tools": tools
                })
            }
        ]
    )

    return parse_plan(result["content"])
