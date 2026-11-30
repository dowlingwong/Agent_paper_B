#!/bin/bash
set -u
BASE=/work/dwong/d3a_audit_20261130
OUT=$BASE/condcheck2_$(date -u +%Y%m%dT%H%M%SZ)
mkdir -p "$OUT"
exec > "$OUT/run.log" 2>&1
echo "start $(date -u +%Y-%m-%dT%H:%M:%SZ)"
{
  echo "utc=$(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "host=$(hostname)"
  echo "nproc=$(nproc)"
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
# Audit environment, warm; bounded so a cold import cannot hang the record.
PY=/ceph/dwong/r1_prepare_20261025/venv/bin/python
{
  echo "interpreter=$PY"
  timeout 90 "$PY" -c 'import sys, sklearn, numpy, pandas, scipy; print("version", sys.version.split()[0]); print("executable", sys.executable); print("sklearn", sklearn.__version__); print("numpy", numpy.__version__); print("pandas", pandas.__version__); print("scipy", scipy.__version__)' 2>&1
  echo "env_rc=$?"
} > "$OUT/env.txt"
{
  echo "harness=/work/dwong/d3-audit-harness-20261128"
  grep -o '^[0-9a-f]\{40\}$' /work/dwong/d3-audit-harness-20261128/.git/HEAD 2>/dev/null | sed 's/^/HEAD=/'
  test -d /work/dwong/d3-audit-harness-20261128 && echo "harness_present=yes" || echo "harness_present=no"
} > "$OUT/harness.txt"
python3 - "$OUT/cotenancy.log" <<'PY' 2>&1
import json, sys, time
out = sys.argv[1]
def load1():
    return float(open('/proc/loadavg').read().split()[0])
with open(out, 'w') as fh:
    for i in range(6):
        v = load1()
        rec = {"utc": time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               "load1": v, "free_for_others": 40.0 - max(0.0, v - 16.0),
               "ok": 40.0 - max(0.0, v - 16.0) >= 10.0}
        fh.write(json.dumps(rec) + "\n")
        if i < 5:
            time.sleep(5)
PY
echo "done $(date -u +%Y-%m-%dT%H:%M:%SZ)"
