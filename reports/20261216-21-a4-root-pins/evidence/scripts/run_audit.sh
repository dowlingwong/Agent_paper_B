#!/bin/bash
# §4A audit run (fresh output under audit/<job_id>/out).  Optional --prior-audit-dir DIR
# supplies audit_cpu_seconds_used from DIR/audit_records.json['audit_cpu'].
# Usage: run_audit.sh <launcher_job_id> [--prior-audit-dir DIR] [--campaign DIR ...]
set -euo pipefail
ROOT=/work/dwong/pbc-20261216-19-a4
JOB_ID="${1:-}"
if [ -z "$JOB_ID" ]; then echo "STOP: launcher job id is required" >&2; exit 64; fi
shift
exec /home/dwong/anaconda3/bin/python3 -B "$ROOT/lease_runner.py" \
  --pins "$ROOT/pins-full.json" --observed "$ROOT/observed.json" \
  --lock-dir "$ROOT/r1_locks" --record-dir "$ROOT/lease-records" \
  --job-id "$JOB_ID" -- \
  /home/dwong/anaconda3/bin/python3 -B "$ROOT/launch_wrapper.py" job audit "$JOB_ID" "$@"
