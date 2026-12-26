from __future__ import annotations

import sqlite3
import uuid
from typing import Any

from modules.edge_sync.db import append_event, utc_now_iso


def upsert_ci(
    conn: sqlite3.Connection,
    *,
    ci_id: str,
    ci_class: str,
    name: str,
    owner_role: str,
    environment: str = "PROD",
    health_status: str = "HEALTHY",
) -> None:
    conn.execute(
        """
        INSERT INTO cmdb_ci (ci_id, ci_class, name, owner_role, environment, health_status)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(ci_id) DO UPDATE SET
            health_status = excluded.health_status,
            name = excluded.name
        """,
        (ci_id, ci_class, name, owner_role, environment, health_status),
    )


def open_ticket(
    conn: sqlite3.Connection,
    *,
    ticket_id: str,
    ci_id: str | None,
    severity: str,
    title: str,
    idempotency_key: str | None = None,
) -> dict[str, Any]:
    now = utc_now_iso()
    idem = idempotency_key or f"itsm:ticket:{ticket_id}"
    with conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO itsm_tickets
                (ticket_id, ci_id, severity, status, title, created_at_utc, updated_at_utc)
            VALUES (?, ?, ?, 'OPEN', ?, ?, ?)
            """,
            (ticket_id, ci_id, severity, title, now, now),
        )
        inserted = append_event(
            conn,
            event_id=str(uuid.uuid4()),
            idempotency_key=idem,
            department="cmdb_itsm",
            entity_type="ticket",
            entity_id=ticket_id,
            event_type="TICKET_OPENED",
            payload={"severity": severity, "title": title, "ci_id": ci_id},
            occurred_at_utc=now,
        )
    return {"ticket_id": ticket_id, "event_recorded": inserted}
