CREATE TABLE IF NOT EXISTS energy_nodes (
    node_id           TEXT PRIMARY KEY,
    node_role         TEXT NOT NULL CHECK (node_role IN ('SOLAR_ARRAY', 'MPPT', 'BATTERY', 'INVERTER', 'MICRO_HYDRO', 'LOAD_BUS')),
    nominal_v         REAL NOT NULL CHECK (nominal_v > 0),
    rated_capacity_w  REAL CHECK (rated_capacity_w >= 0),
    rated_capacity_ah REAL CHECK (rated_capacity_ah >= 0),
    location_zone     TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS energy_telemetry (
    reading_id        TEXT PRIMARY KEY,
    node_id           TEXT NOT NULL REFERENCES energy_nodes(node_id),
    recorded_at_utc   TEXT NOT NULL,
    voltage_v         REAL,
    current_a         REAL,
    power_w           REAL,
    soc_pct           REAL CHECK (soc_pct BETWEEN 0 AND 100),
    temp_c            REAL,
    inverter_mode     TEXT,
    source_protocol   TEXT NOT NULL DEFAULT 'MANUAL'
);

CREATE TABLE IF NOT EXISTS energy_alerts (
    alert_id          TEXT PRIMARY KEY,
    node_id           TEXT NOT NULL REFERENCES energy_nodes(node_id),
    severity          TEXT NOT NULL CHECK (severity IN ('INFO', 'WARNING', 'CRITICAL')),
    rule_code         TEXT NOT NULL,
    message           TEXT NOT NULL,
    triggered_at_utc  TEXT NOT NULL,
    resolved_at_utc   TEXT
);
