#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
RESULTS_DIR=${FINOPS_RESULTS_DIR:-$ROOT/results}
for name in go-analyze prometheus postgres; do
  file="$RESULTS_DIR/$name.pid"
  if [[ -f "$file" ]]; then
    pid=$(<"$file")
    kill -- "-$pid" 2>/dev/null || kill "$pid" 2>/dev/null || true
    rm -f "$file"
  fi
done
