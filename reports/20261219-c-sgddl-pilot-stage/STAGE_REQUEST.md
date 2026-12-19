# Stage request · C §4E SGD-DL development pilot (≤ 64 roots) · 19 Dec 2026

Written by the Coordinator under the 19 Dec parallel order (runbook at research main b76b79b61; excerpt attached). Kind: stage. It covers execution, scoring, the specified reads, reporting and publication in one ACCEPT and PLAN entry. Nothing new is requested: no direction, hypothesis, budget increase or protected access.

## 1. What runs

The development pilot of the DACBench v1.1 "C · SGD-DL checkpoint forks" (excerpt attached) runs on CIFAR-10 **training batches only**: 45,000 train and 5,000 validation in canonical order, with the official test set denied before any I/O.
- **Roots.** Exactly **64 new development roots**, balanced **32 / 32** between the prefix rates 0.001 and 0.01, fixed now, before the run.
- **Per root.**
  - Five prefix epochs, then a checkpoint after epoch 5.
  - Three restored epoch-6 actions (0.001 / 0.01 / 0.05), each continued at 0.01 through epoch 10.
- **Scoring.** Every trace and trigger is recorded and scored with the v1.1 scientific-failure rules: 20 at the trigger and at later endpoints; empty prefix roots count against coverage and are never replaced.
- **Outputs.** Development results only: planned / eligible / empty / failed counts, support, the nine-column design rank, divergences and failures. There is no held-out evaluation, no larger collection, no new autoresearch forks and no trajectory training.

## 2. Bindings

| Item | Binding |
|---|---|
| Pilot code | branch `local-20261219-78-paperc-sgddl-pilot` @ **`88a072a6098409837f497a3e5bc3680d8487f5d5`**. It supersedes the blocked `c0f150742`, which created the output directory twice. Files: `r1/c3/sgd_dl_pilot.py` `84df7cd32c5bad4e23d675723dd77381367795b2c6392cd950be0f49f622631b`; `r1/tests/test_sgd_dl_pilot.py` `3f6d9b441fab0bf35059beaf37622ea0f794a0ccbb4cc39d8f66fcf985863a00`. |
| Restoration code (reused) | `r1/c3/sgd_dl_restore.py` `9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d` (codex/bc-sgddl-restore-20261219 @ 821ad18f5, parent of the pilot branch). Local's review: ACCEPT WITH MINORS, nothing blocking. |
| Restoration qualification (reused) | Receipt `coord/infra` 320e28a91: 100/100 epoch units on TASL-7 RTX 4090 GPU-ab72fb4a…4b92654babb1; torch 2.6.0+cu124; Python 3.12.16; 0.017873252 GPU-h charged. The pins are unchanged; Compute re-verifies them in the receipt before launch. |
| Tests | Affected tests: Local 8 passed (log `00c50bb4…`). Codex independently ran 26/26 on 88a072a6 plus 961b5d8e, including its own regressions. This includes a full `main(['run', …])` synthetic CPU run through the real CLI, which completes roots 0 and 1, and a check that a second invocation on the same output directory refuses before writing. **Before launch: one matched full suite on the final candidate** (R1-BC-EXPERIMENT-TIME rule 3), with zero new FAILED/ERROR ids against its base. |
| Seeds | v1.1 seed split `fit` keys, with distinct init and epoch-order streams, kept disjoint from the engineering roots 0 and 1. Collision scan: 109 published registries, plus a membership check against the sparse LeadingOnes B v1.1 ledger (8,021,776 records, `530546d9…`, 726 probes, 0 collisions). |
| Data | The official CIFAR-10 Python `data_batch_1`…`data_batch_5`, with pinned MD5s, shape and format. Symlinks are rejected. `test_batch` is never staged or read. |
| Prediction freeze | The pilot's prediction or design digest is published on `coord/compute` **before** any validation map is computed (runbook). No validation metric is read before then. |
| Command | On TASL-7 in a fresh output directory: `CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=<leased UUID> /home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python -B -m r1.c3.sgd_dl_pilot run --roots 64 --device cuda --train-dir <train-only dir> --out <fresh> --commit 88a072a6098409837f497a3e5bc3680d8487f5d5`. The `--commit` value must equal the deployed `git rev-parse HEAD`; the launcher checks this, as the review minor requires. |

## 3. Resources, attempts and STOPs

- **Budget.** C §4E allows 2.25 GPU-h in total; **2.232126748 GPU-h remain** after -77.
- **Estimate.** Linear from qualification: 0.0035746504 GPU-h per root, **0.2288 GPU-h for 64 roots**. The admission guard is 0.5 GPU-h, so the admitted total is 0.7288 GPU-h, inside the remainder.
- **Resources.** One TASL-7 RTX 4090 lease on CPUs disjoint from any D.3c use. The card is released at a complete root boundary if a ready D.3c pair needs it (runbook). Actual held card-seconds are charged, including staging and failed starts.
- **Attempts.** One attempt. A resume or replacement after an infrastructure failure is allowed only from the first incomplete root, in fresh storage, inside the remaining allowance, with the failure recorded. No root is replaced because of its outcome, and the sample is never shrunk after outcomes are seen.
- **STOP conditions.** STOP on any of:
  - a state, tensor, batch, loss or sibling mismatch;
  - a restore fingerprint mismatch;
  - a test-split access attempt;
  - a seed collision;
  - an input hash mismatch;
  - the budget being exhausted;
  - an unclear GPU identity (exactly one visible device, which must match the lease).
  Every STOP keeps its incomplete evidence.

## 4. Order, roles and publication

1. **Coordinator.** Technical acceptance of 88a072a6, then publication to research main. The matched full suite must PASS first.
2. **Science.** Stage ACCEPT, followed by the PLAN entry.
3. **Compute (sole submitter).** Launches, monitors and collects the receipt.
4. **Local.** Scores the results and writes the development report, using the published summaries only.
5. **Coordinator.** Technical check, then publication to research main.
6. **Writer.** Uses only the development results in the C fragment, labelled as pilot feasibility, with no held-out claim.

## 5. Asked of Science

ACCEPT this stage as bound, or list every remaining blocker at once.
