#!/usr/bin/env bash
# compute/20261213-10 step 3 — create the delegated worker cgroup scope on TASL-2.
# Run from the persistent tmux shell d3c-smoke-20261213b; leaves the scope alive.
set -euo pipefail
OUT=/home/dowling/r1_tracks/d3c_smoke_20261213a/runtime/scope-b
UNIT=d3c-smoke-worker-d3c-smoke-20261213b
mkdir -p "$OUT"
echo "shell_pid=$$" > "$OUT/shell.txt"
echo "started_utc=$(date -u +%FT%TZ)" >> "$OUT/shell.txt"
setsid systemd-run --user --scope --collect --unit "$UNIT" \
  -p Delegate=yes -p MemoryMax=8G -p MemorySwapMax=0 sleep 86400 \
  > "$OUT/systemd-run.log" 2>&1 &
echo "systemd_run_pid=$!" > "$OUT/systemd-run.pid"
sleep 3
CG=$(systemctl --user show -p ControlGroup --value "$UNIT.scope")
test -n "$CG" || { cat "$OUT/systemd-run.log"; echo "STOP: no ControlGroup" >&2; exit 2; }
CGDIR="/sys/fs/cgroup${CG}"
test -d "$CGDIR" || { echo "STOP: cgroup dir absent: $CGDIR" >&2; exit 2; }
{
  echo "control_group=$CG"
  echo "cgroup_dir=$CGDIR"
  echo "memory.max=$(cat "$CGDIR/memory.max")"
  echo "memory.swap.max=$(cat "$CGDIR/memory.swap.max")"
  echo "cgroup.procs=$(tr '\n' ' ' < "$CGDIR/cgroup.procs")"
  echo "captured_utc=$(date -u +%FT%TZ)"
} | tee "$OUT/scope-record.txt"
test "$(cat "$CGDIR/memory.max")" = 8589934592 || { echo "STOP: memory.max mismatch" >&2; exit 2; }
test "$(cat "$CGDIR/memory.swap.max")" = 0 || { echo "STOP: memory.swap.max mismatch" >&2; exit 2; }
echo "SCOPE_READY"
