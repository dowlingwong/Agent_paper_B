#!/bin/bash
# §4A publication list: public artifact paths and hashes only; no sealed values opened.
# Usage: make_publication_list.sh <launcher_job_id> [--out FILE] [--summary RELEASED_SUMMARY.json]
set -euo pipefail
ROOT=/work/dwong/pbc-20261216-19-a4
if [ -s "$ROOT/allocation-token" ]; then
  A4_ALLOCATION_TOKEN="$(cat "$ROOT/allocation-token")"
  export A4_ALLOCATION_TOKEN
fi
JOB_ID="${1:-}"
if [ -z "$JOB_ID" ]; then echo "STOP: launcher job id is required" >&2; exit 64; fi
shift
exec /home/dwong/anaconda3/bin/python3 -B "$ROOT/lease_runner.py" \
  --pins "$ROOT/pins-full.json" --observed "$ROOT/observed.json" \
  --lock-dir "$ROOT/r1_locks" --record-dir "$ROOT/lease-records" \
  --job-id "$JOB_ID" -- \
  /home/dwong/anaconda3/bin/python3 -B "$ROOT/launch_wrapper.py" job publication-list "$JOB_ID" "$@"
