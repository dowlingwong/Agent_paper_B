#!/usr/bin/env bash
# Gate A final G7-1 for launch-07: static walk + driver dry walk incl. live proposer + live fork+join probe
# + rehearsal seal reverify. Runs inside the launch-07 driver scope (tmux -L d3c-l07). The sealed 4-arm
# stub rehearsal from the Gate-B-accepted draft carries over because no non-proposer byte changed.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch07
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-final-07.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-07/harness" PYTHONPATH="$R/launch-07/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_07_final.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: driver dry walk incl. live proposer" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-07/harness" PYTHONPATH="$R/launch-07/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" gate_a_dry_07_final.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: live fork+join probe" | tee -a "$OUT"
"$PY" "$C/probe_join_07.py" "$(cat $R/runtime/launch07-scope/worker_cgroup.txt)" "$R/launch-07/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07: rehearsal seal reverify" | tee -a "$OUT"
(cd "$C/rehearsal" && sha256sum -c SHA256SUMS --quiet) >> "$OUT" 2>&1
RC4=$?
echo "REHEARSAL_SEAL_RC=$RC4" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G7-1 launch-07 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3 + RC4)) > "$C/gate-a-final-07.exit"
