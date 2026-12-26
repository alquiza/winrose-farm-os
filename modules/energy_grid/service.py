from __future__ import annotations

import sqlite3
import uuid
from typing import Any

from modules.edge_sync.db import append_event, utc_now_iso


def ensure_node(
    conn: sqlite3.Connection,
    *,
    node_id: str,
    node_role: str,
    nominal_v: float,
    location_zone: str,
    rated_capacity_w: float | None = None,
    rated_capacity_ah: float | None = None,
) -> None:
    conn.execute(
        """
        INSERT OR IGNORE INTO energy_nodes
            (node_id, node_role, nominal_v, rated_capacity_w, rated_capacity_ah, location_zone)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        (node_id, node_role, nominal_v, rated_capacity_w, rated_capacity_ah, location_zone),
    )


def ingest_telemetry(
    conn: sqlite3.Connection,
    *,
    reading_id: str,
    node_id: str,
    voltage_v: float | None = None,
    current_a: float | None = None,
    power_w: float | None = None,
    soc_pct: float | None = None,
    temp_c: float | None = None,
    inverter_mode: str | None = None,
    source_protocol: str = "SIM",
    idempotency_key: str | None = None,
) -> dict[str, Any]:
    if soc_pct is not None and not (0.0 <= soc_pct <= 100.0):
        raise ValueError("soc_pct must be between 0 and 100")
    idem = idempotency_key or f"energy:reading:{reading_id}"
    recorded = utc_now_iso()
    alert_triggered = False

    with conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO energy_telemetry
                (reading_id, node_id, recorded_at_utc, voltage_v, current_a, power_w, soc_pct, temp_c, inverter_mode, source_protocol)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (reading_id, node_id, recorded, voltage_v, current_a, power_w, soc_pct, temp_c, inverter_mode, source_protocol),
        )
        inserted = append_event(
            conn,
            event_id=str(uuid.uuid4()),
            idempotency_key=idem,
            department="energy_grid",
            entity_type="telemetry",
            entity_id=reading_id,
            event_type="TELEMETRY_INGESTED",
            payload={"node_id": node_id, "power_w": power_w, "soc_pct": soc_pct},
            occurred_at_utc=recorded,
        )
        if soc_pct is not None and soc_pct < 20.0:
            alert_id = f"alert-{reading_id}"
            conn.execute(
                """
                INSERT OR IGNORE INTO energy_alerts
                    (alert_id, node_id, severity, rule_code, message, triggered_at_utc)
                VALUES (?, ?, 'CRITICAL', 'LOW_SOC', ?, ?)
                """,
                (alert_id, node_id, f"Battery SoC low: {soc_pct:.1f}%", recorded),
            )
            alert_triggered = True

    return {"reading_id": reading_id, "event_recorded": inserted, "alert_triggered": alert_triggered}
