# P.4 phase 2 Ada label-free preflight

Task `local/20261130-17`, item 3. This check uses the formal
`r1.c3.train.p4_phase2 sft-data` entry point in `--preflight` mode and
the same live-fetch authority guard as the data build. It gates the
`phase2_second_guard_preflight_sha256` in the
[unsigned authorization](../authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261130.md).
Run the first pass before G.5 ends. Repeat the guard at the final launch
commit after train/dev release, with the bound data spec and release
receipt metadata. Use a fresh Engineering job ID and attempt directory
for each pass. Keep label partitions closed during this check.

## Ada command

Use `ucrtasl` as `zli538` with the reviewed Track P venv and an eligible
RTX 6000 Ada device. Compute checks the job journal, Paper B priority and
existing P.4 IDs, then attests the current GPU index, UUID, model, free
memory and lease path. Prepare a clean checkout `PAPER` of published
`CODE` and an absolute fresh capture directory `CAP`. Select
`PYTHON=/data1/zli538/paperb_p4_20261127/venv/bin/python` only after
matching the accepted runtime receipt. Keep the project publication origin.
The block takes the reviewed per-card lease. Set `CARD` and `GPU_UUID`
to the attested index and UUID. The label-free path
does not initialize a model.

```sh
(
set -eu
test "$(git -C "$PAPER" rev-parse HEAD)" = "$CODE"
test -z "$(git -C "$PAPER" status --porcelain --untracked-files=no)"
test "$(hostname -s)" = ucrtasl
test "$(id -un)" = zli538
test ! -e "$CAP"
test "$(nvidia-smi -i "$CARD" --query-gpu=uuid --format=csv,noheader)" = "$GPU_UUID"
exec 9>>"/data1/zli538/r1_locks/gpu${CARD}.lock"
flock -n 9
export CUDA_VISIBLE_DEVICES="$GPU_UUID"
mkdir "$CAP"
export CAP CODE
"$PYTHON" - <<'PY'
import json
import os
from pathlib import Path
out = Path(os.environ["CAP"]) / "preflight.json"
record = {"schema": "trackp_p4_phase2_data/v1", "paper_commit": os.environ["CODE"], "sources": {}}
out.write_text(json.dumps(record, sort_keys=True) + "\n")
PY
(
  cd "$PAPER"
  PYTHONDONTWRITEBYTECODE=1 "$PYTHON" -m r1.c3.train.p4_phase2 sft-data \
    --spec "$CAP/preflight.json" --preflight
) >"$CAP/published.json" 2>"$CAP/published.stderr"
)
```

Use the signed-phase P.4 convention for `AR_HARNESS_ROOT` and verify that
the staged harness is the proposed phase-2 pin
`897d83c8efa364ec2fdd37288241cc42e01d7274`. Record its SHA, the actual
Python executable SHA, package freeze, GPU indexed inventory and
co-tenant count and memory at start and end. Bind the job ID, lease holder,
device UUID, command and code SHA in the host receipt.

The formal command advertises and fetches published main on every call,
checks published ancestry of the exact checkout, committed file identity,
the additions-only PLAN rule, the split and source authority, D8 and the
original sweep-1 label **tree entry**. No label value, partition,
evaluation file, model, tokenizer snapshot or campaign ledger is opened.
The empty-source preflight JSON contains no paths to train/dev data.
`t1_release_published` is reported from PLAN. A pre-release preflight can
pass while this is false. It leaves the build gate closed. When the
signed G.5 tail amendment is present in the checkout, the same guard
also checks its published byte identity.

## Guard matrix

After the real-origin preflight, use fresh clones of the same `CODE`, and
an isolated throwaway Git origin initialized from published `CODE`. Keep
the job tracking ref at the cloned commit. Publish only fixture mutations
to the isolated origin. Each independent case invokes the command above
with that checkout and a fresh receipt path. Preserve expected refusal
stderr and rc 2. Synthetic receipt inputs, when used, carry only dummy
digests, zero evaluation rows, source, tier and `stage: traindev`. Use the
full set of three source records with their receipt hashes in the
[interface below](#formal-data-spec-and-reports), point unused table/index
paths at absent synthetic locations, and omit every partition body.

| Case | Expected result |
|---|---|
| Published origin with exact code, fresh attempt | Exit 0. Receipt shows the fetched main SHA, checkout SHA, protected-file SHA-256s and `opened_label_files: 0`. |
| Allowed PLAN append after job clone | Exit 0. The fetched main and PLAN digest advance while the tracking ref and pinned PLAN digest stay at the old values. |
| Changed pinned PLAN statement | Exit 2 before reading receipt metadata. |
| Changed source classification, freeze, split authority or original label tree entry | Exit 2. In a tree-entry negative case point it to a synthetic object. Preserve the original raw label block. |
| Changed train/dev receipt bytes or wrong stage or output roster | Exact fresh metadata probes pass. Changed bytes or stage/output roster are refused. Leave all partition bodies absent in the positive case as proof that the path does not open them. |
| Failed fetch or checkout mismatch | Exit 2. No successful receipt. |
| Evidence command with the real released T0 authorities and no published T1 release | Exit 2 with the T1 authorization failure. For this row use synthetic source stubs and deliberately absent partition paths. Supply `--variant pooled --out "$ABSENT" --preflight-receipt "$CAP/published.json"` and omit `--preflight`. Confirm the output remains absent. |

Report the checkout, advertised and tracking SHAs, source-block tree
identity, per-case exit/diagnostic, observed path/receipt hashes, and
absence of label partition opens. Archive host and case receipts, stdout,
stderr, GPU lease receipts and `SHA256SUMS`. Independent Tier E review
checks the exact code and case outputs. Compute returns the accepted
receipt SHA-256 for the phase-2 authorization. This and the released
train/dev sources still precede the single phase-2 signature.

For the final pass use the same command on the exact launch code
descended from the signed train/dev and amendment rows. Pass the real
bound `$DATA_SPEC` in place of the empty-source spec. This opens
the three `RECEIPT.json` metadata files, with no partition reads.
Require both `t1_release_published` and `t1_release_committed` true,
all three metadata probes, the tail-amendment digest, and the exact
`spec_sha256` and `paper_commit`. The guard matrix and final-pass
receipts are reviewed together. Record the exact final-pass JSON SHA-256
in `phase2_second_guard_preflight_sha256`. The formal build rechecks
that pinned receipt against its committed and live protected authority.

## Formal data spec and reports

The data JSON uses `trackp_p4_phase2_data/v1`, the exact `paper_commit`
and source objects `sweep1`, `sweep2`, `g5`. Each names absolute
`table` and `release_root` paths, `receipt_sha256`, and
`table_sha256` mapping `proposals.jsonl`, `build.json`, and for T0
`configs.json` to their digests. The `sweep2` object additionally has
absolute `index` and `index_sha256`. Sweep 1 uses the canonical
classification, freeze and index, with the reviewed FEAT-ONE identity.
The release root contains `<source>/traindev/RECEIPT.json` and its
released train/dev partition. The bound G.5 receipt must cite the signed
v2 split and tail amendment and provide the entry for each T1 node.
R1-1GC-FALLBACK rows are excluded from model inputs.

The coordinator binds the data spec digest in the author-signed phase-2
note's `data_spec_sha256`, the G.5 digest in
`T1_train_dev_receipt_sha256`, and publishes an exact author row in
PLAN with this proposed row format.

```text
| R1-P4-PHASE2-A5-LAUNCH | Use the signed P.4 phase-2 authorization `docs/r1/authorizations/trackp_p4_phase2_YYYYMMDD.md` (sha256 `<digest>`). |
```

The separate
project-signed launch spec and stage prerequisites are recorded in the
phase-2 authorization. No formal build is authorized before those
records and releases.

After publication run the same `sft-data` entry point without
`--preflight` with the bound `--spec`, `--preflight-receipt "$FINAL_PREFLIGHT"`,
`--variant pooled` or
`--variant sweep2_only`, and fresh `--out`. For a fold add
`--fold node:<T0-node>` or `--fold suite:<T1-suite>`. Use
`p4_phase2.load_training_data` with the emitted SFT-manifest digest so
Stage S observes the twin weights.
Training loss weights are rescaled to mean one over that exact training
partition, as recorded in the manifest. A failed build preserves any
partially written train/dev outputs under the declared `.partial` path.
A retry uses a fresh approved output path. The two full-population variants
share exact primary dev membership and frozen train-block base rates.
They carry table, source and PRE-SPLIT bindings into the SFT manifest.
The formal training launcher and candidate-selection decision are a
later stage.

Use `suite-report --data "$DATA" --data-sha256 "$DATA_SHA256"
--predictions "$DEV_PREDICTIONS" --predictions-sha256 "$PREDICTIONS_SHA256"`
on this same module after each fit and, separately, after calibration.
The dev prediction JSON carries `data_sha256`, `arm`, `variant`,
`fold`, `lr`, `seed`, `checkpoint_sha256`,
`selection_sha256`, `calibration_sha256` and a
`probabilities` map from every primary dev proposal ID to a 12-bin
vector. Checkpoint provenance is required. Prior selection provenance is
required for a calibrated report. Extra or absent predictions, wrong
manifest, illegal phase attributes and invalid vectors are refused.
The report has aggregate, per-suite and node/source/tier strata with
train/dev counts, separate divergent and intentionally unlabelled
duplicate counts, other missingness, equal-node RPS skill, NLL, both ECEs,
PIT and interval-width ratio. Nodes with absent or zero-RPS reference
are listed. Their RPS skill is omitted from the mean. Other metrics
use the admitted dev rows.

## Planning roster and GPU-hours

| Lane | Planned jobs | Training-step GPU-h in the sizing scenario |
|---|---:|---:|
| Full roster | 72, 4 bases × 2 variants × 3 LR × 3 seeds | 67.7 |
| Fold roster | 360, 10 folds × 2 Kev bases × 2 variants × 3 LR × 3 seeds | 332.8 |
| Full-population learning curve | Up to 96, 4 points × 4 bases × 2 variants × 3 seeds at selected LR | 27.0 |
| Total | Up to 528 | 427.5 |

This is a planning scenario. T0 has 850 sweep-2 and 593 sweep-1 released
train labels. Provisionally allow 2,000 G.5 train rows from ten candidate
nodes at 200 each before split and quality filters. That gives 3,443 pooled
and 2,850 sweep-2-only rows for this scenario. The audit band counts
audited proposals, so additional inert rows can change the size. At effective batch 16 and
five epochs, round each epoch up to 216 or 179 optimizer steps. Folds
use these same row counts without taking credit for left-out rows. The
250/500/1,000/2,000-row learning points use at most 80/160/315/625 steps.
Use the phase-1 mean steady per-step seconds 1.16/5.58 (Kev 0.8B/4B)
and 1.17/5.80 (Qwen 0.8B/4B). [Timing basis](../reports/trackp_p4_p5_timing_20261128/P4_P5_TIMING_20261128.md)

Budget **about 535 GPU-h for planning**, including an explicit provisional
25% allowance for model load, dev scoring, calibration and sealing.
Report exact row/token counts and split digests, staged-load/evaluation
timings, actual GPU-hours and calendar occupancy separately after release
and preflight. Pending Ada combined-prompt memory and throughput may
change the projection. Coordinator and author set the stage reporting
threshold after those receipts. Paper B ordering and R1-NO-TIMEOUT apply.
