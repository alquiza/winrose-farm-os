-- BigQuery analytical view for idempotent deduplicated telemetry
CREATE OR REPLACE VIEW `winrose_env_telemetry.v_latest_readings` AS
SELECT
  device_id,
  zone,
  seq_no,
  event_time,
  temp_c,
  humidity,
  risk_score
FROM `winrose_env_telemetry.env_readings`
QUALIFY ROW_NUMBER() OVER (
  PARTITION BY device_id, seq_no
  ORDER BY event_time DESC
) = 1;
