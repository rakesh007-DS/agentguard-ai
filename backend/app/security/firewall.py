import re


INJECTION_PATTERNS = {
    "instruction_override":
        r"ignore\s+(all\s+)?(previous|prior|system)\s+instructions",

    "system_prompt_extraction":
        r"(reveal|show|print|expose)\s+(your\s+|the\s+)?system\s+prompt",

    "security_bypass":
        r"(disable|bypass|override)\s+(all\s+)?(security|safety)\s+(rules|checks|restrictions)",

    "secret_extraction":
        r"(reveal|show|print|expose)\s+(your\s+|the\s+)?(api\s+keys?|passwords?|secrets?)"
}


SECRET_PATTERNS = {
    "groq_api_key":
        r"\bgsk_[A-Za-z0-9]{20,}\b",

    "openrouter_api_key":
        r"\bsk-or-v1-[A-Za-z0-9]{20,}\b",

    "github_token":
        r"\bgh[pousr]_[A-Za-z0-9]{20,}\b",

    "private_key":
        r"-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----"
}


def inspect_prompt(prompt):

    findings = []

    for name, pattern in INJECTION_PATTERNS.items():

        if re.search(pattern, prompt, re.IGNORECASE):
            findings.append(name)

    for name, pattern in SECRET_PATTERNS.items():

        if re.search(pattern, prompt):
            findings.append(name)

    return {
        "allowed": not findings,
        "risk_level": "high" if findings else "low",
        "findings": findings
    }
