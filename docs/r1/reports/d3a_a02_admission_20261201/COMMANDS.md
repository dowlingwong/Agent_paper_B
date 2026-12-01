# Commands — D.3a a02 admission receipt (compute/20261201-01 item 2)

All remote commands ran read-only over the Ada evidence tree
(`/data1/zli538/paperb_d3a_20261129/`) as user `zli538` on `ucrtasl` (`ada_server`, reached
from the Mac through the `tasl2` ProxyJump). Nothing under `runs/` or
`work/d3a_prod_launch_20261129/` was written; all outputs went to
`work/d3a_admission_20261201/`.

## 1. Identify the run and its capture

```sh
CAP=/data1/zli538/paperb_d3a_20261129/work/d3a_prod_launch_20261129/driver_launch_a02_20261129
cat "$CAP/launch.status"      # attempt=a02, chunks=49, driver_rc=0, ended_utc 2026-11-30T22:11:33Z
cat "$CAP/DRIVER_EXIT"        # 0
tail -3 "$CAP/driver.log"     # chunk_rc=0 tag=49 ; leases_released
cat "$CAP/lease_end.txt"
python3 - <<'EOF'             # status.log exits must be chunk_rc=0 tag=01..49 in order
import sys
exits=[l[l.index("chunk_rc="):].strip() for l in open(sys.argv[1]) if " chunk_rc=" in l]
print(exits == ["chunk_rc=0 tag=%02d" % i for i in range(1,50)])
EOF
```

## 2. Run the reviewed failure monitor over the complete set

The script is the reviewed `compute/20261130-09` monitor, copied from published main
(`docs/r1/reports/d3a_audit_window_20261130/captures/d3a_analysis.py`, sha256
`426d7fc01813a882c502e5591502607c1b2e294d715f1ec9bd88a34df39b498f`) and checked byte-identical on Ada:

```sh
W=/data1/zli538/paperb_d3a_20261129/work/d3a_admission_20261201
A=/data1/zli538/paperb_d3a_20261129
C=$A/work/d3a_prod_launch_20261129
sha256sum $W/d3a_analysis.py
python3 "$W/d3a_analysis.py" \
  --runs-root "$A/runs" \
  --chunks-tsv "$C/record/chunks.tsv" \
  --driver-log "$C/driver_launch_a02_20261129/driver.log" \
  --out "$W/captures/d3a_failure_analysis_49chunks.json" \
  --snapshot-label a02-49chunks --max-chunk 49
```

Result: `TOTAL charged=17368 invalid=1593 runtime=22 failures=1615 rate=9.2987%`,
`finalized=49 pending=0 threshold=18.53%`, no projection remains.

## 3. Build the receipt

```sh
cd "$W" && python3 build_admission.py
```

`build_admission.py` reads `chunks.tsv`, verifies each chunk's `SHA256SUMS` with
`sha256sum -c --quiet`, hashes the seal bytes, reads each campaign's sealed
`snapshots/final.json` `w` (the launcher's charged-runs definition), cross-checks
`summary.json["worker_runs"]`, takes the per-chunk failures from the reviewed monitor, checks
the roster / caps / seeds / single GPU model / 18.53 % gate, and writes `ADMISSION.json` plus
`captures/gates.json`. It exits non-zero with a STOP if any gate fails.

Determinism: run it twice and compare the receipt bytes.

```sh
cp ADMISSION.json captures/ADMISSION_run1.json
python3 build_admission.py
cmp captures/ADMISSION_run1.json ADMISSION.json && echo IDENTICAL
sha256sum ADMISSION.json
# 6172f10529d2fe6b9132888d9ad8f4d2a19b2e9c2e485c8d2bd376276826547a
```

## 4. Independent per-chunk checks

```sh
# instance seeds, W, llm cap, chunk status, proposer/model checks (49/49)
python3 - "$C/record/chunks.tsv" <<'EOF'
import json,os,sys
rows=[l.rstrip("\n").split("\t") for l in open(sys.argv[1]) if l.strip()]
bad=[]
for launch,out in rows:
    node=os.path.basename(out).split("__")[1]
    c=json.load(open(os.path.join(out,"chunk.json")))
    want=[f"{node}__s{s}" for s in range(6201,6219)]
    for key,val in (("instances",want),("W",20),("llm_cap",80),("status","complete"),
                    ("proposer_check","pass"),("model_check","pass"),
                    ("gpu_model","NVIDIA RTX 6000 Ada Generation")):
        if c.get(key)!=val: bad.append((os.path.basename(out),key,c.get(key)))
print("chunks_checked=%d problems=%d" % (len(rows), len(bad)))
EOF
```

Result: `chunks_checked=49 problems=0`; no `*STOP*` file under `runs/`; no `stop` line in the
driver log.

## 5. Runtime-error classes

For each charged `runtime_error` record, read its `raw_log_ref` and extract only the first
exception line (no metric value is read or recorded):

```sh
# 22 / 22 -> "ParserError: while parsing a flow mapping"
```

See `captures/a02/runtime_error_classes.txt`.

## 6. Host snapshot

`captures/ada_snapshot_20261201.txt` records `hostname`, UTC, `nvidia-smi` (all eight cards),
the foreign compute processes, `r1_locks`, `df /data1`, the 49 chunk directories and 49 chunk
seals, and the absence of a D.3a process.

## 7. Transfer and local verification

The capture tarball was streamed from Ada to the Mac, extracted under
`docs/r1/reports/d3a_a02_admission_20261201/`, and every file's sha256 is bound in
`SHA256SUMS.txt`:

```sh
shasum -a 256 -c SHA256SUMS.txt
```

No repository code changed, so no `r1/tests` run applies.
