#!/usr/bin/env bash
# Gate A for launch-05: static walk + driver value-free pre-lease sequence + live fork+join probe.
# MUST run from the launch shell inside the driver scope d3c-smoke-launch05-driver-20261214a.scope.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch05
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-05.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-05: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-04c/harness" PYTHONPATH="$R/launch-04c/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_05.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-05: driver value-free pre-lease sequence" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-04c/harness" PYTHONPATH="$R/launch-04c/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" gate_a_live_05.py >> "$OUT" 2>&1
RC2=$?
echo "LIVE_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-05: live fork+join probe (same isolation.join_cgroup_preexec)" | tee -a "$OUT"
"$PY" "$R/runtime/probe_join_05.py" "$(cat $R/runtime/launch05-scope/worker_cgroup.txt)" "$R/launch-04c/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3)) > "$C/gate-a-05.exit"
