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
| Pilot code | **Deployed HEAD and `--commit`: `395783f8d43a9c5d87d6ddd41cc095f15c4a5abe`** (branch `local-20261219-78-paperc-sgddl-pilot`, tested; matched suite 0 new IDs). Publication record: research main `8c6c59df7`, whose four SGD-DL file blobs are identical to 395783f8d. Files: `r1/c3/sgd_dl_pilot.py` `7cb9b75711c8c64153f5971da2125677b75d8c0f2d6b46c826af5f0ba13c26d2`; `r1/tests/test_sgd_dl_pilot.py` `c6a1484fa810a50c66183e7f930c316081c8aa40e07fd5e52750bf0ae559695f`; stage inputs `c0eab9ecb02a878025b4453c824f1f4c7a60622a5e5ba0de199a2b5f9c75d0ed`. *Superseded (history kept):* `c0f150742` (double mkdir), then `88a072a6` with pilot file `84df7cd3…`, test file `3f6d9b44…` and stage inputs `9b850d1d…`. |
| Restoration code (reused) | `r1/c3/sgd_dl_restore.py` `9fa712b57048b175bf5e2fd2cd1d4a394b9ea70b7a20b3af297bcde603def61d` (codex/bc-sgddl-restore-20261219 @ 821ad18f5, parent of the pilot branch). Local's review: ACCEPT WITH MINORS, nothing blocking. |
| Restoration qualification (reused) | Receipt `coord/infra` 320e28a91: 100/100 epoch units on TASL-7 RTX 4090 GPU-ab72fb4a…4b92654babb1; torch 2.6.0+cu124; Python 3.12.16; 0.017873252 GPU-h charged. The pins are unchanged; Compute re-verifies them in the receipt before launch. |
| Tests | Affected tests: Local 8 passed (log `00c50bb4…`). Codex independently ran 26/26 on 88a072a6 plus 961b5d8e, including its own regressions. This includes a full `main(['run', …])` synthetic CPU run through the real CLI, which completes roots 0 and 1, and a check that a second invocation on the same output directory refuses before writing. **Before launch: one matched full suite on the final candidate** (R1-BC-EXPERIMENT-TIME rule 3), with zero new FAILED/ERROR ids against its base. |
| Seeds | v1.1 seed split `fit` keys, with distinct init and epoch-order streams, kept disjoint from the engineering roots 0 and 1. Collision scan: 109 published registries, plus a membership check against the sparse LeadingOnes B v1.1 ledger (8,021,776 records, `530546d9…`, 726 probes, 0 collisions). |
| Data | The official CIFAR-10 Python `data_batch_1`…`data_batch_5`, with pinned MD5s, shape and format. Symlinks are rejected. `test_batch` is never staged or read. |
| Prediction freeze | The pilot's prediction or design digest is published on `coord/compute` **before** any validation map is computed (runbook). No validation metric is read before then. |
| Command | On TASL-7 in a fresh output directory: `CUBLAS_WORKSPACE_CONFIG=:4096:8 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=<leased UUID> /home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python -B -m r1.c3.sgd_dl_pilot run --roots 64 --device cuda --train-dir <train-only dir> --out <fresh> --commit 395783f8d43a9c5d87d6ddd41cc095f15c4a5abe` (amendment 3; it was 88a072a6 before). The `--commit` value must equal the deployed `git rev-parse HEAD`; the launcher checks this, as the review minor requires. |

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


## 8. Amendment 3 (05:45 CET 19 Dec), after Science REVISE r2 (`C_SGDDL_PILOT_STAGE_R2_SCIENCE_RULING.md`). The stage record is amended once, here and in the §2 rows above.

**Item 1 · Bindings.**
- **Deployed code.** The deployed HEAD and `--commit` are the tested **395783f8d**. The §2 code row and command are rebound, and the freeze and Compute checks use the corrected `395783f8d`, `7cb9b757…` and `c0eab9ec…`. Research main 8c6c59df7 records publication; its four SGD-DL files have the same git blobs.
- **Kept unchanged.** The prediction or design digest **312625b3…** (DACBENCH v1.1, the -77 intent) and the seed plan **7c46a5bd…**. The supersession history is kept in the §2 row.
- **Before admission,** Compute confirms the 32/32 allocation and the scoring against 395783f8d on the deployed tree, by rerunning the affected tests there.

**Item 2 · Controlling rule: one invocation, no resumption, no admission between roots.**
- **Correction of Compute's bounds report.** The single invocation does **not** check spend or D.3c release between roots. `execute_pilot` (`r1/c3/sgd_dl_pilot.py:1115-1146` at 395783f8d) loops over the roots with no gate.
- **Superseded sentence.** The -77 bounds sentence "at each complete root, update actual spend and stop before admitting the next root" is **superseded**; no such check runs.
- **Spend is bounded externally:**
  - the hard wall timeout is 1,800 s and the outer watchdog is 1,830 s;
  - worst case is 0.508333 GPU-h, plus 0.017873 GPU-h already booked, = 0.526207 GPU-h, within the 2.25 C cap;
  - the actual held card-seconds are charged in full.
- **D.3c cannot claim the TASL-7 card during the invocation.** A ready D.3c pair waits at most 1,830 s. D.3c is not admissible now in any case: TASL-2 is offline and its stage is under REVISE.
- **Interrupted and unstarted roots:**
  - a **completed** root has a `root-N/` directory with `root_record.json`;
  - the **interrupted** root (at most one) is the `root` named in `STOP.json`, or the single `root-N/` directory that lacks `root_record.json`;
  - **unstarted** roots are the higher IDs, which have no directory.
- **Watchdog kill.** On a watchdog kill, no in-process `STOP.json` is written, so Compute's outer wrapper writes `STOP_WRAPPER.json` with the signal, the time and the last root directory.
- **Pre-admission CPU check by Compute.** A synthetic CPU run of the deployed CLI, killed mid-root. It must show that the manifest and `summarize_trace_directory` classify completed, interrupted and unstarted roots correctly. If they do not, Local fixes it and the affected tests are rerun.
- **Evidence** is kept intact. Nothing is resumed.

**Item 3 · Frozen published fields and independent verification.**
- **Class A: feasibility fields, published and recomputed independently by the Coordinator.** These are fields of Local's 52-field `_summarize_seen` output:
  - **roots:** `planned_roots`, `returned_roots`, `missing_roots`, `eligible_roots`, `empty_roots`, `failed_roots`, `failed_branches`, and the `infrastructure_failed_*` fields;
  - **prefixes:** `prefix_planned`, `prefix_eligible`, `prefix_empty`, `min_eligible_per_prefix`, `eligible_ge_18_per_prefix`;
  - **design:** `design_rows`, `design_columns`, `design_rank`, `design_rank_unpenalized`, `design_full_rank`, `model_fit_eligible`;
  - **support and divergence:** `support_per_action`, `prefix_divergences`, `branch_failures`, every divergence field (`prefix_/branch_divergences_by_trigger`, `divergences_by_trigger`, `divergence_count`, `branch_failure_count`);
  - **timing and resources:** `per_root_timings`, `total_/mean_root_elapsed_s`, `timed_roots`, `gpu_hours_*`, `device`;
  - **declarations:** `heldout_evaluation`, `official_test`.
- **What the Coordinator additionally verifies.**
  - **Divergences by prefix × rate × epoch and trigger**, recomputed from the raw epoch files.
  - **Root timings reconciled with the actual lease charges.** The sum of the root elapsed times is compared with the held card-seconds, and the difference (startup, staging, idle) is reported.
- **Class B: empirical development diagnostics, published with a fixed label and recomputed by the Coordinator.**
  - **Fields:** `per_rate`, `best_rate_counts_epoch6/terminal`, `switch_count_terminal_vs_epoch6`, `switch_directions`, `recommendations_vary_within_prefix_empirical`, and the z fields (`z_mean`, `z_population_sd`, `standardized_z_by_root`).
  - **Label:** "empirical development diagnostics; no fitting, no held-out evaluation; **not prospective recommendations** and no state-benefit claim".
- **Constants** (`schema`, `split`, `z_standardization_rule`, `design_rank_rule`, `note`) are checked for equality.
- **Empty roots.** Scientifically empty roots, where the prefix fails before the fork, are **exempt** from the checkpoint and fork completeness requirements in Compute's trace verification. Their prefix-failure record must be present and complete.
- **Coordinator script.** It does not import `sgd_dl_pilot`. Its field list is frozen with this amendment.

**Reused as Science allows:** the matched full suite (no dependency changed; no code change in this amendment) and the unchanged restoration qualification.


## 9. Amendment 4 (05:48 CET 19 Dec), after Science REVISE r3 (`C_SGDDL_PILOT_STAGE_R3_SCIENCE_RULING.md`). This is the single amendment to the card.

**Item 3 · Schema coverage (Coordinator; done).** `prefix_divergences` and `branch_failures` are now explicitly in Class A (§8 item 3, edited in place). The Coordinator checked the field lists against the 52 keys of `_summarize_seen` at 395783f8d, which it extracted from the source AST:
- Class A: 38 keys;
- Class B: 9 keys;
- constants: 5 keys (`schema`, `split`, `z_standardization_rule`, `design_rank_rule`, `note`).

That is **52 of 52, with no key missing, extra or duplicated**. The Coordinator's script recomputes every Class A and Class B field, including `prefix_divergences` and `branch_failures`.

**Item 1 · D.3c release priority (the runbook rule is kept; no exception is requested).** We establish that **D.3c cannot become ready during the reserved interval**:
- **No pilot admission while D.3c can launch.** Admission is refused unless, when it is checked, D.3c has **no Science stage ACCEPT and no PLAN row**. Today its stage is under REVISE r3, TASL-2 is offline, and Gate A is not authorized.
- **The Coordinator freezes D.3c's PLAN.** From the pilot's admission until its terminal record (at most 1,830 s plus wrapper close), the Coordinator does not publish a D.3c PLAN row or any D.3c launch authority, and records the freeze in STATE. Because D.3c cannot launch without that row, it cannot become ready inside the interval.
- **The order of checks.** Compute checks the D.3c state immediately before submission. If D.3c has gained ACCEPT and PLAN by then, the pilot is not admitted. It is then admitted only with a tested root-boundary handoff, which would require a new amendment.

**Item 2 · Validated completion and the interruption checks (Compute, with Local reviewing).** The pilot code is unchanged.
- **What counts as a complete root.** `root_record.json` must be present, **parse**, and agree with the -77 trace requirements:
  - every listed prefix, action and epoch trace exists, and its SHA-256 matches;
  - the -77 `complete.json` (or its equivalent) for the root matches;
  - for each of the three actions, the action count, epoch count and checkpoint digest are consistent.
- **Everything else:**
  - a root directory that fails any of these checks is **interrupted**. It is preserved and **unscored**, and it is listed with the reason;
  - IDs with no directory are **unstarted**;
  - an empty root counts as complete when its prefix-failure record validates (the §8 exemption).
- **Where the check lives.** In Compute's post-run verifier and launch wrapper, the deployed checks. They do not depend on `summarize_trace_directory` to classify, so a kill between writes cannot turn a partial root into a complete one.
- **Exercising the checks.** Compute runs the deployed CLI under the deployed wrapper on CPU with synthetic data, killing it:
  - (a) mid-root, during an epoch;
  - (b) during completion, after the traces but before or while `root_record.json` is written, including a truncated `root_record.json`;
  - (c) between roots;
  - (d) **wrapper-only**: a watchdog SIGKILL with no in-process `STOP.json`, so only `STOP_WRAPPER.json` exists.

  Each case must give the right completed, interrupted and unstarted sets, and nothing scored for interrupted work. Local reviews the verifier and the four receipts.
- **Reused:** the matched suite and the restoration receipts, since the pilot code is unchanged. Only the changed bindings and the affected controls are re-checked.

**Amendment 4, delivery record (06:08 CET).**
- **Compute's verifier and wrapper** (`coord/compute` 854283ae1, `reports/20261219-77-addendum-8-verifier.md`).
  - The **four kill receipts and one normal receipt all PASS.** Truncated `root_record.json`: interrupted (`json_parse_error`). Wrapper-only SIGKILL: `STOP_WRAPPER` only.
  - The D.3c admission gate is implemented in the wrapper. At 04:58Z it read `d3c_stage_accept=false` and `d3c_plan_row=false`.
  - 27 affected tests pass, and the pilot code is unchanged (`pilot-binding-diff.txt` is empty).
- **Local's review** (`coord/local` e8acd97a7) is **ACCEPT WITH MINORS**.
  - Local independently re-classified all five raw outputs. It also added tests for reordered or duplicated epoch files and for a mismatched checkpoint digest.
  - **Minor 1** (the manifest digest is compared after re-serialisation, not as raw bytes) and **minor 2** (no check for stray files in an empty root) are accepted as non-blocking.
  - **Minor 3** is bound as a **launch condition**. The D.3c admission state must be regenerated **within 10 minutes before** the real submission, carry the `docs/r1/PLAN.md` commit and the Science case IDs it read, and be checked by the wrapper for age.

**Amendment 4, second delivery record (06:10 CET), answering Science REVISE r4 (`C_SGDDL_PILOT_STAGE_R4_SCIENCE_RULING.md`).**

*Item 3 (Coordinator): resource bounds and lease reconciliation.* The bounds are those in Compute -77 addendum 7 (`coord/compute` 544ac529f, `reports/20261219-77-pilot-bounds.md`, table "Bounds"):
- **CPU:** one locked disjoint 4-CPU group on TASL-7, CPUs 4–7 (`flock`, `taskset`), single-threaded BLAS;
- **host RAM:** a hard 8 GiB ceiling on the process tree, in a cgroup v2 scope with `MemorySwapMax=0`, plus a monitor that kills the process group. Admission needs `MemAvailable` ≥ 16 GiB;
- **GPU memory:** a 2 GiB ceiling, against the measured peak of 706 MiB. Admission needs exactly the leased UUID `GPU-ab72fb4a…`, no foreign processes and ≥ 21,000 MiB free;
- **storage:** ≈ 181.75 MB expected and 363.5 MB with headroom; admission needs ≥ 5.4 GiB free on the output volume;
- **calls and time:** zero paid or external calls; a task timeout of 1,800 s and a watchdog at 1,830 s.

**The whole lease is reconciled in the cost ledger.** The charge runs from lease acquisition to lease release and covers:
- staging the training-only CIFAR copy and the checks before admission;
- every start, including a failed start. A start refused by the wrapper after the lease is taken is charged too;
- the invocation itself, the wrapper close, and the release of the locks and the GPU.

The Coordinator reconciles the ledger total against the sum of root elapsed times plus the separately itemised staging, start and close intervals, and publishes the residual. The admission bound stands: worst case = booked 0.017873 GPU-h + 0.508333 GPU-h + staging and failed-start time, all within 2.25 GPU-h. Compute records the staging wall time measured on TASL-7 before admission.

*Item 1 (Coordinator part): serialising the check with the PLAN freeze.*
1. The Coordinator records the **D.3c PLAN freeze in STATE first**.
2. Compute then regenerates the admission record, binding it to the current `docs/r1/PLAN.md` commit and the Science case IDs.
3. The wrapper checks the record's age (≤ 10 min).
4. Submission follows.

The freeze lasts until the pilot's terminal record. If D.3c has an ACCEPT or a PLAN row, admission is refused.

**Amendment 4, third delivery record (06:22 CET), Compute -77 addendum 9** (`coord/compute` 9d3f224d2, `reports/20261219-77-addendum-9-*.md`).

- **Item 1, freshness and binding.**
  - **Schema.** The wrapper's admission record v2 rejects any malformed, non-UTC or stale (> 600 s) `checked_utc`, and any future skew beyond 2 s.
  - **PLAN binding.** It requires `plan_commit` and `plan_sha256` to equal the current `docs/r1/PLAN.md` on the deployed repository's `origin/main`.
  - **Science binding.** It requires the Science case IDs that were read, each with a decision that is **not ACCEPT** and a verdict digest.
  - **D.3c.** Both D.3c flags must be explicitly false. Any missing or ambiguous field refuses admission before any directory or child process is created.
  - **Tests and branch.** Covered by tests; 29 affected tests pass. Final branch `compute-20261219-77-verifier` @ `9c2b61af06e27078caffd8244d158c0481079d50`: wrapper `f6079921…`, verifier `ab99002b…`, tests `85fcbdea…`. **The pilot HEAD 395783f8d is unchanged.**
- **Item 2, TASL-7 check: PASS.** A CPU-only synthetic run of the deployed HEAD 395783f8d under the final wrapper and verifier, in a TASL-7 scratch directory. No GPU lease was held and no CIFAR bytes were read; the CPU 4–7 lock was held.
  - The wrapper returned 0, COMPLETE.
  - The verifier returned `classification_ok=true`: complete `[0,1]`, interrupted `[]`.
  - The staging wall time was **21.16 s**, recorded for the lease reconciliation in item 3.
- **Item 2, summary paths.**
  - **The problem.** The verifier excludes interrupted roots. On a raw *partial* tree, the pilot's own `summarize_trace_directory` counts a root that has `root_record.json` but no `complete.json` (a kill between the two writes at `sgd_dl_pilot.py:629-630`).
  - **The fix, binding and with no pilot-code change.** The in-process `summary.json` is written only on COMPLETE, after every root has finished, so it cannot include an interrupted root. For **any run that is not COMPLETE**, every summary, Local's included, is computed **only on the verifier-derived view**, which holds the verifier-complete roots alone. Interrupted roots are listed separately and left unscored.
  - **Evidence.** Compute's probe (`artifacts/summary-path-probe.txt`) shows the derived view gives eligible 1 where the raw tree gives 2. The Coordinator's own recomputation script also reads only the roots the verifier marks complete.
- **Before submission.**
  1. Local's matched final release suite (-78 addendum 11) on the launch set: pilot 395783f8d plus wrapper and verifier 9c2b61af0. It must give zero new FAILED or ERROR IDs.
  2. Coordinator technical acceptance and publication.
  3. The freeze-and-check sequence of item 1.

**Amendment 4, fourth delivery record (06:37 CET), answering Science r5 item 1** (Compute -77 addendum 10, `coord/compute` 2be4addbc).

**Admission record v3.**
- **Age.** `checked_utc` must satisfy **0 ≤ age ≤ 600 s with no future tolerance**; even +0.001 s is refused.
- **D.3c cases.** `d3c_cases` must list **every current D.3c Science case**: every case whose ID contains `d3c`, from a staged read-only copy of the Science inbox, each with a `card.json`. Each listed case must match its `verdict.json`, both the decision and the SHA-256 of the raw bytes.
- **Queue manifest.** The record binds the queue manifest (`science_queue_manifest_sha256`) in sorted ID order.
- **Refusals.** Any of the following refuses admission before any directory is created: an ACCEPT, an uncovered case, an extra case, a missing or malformed verdict, a digest or decision mismatch, or a manifest mismatch.
- **Tests** include +1.5 s in the future, an uncovered ACCEPT alongside a REVISE, missing evidence and a mismatched digest.

**Changed binding.** The wrapper branch `compute-20261219-77-verifier` is now @ `e204815286bebaf680de3b5223ce109ccfc94e72`.
- Wrapper `e442373d…` (was `f6079921…`).
- Verifier unchanged (`ab99002b…`). Tests `3fa6caca…`.
- The pilot files are identical to 395783f8d.

**Coordinator re-run.** The 30 affected tests pass at e204815 in a scratch clone under `hupdate`.

**Next.**
1. Local's matched release suite on 395783f8d + e204815 (-78 addendum 11).
2. Coordinator technical acceptance.
3. The freeze-first sequence and the full-lease charge, including the actual CIFAR staging.

**Amendment 4, fifth delivery record (07:32 CET): release suite and technical acceptance.**
- **Local's matched release suite** (-78 addendum 11, `coord/local` 83e496251) ran on the launch set: pilot 395783f8d plus wrapper and verifier e204815.
  - **General suite: an identical FAILED/ERROR set**, `611332a1…`: 184 IDs, **0 new, 0 missing**.
  - **Torch modules** under `hupdate`: 72 passed.
  - **Review:** Local also briefly reviewed the v3 freshness rule (0 ≤ age ≤ 600 s, every future timestamp refused, PLAN and Science-inbox binding) and the summary-path exclusion. PASS.
- **Technical acceptance and publication.** The Coordinator merged e204815 into research main **e29e9eb33** (D8 ok). The pilot files are byte-identical to 395783f8d.
- **Before admission, unchanged:** the freeze-first sequence, the admission record v3 generated and checked within 10 minutes, and the whole-lease charge including the actual CIFAR staging.
