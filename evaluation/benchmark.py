import argparse
import asyncio
import json

from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import AsyncMock

from evaluation.runner import (
    evaluate_question,
    STRATEGIES
)
from evaluation.metrics import summarize_results
from backend.app.providers.registry import get_providers


async def run_benchmark(args):

    questions = json.loads(
        Path(args.dataset).read_text()
    )

    questions = questions[:args.limit]

    if args.live:
        providers = get_providers()
        mode = "live"
    else:
        provider = AsyncMock()
        providers = {"groq": provider}
        mode = "simulation"

    results = []
    total = len(questions) * len(STRATEGIES)

    print(f"Mode: {mode}")
    print(f"Questions: {len(questions)}")
    print(f"Total evaluations: {total}")

    for question in questions:

        for strategy in STRATEGIES:

            if not args.live:
                provider.chat.return_value = {
                    "content": question["expected_answer"],
                    "usage": {
                        "prompt_tokens": 30,
                        "completion_tokens": 5,
                        "total_tokens": 35
                    }
                }

            result = await evaluate_question(
                question,
                strategy,
                providers
            )

            results.append(result)

            print(
                f"[{len(results)}/{total}] "
                f"{question['id']} | "
                f"{strategy} | "
                f"score={result['score']} | "
                f"{result['status']}"
            )

            if args.live:
                await asyncio.sleep(args.delay)

    summary = summarize_results(results)

    timestamp = datetime.now(timezone.utc)

    report = {
        "timestamp": timestamp.isoformat(),
        "mode": mode,
        "dataset": args.dataset,
        "questions": len(questions),
        "summary": summary,
        "results": results
    }

    output = Path("evaluation/results")
    output.mkdir(parents=True, exist_ok=True)

    filename = output / (
        f"{mode}_"
        f"{timestamp.strftime('%Y%m%d_%H%M%S_%f')}.json"
    )

    filename.write_text(
        json.dumps(report, indent=2)
    )

    print("\nBENCHMARK SUMMARY")
    print(json.dumps(summary, indent=2))
    print(f"\nResults saved to: {filename}")


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        default="evaluation/datasets/benchmark_v1.json"
    )

    parser.add_argument(
        "--limit",
        type=int,
        default=10
    )

    parser.add_argument(
        "--delay",
        type=float,
        default=5
    )

    parser.add_argument(
        "--live",
        action="store_true"
    )

    args = parser.parse_args()

    if args.limit < 1 or args.delay < 0:
        parser.error("Invalid limit or delay")

    asyncio.run(run_benchmark(args))
