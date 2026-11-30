#!/bin/bash
# Detached one-shot command runner for the D.3a terminal audit on deepthought.
# Started once from ~/.ssh/rc because sshd exec sessions are intermittently reset by the host.
# It waits for BASE/GO, then runs BASE/run.sh detached and records the exit status.
set -u
BASE=/work/dwong/d3a_audit_20261130
mkdir -p "$BASE" 2>/dev/null
LOG="$BASE/watch.log"
log() { echo "$(date -u +%Y-%m-%dT%H:%M:%SZ) $*" >> "$LOG" 2>/dev/null; }
if [ -f "$BASE/watch.pid" ]; then
  old=$(cat "$BASE/watch.pid" 2>/dev/null)
  if [ -n "${old:-}" ] && kill -0 "$old" 2>/dev/null; then
    log "watch already running pid=$old"
    exit 0
  fi
fi
echo $$ > "$BASE/watch.pid"
log "watch_start host=$(hostname) pid=$$"
while true; do
  if [ -f "$BASE/GO" ]; then
    if [ ! -f "$BASE/run.sh" ]; then
      log "GO present but run.sh missing; waiting"
      sleep 10
      continue
    fi
    stamp=$(date -u +%Y%m%dT%H%M%SZ)
    mv "$BASE/GO" "$BASE/GO.$stamp"
    chmod +x "$BASE/run.sh" 2>/dev/null
    log "run_start stamp=$stamp script=$BASE/run.sh"
    setsid /bin/bash "$BASE/run.sh" > "$BASE/run.$stamp.out" 2>&1 < /dev/null &
    pid=$!
    echo "$pid" > "$BASE/run.pid"
    log "run_pid=$pid out=$BASE/run.$stamp.out"
    wait "$pid"
    rc=$?
    echo "$rc" > "$BASE/run.exit"
    log "run_finish pid=$pid rc=$rc"
    rm -f "$BASE/run.sh"
  fi
  sleep 10
done
