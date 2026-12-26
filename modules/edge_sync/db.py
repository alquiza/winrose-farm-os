from __future__ import annotations

import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCHEMA_FILES = [
    "event_envelope.sql",
    "swine_herd.sql",
    "energy_grid.sql",
    "cmdb_itsm.sql",
]


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def connect_db(db_path: str | Path) -> sqlite3.Connection:
    path = Path(db_path)
    if str(path) != ":memory:":
        path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(path), timeout=30.0, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    conn.execute("PRAGMA journal_mode = WAL;")
    conn.execute("PRAGMA synchronous = NORMAL;")
    conn.execute("PRAGMA busy_timeout = 5000;")
    return conn


def init_schema(conn: sqlite3.Connection, schemas_dir: Path) -> None:
    for name in SCHEMA_FILES:
        sql = (schemas_dir / name).read_text(encoding="utf-8")
        conn.executescript(sql)


def append_event(
    conn: sqlite3.Connection,
    *,
    event_id: str,
    idempotency_key: str,
    department: str,
    entity_type: str,
    entity_id: str,
    event_type: str,
    payload: dict[str, Any],
    source_node: str = "termux-x6731",
    occurred_at_utc: str | None = None,
) -> bool:
    occurred = occurred_at_utc or utc_now_iso()
    ingested = utc_now_iso()
    payload_json = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    digest = hashlib.sha256(payload_json.encode("utf-8")).hexdigest()
    cur = conn.execute(
        """
        INSERT OR IGNORE INTO event_log (
            event_id, idempotency_key, department, entity_type, entity_id,
            event_type, payload_json, payload_sha256, source_node,
            occurred_at_utc, ingested_at_utc, sync_status
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'PENDING')
        """,
        (
            event_id, idempotency_key, department, entity_type, entity_id,
            event_type, payload_json, digest, source_node, occurred, ingested,
        ),
    )
    return cur.rowcount == 1


def integrity_ok(conn: sqlite3.Connection) -> bool:
    row = conn.execute("PRAGMA integrity_check;").fetchone()
    return bool(row and str(row[0]).lower() == "ok")
