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
