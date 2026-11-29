#!/usr/bin/env bash
set -uo pipefail
cd "$(dirname "$0")/.."
SCENARIOS="healthy noisy_healthy error_regression p99_regression leak no_traffic crash_loop"
docker compose up -d
sleep 20
for S in $SCENARIOS; do
  echo "=== $S ==="
  ./scripts/inject.sh "$S" > /dev/null
  sleep 20
  python -m judge.rollout config/rollout.yaml "$S" || true
done
docker compose down
printf 'split_clients "${request_id}" $cjg_pool {\n    * stable;\n}\n' > config/nginx/split.conf
echo "all scenarios recorded in results/"
