from backend.app.db.database import get_connection


def get_analytics():
    connection = get_connection()

    try:
        summary = dict(connection.execute("""
            SELECT
                COUNT(*) AS total_requests,
                COALESCE(SUM(cache_hit), 0) AS cache_hits,
                SUM(estimated_cost_usd)
                    AS estimated_cost_usd,
                COUNT(estimated_cost_usd)
                    AS priced_requests,
                COUNT(CASE WHEN status = 'success'
                    THEN 1 END) AS successful_requests,
                COUNT(CASE WHEN status = 'failed'
                    THEN 1 END) AS failed_requests,
                ROUND(AVG(latency_ms), 2)
                    AS average_latency_ms,
                COALESCE(SUM(total_tokens), 0)
                    AS total_tokens,
                COALESCE(SUM(fallback_used), 0)
                    AS fallback_requests,
                COALESCE(SUM(retry_count), 0)
                    AS recorded_retries
            FROM requests
        """).fetchone())

        total = summary["total_requests"]

        summary["cache_hit_rate"] = (
            round(summary["cache_hits"] / total * 100, 2)
            if total else 0
        )

        summary["success_rate"] = (
            round(
                summary["successful_requests"]
                / total * 100, 2
            )
            if total else None
        )

        models = connection.execute("""
            SELECT
                provider,
                model,
                COUNT(*) AS requests,
                SUM(total_tokens) AS total_tokens,
                ROUND(AVG(latency_ms), 2)
                    AS average_latency_ms
            FROM requests
            WHERE status = 'success'
            GROUP BY provider, model
            ORDER BY requests DESC
        """).fetchall()

        return {
            "summary": summary,
            "model_usage": [dict(row) for row in models]
        }

    finally:
        connection.close()
