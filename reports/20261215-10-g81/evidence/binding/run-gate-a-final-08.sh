#!/usr/bin/env bash
# Gate A final G8-1 for launch-08: static walk + driver dry walk incl. live proposer + live fork+join probe
# + rehearsal seal reverify + wrapper trap check + live watchdog GET /health with TASL-2 token file 0600.
# Runs inside the launch-08 driver scope (tmux -L d3c-l08). The sealed 4-arm stub rehearsal from the
# Gate-B-accepted draft carries over because no non-proposer byte changed.
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch08
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-final-08.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_08_final.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: driver dry walk incl. live proposer" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  D3C_GATE_A_LIVE=1 "$PY" gate_a_dry_08_final.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: live fork+join probe" | tee -a "$OUT"
"$PY" "$C/probe_join_08.py" "$(cat $R/runtime/launch08-scope/worker_cgroup.txt)" "$R/launch-08/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: rehearsal seal reverify" | tee -a "$OUT"
(cd "$C/rehearsal" && sha256sum -c SHA256SUMS --quiet) >> "$OUT" 2>&1
RC4=$?
echo "REHEARSAL_SEAL_RC=$RC4" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: wrapper EXIT/signal trap check" | tee -a "$OUT"
"$PY" "$C/wrapper_trap_check_08_final.py" >> "$OUT" 2>&1
RC5=$?
echo "WRAPPER_TRAP_RC=$RC5" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08: live watchdog GET /health + TASL-2 token file 0600" | tee -a "$OUT"
"$PY" "$C/watchdog_check_08_final.py" --live >> "$OUT" 2>&1
RC6=$?
echo "WATCHDOG_RC=$RC6" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A final G8-1 launch-08 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3 + RC4 + RC5 + RC6)) > "$C/gate-a-final-08.exit"
