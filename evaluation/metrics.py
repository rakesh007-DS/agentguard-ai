from statistics import mean


def summarize_results(results):

    summary = {}

    strategies = sorted({
        row["strategy"] for row in results
    })

    for strategy in strategies:

        rows = [
            row for row in results
            if row["strategy"] == strategy
        ]

        successful = [
            row for row in rows
            if row["status"] == "success"
        ]

        costs = [
            row["estimated_cost_usd"]
            for row in rows
            if row["estimated_cost_usd"] is not None
        ]

        total = len(rows)
        correct = sum(row["score"] for row in rows)

        summary[strategy] = {
            "total_questions": total,
            "correct_answers": correct,
            "accuracy_percent": round(
                correct / total * 100, 2
            ),
            "success_rate_percent": round(
                len(successful) / total * 100, 2
            ),
            "average_latency_ms": round(
                mean(row["latency_ms"] for row in rows),
                2
            ),
            "priced_requests": len(costs),
            "total_estimated_cost_usd": (
                round(sum(costs), 10)
                if len(costs) == total else None
            )
        }

    return summary
