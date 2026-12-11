READ_ONLY_TOOLS = frozenset({
    "calculator",
    "get_system_information",
    "get_request_analytics",
    "github_repository_info",
    "github_repository_files",
    "github_repository_issues",
    "github_read_file"
})


APPROVAL_REQUIRED_TOOLS = frozenset({
    "github_create_pull_request",
    "github_write_file",
    "github_create_issue",
    "execute_code"
})


def check_tool_permission(tool_name):

    if tool_name in READ_ONLY_TOOLS:

        return {
            "allowed": True,
            "approval_required": False,
            "reason": "Authorized tool"
        }

    if tool_name in APPROVAL_REQUIRED_TOOLS:

        return {
            "allowed": False,
            "approval_required": True,
            "reason": "Human approval required"
        }

    return {
        "allowed": False,
        "approval_required": False,
        "reason": "Unauthorized tool"
    }
