# M8 — held GPU-hour tracking for the two TASL cards

**Scope.** The D.3c engineering smoke holds two physical cards: TASL-2
`GPU-4d623e76-7587-ee15-a633-46f60d220d94` (worker plus Q6(a) A5 sidecar) and
TASL-7 `GPU-ab72fb4a-f3de-6e37-f03b-4b92654babb1` (proposer). The planning
bound is **6.2 held GPU-h**, a reporting threshold only (R1-NO-TIMEOUT). The
threshold is crossed by the sum of held time on the two physical cards over
all attempts; actual device utilization is descriptive and does not decide a
check or an outcome.

## Method

1. **Worker card.** The driver holds the worker lease and writes the measured
   interval into the sealed terminal record as `lease_held_seconds`
   (`smoke-summary.json` on PASS, `STOP.json` on STOP). This is the held time
   on TASL-2; do not recompute it from process wall time.
2. **Proposer card.** The driver validates the proposer attestation
   (`d3c_proposer_attestation/v1`) but does not time the proposer lease. Start
   `llama-server` through the holder below, which holds the TASL-7 lock for the
   whole server lifetime and writes one `d3c_gpu_lease/v1` record:

   ```text
   /home/dowling/r1_locks/gpu0.lock              (TASL-7)
   <attempt>/proposer/gpu-lease.json             (schema d3c_gpu_lease/v1)
   ```

   Required fields: `schema`, `host`, `gpu_uuid`, `lease_path`, `pid`,
   `started_utc`, `ended_utc`, `held_seconds`. `pid` is the **holder** process
   that owns the lock; the server pid is recorded separately as
   `proposer_pid`. The driver's separate proposer attestation must name the
   same `host`, `gpu_uuid`, `lease_path` and `base_url`; its own `pid` is the
   live proposer health-server pid, which may differ from the holder pid, and
   its field set is fixed by the validator (`schema`, `host`, `gpu_uuid`,
   `gpu_model`, `base_url`, `lease_path`, `lease_held`, `pid`,
   `model_file_sha256`, `server_build_sha256`, `observed_utc`). Do not add the
   holder fields to the attestation.

   ```bash
   #!/usr/bin/env bash
   # proposer-holder.sh <attempt-root> <llama-server> [server args...]
   # TASL-7 only. Exits 75 before starting the server if the lease is held.
   set -euo pipefail
   ATTEMPT=$1; shift
   LEASE=/home/dowling/r1_locks/gpu0.lock
   OUT="$ATTEMPT/proposer"; mkdir -p "$OUT"
   test -n "${GPU_UUID:?set GPU_UUID to the TASL-7 GPU UUID}"
   exec 9>"$LEASE"
   flock -n 9 || { echo "proposer lease busy: $LEASE" >&2; exit 75; }
   python3 - "$OUT/gpu-lease.json" "$$" "$LEASE" "$GPU_UUID" <<'PY'
   import datetime as dt, json, socket, sys
   path, pid, lease, uuid = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
   json.dump({"schema": "d3c_gpu_lease/v1", "host": "TASL-7", "gpu_uuid": uuid,
              "lease_path": lease, "pid": pid, "proposer_pid": None,
              "started_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "ended_utc": None, "held_seconds": None},
             open(path, "w"), sort_keys=True)
   PY
   "$@" & SERVER=$!
   echo "$SERVER" > "$OUT/server.pid"
   python3 - "$OUT/gpu-lease.json" "$SERVER" <<'PY'
   import json, sys
   path, pid = sys.argv[1], int(sys.argv[2]); r = json.load(open(path))
   r["proposer_pid"] = pid
   json.dump(r, open(path, "w"), sort_keys=True)
   PY
   RC=0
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
   exit "$RC"
   ```

   A holder killed without `wait` returning leaves `ended_utc: null`; that is
   an invalid charge record and a STOP, not a zero-hour attempt. Keep the
   holder, server pid file and JSON under the attempt root outside every repo.
3. **Occupancy sampling (descriptive only).** While either card is held, sample
   every 60 s on its host:

   ```bash
   nvidia-smi --query-gpu=timestamp,uuid,memory.used,utilization.gpu \
     --format=csv,noheader >> "$OUT/gpu-occupancy.csv"
   nvidia-smi --query-compute-apps=gpu_uuid,pid,process_name,used_memory \
     --format=csv,noheader >> "$OUT/gpu-apps.csv"
   ```

   Keep the CSVs outside the paper checkout. They record foreign occupancy and
   sidecar peak behaviour; they do not replace the held-time figures.

## Command

Per attempt, after the sealed terminal record exists:

```bash
OUT=/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/<launch_id>-attempt-<n>
python3 - "$OUT" <<'PY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
term = out / "smoke-summary.json"
if not term.is_file():
    term = out / "STOP.json"          # a STOP still carries lease_held_seconds
rec = json.loads(term.read_text())
worker_h = float(rec.get("lease_held_seconds", 0.0)) / 3600.0
prop = json.loads((out / "proposer" / "gpu-lease.json").read_text())
prop_h = float(prop["held_seconds"]) / 3600.0
print(json.dumps({"attempt": out.name, "verdict": rec.get("verdict", "STOP"),
                  "worker_card_gpu_h": worker_h, "proposer_card_gpu_h": prop_h,
                  "attempt_total_gpu_h": worker_h + prop_h}, sort_keys=True))
PY
```

Cumulative figure across all attempts:

```bash
python3 - <<'PY'
import glob, json, os
total = 0.0
for p in sorted(glob.glob("/home/dowling/r1_tracks/d3c_smoke_20261213a/attempts/*/gpu-hours.jsonl")):
    for line in open(p):
        total += float(json.loads(line)["attempt_total_gpu_h"])
print(f"cumulative_held_gpu_h={total:.3f} threshold=6.2 crossed={total >= 6.2}")
PY
```

Write one `gpu-hours.jsonl` row per attempt (the per-attempt JSON above) under
the attempt directory, and one cumulative `GPU-HOURS.md` under the attempt
root. Report the figure once at crossing; the work continues unless the
coordinator finds a defect.

## Why this is exact enough

The quantity the note bounds is *held card time*, not active kernels. The
worker interval comes from the same `time.monotonic()` bracket that acquires
and releases the driver's `FileLease`; the proposer interval comes from the
process that holds the TASL-7 lock. Sampling is reported separately and is
never substituted for either interval. A failed admission before the lease is
taken contributes zero held time; a STOP after the lease is taken contributes
its recorded interval.
