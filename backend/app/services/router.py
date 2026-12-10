import re

COMPLEX_KEYWORDS = [
    "analyze",
    "analyse",
    "algorithm",
    "debug",
    "architecture",
    "optimize",
    "optimization",
    "prove",
    "derive",
    "step by step",
    "mathematical",
    "implement",
    "compare",
    "complex",
    "reasoning"
]


def route_prompt(prompt: str) -> dict:
    normalized = prompt.lower()
    word_count = len(normalized.split())

    matched_keywords = [
        keyword
        for keyword in COMPLEX_KEYWORDS
        if re.search(
            r"\b" + re.escape(keyword) + r"\b",
            normalized
        )
    ]

    score = 0

    if word_count > 50:
        score += 2

    if word_count > 150:
        score += 2

    score += len(matched_keywords) * 2

    if "```" in prompt:
        score += 3

    complex_task = score >= 2

    return {
        "provider": "groq",
        "model": (
            "openai/gpt-oss-120b"
            if complex_task
            else "openai/gpt-oss-20b"
        ),
        "complexity": (
            "complex" if complex_task else "simple"
        ),
        "score": score,
        "matched_keywords": matched_keywords,
        "reason": (
            "Advanced model selected"
            if complex_task
            else "Lightweight model selected"
        )
    }
