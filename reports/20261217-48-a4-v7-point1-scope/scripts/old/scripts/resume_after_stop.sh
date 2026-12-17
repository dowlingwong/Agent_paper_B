#!/bin/bash
# §4A resume: phase selects the pin file (first-pair or full) and is passed to a4_job.
# Usage: resume_after_stop.sh <launcher_job_id> <first-pair|full> [--reconcile-attempt DIR --reason CODE]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ -s "$ROOT/allocation-token" ]; then
  A4_ALLOCATION_TOKEN="$(cat "$ROOT/allocation-token")"
  export A4_ALLOCATION_TOKEN
fi
JOB_ID="${1:-}"
PHASE="${2:-}"
if [ -z "$JOB_ID" ]; then echo "STOP: launcher job id is required" >&2; exit 64; fi
case "$PHASE" in
  first-pair) PINS="$ROOT/pins-first-pair.json" ;;
  full) PINS="$ROOT/pins-full.json" ;;
  *) echo "STOP: resume phase must be first-pair or full" >&2; exit 64 ;;
esac
shift 2
exec /home/dwong/anaconda3/bin/python3 -B "$ROOT/lease_runner.py" \
  --pins "$PINS" --observed "$ROOT/observed.json" \
  --lock-dir "$ROOT/r1_locks" --record-dir "$ROOT/lease-records" \
  --job-id "$JOB_ID" -- \
  /home/dwong/anaconda3/bin/python3 -B "$ROOT/launch_wrapper.py" job resume "$JOB_ID" "$PHASE" "$@"
