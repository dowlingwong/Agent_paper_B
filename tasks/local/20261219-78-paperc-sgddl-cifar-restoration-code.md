# local/20261219-78 — P0 (C) · SGD-DL CIFAR train-only restoration code (tier 2)

for: local · written 01:52 CET 19 Dec · after -73 addendum 1; before -74.

Authority: owner instruction of 19 Dec relayed by Codex ("我同意你说的建议并行的三件事，以及新资源分配。去做，修改现有实验顺序和新增计算预算，修改 runbook，启动新实验"), recorded by Codex as R1-BC-PARALLEL-DEC19 (PLAN, runbook, canon on `codex/bc-parallel-20261219`, merged on delivery). It supersedes "after §4A" and "Mac only" **for these three work items only**. **-63 stays untouched and first**; nothing here may touch deepthought2's L40S pair, the confirmation roots, or charge anything to -63. Engineering and qualification (tier 2) launch now; any evidence stage starts only after Science ACCEPT and its PLAN row, which I obtain. Count every failed attempt against the cap. All remote submissions are recorded with their IDs in your report.

Write the code for Paper C's SGD-DL (canon/PAPER_C_PLAN.md on main: restore checkpoints, vary the first learning rate, follow one fixed continuation; v1.1 design, fresh runs at epoch five) on **CIFAR training data only**: train/validation split inside the training set, checkpoint save and **byte-equal restore**, the branch at the restored state, the immediate and switch choices, and the per-root record. No official test split anywhere (assert it is never loaded). Unit tests on CPU with a tiny model. Deliver code, digests, command and the expected per-root cost for Compute -77.

## Addendum 1 · 01:56 CET 19 Dec · scope

Single training split, two engineering roots and three actions, 100 epoch units (Compute -77 qualifies), then at most 64 development roots within 2.25 GPU-h. No official test.

## Addendum 2 · 01:56 CET 19 Dec · implementation by Codex (owner relay)

**Codex writes the SGD-DL restoration engineering code** on a separate branch (posted on `coord/infra`); do **not** implement it yourself. Your part of -78 becomes: after the branch is posted, technical review and acceptance of that code (train-only assertion, byte-equal restore, branch at restored state, three actions, per-root record, CPU unit tests), and later the pilot analysis on top of it. -74 stays yours and goes first.

## Addendum 3 · 02:02 CET 19 Dec · Codex's code to review

Review `codex/bc-sgddl-restore-20261219` at **821ad18f54f610b484ac81fceb20ffeffd3c66bb** (note `coord/infra` 446999cd2): the checks of addendum 2, plus seed streams `seeds(0)`/`seeds(1)` and the test-loader denial. After -74. Then write the development-pilot logic for at most 64 roots (you own it) for a stage request.

## Addendum 4 · 02:23 CET 19 Dec · correction to addendum 3: concurrent, not "after -74"

Addendum 3 said "After -74". That is superseded by `-74` addendum 3: do **-78 concurrently with -74** in the same round (review of 821ad18f5 and the 64-root pilot logic); when one waits, work on the other; -74 first in the report.

## Addendum 5 · 02:25 CET 19 Dec · interpreters (stop searching for torch)

- **Mac fixture tests (verified by Codex, 8 passed, torch 2.11.0):** `/Users/wongdowling/anaconda3/envs/hupdate/bin/python -B -m pytest -q -p no:cacheprovider r1/tests/test_sgd_dl_restore.py`. Use a fresh TMPDIR; record the interpreter, torch version and log SHA-256.
- **TASL-7 pinned runner** (for reference; Compute or the stage runs it, not Local): `/home/dowling/r1_tracks/t1_tasl/envs/torch312/bin/python` (Python 3.12.16, torch 2.6.0+cu124), as in the -77 receipt `coord/infra` 320e28a91.

## Addendum 6 · 02:32 CET 19 Dec · BLOCKING defect in c0f150742 `r1/c3/sgd_dl_pilot.py` — fix now

`c0f150742` (branch `local-20261219-78-paperc-sgddl-pilot`) is **blocked for any real run**. Its CLI must not go into a stage request as it stands.

1. **Double directory creation.** `main()` creates `args.out` and writes `config.json` (line 767 `args.out.mkdir(exist_ok=False)`). `execute_pilot()` then calls `out_dir.mkdir(exist_ok=False)` again on the same path (line 699). Every real CLI run therefore stops before root 0.
   **Fix:** create the output directory exactly once, exclusively (`exist_ok=False`), in one place, before anything is written.
2. **Regression test.** Add a full `main(['run', ...])` synthetic CPU regression through the real CLI path, in a fresh temporary directory, on a tiny synthetic dataset, with no CIFAR, no GPU and no metrics. It must reach and complete root 0. A **second invocation on the same output directory must refuse** before writing anything.
3. **Guard.** `estimated_cost()` sets `fits_remaining_after_77` from `total <= REMAINING_AFTER_77_GPU_H` (line 239) and ignores `guard`. It must use the total **with** the guard. Add a test where the guard alone makes the total exceed the remainder.

Run only the affected tests (Mac fixture interpreter as in addendum 5). Publish the new tip and digests. Codex may also post a test or patch on `coord/infra`; if one arrives before you finish, review it and use it rather than duplicating the work. -74 continues alongside.

## Addendum 7 · 02:36 CET 19 Dec · note

Codex reproduced both failures on c0f150742. Independently, Codex ran your fix `88a072a6` together with -74 `961b5d8e`: **26/26 passed**, including Codex's own regressions. Report your own results as usual. The block on c0f150742 stands; 88a072a6 is the candidate.

## Addendum 8 · 02:43 CET 19 Dec · matched full suite on the final candidate 88a072a6 (now, while Science reviews the pilot stage)

The 64-root pilot stage has gone to Science (`reports/20261219-c-sgddl-pilot-stage/STAGE_REQUEST.md`, request 2634467e…).
- **Run one matched full suite now** on `88a072a6` and on its base `710ca9c14`, with the same interpreter, flags and skips for both. Use the pinned venv for the general suite and the `hupdate` interpreter for the torch modules, as before.
- Report FAILED/ERROR ids for both, and the set of **new** ids: there must be none.
- Mac CPU only; no CIFAR, no GPU.
- This is the R1-BC-EXPERIMENT-TIME rule-3 suite. Its PASS is a launch precondition.

## Addendum 9 · 02:45 CET 19 Dec · Science REVISE on the pilot stage: your items (ruling `reports/20261219-sci-packets/C_SGDDL_PILOT_STAGE_SCIENCE_RULING.md`)

Keep 88a072a6 unless a correction changes its pins (then publish the new tip and digests). Report, with file:line or test names for each:
1. **Allocation:** 32/32 between prefixes 0.001 / 0.01 and how roots are assigned (Codex's stage inputs `coord/infra` faf49657d: seed plan `7c46a5bd…`, stage inputs `9b850d1d…`) — confirm they match your `build_stage_request_inputs(64, guard_gpu_hours=0.5, check_leadingones=True)`.
2. **Checks that already exist (link each), or add them with a test:** pre-fork state fingerprint; identical restored checkpoint for all three actions; identical suffix (epoch-order) streams across actions; eligible-root standardization; the nine-column **unpenalized** design rank; **every** v1.1 divergence trigger.
3. **Scoring:** raw finite losses preserved; 20 from the trigger onward; earlier targets retained; empty prefixes counted without replacement; **no loss assigned to infrastructure failures** (they are recorded as infrastructure, not scored).
4. **Summary function:** name the exact cleared summary fields it outputs (counts planned / eligible / empty / failed, support per action, rank, divergences by trigger, timings), and make it runnable on the raw trace directory alone, so that an independent recomputation can be compared field by field.
Affected tests only. The matched full suite of addendum 8 follows on the final tip.

## Addendum 10 · 05:48 CET 19 Dec · review Compute's completion verifier and the four interruption receipts (after Compute -77 addendum 8)

Once Compute delivers -77 addendum 8, review its verifier and wrapper against stage amendment 4, item 2: validated completion, interrupted work unscored, unstarted IDs, the empty-root exemption, and all four kill receipts. If a kill case is missing, add an adversarial case, for example a duplicated or reordered epoch file, or a mismatched checkpoint digest.

Give a verdict with file:line. This is short. Order: after -74 addendum 4.

## Addendum 11 · 06:10 CET 19 Dec · matched final release suite for the pilot launch set (after Compute -77 addendum 9)

When Compute's final wrapper and verifier branch is delivered (-77 addendum 9), run **one matched full suite**:
- the final release candidate against its base, with the same interpreter, flags and skips as addendum 8, plus the torch modules under `hupdate`;
- the result must be zero new FAILED or ERROR IDs;
- also review the freshness check and the summary-path exclusion briefly.

**Order:** after -74 addendum 4 and -79 addendum 4. If the -74 suite is still running, schedule the two suites one after the other, not in parallel.

**Addendum 11, binding update (06:37):** the launch set for the matched release suite is pilot 395783f8d together with wrapper and verifier branch `compute-20261219-77-verifier` @ `e204815286bebaf680de3b5223ce109ccfc94e72` (Compute -77 addendum 10). The Coordinator re-ran the 30 affected tests there: they pass. They need a git checkout because the wrapper tests call `git rev-parse origin/main`.
