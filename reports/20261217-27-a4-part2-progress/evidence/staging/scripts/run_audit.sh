#!/bin/bash
# §4A audit run (fresh output under audit/<job_id>/out). Requires the published
# forecast-digests commit and path: --forecast-digests-commit COMMIT:PATH.
# Optional --prior-audit-dir DIR supplies prior audit_cpu.used_child_cpu_seconds and
# audit_fits.used from DIR/audit_records.json; an interrupted repeat also requires
# a positive --repeat-cpu-seconds-bound covered by the remaining CPU allowance.
# Usage: run_audit.sh <launcher_job_id> --forecast-digests-commit COMMIT:PATH [--prior-audit-dir DIR --repeat-cpu-seconds-bound SECONDS] [--campaign DIR ...]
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
