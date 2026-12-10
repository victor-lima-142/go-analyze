#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PROFILE=${MINIKUBE_PROFILE:-mba-finops}
export KUBECTL="minikube -p $PROFILE kubectl --"
EXPERIMENT_RESET_TOKEN=$(minikube -p "$PROFILE" kubectl -- -n finops-system get secret finops-secrets -o jsonpath='{.data.EXPERIMENT_RESET_TOKEN}' | base64 -d)
DB_USER=$(minikube -p "$PROFILE" kubectl -- -n finops-system get secret finops-secrets -o jsonpath='{.data.DB_USER}' | base64 -d)
DB_PASSWORD=$(minikube -p "$PROFILE" kubectl -- -n finops-system get secret finops-secrets -o jsonpath='{.data.DB_PASSWORD}' | base64 -d)
export EXPERIMENT_RESET_TOKEN
export TEST_DATABASE_URL="postgresql://${DB_USER}:${DB_PASSWORD}@127.0.0.1:55432/go_analyze?sslmode=disable"
cd "$ROOT"
exec "$@"
