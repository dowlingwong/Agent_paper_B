#!/bin/bash
# Read-only capture of the completed P.4 phase-2 grid on Ada.
# Usage: collect-final.sh OUTDIR
set -uo pipefail
HOST=${HOST:-ada_server}
ROOT=/data1/zli538/paperb_p4_phase2_20261206
OUT=${1:?usage: collect-final.sh OUTDIR}
mkdir -p "$OUT"

ssh -o BatchMode=yes -o ConnectTimeout=30 "$HOST" "bash -s -- '$ROOT'" > "$OUT/host.txt" 2>&1 <<'EOF'
ROOT=$1
date -u
hostname; id -un; nproc; free -g | head -2
nvidia-smi --query-gpu=index,uuid,name,memory.used,utilization.gpu,driver_version --format=csv,noheader
uptime
df -h /data1 / | tail -2
ps -eo pid,ppid,stat,etime,args | grep -E 'run-p4p2-all|run-grid\.sh|run-learning\.sh|p4_phase2_launch\.py|gen_learning' | grep -v grep || true
tmux list-sessions 2>&1 || true
EOF

ssh -o BatchMode=yes -o ConnectTimeout=30 "$HOST" "bash -s -- '$ROOT'" > "$OUT/grid.json" 2>&1 <<'EOF'
ROOT=$1
python3 - "$ROOT" <<'PY'
import hashlib, json, sys
from pathlib import Path
ROOT = Path(sys.argv[1]); OUT = ROOT/"out"/"trackp-p4-p2-a5-20261206-a"; RUN = ROOT/"run"

def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

jobs = []
for i in range(8):
    p = RUN/f"jobs.{i}"
    if p.exists():
        for line in p.read_text().splitlines():
            if line.strip():
                jobs.append(tuple(line.split("\t")))
for j in [("full","pooled","kev-0.8b","1e-05","0"), ("full","pooled","kev-4b","1e-05","0")]:
    if j not in jobs:
        jobs.append(j)

rows = []
for fold, var, arm, rate, seed in jobs:
    cell = OUT/fold.replace(":", "-")/var/f"{arm}-lr{rate}-s{seed}"
    attempts = sorted([p for p in cell.glob("attempt-*") if p.is_dir()])
    chosen = next((a for a in attempts if (a/"complete.json").exists()), None)
    if chosen is None and attempts:
        chosen = attempts[-1]
    row = {"fold": fold, "variant": var, "arm": arm, "lr": rate, "seed": int(seed),
           "cell": str(cell.relative_to(OUT)), "attempt": chosen.name if chosen else None,
           "status": "pending", "published_main": None, "launch_commit": None,
           "spec_sha256": None, "held_device_hours": 0.0, "gpu_uuid": None,
           "start_utc": None, "end_utc": None, "stop": None,
           "foreign_start": None, "foreign_end": None, "complete_sha256": None}
    if chosen is None:
        rows.append(row); continue
    c = chosen/"complete.json"
    if c.exists():
        d = json.loads(c.read_text())
        lease = d.get("lease", {}); launch = d.get("launch", {})
        row.update(status="sealed", published_main=launch.get("published_main"),
                   launch_commit=launch.get("project_signed_launch_commit"),
                   spec_sha256=launch.get("spec_sha256"),
                   held_device_hours=float(lease.get("held_device_hours", 0.0)),
                   gpu_uuid=lease.get("gpu_uuid"), start_utc=lease.get("start_utc"),
                   end_utc=lease.get("end_utc"), stop=d.get("stop", lease.get("stop")),
                   foreign_start=lease.get("other_processes_start"),
                   foreign_end=lease.get("other_processes_end"),
                   complete_sha256=sha(c))
    elif (chosen/"lease-start.json").exists():
        row["status"] = "running_or_pending"
    rows.append(row)

sealed = [r for r in rows if r["status"] == "sealed"]
by = lambda key: {k: sum(1 for r in rows if r.get(key) == k) for k in sorted({r.get(key) for r in rows}, key=str)}
summary = {
    "utc": __import__("subprocess").check_output(["date","-u","+%FT%TZ"], text=True).strip(),
    "expected_cells": len(rows), "sealed": len(sealed),
    "running_or_pending": sum(1 for r in rows if r["status"] == "running_or_pending"),
    "pending": sum(1 for r in rows if r["status"] == "pending"),
    "non_null_stop": sum(1 for r in sealed if r["stop"] is not None),
    "sum_held_device_hours": round(sum(r["held_device_hours"] for r in sealed), 9),
    "min_held": round(min((r["held_device_hours"] for r in sealed), default=0), 9),
    "max_held": round(max((r["held_device_hours"] for r in sealed), default=0), 9),
    "by_attempt": by("attempt"),
    "by_published_main": by("published_main"),
    "by_launch_commit": by("launch_commit"),
    "by_spec_sha256": by("spec_sha256"),
    "by_gpu_uuid": by("gpu_uuid"),
    "foreign_process_cells": sum(1 for r in sealed if (r["foreign_start"] or {}).get("count") or (r["foreign_end"] or {}).get("count")),
    "sealed_complete_sha256": {r["cell"]: r["complete_sha256"] for r in sealed},
    "rows": rows,
}
print(json.dumps(summary, indent=2, sort_keys=True))
PY
EOF

ssh -o BatchMode=yes -o ConnectTimeout=30 "$HOST" "bash -s -- '$ROOT'" > "$OUT/status.txt" 2>&1 <<'EOF'
ROOT=$1
for f in all.status grid.status select.status calibrate.status learning.status GLOBAL_STOP LEARNING_GLOBAL_STOP; do
  if [ -e "$ROOT/run/$f" ]; then echo "===== run/$f"; cat "$ROOT/run/$f"; else echo "===== run/$f ABSENT"; fi
done
echo "===== fit-done"; wc -l "$ROOT/run/fit-done.txt" 2>/dev/null || echo ABSENT
echo "===== fit-failures"; wc -l "$ROOT/run/fit-failures.txt" 2>/dev/null; md5sum "$ROOT/run/fit-failures.txt" 2>/dev/null; cat "$ROOT/run/fit-failures.txt" 2>/dev/null
echo "===== learning-done"; wc -l "$ROOT/run/learning-done.txt" 2>/dev/null || echo ABSENT
echo "===== learning-jobs"; cat "$ROOT/run/learning-jobs.json" 2>/dev/null || echo ABSENT
echo "===== selection.json"; find "$ROOT/out" -name selection.json -print0 | sort -z | xargs -0 -r sha256sum
echo "===== run/select-*.json"; ls -l "$ROOT"/run/select-*.json 2>/dev/null || echo NONE
echo "===== run/calibrate-*.json"; ls -l "$ROOT"/run/calibrate-*.json 2>/dev/null || echo NONE
echo "===== calibrate outputs"; find "$ROOT/out" -iname '*calibrat*' -type f -print0 | sort -z | xargs -0 -r sha256sum
echo "===== calibrate stderr tail"; for f in "$ROOT"/run/calibrate-*.stderr; do [ -s "$f" ] && { echo "--- $f"; tail -5 "$f"; }; done 2>/dev/null
echo "===== receipts"; echo "lease-receipt $(find "$ROOT/out" -name lease-receipt.json | wc -l)"; echo "lease-start $(find "$ROOT/out" -name lease-start.json | wc -l)"
echo "===== drivers"; for f in run-grid.sh run-learning.sh run-p4p2-all.sh gen_learning.py; do echo "--- $f"; sha256sum "$ROOT/$f" 2>/dev/null; bash -n "$ROOT/$f" 2>&1 && echo "bash -n OK"; done
echo "===== attempt-03 count"; find "$ROOT/out" -type d -name 'attempt-03' | wc -l
echo "===== preserved STOP-era attempt-01 trees"; find "$ROOT/out" -path '*kev-4b*' -name 'attempt-01' -type d | while read d; do [ -f "$d/complete.json" ] || echo "$d"; done | wc -l
EOF
ls -l "$OUT"
