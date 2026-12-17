#!/bin/bash
# §4A first pair: two campaigns of the first start (F then X), pins-first-pair.json.
# Usage: start_first_pair.sh <launcher_job_id> [extra args passed to a4_job first-pair]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ -s "$ROOT/allocation-token" ]; then
  A4_ALLOCATION_TOKEN="$(cat "$ROOT/allocation-token")"
  export A4_ALLOCATION_TOKEN
fi
JOB_ID="${1:-}"
if [ -z "$JOB_ID" ]; then echo "STOP: launcher job id is required" >&2; exit 64; fi
shift
exec /home/dwong/anaconda3/bin/python3 -B "$ROOT/lease_runner.py" \
  --pins "$ROOT/pins-first-pair.json" --observed "$ROOT/observed.json" \
  --lock-dir "$ROOT/r1_locks" --record-dir "$ROOT/lease-records" \
  --job-id "$JOB_ID" -- \
  /home/dwong/anaconda3/bin/python3 -B "$ROOT/launch_wrapper.py" job first-pair "$JOB_ID" "$@"
