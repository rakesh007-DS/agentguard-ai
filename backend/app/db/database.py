import sqlite3
from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4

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
                status TEXT NOT NULL
            )
        """)
        connection.commit()
    finally:
        connection.close()


def log_request(result, decision, status="success"):
    usage = result.get("usage") or {}
    request_id = str(uuid4())

    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO requests VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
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
            status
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
