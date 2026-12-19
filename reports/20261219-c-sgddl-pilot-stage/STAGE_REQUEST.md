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

## 6. Amendment 1 (19 Dec, after Science REVISE `C_SGDDL_PILOT_STAGE_SCIENCE_RULING.md`). Coordinator items 1 and 4. Items 2 and 3 are delegated to Local -78 add. 9 and Compute -77 add. 7.

**Item 1: prediction, criteria and chronology.**
- **Criteria.** The pilot's criteria are fixed in DACBench v1.1 § "C · SGD-DL checkpoint forks" (research main; excerpt attached) and in the runbook's "C SGD-DL pilot" paragraph. There is no held-out prediction: this is a development pilot.
- **Published digests.** The design inputs are published as Codex's `stage-inputs.json`, SHA-256 `9b850d1d99a7740d991957a097d3ab7baa785ac68479fe126adb5ca452b29b93`, with seed plan `7c46a5bd4963c60eeddb086c9a294a9d949e9a87180dde4223d4fab574ea5762`. They are on `coord/infra` faf49657d, committed 02:44:41 CET 19 Dec.
- **These digests are the pilot's design/prediction freeze.** Compute's prelaunch journal must quote them, and the run must reproduce them before the first epoch.
- **Chronology.**
  - **No development-root validation map exists yet.** No development root has been trained, the pilot code has never been run on CIFAR, and the only CIFAR execution was -77.
  - **-77 scope.** It used engineering roots 0 and 1 only; these are excluded from the development sample, and the seed audit shows they are disjoint. -77 computed losses solely to compare the live branch with the reloads. No metric was released, and only digests and timings were published.
  - **No premature exposure** of any development-root quantity occurred. If any is found, it is escalated, not absorbed.

**Item 4: independent verification and publication.**
1. **Compute.** After the run, Compute verifies every root and action trace (presence, SHA-256, completeness) and publishes the raw-trace manifest.
2. **Coordinator recomputation.** Before Local's summary-only analysis, the Coordinator **independently recomputes** the cleared summary fields from the raw traces with its own script, which does not import `sgd_dl_pilot`.
   - The fields: counts planned / eligible / empty / failed / infrastructure-failed; per-action support; the nine-column unpenalized design rank; divergences by v1.1 trigger; per-root timings; GPU-h.
   - The Coordinator then compares them field by field with the output of Local's summary function, and publishes every match or mismatch.
3. **Retained evidence.** All traces, checkpoints' digests, manifests, logs, receipts and the attempt ledger are kept on TASL-7, and digests go on `coord/compute`.
4. **Publication.** Every outcome is published, including failures and incompleteness. The single Science result verdict comes before any Writer interpretation, and Writer uses development-feasibility wording only.

**Item 1, addition: -77 chronology from Codex's provenance.**
- **Definitions pinned first.** The -77 intent was published and its push verified on `coord/infra` `34da0a6a27471c3fa714c0cdbd9d09bb909020ae` (`reports/20261219-07-sgddl-intent.md`), at commit time 01:07:28 UTC. It pins `DACBENCH_DEFINITIONS_20261215.md` SHA-256 `312625b3559fb3f7925817a26437ef09195f2a57b25c0225a597b2da4406d234`. These are the exact v1.1 bytes from 6b45c51ae (15 Dec), already present at research main 710ca9c14; lines 284–334 bind the rank, the scoring and positive savings.
- **The job started afterwards:** at 01:07:43 UTC, per `coord/infra` c60206ff3.
- **What -77 computed.** Inside engineering roots 0 and 1 only, it computed validation losses for the restoration comparison, and only after that pin. It recorded traces and released no metrics.
- **What -77 did not compute.** There is no development-root or evaluation map.
- **Conclusion.** The criteria were frozen and published before any validation computation, and no development quantity has been exposed.


## 7. Amendment 2 (05:41 CET 19 Dec): items 2, 3 and 5 delivered; seed-overlap note

- **Item 2 (Local and Compute: allocation, checks, scoring).** Local -78 addendum 9 (`coord/local` b9c579724, `reports/20261219-78-addendum-9.md`), new tip `395783f8d43a9c5d87d6ddd41cc095f15c4a5abe`, stage-inputs digest `c0eab9ecb02a878025b4453c824f1f4c7a60622a5e5ba0de199a2b5f9c75d0ed`.
  - **Allocation:** 32/32 roots, even IDs on prefix 0.001 and odd IDs on 0.01.
  - **Checks, each with its test:**
    - the pre-fork state fingerprint;
    - an identical restored checkpoint for all three actions;
    - identical suffix order fingerprints;
    - eligible-root standardisation with the population SD;
    - a nine-column unpenalised design rank;
    - all seven v1.1 divergence triggers, with the finite raw losses preserved.
  - **Scoring:** a failed action scores 20 from the failing epoch onward, and the earlier epoch-6 target is kept.
  - **Summary:** it is reconstructed from the raw trace directory alone and never reads `summary.json`.
  - **Guard:** 0.7288 GPU-h, within the bound of 2.2321.
- **Item 3 (Compute: resource and retry bounds).** Compute -77 addendum 7 (`coord/compute` 544ac529f, `reports/20261219-77-pilot-bounds.md`).
- **Item 5 (matched full suite, technical acceptance, publication order), done in that order.**
  - **Matched full suite**, identical interpreter, flags and skips. The base 710ca9c14 and the final 395783f8d have an **identical FAILED/ERROR set**, `611332a1…`: 184 IDs, **0 new, 0 missing**. Torch modules: 22 passed under `hupdate`.
  - **One flake:** a first final run showed one new ID in an untouched module (`test_a4_v7_points.py::test_no_work_before_the_guard_runs`, CPU accounting unavailable). It passed alone, and it was absent from the matched run 2. Both runs are preserved.
  - **Technical acceptance and publication:** the Coordinator accepted 395783f8d technically and merged it into research main **8c6c59df7** (D8 ok). This is engineering code only; **a run still requires Science stage ACCEPT and PLAN.**
- **Seed-overlap note** (Codex supplement, documented and not acted on).
  - Codex's audit (`coord/compute` faf49657d, `reports/20261219-17-sgddl-seed-check.md`) found **0 overlaps** of the 64 development seeds with §4F and the sparse LeadingOnes ledger.
  - The torch low-32 value 6735205 falls only *nominally* inside the E-SYN `p8_dev` INDEX interval. The actual DEV range is 6000000..6001199, and E-SYN uses a different generator, so the two do not share streams.
  - **The roster is kept; nothing was replaced ad hoc.**
- **Before admission, the item 5 checks are bound to Compute's sole submission:** deployed code = 8c6c59df7 / 395783f8d; the environment; the GPU lease; the seed roster `7c46a5bd…`; the file, order and split digests; the attempt ledger and the remaining balance. -77 is reused only where its dependencies match.
