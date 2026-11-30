# D.3a terminal audit on deepthought

Compute operates this runbook after the coordinator publishes the signed audit addendum.
The campaign remains `d3a-prod-20261128-a`, Ada attempt `a02`. Its paper commit is
`421559da246170f3dcc53a815f5151b58821d6fb`. The audit checkout pins the later reviewed
launcher. The audit and the G7 build follow the signed D.3a note and frozen revision 7.
[Campaign note](../authorizations/d3a_20261129.md) · [Audit addendum draft](../authorizations/D3A_AUDIT_ADDENDUM_DRAFT_20261130.md) · [P8 host record](../reports/d3a_p8_host_20261128/D3A_P8_HOST_20261128.md)

## Admit the completed campaign

Check the `a02` driver exit, all 49 chunks and seals, all §10 campaign gates, and the
last host and lease record. Preserve the sealed source on Ada. Use the failure
monitor against the complete admitted set and corroborate its charged harness and
replicate counts. The review records the checked gates and the exact SHA-256 of the
following compact UTF-8 JSON receipt. Each of the 49 `chunks` entries uses its
`<ARM>__<node>__r0` directory name and original `SHA256SUMS` file digest. Derive
`charged_runs` and `worker_failures` from the admitted campaign records.
[Compute's failure monitor](../reports/d3a_audit_window_20261130/captures/d3a_analysis.py) · [Frozen §10](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#10-stop-rules)

```json
{
  "schema": "r1_d3a_audit_admission/v1",
  "run_id": "d3a-prod-20261128-a",
  "attempt": "a02",
  "predeclaration_sha256": "259605367d9b9569e3d7fdc72574b0e37ea9f63f451c46cbacdcb86aeeb293af",
  "section_10_verdict": "PASS",
  "chunks": {
    "A0__digits_mlp__r0": {"seal_sha256": "<original chunk seal sha256>", "charged_runs": 0, "worker_failures": 0}
  }
}
```

Put the reviewed receipt outside the runs and driver capture directories. Set
`ADMISSION` to its absolute path and `ADMISSION_SHA` to its reviewed digest. On Ada,
from a clean checkout of the reviewed launcher commit, project the admitted source
into a fresh staging directory. The command transfers only audit inputs and the run
identity and seal metadata. The per-chunk run trees and G7 campaign summaries stay
with the Ada evidence.

```sh
ADA=/data1/zli538/paperb_d3a_20261129
CAPTURE=$ADA/work/d3a_prod_launch_20261129/driver_launch_a02_20261129
STAGE_OUT=$ADA/work/d3a-a02-audit-inputs
PYTHONPATH="$ADA/pydeps_audit_ada" "$ADA/venv/bin/python" -B -m r1.c3.d3.audit_launcher stage \
  --campaigns "$ADA/runs" --a02-capture "$CAPTURE" \
  --admission "$ADMISSION" --admission-sha256 "$ADMISSION_SHA" --out "$STAGE_OUT"
(cd "$STAGE_OUT" && sha256sum -c SHA256SUMS)
```

Transfer the staging directory to deepthought. Keep its `SHA256SUMS`, the reviewed
admission digest and the transfer result in the Compute record. The launcher
allows exactly the original sealed snapshot and keep file roster plus the listed
metadata. It checks the admission digest and the 18.53% pooled gate independently
of the transfer seal.

## Install the detached run

Under `compute/20261130-17`, verify the detached watcher PID, the last exit receipt,
and the absence of a live audit or a second GO. Check the current conditions
before placing GO. Provision output and scratch space for preserved worker copies.
Use the exact code object from the signed addendum as `AUDIT_CODE`, a fresh attempt
suffix as `ATTEMPT`, and keep `ADMISSION_SHA` equal to the reviewed receipt digest.
Set `STAGED` to the transferred directory. Fill these variables with literal values
in the staged `run.sh` for `watch.sh`. The existing checked-out campaign repo stays
with its original pin.
[Compute's access record](https://github.com/dowlingwong/Agent_paper_B/tree/compute-20261130-17-deepthought-access/docs/r1/reports/deepthought_access_20261130)

```bash
#!/bin/bash
set -euo pipefail
AUDIT_CODE='<commit from signed addendum>'
ATTEMPT='<fresh audit attempt suffix>'
STAGED='<absolute path to the transferred staging directory>'
ADMISSION_SHA='<digest of the reviewed a02 admission receipt>'
BASE=/work/dwong/d3a_audit_20261130
VENV=/ceph/dwong/r1_prepare_20261025/venv
CHECKOUT=$BASE/paper-$ATTEMPT
git clone --no-checkout --single-branch --branch main \
  https://github.com/dowlingwong/Agent_paper_B.git "$CHECKOUT"
cd "$CHECKOUT"
git checkout --detach "$AUDIT_CODE"
for authority in docs/r1/PLAN.md docs/r1/authorizations/d3a_20261129.md \
    docs/r1/authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md \
    docs/r1/authorizations/d3a_audit_20261130.md; do
  git show "refs/remotes/origin/main:$authority" > "$authority"
done
unset PYTHONPATH
export PATH="$VENV/bin:$PATH"
export AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
exec "$VENV/bin/python3" -B -m r1.c3.d3.audit_launcher run \
  --staged "$STAGED" --admission-sha256 "$ADMISSION_SHA" \
  --out "$BASE/out-$ATTEMPT" --scratch "$BASE/scratch-$ATTEMPT"
```

Install `run.sh` before releasing GO through the Compute-controlled watcher. Preserve
the exact wrapper bytes in the Compute record because the watcher consumes the staged
`run.sh`. Record the GO timestamp, watcher PID, run PID, selected audit checkout,
exit code and log.
The pre-dispatch sample uses zero active audit workers. While running, the launcher
logs actual active workers and the estimated CPUs left to others every five seconds.
A busy pre-dispatch window defers the launch. A breach during the audit or a failed
or non-finite seed produces a sealed STOP. The launcher stops dispatch and preserves
in-flight G6 configuration calls before sealing. Wait for the coordinator's
disposition after a STOP. Keep all attempt roots, including capacity refusals.

## Handoff to G7

Require exit 0, `COMPLETE.json` with 882 campaigns and seven groups, and a verified
`SHA256SUMS`. Review the seal, `PREFLIGHT.json`, `cotenancy.log`, all three `Y_*.jsonl`
files and `g7_rows.jsonl`. Only after this review, pass one `--audit` argument for the
sealed audit root to `r1.c3.d3.assemble` and pass all 49 admitted G1 chunk directories
as `--chunk` arguments. Keep the G1 summaries on their sealed evidence path and use
the approved evidence transfer for G7. The original signed D.3a note governs the
one analysis read.
[G7 builder](../../../r1/c3/d3/assemble.py) · [Signed campaign note](../authorizations/d3a_20261129.md)
