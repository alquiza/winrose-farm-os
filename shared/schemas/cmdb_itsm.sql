CREATE TABLE IF NOT EXISTS cmdb_ci (
    ci_id             TEXT PRIMARY KEY,
    ci_class          TEXT NOT NULL,
    name              TEXT NOT NULL,
    owner_role        TEXT NOT NULL,
    environment       TEXT NOT NULL DEFAULT 'PROD',
    mac_address       TEXT,
    ip_address        TEXT,
    parent_ci_id      TEXT REFERENCES cmdb_ci(ci_id),
    health_status     TEXT NOT NULL DEFAULT 'UNKNOWN'
);

CREATE TABLE IF NOT EXISTS itsm_tickets (
    ticket_id         TEXT PRIMARY KEY,
    ci_id             TEXT REFERENCES cmdb_ci(ci_id),
    severity          TEXT NOT NULL CHECK (severity IN ('P1', 'P2', 'P3', 'P4')),
    status            TEXT NOT NULL DEFAULT 'OPEN',
    title             TEXT NOT NULL,
    root_cause        TEXT,
    created_at_utc    TEXT NOT NULL,
    updated_at_utc    TEXT NOT NULL,
    closed_at_utc     TEXT
);
