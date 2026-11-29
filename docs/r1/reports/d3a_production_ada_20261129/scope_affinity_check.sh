#!/bin/bash
# Engineering check for compute/20261129-01 (2): the scoped chunk command applies CPUs 64-79,
# the child worker inherits that affinity, and the 20 GiB user scope is the cgroup the chunk
# will run in.  No GPU, server, campaign or label is touched.
#
# It mirrors the driver's chunk line:
#   systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0 \
#       taskset -c 64-79 <python>
set -uo pipefail
CPU_LEASE="${D3A_CPU_LEASE:-/data1/zli538/r1_locks/cpus-64-79.lock}"
SCOPE="systemd-run --user --scope -p Delegate=yes -p MemoryMax=20G -p MemorySwapMax=0"
PY="${D3A_SYSTEM_PYTHON:-python3}"
OUT="${1:-}"

exec 8>"$CPU_LEASE"
flock -n 8 || { echo "STOP: cpu lease busy"; exit 75; }

run() {
  $SCOPE taskset -c 64-79 "$PY" - <<'PY'
import os, subprocess, sys

def read_cgroup():
    line = [ln for ln in open("/proc/self/cgroup").read().splitlines() if ln.startswith("0::")][-1]
    return line.split("::", 1)[1]

def read_affinity():
    for line in open("/proc/self/status"):
        if line.startswith("Cpus_allowed_list:"):
            return line.split(":", 1)[1].strip()
    return "missing"

def read_memmax(cg):
    try:
        return open(f"/sys/fs/cgroup{cg}/memory.max").read().strip()
    except OSError as exc:
        return f"unreadable: {exc}"

cg = read_cgroup()
print(f"parent_pid={os.getpid()}")
print(f"parent_cgroup={cg}")
print(f"parent_memory_max={read_memmax(cg)}")
print(f"parent_cpus={read_affinity()}")
code = (
    "import os\n"
    "def a():\n"
    "    return [l.split(':',1)[1].strip() for l in open('/proc/self/status') if l.startswith('Cpus_allowed_list:')][0]\n"
    "def c():\n"
    "    return [l for l in open('/proc/self/cgroup').read().splitlines() if l.startswith('0::')][-1].split('::',1)[1]\n"
    "print(f'child_pid={os.getpid()}')\n"
    "print(f'child_cgroup={c()}')\n"
    "print(f'child_cpus={a()}')\n"
)
proc = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
sys.stdout.write(proc.stdout)
sys.stderr.write(proc.stderr)
raise SystemExit(proc.returncode)
PY
}

if [ -n "$OUT" ]; then
  run | tee "$OUT"
else
  run
fi
