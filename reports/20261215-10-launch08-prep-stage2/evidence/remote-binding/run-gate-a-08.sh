#!/usr/bin/env bash
# Gate A for launch-08: static walk + driver dry walk (draft or live via D3C_GATE_A_LIVE=1)
# + live fork+join probe + full 4-arm stub rehearsal + tampered-data refusal + wrapper trap
# + watchdog binding (or live GET /health when D3C_GATE_A_LIVE=1). Runs inside the launch-08
# driver scope (tmux -L d3c-l08).
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch08
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-08.txt
LIVE=${D3C_GATE_A_LIVE:-0}
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: static walk (LIVE=$LIVE)" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_08.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: driver dry walk (LIVE=$LIVE)" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  D3C_GATE_A_LIVE="$LIVE" "$PY" gate_a_dry_08.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: live fork+join probe (same isolation.join_cgroup_preexec)" | tee -a "$OUT"
"$PY" "$C/probe_join_08.py" "$(cat $R/runtime/launch08-scope/worker_cgroup.txt)" "$R/launch-08/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: full 4-arm value-free stub rehearsal" | tee -a "$OUT"
test ! -e "$C/rehearsal" || { echo "STOP: rehearsal dir exists" >&2; exit 2; }
AR_HARNESS_ROOT="$R/launch-08/harness" PYTHONPATH="$R/launch-08/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" "$C/rehearse_arms_08.py" "$C/rehearsal" "$C/rehearsal-env.json" >> "$OUT" 2>&1
RC4=$?
echo "REHEARSAL_RC=$RC4" | tee -a "$OUT"
if [ -d "$C/rehearsal" ]; then
  (cd "$C/rehearsal" && find . -type f ! -name SHA256SUMS ! -path './tamper/*' -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
  (cd "$C/rehearsal" && sha256sum -c SHA256SUMS --quiet) >> "$OUT" 2>&1
  RC5=$?
else
  RC5=2
fi
echo "SEAL_RC=$RC5" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: wrapper EXIT/signal trap check" | tee -a "$OUT"
"$PY" "$C/wrapper_trap_check_08.py" >> "$OUT" 2>&1
RC6=$?
echo "WRAPPER_TRAP_RC=$RC6" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08: watchdog binding (LIVE=$LIVE)" | tee -a "$OUT"
if [ "$LIVE" = 1 ]; then
  "$PY" "$C/watchdog_check_08.py" --live >> "$OUT" 2>&1
else
  "$PY" "$C/watchdog_check_08.py" >> "$OUT" 2>&1
fi
RC7=$?
echo "WATCHDOG_RC=$RC7" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-08 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3 + RC4 + RC5 + RC6 + RC7)) > "$C/gate-a-08.exit"
