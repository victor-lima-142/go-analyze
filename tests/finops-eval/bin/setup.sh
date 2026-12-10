#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
PROFILE=${MINIKUBE_PROFILE:-mba-finops}
if [[ -z "${EXPERIMENT_RESET_TOKEN:-}" ]]; then
  EXPERIMENT_RESET_TOKEN=$(openssl rand -hex 32)
fi
DB_PASSWORD=${FINOPS_DB_PASSWORD:-finops-local-only}
K="minikube -p $PROFILE kubectl --"

minikube start -p "$PROFILE" --driver=docker --kubernetes-version=v1.35.1 --cpus=6 --memory=10240 --disk-size=30g
$K create namespace monitoring --dry-run=client -o yaml | $K apply -f -
$K create namespace finops-system --dry-run=client -o yaml | $K apply -f -
$K create namespace finops-test --dry-run=client -o yaml | $K apply -f -
$K -n finops-system create secret generic finops-secrets \
  --from-literal=DB_USER=go_analyze --from-literal=DB_PASSWORD="$DB_PASSWORD" \
  --from-literal=EXPERIMENT_RESET_TOKEN="$EXPERIMENT_RESET_TOKEN" \
  --dry-run=client -o yaml | $K apply -f -

helm upgrade --install monitoring oci://ghcr.io/prometheus-community/charts/kube-prometheus-stack \
  --version 91.4.0 --namespace monitoring --values "$ROOT/k8s/monitoring-values.yaml" --wait --timeout 15m
$K apply -f "$ROOT/k8s/postgres.yaml"
$K -n finops-system rollout status deployment/postgres --timeout=5m

docker build --pull -t go-analyze:finops-eval-20260919-v2 "$ROOT/../.."
minikube -p "$PROFILE" image load --overwrite=true go-analyze:finops-eval-20260919-v2
$K apply -f "$ROOT/k8s/go-analyze.yaml"
$K -n finops-system rollout status deployment/go-analyze --timeout=5m
$K -n monitoring wait --for=condition=Ready pod --all --timeout=10m
echo "setup complete for $PROFILE"
