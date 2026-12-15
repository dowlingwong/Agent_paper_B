#!/usr/bin/env bash
set -uo pipefail
OUT=$1
LEASE=$2
mkdir -p "$OUT"
exec 9>"$LEASE"
flock -n 9 || exit 3
python3 - "$OUT/gpu-lease.json" "$$" "$LEASE" <<'PY'
import datetime as dt, json, sys
path, pid, lease = sys.argv[1], int(sys.argv[2]), sys.argv[3]
json.dump({"schema": "d3c_gpu_lease/v1", "host": "TASL-2-dummy", "gpu_uuid": "GPU-dummy",
           "lease_path": lease, "pid": pid, "proposer_pid": None,
           "started_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
           "ended_utc": None, "held_seconds": None},
          open(path, "w"), sort_keys=True)
PY
setsid python3 -c "import time; time.sleep(300)" dummy_adapter > "$OUT/adapter.log" 2>&1 &
ADAPTER=$!
setsid python3 -c "import time; time.sleep(300)" dummy_llama_server > "$OUT/server.log" 2>&1 &
SERVER=$!
echo "$ADAPTER" > "$OUT/adapter.pid"
echo "$SERVER" > "$OUT/server.pid"
python3 - "$OUT/gpu-lease.json" "$SERVER" <<'PY'
import json, sys
path, pid = sys.argv[1], int(sys.argv[2]); r = json.load(open(path))
r["proposer_pid"] = pid
json.dump(r, open(path, "w"), sort_keys=True)
PY
echo "DUMMY_PROPOSER_READY $(date -u +%FT%TZ)" > "$OUT/READY"
wait "$SERVER" || RC=$?
python3 - "$OUT/gpu-lease.json" <<'PY'
import datetime as dt, json, sys
path = sys.argv[1]; r = json.load(open(path))
end = dt.datetime.now(dt.timezone.utc)
start = dt.datetime.strptime(r["started_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
r["ended_utc"] = end.strftime("%Y-%m-%dT%H:%M:%SZ")
r["held_seconds"] = (end - start).total_seconds()
json.dump(r, open(path, "w"), sort_keys=True)
PY
echo "DUMMY_PROPOSER_EXIT ${RC:-0}" > "$OUT/EXITED"
exit "${RC:-0}"
