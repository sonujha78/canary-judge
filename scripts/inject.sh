#!/usr/bin/env bash
set -euo pipefail
S="${1:?usage: inject.sh <scenario>}"
case "$S" in
  healthy|no_traffic) F=none ;;
  error_regression)   F=errors ;;
  p99_regression)     F=latency_p99 ;;
  leak)               F=leak ;;
  noisy_healthy)      F=noisy ;;
  crash_loop)         F=crash ;;
  *) echo "unknown scenario: $S" >&2; exit 3 ;;
esac
cd "$(dirname "$0")/.."
docker compose build -q stable
docker compose up -d loadgen
CANARY_FAULT=$F docker compose up -d --force-recreate canary
if [ "$S" = "no_traffic" ]; then docker stop cjg-loadgen; fi
echo "injected: $S (fault=$F)"
