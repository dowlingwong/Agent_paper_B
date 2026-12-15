#!/usr/bin/env bash
# compute/20261213-10 launch-08: create the delegated worker + driver user systemd scopes on TASL-2
# and write runtime/launch08-scope files. No lease, GPU, proposer, sidecar, campaign or protected read.
set -euo pipefail
R=/home/dowling/r1_tracks/d3c_smoke_20261213a
SD=$R/runtime/launch08-scope
UNIT_W=d3c-smoke-worker-launch08-20261215a
UNIT_D=d3c-smoke-launch08-driver-20261215a
fail() { echo "STOP: $*" >&2; exit 2; }
test ! -e "$SD" || fail "scope dir already exists: $SD"
systemctl --user list-units --type=scope --all --no-pager | grep -qE "$UNIT_W|$UNIT_D" && fail "launch-08 scope already exists"
tmux -L d3c-l08 list-sessions >/dev/null 2>&1 && fail "tmux -L d3c-l08 already exists"
mkdir -p "$SD"
# worker scope
setsid systemd-run --user --scope --collect --unit "$UNIT_W" \
  -p Delegate=yes -p MemoryMax=8G -p MemorySwapMax=0 sleep 86400 \
  > "$SD/worker-scope.log" 2>&1 < /dev/null &
sleep 3
CG=$(systemctl --user show -p ControlGroup --value "$UNIT_W.scope")
test -n "$CG" || { cat "$SD/worker-scope.log"; fail "worker scope ControlGroup empty"; }
CGDIR="/sys/fs/cgroup${CG}"
test -d "$CGDIR" || fail "worker cgroup dir absent: $CGDIR"
test "$(cat "$CGDIR/memory.max")" = "8589934592" || fail "worker memory.max mismatch: $(cat "$CGDIR/memory.max")"
test "$(cat "$CGDIR/memory.swap.max")" = "0" || fail "worker memory.swap.max mismatch: $(cat "$CGDIR/memory.swap.max")"
echo "$CGDIR" > "$SD/worker_cgroup.txt"
# driver scope with persistent tmux -L d3c-l08 main session
setsid systemd-run --user --scope --collect --unit "$UNIT_D" \
  -p Delegate=yes -- bash -c 'tmux -L d3c-l08 new-session -d -s main; sleep 86400' \
  > "$SD/driver-scope.log" 2>&1 < /dev/null &
sleep 3
DCG=$(systemctl --user show -p ControlGroup --value "$UNIT_D.scope")
test -n "$DCG" || { cat "$SD/driver-scope.log"; fail "driver scope ControlGroup empty"; }
DCGDIR="/sys/fs/cgroup${DCG}"
test -d "$DCGDIR" || fail "driver cgroup dir absent: $DCGDIR"
echo "$DCGDIR" > "$SD/driver_cgroup.txt"
PANE=$(tmux -L d3c-l08 list-panes -t main -F '#{pane_pid}' 2>/dev/null | head -1)
test -n "$PANE" || fail "tmux -L d3c-l08 main pane pid missing"
echo "$PANE" > "$SD/driver_pane_pid.txt"
# verify pane is inside the driver scope cgroup
PANECG=$(awk -F'::' '/^0::/{print $2}' "/proc/$PANE/cgroup")
test "$PANECG" = "$DCG" || fail "pane cgroup $PANECG != driver cgroup $DCG"
{
  echo "task compute/20261213-10 launch-08 scope creation"
  echo "host $(hostname)"
  echo "worker_unit $UNIT_W"
  echo "worker_cgroup $CGDIR"
  echo "worker_memory_max $(cat "$CGDIR/memory.max")"
  echo "worker_memory_swap_max $(cat "$CGDIR/memory.swap.max")"
  echo "driver_unit $UNIT_D"
  echo "driver_cgroup $DCGDIR"
  echo "driver_pane_pid $PANE"
  echo "tmux_session d3c-l08/main"
  echo "created_utc $(date -u +%FT%TZ)"
} > "$SD/scope-record.txt"
cat "$SD/scope-record.txt"
echo SCOPE_CREATED
