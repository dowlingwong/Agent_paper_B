# D.3b terminal audit and paired analysis

Task `local/20261208-07`. Compute uses this checkout after publication
of the signed D.3b launch note and the exact audit row. Campaign run
`d3b-prod-20261208-a` remains bound to
`ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`. Use a separate audit checkout
from published main. The coordinator records the code and independent
review under the audit authority approved by the author.

[Signed rev 7](../authorizations/D3_PREDECLARATION_DRAFT_20261129_R7.md#72-audit-k--10-seeds-67016880-host-deepthought-cpus) ·
[D.3a audit precedent](D3A_TERMINAL_AUDIT_20261130.md)

## Publish the audit binding

After tier-E acceptance, use the canonical note digest, audit code SHA and
committed review digest in PLAN §10. The review must contain a line
`Code-Commit: <audit-code-commit>` and the verdict line `Verdict: ACCEPTED`.
Publish the note and `R1-D3B-LAUNCH` row under the author's launch decision.

```markdown
| R1-D3B-TERMINAL-AUDIT | Under the signed D.3b note `docs/r1/authorizations/d3b_20261208.md` (sha256 `<signed-note-sha256>`), authorize the deepthought terminal audit, G7 assembly and single frozen analysis using audit code commit `<audit-code-commit>` and independent review `docs/r1/reviews/D3B_TERMINAL_AUDIT_REVIEW_20261208.md` (sha256 `<review-sha256>`). |
```

All commands verify the current published main reference, require a clean
detached audit checkout and verify the configured authority. Use the same
audit commit throughout. Set `AR_HARNESS_ROOT` to a clean harness checkout
at `9bb416805175149eb87b71f28d77530572aa4bce`. Run with Python and its
dependencies installed in the selected environment so the provenance
check sees environment paths, the harness source and the paper checkout.

## Admit the completed 14 chunks on Ada

Reconcile the production driver exit and job journal. Admit just the
14 accepted chunk directories with 18 complete campaigns each. Verify
the signed §10 conditions against the entire admitted set and preserve
the production completion record, including the selected attempts, exits,
their original seals, and the final campaign gates. Give the independently
checked completion receipt the following admission record. The reviewer
verifies the completion receipt digest and the charged-run and failure
counts from the admitted campaigns and records the admission file's SHA-256.

```json
{
  "schema": "r1_d3b_audit_admission/v1",
  "run_id": "d3b-prod-20261208-a",
  "paper_commit": "ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3",
  "note_sha256": "<published signed-note SHA-256>",
  "manifest_sha256": "<signed campaign manifest SHA-256>",
  "section_10_verdict": "PASS",
  "driver_exit": 0,
  "completion_receipt_sha256": "<reviewed production completion receipt SHA-256>",
  "chunks": {
    "A3__digits_mlp__r0": {
      "seal_sha256": "<original chunk SHA256SUMS digest>",
      "charged_runs": 0,
      "worker_failures": 0
    }
  }
}
```

Expand `chunks` to all 14 arm/node pairs. Use actual counts in each row.
Give `CAMPAIGNS` a parent with the 14 admitted chunk directories named
`<ARM>__<node>__r0`, preserving their original sealed bytes and retry
histories. Keep the admission receipt outside that parent. Stage in an
unused directory. The transfer projects snapshots and keep configurations
for G6 and campaign summaries and events for G7 and observed usage. Source
campaign trees, raw worker run logs and sealed sweep partitions stay in
place. The projection preserves original seals and adds a transfer seal.

```bash
git fetch origin main
git switch --detach "$AUDIT_CODE"
unset PYTHONPATH
export PYTHONDONTWRITEBYTECODE=1
"$STAGE_PYTHON" -B -m r1.c3.d3.d3b_audit stage \
  --campaigns "$CAMPAIGNS" --admission "$ADMISSION" \
  --admission-sha256 "$ADMISSION_SHA" --out "$STAGE_OUT"
(cd "$STAGE_OUT" && sha256sum --check --strict SHA256SUMS)
```

Transfer the projection host-to-host to deepthought. Preserve the
reviewed admission digest and rehash the transfer.

## Run the deepthought CPU audit

Reconcile the journal, watcher and any prior audit attempt before dispatch.
Use the deepthought e1 replay environment and its clean pinned harness.
The same lease as D.3a protects the CPU lane. The launcher checks the
40-CPU host, caps audit workers at 16, leaves at least ten logical CPUs
available to others and logs co-tenancy. It defers a busy start. A failed
or non-finite audit seed or a co-tenancy breach during the audit seals a
STOP. Keep the receipts and apply the coordinator's disposition.

```bash
git fetch origin main
git switch --detach "$AUDIT_CODE"
unset PYTHONPATH
export AR_HARNESS_ROOT=/work/dwong/d3-audit-harness-20261128
export PYTHONDONTWRITEBYTECODE=1 CUDA_VISIBLE_DEVICES=""
export OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1
AUDIT_PYTHON=/ceph/dwong/r1_prepare_20261025/venv/bin/python3
"$AUDIT_PYTHON" -B -m r1.c3.d3.d3b_audit run \
  --staged "$STAGED" --admission-sha256 "$ADMISSION_SHA" \
  --out "$AUDIT_OUT" --scratch "$SCRATCH"
(cd "$AUDIT_OUT" && sha256sum --check --strict SHA256SUMS)
```

Use new disjoint output and scratch paths for each authorized attempt.
The G6 seed block is `6700 + 10 * (instance_seed - 6201) + k` for
`k = 1..10`, paired with D.3a. The frozen cache and unchanged-incumbent
rule apply. Require exit 0 and a reviewed complete audit seal covering
252 campaigns and both arm groups. Confirm stage, source binding,
co-tenancy log and the declared outcome records. Set `AUDIT_SHA` to the
reviewed audit `SHA256SUMS` digest.

## Assemble G7 and run the frozen analysis once

Select and record one durable `FINAL_OUT` for the whole production run
before dispatch, and reconcile it and the analysis journal before invoking
`finish`. Once `analysis_started.json` exists, any failure requires
coordinator disposition. The audit attempt's path may change after a
permitted retry. Keep the recorded analysis destination for this run.

Use the reviewed audit checkout and numerical environment on deepthought.
The launcher checks the exact audited transfer, G7 schema and token/fallback
reconciliation. It binds the published D.3a outcome and analysis digests
from the signed note, calls the frozen analysis once, and requires the
D.3a family to reproduce exactly before sealing results.

```bash
"$AUDIT_PYTHON" -B -m r1.c3.d3.d3b_audit finish \
  --staged "$STAGED" --admission-sha256 "$ADMISSION_SHA" \
  --audit "$AUDIT_OUT" --audit-sha256 "$AUDIT_SHA" --out "$FINAL_OUT"
(cd "$FINAL_OUT" && sha256sum --check --strict SHA256SUMS)
```

The deliverable includes the G7 table, frozen analysis, and `results.json`.
Arm rows report mean audited gain in σ-node units across the 126 paired
instances per arm and totals for the charged runs, calls, tokens, skips,
keeps and per-campaign distinct executed configurations. The declared
paired contrasts carry their original intervals and Holm results. Report
production Kev GPU time as `unmeasured`, and `n/a` for the other arms.
The observed sidecar service elapsed seconds occupy their own column.
Report infrastructure losses and retries from the Compute journal.
