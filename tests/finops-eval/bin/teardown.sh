#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
"$ROOT/bin/stop-port-forwards.sh"
minikube stop -p "${MINIKUBE_PROFILE:-mba-finops}"
