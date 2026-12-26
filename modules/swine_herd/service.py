from __future__ import annotations

import sqlite3
import uuid
from typing import Any

from modules.edge_sync.db import append_event, utc_now_iso


def register_animal(
    conn: sqlite3.Connection,
    *,
    animal_id: str,
    tag_code: str,
    sex: str,
    breed_code: str,
    ear_type: str | None = None,
    origin_source: str | None = None,
    idempotency_key: str | None = None,
) -> dict[str, Any]:
    idem = idempotency_key or f"swine:animal:{animal_id}"
    with conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO swine_animals
                (animal_id, tag_code, sex, breed_code, ear_type, origin_source, status)
            VALUES (?, ?, ?, ?, ?, ?, 'ACTIVE')
            """,
            (animal_id, tag_code, sex, breed_code, ear_type, origin_source),
        )
        inserted = append_event(
            conn,
            event_id=str(uuid.uuid4()),
            idempotency_key=idem,
            department="swine_herd",
            entity_type="animal",
            entity_id=animal_id,
            event_type="ANIMAL_REGISTERED",
            payload={"tag_code": tag_code, "sex": sex, "breed_code": breed_code},
        )
    return {"animal_id": animal_id, "event_recorded": inserted}


def record_feed_batch(
    conn: sqlite3.Connection,
    *,
    batch_id: str,
    pen_code: str,
    feed_type: str,
    brand_or_forage: str,
    weight_kg: float,
    unit_cost_php: float = 0.0,
    idempotency_key: str | None = None,
) -> dict[str, Any]:
    if weight_kg <= 0:
        raise ValueError("weight_kg must be positive")
    idem = idempotency_key or f"swine:feed:{batch_id}"
    fed_at = utc_now_iso()
    with conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO swine_feed_batches
                (batch_id, pen_code, feed_type, brand_or_forage, weight_kg, unit_cost_php, fed_at_utc)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (batch_id, pen_code, feed_type, brand_or_forage, weight_kg, unit_cost_php, fed_at),
        )
        inserted = append_event(
            conn,
            event_id=str(uuid.uuid4()),
            idempotency_key=idem,
            department="swine_herd",
            entity_type="feed_batch",
            entity_id=batch_id,
            event_type="FEED_BATCH_RECORDED",
            payload={"pen_code": pen_code, "weight_kg": weight_kg, "brand_or_forage": brand_or_forage},
            occurred_at_utc=fed_at,
        )
    return {"batch_id": batch_id, "event_recorded": inserted}


def herd_summary(conn: sqlite3.Connection) -> dict[str, Any]:
    animals = conn.execute("SELECT COUNT(*) AS c FROM swine_animals;").fetchone()["c"]
    feed_kg = conn.execute("SELECT COALESCE(SUM(weight_kg), 0.0) AS s FROM swine_feed_batches;").fetchone()["s"]
    return {"animals_count": animals, "total_feed_kg": round(float(feed_kg), 2)}
