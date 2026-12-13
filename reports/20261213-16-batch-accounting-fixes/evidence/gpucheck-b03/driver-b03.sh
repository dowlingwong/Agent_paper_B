#!/bin/bash
set -u
CODE=/home/dowling/r1_tracks/batch_gpucheck_20261213a/code
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python
ROOT=/home/dowling/r1_tracks/batch_gpucheck_20261213b
RUN=$ROOT/run-b03
UUID=GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1
mkdir -p "$ROOT"
rm -rf "$RUN"
cd "$CODE" || exit 1
"$PY" probe.py "$RUN" "$UUID" > "$ROOT/probe-b03.log" 2>&1 &
PROBE=$!
PYTHONPATH=$CODE "$PY" -m r1.batch.wrapper --run-dir "$RUN" --name batch-gpucheck-20261213b-b03 --unit-key gpucheck-b03 --token gpucheck-token --gpu-uuid "$UUID" -- /bin/bash "$ROOT/runner.sh" > "$ROOT/wrapper-b03.log" 2>&1
echo "wrapper_rc=$?" > "$ROOT/wrapper-b03.rc"
wait "$PROBE"
echo "probe_rc=$?" > "$ROOT/probe-b03.rc"
cp "$ROOT/probe.json" "$ROOT/probe-b03.json" 2>/dev/null || true
echo "DONE $(date -u +%FT%TZ)" > "$ROOT/driver-b03.done"
