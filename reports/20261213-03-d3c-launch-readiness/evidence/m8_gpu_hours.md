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
2. **Proposer card.** The driver validates the proposer attestation but does
   not time the proposer lease. Wrap the `llama-server` lifetime in a small
   `flock` holder that writes one JSON record when the lease is taken and one
   when it is released:

   ```text
   /home/dowling/r1_locks/gpu0.lock              (TASL-7)
   <attempt>/proposer/gpu-lease.json             (schema d3c_gpu_lease/v1)
   ```

   Required fields: `schema`, `host`, `gpu_uuid`, `lease_path`, `pid`,
   `started_utc`, `ended_utc`, `held_seconds`. The holder must be the process
   that owns the lock for the whole `llama-server` lifetime; the driver's
   proposer attestation must name the same `pid`, `lease_path`, `gpu_uuid` and
   `base_url`.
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
