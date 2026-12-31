#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="${1:-$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)}"

mkdir -p \
  "${ROOT_DIR}/scripts/ci" \
  "${ROOT_DIR}/ai-ml/edge_pipeline" \
  "${ROOT_DIR}/gcp/bigdata" \
  "${ROOT_DIR}/gcp/anthos" \
  "${ROOT_DIR}/observability/env_stack" \
  "${ROOT_DIR}/k8s/winrose-farm-os" \
  "${ROOT_DIR}/iot/edge_gateway" \
  "${ROOT_DIR}/erp/farm_ledger"

cat << 'PY' > "${ROOT_DIR}/ai-ml/edge_pipeline/drift_monitor.py"
"""Edge drift & heat-stress scoring scaffold for WinRose Farm OS."""
from dataclasses import dataclass
from typing import List


@dataclass
class TelemetryPoint:
    device_id: str
    zone: str
    seq_no: int
    temp_c: float
    humidity: float


def compute_thi(temp_c: float, rh: float) -> float:
    return round((1.8 * temp_c + 32.0) - ((0.55 - 0.0055 * rh) * (1.8 * temp_c - 26.0)), 2)


def detect_drift(values: List[float], threshold: float = 3.5) -> List[int]:
    if len(values) < 3:
        return []
    mean = sum(values) / len(values)
    return [i for i, v in enumerate(values) if abs(v - mean) >= threshold]
PY

cat << 'SQL' > "${ROOT_DIR}/gcp/bigdata/env_telemetry_views.sql"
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
SQL

cat << 'YAML' > "${ROOT_DIR}/gcp/anthos/configmanagement-sync.yaml"
apiVersion: configmanagement.gke.io/v1
kind: ConfigManagement
metadata:
  name: config-management
spec:
  clusterName: winrose-edge-anthos
  enableConfigSync: true
  git:
    syncRepo: https://github.com/alquiza/winrose-farm-os.git
    syncBranch: main
    policyDir: k8s/winrose-farm-os
    secretType: none
YAML

cat << 'YAML' > "${ROOT_DIR}/observability/env_stack/otel-collector.yaml"
receivers:
  otlp:
    protocols:
      grpc:
        endpoint: 0.0.0.0:4317
processors:
  batch:
    timeout: 5s
exporters:
  logging:
    verbosity: normal
service:
  pipelines:
    metrics:
      receivers: [otlp]
      processors: [batch]
      exporters: [logging]
