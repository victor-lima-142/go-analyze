#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PROFILE=${MINIKUBE_PROFILE:-mba-finops}
RESULTS_DIR=${FINOPS_RESULTS_DIR:-$ROOT/results}
ANALYZER_PORT=${FINOPS_ANALYZER_PORT:-8081}
mkdir -p "$RESULTS_DIR/logs"
FINOPS_RESULTS_DIR="$RESULTS_DIR" "$ROOT/bin/stop-port-forwards.sh"
nohup setsid minikube -p "$PROFILE" kubectl -- -n finops-system port-forward service/go-analyze "$ANALYZER_PORT:8080" >"$RESULTS_DIR/logs/port-forward-go-analyze.log" 2>&1 </dev/null & echo $! >"$RESULTS_DIR/go-analyze.pid"
nohup setsid minikube -p "$PROFILE" kubectl -- -n monitoring port-forward service/monitoring-kube-prometheus-prometheus 9090:9090 >"$RESULTS_DIR/logs/port-forward-prometheus.log" 2>&1 </dev/null & echo $! >"$RESULTS_DIR/prometheus.pid"
nohup setsid minikube -p "$PROFILE" kubectl -- -n finops-system port-forward service/postgres 55432:5432 >"$RESULTS_DIR/logs/port-forward-postgres.log" 2>&1 </dev/null & echo $! >"$RESULTS_DIR/postgres.pid"
sleep 3
echo "port-forwards started: $ANALYZER_PORT 9090 55432"
