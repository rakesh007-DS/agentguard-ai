import json
from time import perf_counter

from backend.app.providers.registry import get_providers
from backend.app.providers.client import ProviderError
from backend.app.services.router import route_prompt
from backend.app.services.pricing import estimate_cost
from evaluation.scorer import score_answer


STRATEGIES = [
    "always_cheap",
    "always_strong",
    "smart_router"
]


def select_model(prompt, strategy):

    if strategy == "always_cheap":
        return {
            "provider": "groq",
            "model": "openai/gpt-oss-20b"
        }

    if strategy == "always_strong":
        return {
            "provider": "groq",
            "model": "openai/gpt-oss-120b"
        }

    if strategy == "smart_router":
        return route_prompt(prompt)

    raise ValueError("Unknown evaluation strategy")


async def evaluate_question(question, strategy, providers):

    decision = select_model(question["prompt"], strategy)

    start = perf_counter()

    record = {
        "question_id": question["id"],
        "category": question["category"],
        "difficulty": question["difficulty"],
        "strategy": strategy,
        "provider": decision["provider"],
        "model": decision["model"],
        "expected": question["expected_answer"]
    }

    try:

        response = await providers[
            decision["provider"]
        ].chat(
            model=decision["model"],
            messages=[
                {
                    "role": "system",
                    "content": (
                        "Return only the final answer. "
                        "Do not include explanations."
                    )
                },
                {
                    "role": "user",
                    "content": question["prompt"]
                }
            ],
            max_tokens=2048
        )

        predicted = response["content"]
        usage = response.get("usage") or {}

        record.update({
            "predicted": predicted,
            "score": score_answer(
                predicted,
                question["expected_answer"],
                unit=question.get("unit"),
                variable=question.get("variable")
            ),
            "status": "success",
            "total_tokens": usage.get("total_tokens"),
            "estimated_cost_usd": estimate_cost(
                decision["provider"],
                decision["model"],
                usage.get("prompt_tokens"),
                usage.get("completion_tokens")
            )
        })

    except ProviderError as error:

        record.update({
            "predicted": None,
            "score": 0,
            "status": "failed",
            "error": str(error),
            "total_tokens": None,
            "estimated_cost_usd": None
        })

    record["latency_ms"] = round(
        (perf_counter() - start) * 1000, 2
    )

    return record
