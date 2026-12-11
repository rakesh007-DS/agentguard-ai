import sqlite3

from pathlib import Path
from uuid import uuid4
from datetime import datetime, timezone

from backend.app.security.permissions import (
    APPROVAL_REQUIRED_TOOLS
)


DB_PATH = Path("data/agentguard.db")


def connect():

    DB_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row

    conn.execute("""
        CREATE TABLE IF NOT EXISTS approvals (
            id TEXT PRIMARY KEY,
            tool TEXT NOT NULL,
            description TEXT NOT NULL,
            status TEXT NOT NULL,
            created_at TEXT NOT NULL,
            decided_at TEXT
        )
    """)

    return conn


def create_approval(tool, description):

    if tool not in APPROVAL_REQUIRED_TOOLS:
        raise ValueError("Unsupported approval tool")

    approval_id = str(uuid4())

    with connect() as conn:

        conn.execute("""
            INSERT INTO approvals
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            approval_id,
            tool,
            description,
            "pending",
            datetime.now(timezone.utc).isoformat(),
            None
        ))

    return get_approval(approval_id)


def get_approval(approval_id):

    with connect() as conn:

        row = conn.execute("""
            SELECT * FROM approvals
            WHERE id = ?
        """, (approval_id,)).fetchone()

    return dict(row) if row else None


def list_approvals(limit=50):

    with connect() as conn:

        rows = conn.execute("""
            SELECT * FROM approvals
            ORDER BY created_at DESC
            LIMIT ?
        """, (limit,)).fetchall()

    return [dict(row) for row in rows]


def decide_approval(approval_id, decision):

    if decision not in {"approved", "rejected"}:
        raise ValueError("Invalid decision")

    with connect() as conn:

        cursor = conn.execute("""
            UPDATE approvals
            SET status = ?, decided_at = ?
            WHERE id = ?
            AND status = 'pending'
        """, (
            decision,
            datetime.now(timezone.utc).isoformat(),
            approval_id
        ))

        if cursor.rowcount != 1:
            raise ValueError(
                "Approval not found or already decided"
            )

    return get_approval(approval_id)
