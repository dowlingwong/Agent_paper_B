#!/usr/bin/env bash
# Gate A final G6-2 for launch-06: static walk + driver dry walk incl. live proposer + live fork+join probe.
# Runs inside the launch-06 driver scope (tmux -L d3c-l06). The sealed 4-arm stub rehearsal from draft
# 5a388239 carries over because no non-proposer byte changed; it is not repeated here.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch06
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-final-06.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-06/harness" PYTHONPATH="$R/launch-06/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_06_final.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06: driver dry walk incl. live proposer" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-06/harness" PYTHONPATH="$R/launch-06/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" gate_a_dry_06_final.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06: live fork+join probe" | tee -a "$OUT"
"$PY" "$C/probe_join_06.py" "$(cat $R/runtime/launch06-scope/worker_cgroup.txt)" "$R/launch-06/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G6-2 launch-06 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3)) > "$C/gate-a-final-06.exit"
