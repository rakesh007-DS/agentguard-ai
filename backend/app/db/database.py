import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

from backend.app.services.pricing import estimate_cost


DB_PATH = (
    Path(__file__).resolve().parents[3]
    / "data"
    / "agentguard.db"
)


def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(DB_PATH, timeout=5)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    connection = get_connection()

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                provider TEXT,
                model TEXT,
                complexity TEXT,
                input_tokens INTEGER,
                output_tokens INTEGER,
                total_tokens INTEGER,
                latency_ms REAL,
                fallback_used INTEGER,
                retry_count INTEGER,
                status TEXT NOT NULL,
                estimated_cost_usd REAL
            )
        """)

        columns = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(requests)"
            )
        }

        if "estimated_cost_usd" not in columns:
            connection.execute("""
                ALTER TABLE requests
                ADD COLUMN estimated_cost_usd REAL
            """)

        if "cache_hit" not in columns:
            connection.execute("""
                ALTER TABLE requests
                ADD COLUMN cache_hit INTEGER NOT NULL DEFAULT 0
            """)

        connection.commit()

    finally:
        connection.close()


def log_request(result, decision, status="success"):
    usage = result.get("usage") or {}
    request_id = str(uuid4())

    cost = 0.0 if result.get("cache_hit") else estimate_cost(
        result.get("provider"),
        result.get("model"),
        usage.get("prompt_tokens"),
        usage.get("completion_tokens")
    )

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO requests (
                id, timestamp, provider, model,
                complexity, input_tokens, output_tokens,
                total_tokens, latency_ms, fallback_used,
                retry_count, status, estimated_cost_usd, cache_hit
            ) VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
        """, (
            request_id,
            datetime.now(timezone.utc).isoformat(),
            result.get("provider"),
            result.get("model"),
            decision.get("complexity"),
            usage.get("prompt_tokens"),
            usage.get("completion_tokens"),
            usage.get("total_tokens"),
            result.get("total_latency_ms"),
            int(result["fallback_used"])
                if "fallback_used" in result else None,
            result.get("retry_count"),
            status,
            cost,
            int(result.get("cache_hit", False))
        ))

        connection.commit()

    finally:
        connection.close()

    return request_id


def get_requests(limit=50):
    connection = get_connection()

    try:
        rows = connection.execute("""
            SELECT * FROM requests
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,)).fetchall()

        return [dict(row) for row in rows]

    finally:
        connection.close()
