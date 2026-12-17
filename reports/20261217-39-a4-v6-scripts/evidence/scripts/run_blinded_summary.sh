#!/bin/bash
# §4A blinded variance summary (centred quantities only; mandatory roster).
# Usage: run_blinded_summary.sh <launcher_job_id> --audit-seal-commit COMMIT:PATH \
#          --forecast-digests-commit COMMIT:PATH --audits FILE --plan FILE --plan-sha256 HEX --out FILE \
#          [--audit-sums FILE] [--roster FILE] [--constants FILE] \
#          [--constants-sha256 HEX] [--pins FILE] [--private-errors FILE]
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
  --pins "$ROOT/pins-full.json" --observed "$ROOT/observed.json" \
  --lock-dir "$ROOT/r1_locks" --record-dir "$ROOT/lease-records" \
  --job-id "$JOB_ID" -- \
  /home/dwong/anaconda3/bin/python3 -B "$ROOT/launch_wrapper.py" job summary "$JOB_ID" "$@"
