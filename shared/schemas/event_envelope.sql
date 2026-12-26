CREATE TABLE IF NOT EXISTS event_log (
    event_id          TEXT PRIMARY KEY,
    idempotency_key   TEXT NOT NULL UNIQUE,
    department        TEXT NOT NULL,
    entity_type       TEXT NOT NULL,
    entity_id         TEXT NOT NULL,
    event_type        TEXT NOT NULL,
    payload_json      TEXT NOT NULL,
    payload_sha256    TEXT NOT NULL,
    source_node       TEXT NOT NULL,
    occurred_at_utc   TEXT NOT NULL,
    ingested_at_utc   TEXT NOT NULL,
    sync_status       TEXT NOT NULL DEFAULT 'PENDING'
);
CREATE INDEX IF NOT EXISTS idx_event_log_dept_time
    ON event_log (department, occurred_at_utc);
