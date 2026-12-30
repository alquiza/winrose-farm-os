#!/usr/bin/env bash
set -euo pipefail
python3 -m py_compile modules/env-monitoring/anomaly_scorer.py
echo "CI check passed: anomaly_scorer.py syntax verified"
