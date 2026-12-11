import asyncio
import json
from pathlib import Path
from collections import Counter

from backend.app.providers.registry import get_providers
from evaluation.runner import evaluate_question


async def main():

    questions = json.loads(
        Path(
            "evaluation/datasets/splits_v3/train.json"
        ).read_text()
    )

    output = Path(
        "evaluation/training/train_labels.jsonl"
    )

    existing = {
        json.loads(line)["question_id"]
        for line in output.read_text().splitlines()
        if line.strip()
    }

    pending = [
        q for q in questions
        if q["id"].startswith("ADV")
        and q["id"] not in existing
    ]

    pending = sorted(
        pending,
        key=lambda q: q["family"] != "advanced_recurrence"
    )[:10]

    providers = get_providers()

    for i, q in enumerate(pending, 1):

        result = await evaluate_question(
            q, "always_cheap", providers
        )

        if result["status"] != "success":
            print("Provider failure:", result.get("error"))
            if "empty response" in str(result.get("error")):
                print("Skipping unanswered question.")
                await asyncio.sleep(10)
                continue

            print("Stopping collection.")
            break

        row = {
            "question_id": q["id"],
            "prompt": q["prompt"],
            "category": q["category"],
            "difficulty": q["difficulty"],
            "family": q["family"],
            "expected_answer": q["expected_answer"],
            "predicted_answer": result["predicted"],
            "label": int(result["score"]),
            "model": result["model"],
            "latency_ms": result["latency_ms"],
            "estimated_cost_usd":
                result["estimated_cost_usd"]
        }

        with output.open("a") as f:
            f.write(json.dumps(row) + "\n")

        print(
            f"[{i}/{len(pending)}] "
            f"{q['id']} | label={row['label']}"
        )

        if row["label"] == 0:
            print("Expected:", row["expected_answer"])
            print("Predicted:", row["predicted_answer"])

        if i < len(pending):
            await asyncio.sleep(10)

    rows = [
        json.loads(line)
        for line in output.read_text().splitlines()
        if line.strip()
    ]

    print("\nTotal samples:", len(rows))
    print("Labels:", Counter(r["label"] for r in rows))


if __name__ == "__main__":
    asyncio.run(main())
