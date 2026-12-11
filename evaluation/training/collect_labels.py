import argparse
import asyncio
import json

from pathlib import Path
from collections import Counter

from evaluation.runner import evaluate_question
from backend.app.providers.registry import get_providers


async def collect_labels(split, limit, delay):

    source = Path(
        f"evaluation/datasets/splits/{split}.json"
    )

    questions = json.loads(source.read_text())

    output = Path(
        f"evaluation/training/{split}_labels.jsonl"
    )

    existing = {}

    if output.exists():
        for line in output.read_text().splitlines():
            if line.strip():
                row = json.loads(line)
                existing[row["question_id"]] = row

    pending = [
        q for q in questions
        if q["id"] not in existing
    ]

    from collections import defaultdict

    groups = defaultdict(list)

    for question in pending:
        groups[question["family"]].append(question)

    balanced = []

    while any(groups.values()):
        for family in sorted(groups):
            if groups[family]:
                balanced.append(groups[family].pop(0))

    pending = sorted(
        balanced,
        key=lambda q: q["difficulty"] != "hard"
    )

    if limit is not None:
        pending = pending[:limit]

    print("Dataset:", split)
    print("Already collected:", len(existing))
    print("New API requests:", len(pending))

    providers = get_providers()

    for index, question in enumerate(pending, 1):

        result = await evaluate_question(
            question,
            "always_cheap",
            providers
        )

        if (
            result["status"] != "success"
            and "empty response" in result.get("error", "").lower()
        ):
            print("Empty response. Retrying in 20 seconds...")
            await asyncio.sleep(20)

            result = await evaluate_question(
                question,
                "always_cheap",
                providers
            )

        if result["status"] != "success":
            print("Provider failure:", result.get("error"))
            print("Stopping. Resume later.")
            break

        row = {
            "question_id": question["id"],
            "prompt": question["prompt"],
            "category": question["category"],
            "difficulty": question["difficulty"],
            "family": question["family"],
            "expected_answer": question["expected_answer"],
            "predicted_answer": result["predicted"],
            "label": result["score"],
            "model": result["model"],
            "latency_ms": result["latency_ms"],
            "estimated_cost_usd": result["estimated_cost_usd"]
        }

        with output.open("a") as file:
            file.write(json.dumps(row) + "\n")

        existing[question["id"]] = row

        print(
            f"[{index}/{len(pending)}] "
            f"{question['id']} | "
            f"{question['category']} | "
            f"label={row['label']}"
        )

        if index < len(pending):
            await asyncio.sleep(delay)

    print("\nCOLLECTION SUMMARY")
    print("Total collected:", len(existing))
    print("Label distribution:",
          dict(Counter(
              row["label"]
              for row in existing.values()
          )))
    print("Saved to:", output)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--split",
        choices=["train", "validation"],
        default="train"
    )

    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--delay", type=float, default=10)

    args = parser.parse_args()

    if args.limit < 1 or args.delay < 0:
        parser.error("Invalid limit or delay")

    asyncio.run(
        collect_labels(
            args.split,
            args.limit,
            args.delay
        )
    )
