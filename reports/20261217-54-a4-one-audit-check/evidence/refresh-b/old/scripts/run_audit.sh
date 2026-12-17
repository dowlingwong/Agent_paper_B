#!/bin/bash
# §4A audit run (fresh output under audit/<job_id>/out). Requires the published
# forecast-digests commit and path: --forecast-digests-commit COMMIT:PATH.
# Runs in a kernel user scope with RuntimeMaxSec = limits.audit_cpu_hours*3600
# minus the audit CPU seconds already used under --prior-audit-dir (audit mode
# of scripts/allocation_scope.py): every fit and its children are on one CPU,
# so their child CPU time cannot exceed the wall time of the scope.  Refused
# before any fit when no positive allowance remains.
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
if [ -z "${A4_SCOPE_UNIT:-}" ]; then
  exec /usr/bin/python3 -B "$ROOT/scripts/allocation_scope.py" --mode audit "$ROOT" "$0" "$@"
fi
/usr/bin/python3 -B - "$A4_SCOPE_UNIT" <<'PY' || { echo "STOP: process /proc/self/cgroup does not end in A4_SCOPE_UNIT" >&2; exit 2; }
import sys
from pathlib import Path
unit = sys.argv[1].strip()
if not unit:
    raise SystemExit(2)
try:
    lines = Path("/proc/self/cgroup").read_bytes().decode("utf-8", "replace").splitlines()
except OSError:
    raise SystemExit(2)
ok = False
for line in lines:
    parts = line.split(":", 2)
    path = parts[2] if len(parts) == 3 else ""
    if path == unit or path == "/" + unit or path.endswith("/" + unit):
        ok = True
        break
if not ok:
    print(f"STOP: /proc/self/cgroup does not end in A4_SCOPE_UNIT {unit!r}", file=sys.stderr)
    raise SystemExit(2)
PY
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
