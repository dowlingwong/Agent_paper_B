#!/bin/bash
# add. 91 item 2 / add. 92 item 2: read-only check for systemd user scope and cgroup fencing on Ada.
# Nothing is created, started or written; no unit is run.
set -u
echo "== host"; hostname; date -u +%FT%TZ; uname -r
echo "== whoami/id"; id -un; id -u
echo "== cgroup version"; stat -fc %T /sys/fs/cgroup 2>&1
echo "== own cgroup"; cat /proc/self/cgroup
echo "== cgroup controllers (root)"; cat /sys/fs/cgroup/cgroup.controllers 2>&1
CG=$(awk -F: '$1=="0"{print $3}' /proc/self/cgroup)
echo "== own cgroup dir: $CG"
ls -la "/sys/fs/cgroup$CG" 2>&1 | head -20
echo "== delegated controllers in own user slice"
U=/sys/fs/cgroup/user.slice/user-$(id -u).slice
ls -ld "$U" 2>&1; cat "$U/cgroup.controllers" 2>&1; cat "$U/cgroup.subtree_control" 2>&1
ls -ld "$U/user@$(id -u).service" 2>&1; cat "$U/user@$(id -u).service/cgroup.controllers" 2>&1
cat "$U/user@$(id -u).service/cgroup.subtree_control" 2>&1
echo "== writable? (test -w only, no write)"; test -w "$U/user@$(id -u).service" && echo "user@ service dir writable" || echo "user@ service dir not writable"
echo "== systemd"; systemctl --version 2>&1 | head -2
echo "== user manager"; systemctl --user is-system-running 2>&1; echo "rc=$?"
echo "XDG_RUNTIME_DIR=${XDG_RUNTIME_DIR:-unset} DBUS_SESSION_BUS_ADDRESS=${DBUS_SESSION_BUS_ADDRESS:-unset}"
ls -ld "/run/user/$(id -u)" 2>&1; ls -la "/run/user/$(id -u)/bus" 2>&1
echo "== linger"; loginctl show-user "$(id -un)" -p Linger -p State 2>&1
echo "== systemd-run present"; command -v systemd-run; systemd-run --version 2>&1 | head -1
echo "== user units listing (read-only)"; systemctl --user list-units --type=scope --no-pager 2>&1 | head -10
echo "== prctl subreaper availability (kernel)"; grep -E '^(NoNewPrivs|Seccomp)' /proc/self/status
echo "== private b4f root (listing only)"
ls -la /data1/zli538/paperbc_ada_20261219/b4f/ 2>&1
ls -la /data1/zli538/paperbc_ada_20261219/ 2>&1
echo "== tmux sessions (names only)"; tmux ls 2>&1 | cut -d: -f1
echo "== python3 system"; command -v python3; python3 --version
echo "== done"; date -u +%FT%TZ
