#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

python3 -m py_compile modules/env-monitoring/anomaly_scorer.py ai-ml/edge_pipeline/drift_monitor.py tests/test_edge_pipeline.py
python3 -m json.tool iot/edge_gateway/device_contract.schema.json >/dev/null
python3 -m unittest discover -s tests -p "test_*.py" -v
grep -q "CREATE TABLE IF NOT EXISTS herd_batches" erp/farm_ledger/schema.sql
grep -q "kind: Deployment" k8s/winrose-farm-os/deployment.yaml
echo "ALL_CHECKS_PASSED"
