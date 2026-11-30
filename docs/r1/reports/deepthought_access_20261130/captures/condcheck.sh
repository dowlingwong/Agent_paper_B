#!/bin/bash
# compute/20261130-17 condition check, revision 2 (review F1/F2/F3).
# Free-for-others uses the ACTUAL number of our audit workers included in load1,
# never a hard-coded 16.  Run with OUR_WORKERS=<n>; the script records cpus and
# our_workers in every cotenancy sample.
set -u
BASE=/work/dwong/d3a_audit_20261130
CPUS=${CPUS:-$(nproc)}
OUR_WORKERS=${OUR_WORKERS:-0}
OUT=$BASE/condcheck4_$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$OUT"
exec > "$OUT/run.log" 2>&1
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ) cpus=$CPUS our_workers=$OUR_WORKERS"

{
  echo "utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "host=$(hostname)"
  echo "nproc=$(nproc)"
  echo "cpus=$CPUS"
  echo "our_workers=$OUR_WORKERS"
  echo "loadavg=$(cat /proc/loadavg)"
  grep -E '^(MemTotal|MemFree|MemAvailable|SwapTotal|SwapFree)' /proc/meminfo
  echo "who:"; who 2>&1
  echo "df:"; df -h /work /ceph /home 2>&1
} > "$OUT/snapshot.txt"

# Safe process listing: /proc status+comm only, never cmdline or ps.
: > "$OUT/processes.txt"
for d in /proc/[0-9]*; do
  pid=${d#/proc/}
  uid=$(awk '/^Uid:/{print $2; exit}' "$d/status" 2>/dev/null) || continue
  [ "$uid" = "12100" ] || continue
  state=$(awk '{print $3; exit}' "$d/stat" 2>/dev/null) || state=?
  comm=$(cat "$d/comm" 2>/dev/null) || comm=?
  echo "$pid $state $comm" >> "$OUT/processes.txt"
done
echo "process_count=$(wc -l < "$OUT/processes.txt")" >> "$OUT/processes.txt"

# Interpreter version is immediate; the package imports are bounded because a
# cold filesystem can be slow.  If this times out, RECORD declares the P8 values
# inherited rather than measured here.
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python
{
  echo "interpreter=$PY"
  timeout 20 "$PY" --version 2>&1
  echo "version_rc=$?"
  timeout 180 "$PY" -c 'import sys, sklearn, numpy, pandas, scipy; print("version", sys.version.split()[0]); print("executable", sys.executable); print("sklearn", sklearn.__version__); print("numpy", numpy.__version__); print("pandas", pandas.__version__); print("scipy", scipy.__version__)' 2>&1
  echo "env_rc=$?"
} > "$OUT/env.txt"

H=/work/dwong/d3-audit-harness-20261128
{
  echo "harness=$H"
  test -d "$H" && echo "harness_present=yes" || echo "harness_present=no"
  git -C "$H" rev-parse HEAD 2>&1 | sed 's/^/HEAD=/'
  echo "status_porcelain_begin"
  git -C "$H" status --porcelain 2>&1
  echo "status_porcelain_end"
  git -C "$H" rev-parse HEAD:configs 2>&1 | sed 's/^/configs_tree=/'
  git -C "$H" rev-parse HEAD:src/autoresearch 2>&1 | sed 's/^/src_tree=/'
  sha256sum "$H/uv.lock" 2>&1 | sed 's/^/uv_lock=/'
} > "$OUT/harness.txt"

# The four R1-SWEEP2-B2-GO conditions: the environment and worker-runtime probe
# are inherited from the accepted P8 record (D3A_P8_HOST_20261128); the clean
# harness is re-captured above; the authority files are on main (P8).
{
  echo "authority_files=inherited from P8 (D3A_P8_HOST_20261128) and main; not re-read here"
  echo "worker_runtime_probe=inherited from P8 (16 pinned workers, 65 s, pre-launch 34.07 free cores)"
  echo "environment_values=measured in env.txt when env_rc=0; otherwise inherited from P8"
} > "$OUT/authority.txt"

python3 - "$OUT/cotenancy.log" "$CPUS" "$OUR_WORKERS" <<'PY' 2>&1
import json, sys, time
out, cpus, workers = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
def load1():
    return float(open('/proc/loadavg').read().split()[0])
with open(out, 'w') as fh:
    for i in range(6):
        v = load1()
        free = cpus - max(0.0, v - workers)
        rec = {"utc": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               "cpus": cpus, "our_workers": workers, "load1": v,
               "free_for_others": round(free, 2), "ok": free >= 10.0}
        fh.write(json.dumps(rec) + "\n")
        if i < 5:
            time.sleep(5)
PY

{
  ls -l /home/dwong/.ssh/rc 2>&1
  ls -ld "$BASE" 2>&1
  ls -l "$BASE/watch.sh" 2>&1
} > "$OUT/perms.txt"

echo "done $(date -u +%Y-%m-%dT%H:%M:%SZ)"
