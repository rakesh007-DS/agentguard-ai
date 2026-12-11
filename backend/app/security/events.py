import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone
from uuid import uuid4


DB_PATH = Path("data/agentguard.db")


def log_security_event(event_type, endpoint, findings):

    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    with sqlite3.connect(DB_PATH) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS security_events (
                id TEXT PRIMARY KEY,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                endpoint TEXT NOT NULL,
                findings TEXT NOT NULL
            )
        """)

        event_id = str(uuid4())

        conn.execute("""
            INSERT INTO security_events
            VALUES (?, ?, ?, ?, ?)
        """, (
            event_id,
            datetime.now(timezone.utc).isoformat(),
            event_type,
            endpoint,
            json.dumps(findings)
        ))

    return event_id


def get_security_events(limit=50):

    if not DB_PATH.exists():
        return []

    with sqlite3.connect(DB_PATH) as conn:

        conn.row_factory = sqlite3.Row

        exists = conn.execute("""
            SELECT name FROM sqlite_master
            WHERE type='table'
            AND name='security_events'
        """).fetchone()

        if not exists:
            return []

        rows = conn.execute("""
            SELECT * FROM security_events
            ORDER BY timestamp DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [
        {
            **dict(row),
            "findings": json.loads(row["findings"])
        }
        for row in rows
    ]
