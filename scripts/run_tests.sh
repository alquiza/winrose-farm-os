cat <<'EOF' > scripts/run_tests.sh
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="$(pwd)/src"
python3 -m unittest discover -s tests -p "test_*.py" -v
echo "SMOKE_OK"
EOF
chmod +x scripts/run_tests.sh
./scripts/run_tests.sh

