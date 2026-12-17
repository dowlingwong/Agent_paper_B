#!/bin/bash
# §4A audit run (fresh output under audit/<job_id>/out). Requires the published
# forecast-digests commit and path: --forecast-digests-commit COMMIT:PATH.
# Optional --prior-audit-dir DIR supplies prior audit_cpu.used_child_cpu_seconds and
# audit_fits.used from DIR/audit_records.json; an interrupted repeat uses the audit
# runner's fixed AUDIT_REPEAT_CPU_S_PER_FIT constant times planned fits, never a mean,
# or a larger positive --repeat-cpu-seconds-bound, covered by the remaining CPU allowance.
# The audit needs no card and does not enter pair-hours: it runs launch_wrapper
# directly under an exclusive root lock instead of lease_runner.
# The pins are always passed explicitly (--pins); no card lease is taken.
# Usage: run_audit.sh <launcher_job_id> --forecast-digests-commit COMMIT:PATH [--prior-audit-dir DIR --repeat-cpu-seconds-bound SECONDS] [--campaign DIR ...]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ -s "$ROOT/allocation-token" ]; then
  A4_ALLOCATION_TOKEN="$(cat "$ROOT/allocation-token")"
  export A4_ALLOCATION_TOKEN
fi
JOB_ID="${1:-}"
if [ -z "$JOB_ID" ]; then echo "STOP: launcher job id is required" >&2; exit 64; fi
shift
exec 9>"$ROOT/audit-root.lock"
flock -n 9 || { echo "STOP: audit root lock is busy: $ROOT/audit-root.lock" >&2; exit 3; }
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export NUMEXPR_NUM_THREADS=1
exec /home/dwong/anaconda3/bin/python3 -B "$ROOT/launch_wrapper.py" job audit "$JOB_ID" --pins "$ROOT/pins-full.json" "$@"
