#!/bin/bash
# §4A resume: phase selects the pin file (first-pair or full) and is passed to a4_job.
# Usage: resume_after_stop.sh <launcher_job_id> <first-pair|full> [--reconcile-attempt DIR --reason CODE]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
if [ -z "${A4_SCOPE_UNIT:-}" ]; then
  exec /usr/bin/python3 -B "$ROOT/scripts/allocation_scope.py" "$ROOT" "$0" "$@"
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
