#!/usr/bin/env bash
# Gate A for launch-07: static walk + driver dry walk + live fork+join probe + full 4-arm stub rehearsal
# + tampered-data refusal. Runs inside the launch-07 driver scope (tmux -L d3c-l07).
set -uo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
C=$R/launch-binding/launch07
PY=/home/dowling/r1_trackp/venvs/trackp-gpu/bin/python3
OUT=$C/gate-a-07.txt
: > "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-07: static walk" | tee -a "$OUT"
cd "$C" || exit 2
AR_HARNESS_ROOT="$R/launch-07/harness" PYTHONPATH="$R/launch-07/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" static_walk_07.py >> "$OUT" 2>&1
RC1=$?
echo "STATIC_RC=$RC1" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-07: driver dry walk (no live proposer by card)" | tee -a "$OUT"
AR_HARNESS_ROOT="$R/launch-07/harness" PYTHONPATH="$R/launch-07/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" gate_a_dry_07.py >> "$OUT" 2>&1
RC2=$?
echo "DRYWALK_RC=$RC2" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-07: live fork+join probe (same isolation.join_cgroup_preexec)" | tee -a "$OUT"
"$PY" "$C/probe_join_07.py" "$(cat $R/runtime/launch07-scope/worker_cgroup.txt)" "$R/launch-07/harness" >> "$OUT" 2>&1
RC3=$?
echo "PROBE_RC=$RC3" | tee -a "$OUT"
echo "[$(date -u +%FT%TZ)] Gate A launch-07: full 4-arm value-free stub rehearsal" | tee -a "$OUT"
test ! -e "$C/rehearsal" || { echo "STOP: rehearsal dir exists" >&2; exit 2; }
AR_HARNESS_ROOT="$R/launch-07/harness" PYTHONPATH="$R/launch-07/paper" PYTHONDONTWRITEBYTECODE=1 \
  "$PY" "$C/rehearse_arms_07.py" "$C/rehearsal" "$C/rehearsal-env.json" >> "$OUT" 2>&1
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
echo "[$(date -u +%FT%TZ)] Gate A launch-07 done" | tee -a "$OUT"
echo $((RC1 + RC2 + RC3 + RC4 + RC5)) > "$C/gate-a-07.exit"
