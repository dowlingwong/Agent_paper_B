# Independent tier-E review: P.4 phase 2 (A5) launcher, launch spec and unsigned stage note

Code-Commit: d65dd7240cd7bd7032a296a794eafaef41f87f19
Launcher-Commit: 5951ab04013f508d453c6cc114a1b157a2f093bd (launcher and test bytes identical at the candidate tip)
Base: published main 7a8d9fbfabe030cc25a99b14030bec80c427baa9
Data caller: a951e25c430c5626786829f87417dbf76c32fe60
Task: `local/20261206-13` (card on `coord/coordinator`)

Scope: `r1/scripts/htcondor/trackp_p4/p4_phase2_launch.py`, `r1/tests/test_trackp_p4_phase2_launch.py`,
`docs/r1/proposals/trackp_p4_phase2_20261206/LAUNCH_SPEC.json` and `LAUNCH_HANDOFF.md`, the unsigned note
`docs/r1/authorizations/TRACKP_P4_PHASE2_A5_AUTHORIZATION_DRAFT_20261206.md`, and Local's review and recheck. I read
the caller primitives at `a951e25c` (`r1/c3/train/p4_phase2.py`, `audit._key_block`, `release.author_rows`,
`dataset._verify_published`, `sft.stage_s_loss_fn`, `p4_phase1.lc_subset`, `arms_freeze.choose`), the desk package
(`DATA_SPEC.json`, `GRID_AND_PREFLIGHT.md`), the final-preflight review and PLAN §10 (R1-NO-TIMEOUT, R1-STAGE-APPROVAL).
I worked in a scratch clone and a throwaway local bare repo. I used no host access, signing credential or sealed
payload, and I opened no label partition.

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

- **m1. No test exercises `authorize()` (`p4_phase2_launch.py:123-154`, `r1/tests/test_trackp_p4_phase2_launch.py`).**
  The launcher's own fail-closed checks are the note binding at lines 145-150 (run_id, launch `spec_sha256`,
  `project_signed_launch_commit`, the preflight key, the readings key and the threshold), the readings re-check at
  152-153 and the spec schema/threshold pin at 84-90. No test covers them. I deleted both the note-binding check and the
  `!= 255` threshold pin in a scratch copy, and all 7 launcher tests still passed. The publication simulation below
  shows that the shipped code refuses correctly. Add a published-fixture unit test, for example a local bare origin
  plus a `remote get-url` stub, before the code is next changed. The signed-commit test covers only
  `verify_signed_checkout`.
- **m2. The author cannot change the threshold or run ID without new code (`p4_phase2_launch.py:29`, `:87-88`;
  note lines 43-45).** `launch_spec` refuses any `stage_reporting_threshold_gpu_hours` other than the integer 255, and
  `RUN_ID` is a constant. Under R1-STAGE-APPROVAL (1) the author decides the budget. If the author picks another
  reporting threshold, the launcher commit, the launch spec, `spec_sha256` and this review must all be redone. The note
  calls 255 a proposal and does not say this. Add one sentence: the 255 figure and the run ID are fixed in the reviewed
  launcher, and a different value requires a new reviewed launcher commit and spec.
- **m3. The PLAN decision cell must match the template exactly (note lines 54-58).** `_authorize` applies `re.fullmatch`
  to the decision cell: ``Use the signed P.4 phase-2 authorization `docs/r1/authorizations/trackp_p4_phase2_[0-9]{8}.md`
  (sha256 `<64 hex>`).``. The usual PLAN style puts a bold summary and the author's quoted words in the decision cell.
  Either addition makes the row invisible to the guard ("exact signed P.4 phase-2 launch row is missing"). In the
  simulation the template row passed under a dated `### … (author)` heading with an `| ID | Decision |` table. The note
  should say that the cell carries this text and nothing else, and that the author's words go in the heading or prose
  above the table.

### NIT

- **n1. Two runtime refusals in the learning-curve fit can bypass the STOP interface (`p4_phase2_launch.py:361`, `:371`).**
  `p4_phase1.lc_points` and `lc_subset` raise `P4Stop(Exception)`. That class is not in the catch tuple at line 627, so
  these paths print a traceback and exit 1. The refusal itself still holds. The paths are nearly unreachable because the
  output directory is fresh and the row count is checked first. `re.search(...).group(1)` at line 143 can raise
  `AttributeError` in principle, but `_authorize` has already full-matched the row.
- **n2. Aggregate held device-hours are tallied by hand (`p4_phase2_launch.py:320-341`, handoff).** Each attempt writes
  `lease-receipt.json` in `finally`. A process killed by SIGKILL or a host loss writes no receipt. In that case the
  operator should reconstruct held time from `gpu-lease.jsonl` when tallying against 255. The handoff could say so.
- **n3. One failed control blocks the Kev primary selection for the full fold (`p4_phase2_launch.py:445-447`).**
  `select` requires exactly one sealed attempt in every one of the 72 full-fold cells. A Qwen-control arm STOP therefore
  blocks the Kev primary selection for that fold. This is consistent with the STOP rules, but the note or handoff could
  state it.
- **n4. Wording of the price (note line 43).** The note calls 254.07 "held device-hours". GRID calls it 254.07 GPU-h:
  step GPU-h plus a 25% allowance for load, dev scoring, calibration and seals. Calibration runs outside the lease. The
  threshold semantics are unaffected.
- **n5. The seed rule is not cited.** The deployable candidate is the seed-0 (lowest-seed) run at the rate chosen by
  the 3-seed mean (`p4_phase2_launch.py:471-474`). This follows R1-ARMS-DECISIONS, which the 2026-11-30 draft cited.
  The 2026-12-06 note does not. Consider one clause.
- **n6.** The note defines the `[runbook]` link but never uses it (note line 61).

## (1) Wiring, grid and caller pin

- **Caller pin unchanged.** `git diff a951e25c d65dd724 -- . ':!docs'` touches only the new launcher and its test, plus
  `r1/scripts/qwen4_cifar_pilot.py` and its test, which were already on main and are outside the caller's paths. Nothing
  under `r1/c3`, `p4_lib.py`, `trackp.py` or the configs changed. The candidate's diff against main touches no AUTHORITY
  path and no PLAN line. The launcher refuses unless `--caller` is a separate, clean, unaliased checkout whose HEAD is
  `a951e25c` (lines 566-569). It imports every data and training primitive from that checkout. The host config
  (`bb0c7251…`), the SFT config (`093fffd7…`) and the readings amendment (`6c7c2156…`) recompute at `a951e25c`. The
  launcher is byte-identical at `5951ab04` and at the tip.
- **Weighted loader.** `fit` calls `p4_phase2.load_training_data`, which sets the mean-one `loss_weight` from the
  manifest's `train_weight`. The shared `sft.stage_s_loss_fn` applies `(values*weights).mean()`. The fit fixture
  asserts non-uniform weights reach the loss. The protocol is `trackp_sft.json` `train`, hash-checked: rps+ce,
  effective batch 16, micro-batch 8 (equal to the Ada host value), 5 epochs, `lr_grid` 1e-5/3e-5/1e-4. Temperature
  scaling is off inside Stage S. Checkpointing is on for both 4B bases and off for 0.8B. Kev uses `softmax12` and the
  Qwen controls use `linear12`.
- **Grid.** The full fold has 2 variants × 4 arms × 3 rates × 3 seeds = 72 cells. The nine nonempty folds (7 T0
  nodes plus the MLAgentBench and MLGym suites) have 2 × 2 Kev × 9 = 324. `suite:autoresearch` is absent from the
  admitted folds and is emitted as `downstream_stop`. Learning fits run only in the full fold, at the selected rate,
  with `--rows` strictly below the actual train count (`lc_points`). The roster's 72 is 3 points × 3 seeds × 4 arms
  × 2 variants. I recomputed the price at 5 × ceil(rows/16) = 605/420 steps and the phase-1 rates. Full grid:
  35.13 GPU-h. Folds: 155.44. Learning: 12.68. Total 203.25, and 254.07 with 25% (unrounded 254.065). The threshold
  of 255 is at or above both. Step counts come from the protocol and the actual manifests and are not hard-coded,
  which matches GRID ("use the full-population step count … until its actual manifest reports").
- **Per-suite reporting.** Every fit writes `suites.json` via `p4_phase2.suite_report`. So does every calibration,
  with `dev_reporting: calibrated`. The completion receipts bind the prediction, suite and best-tree digests. `select`
  recomputes each suite report and requires one common PRE-DUP primary, one excluded-node set and one base-rate digest
  across all candidates. Ties go through the unchanged `arms_freeze.choose`, and `choose_arms` keeps the overall
  primary in the calibration roster.

## (2) Fail-closed order, budgets, data boundary

- Every operation except `roster` checks `-IB`, the spec schema/pins and the caller pin. It then runs `authorize`
  before any output path, asset, host or GPU step. `authorize` first runs the caller's own `_authority`/`_authorize`,
  which requires:
  - the fetched `git ls-remote origin` main;
  - exactly one exact `R1-P4-PHASE2-A5-LAUNCH` row;
  - a note at the row's path with the row's sha256, `approved: true`, a real `signed_by`, the paper commit, the data
    spec and the T1 receipt;
  - a preflight receipt whose sha equals the note's `phase2_second_guard_preflight_sha256`, with matching protected
    hashes and probes.

  The launcher then checks the receipt bytes against the spec (`b0e87eb7…`). It verifies that the launch checkout is
  a clean, one-parent, SSH-verified commit that adds only the spec, is an ancestor of published main, and uses
  published `allowed_signers`. It binds the note's run_id, launch spec sha, signed commit, preflight, readings and
  threshold. Last, it checks the published readings bytes. `fit` additionally requires the exact admitted cell, a
  numeric attempt ID, the attested Ada account and runtime, a clean harness at `897d83c8`, an identical env3 freeze
  and a leased card of the reviewed class above the free-memory floor.
- **Budget.** 255 is a reporting threshold under R1-NO-TIMEOUT (3). It is pinned in the spec and the note, and the
  lease receipts record held hours plus start and end foreign occupancy. The launcher does not stop at the figure,
  which is consistent with that rule.
- **No test or evaluation access.** The build delegates to `build_data`, which uses the train/dev receipts only and
  refuses `evaluation_rows != 0`. `_data_rows` refuses any split outside train/val/val_seen and any evaluation column.
  Selection, calibration and the reports read `split == "val"` only.
- **neg_inf.** The G.5 rows pass through `dataset.decode_g5_proposal` in `_table_and_receipt` after the file pins are
  checked. That function admits `-Infinity` only for `discarded_divergent`. It is caller code at `a951e25c`, covered by
  the final-preflight review.

## (3) The unsigned note

Under `r1.c3.audit._key_block` the note has 17 distinct keys with no duplicates and no stray prose keys. The values
check out:

- `phase2_second_guard_preflight_sha256` is `b0e87eb7…`, it is the only receipt key, and it is not the guard receipt
  `e2c5fd4c…`. The guard matrix is cited in prose only.
- `spec_sha256` is `184cf414…`, which recomputes from `LAUNCH_SPEC.json`.
- `run_id` is `trackp-p4-p2-a5-20261206-a`.
- `project_signed_launch_commit` is present as a placeholder.
- `stage_reporting_threshold_gpu_hours` is 255.
- `data_spec_sha256` is `a978eb5e…`.
- The receipt keys match `DATA_SPEC.json`: sweep1 `f06e37a9…`, sweep2 `de95b218…`, T1 `aa65bceb…`. `split_sha256`
  equals `P3_SPLIT_V2_SHA256`, and `g5_tail_amendment_sha256` (`edcd696a…`) recomputes.

The prose covers the following:

- the costed roster (72/324/72, with the conditional 2,000-row point);
- the autoresearch leave-one-suite-out STOP;
- separate step GPU-h, leased device-h and occupancy, with 203.25/254.07;
- the capacity caveat that the 896-token bound is inferred and memory and throughput at full length are not measured;
- the readings amendment `6c7c2156…` bound as textual, with the launcher's extra check;
- the PLAN-row template with the `YYYYMMDD` path and the sha placeholder.

### Fields to fill at signature and publication

1. `approved: false` → `approved: true` (author, at signature only).
2. `signed_by: <pending author>` → the author. The guard refuses an empty value or one starting with `TODO` or `<`.
3. `project_signed_launch_commit: <pending verified project-signed one-file commit>` → the full SHA of the SSH-signed
   commit, verified against published `docs/r1/keys/allowed_signers`. That commit has parent `5951ab04…` and adds
   exactly `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` with the `LAUNCH_SPEC.json` bytes (sha
   `184cf414…`).
4. Final note path: `docs/r1/authorizations/trackp_p4_phase2_YYYYMMDD.md`, with eight digits.
5. PLAN row: replace `YYYYMMDD` in the path and `<approved-note-sha256>` with the sha256 of the published note bytes.
   Place it under a dated `### … (author)` heading in §10, using the exact cell text (m3).
6. Publication order: the signed spec commit (and the candidate branch) merged so that it is an ancestor of main, plus
   the note and the PLAN row, all on main. `allowed_signers` on main must stay byte-identical to the launch checkout's.

These values must stay unchanged unless the launcher is re-reviewed: `spec_sha256 184cf414…`, `run_id`, threshold 255
(m2), `paper_commit a951e25c…`, `data_spec_sha256` and the preflight sha.

## (4) Publication simulation

**Setup.** I created a throwaway bare repo seeded with published main `7a8d9fbf`, the candidate and `a951e25c`, and
used it as `origin` for every clone. Published main is whatever `git ls-remote origin` advertises.

**Checkouts.** The caller clone sat at `a951e25c`. The preflight was the byte-identical copy of
`captures/final-preflight.json` (`b0e87eb7…`). Every invocation used `python3.11 -IB p4_phase2_launch.py authorize
--caller … --preflight …`. This operation is inert: no output root, assets, host or GPU.

**Fixture signer.** A fixture key had to verify, so I made a fixture parent `1fa6ffea`: `5951ab04` plus one
`allowed_signers` line, with the launcher bytes unchanged. The spec copy differs only in `launcher_commit` (sha
`fd9e34f6…`). The signed one-file commit is `9e6e147e`.

**Git stub.** The caller's `_authorize` accepts only a GitHub origin URL, so a PATH `git` stub answered only `remote
get-url origin` with the GitHub URL and passed every other command, including `ls-remote` and `fetch`, to the bare
repo. A control without the stub refused with "requires the Paper B publication origin".

**Published note.** I filled the note with `approved: true`, a fixture `signed_by`, the signed commit and the fixture
spec sha. I published it at `docs/r1/authorizations/trackp_p4_phase2_20261206.md` (sha `bb075372…`) with the template
PLAN row under `### 6 December 2026 (d) — P.4 phase 2 launch (author)`.

| Case | Published main / input | Result |
|---|---|---|
| Accept | note + exact row + signed commit merged | exit 0, `{"project_signed_launch_commit": "9e6e147e…", "published_main": "fa26595f…", "spec_sha256": "fd9e34f6…"}` (reproduced on two later republishes) |
| PLAN row missing | note published, no row | exit 2, `STOP: exact signed P.4 phase-2 launch row is missing` |
| Note byte changed | row sha of original, then one byte in note prose | exit 2, `STOP: published phase-2 note does not bind this exact data spec` (sha mismatch) |
| Wrong receipt (altered) | preflight + one byte | exit 2, `STOP: SHA-256 differs at …/altered.json` |
| Wrong receipt (guard) | `--preflight` = guard receipt `e2c5fd4c…` | exit 2, `STOP: SHA-256 differs at …/guard-receipt.json` |
| Note binds guard receipt | note key = `e2c5fd4c…` | exit 2, `STOP: P.4 phase-2 note lacks the matching final-commit label-free preflight` |
| Note names wrong commit | `project_signed_launch_commit` = parent | exit 2, `STOP: signed note differs from the exact launch binding` |
| Signed commit not on main | note + row, no merge | exit 2, `merge-base --is-ancestor` refusal |
| Real spec bytes, unlisted key | exact `LAUNCH_SPEC.json` (`184cf414…`) on `5951ab04`, fixture key not in published signers | passes every data/note check, then exit 2 at `git verify-commit` |
| Caller off pin / dirty | caller at `7a8d9fbf`; tracked edit | exit 2, `STOP: use the separate clean preflighted data caller` |
| Launch checkout dirty | spec byte appended | exit 2, `STOP: launch checkout or spec bytes differ from the committed pin` |
| No `-IB` | plain `python3.11` | exit 2, `STOP: invoke the launcher with Python -IB` |
| `fit` on accepted fixture | non-Ada host | exit 2 at the Ada account/runtime check, no output written |
| `fit` with row missing | — | exit 2 at the launch row, before any asset or GPU step |
| `fit` Qwen on a node fold / `suite:autoresearch` | — | refused, grid check / argparse choices |

**What the accept case also shows.** Against current main, every `protected_sha256` in `b0e87eb7…` still matches and
PLAN is additions-only relative to `a951e25c`. The bound preflight is still valid on today's main.

## (5) Tests

- `python3.11 -m pytest r1/tests/test_trackp_p4_phase2_launch.py r1/tests/test_trackp_p4_phase2.py`: 11 passed and
  4 skipped, because this interpreter has no torch.
- The same two files under a local Python 3.12 environment with torch 2.11: 15/15 passed.
- `git diff --check origin/main...HEAD` is clean.

The tests are meaningful for the roster, isolation, signed-commit shape, weighted fit, suite receipt, select-then-
calibrate, the B3 tie and OOM classification. They do not cover the authorization binding (m1). I did not run the
full suite. The card leaves that to the coordinator.

## Assessment of Local's review and recheck

I agree that B1–B3 and M1, M2 and m1 are closed. One part of m1 remains open (n1): the learning-curve helpers still
raise `P4Stop` outside the catch. The operational minor about the Paper A waiting-card check stands. The note is
compatible with the final-preflight review's item-6 list and keeps one receipt key only.

FINAL VERDICT: ACCEPTED WITH MINORS @ d65dd7240cd7bd7032a296a794eafaef41f87f19
