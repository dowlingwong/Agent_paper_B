# local/20261217-50 — part B: §4A confirmation pair check behind the last trial (tier 2)

for: coordinator / science

## Stated before the work

- **Task ID.** `local/20261217-50` part B (tier 2): pair-check correction for the confirmation (card section B, under the Coordinator's 14:31/14:44 notes). No new Science signature. The pilot stays pinned at `fd9471318`; this code is not needed by it.
- **Pause and holder.** Checked before the work and again before delivery: `.work-edits/paperbc-flow/PAUSED` absent, `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`, fetched `origin/coord/coordinator:COORDINATOR` names session 76a2b79d; latest `STATE.md` (14:47/14:44/14:31) read. No blocker.
- **Base SHAs.** `origin/main` `b4e7e76d61b8e0f0262caea27c557f4e55728dd9`; `origin/coord/coordinator` `650d1472a6c37cd0e9cfafe6b1581a9d8dde8f53`; `origin/coord/local` `f1e7e9457153ac1571f7e5dadcc1197fd6011510` (includes the A2 report). Task slot `.scratch/gate-wrapper-base-20261213` reused detached at `b4e7e76d6` after `--check-reuse`; report slot `.scratch/local-report-20261213-90-storage-inventory` clean at `f1e7e9457`. Zero local branches created; no worktree added/removed/pruned. Shared counts before/after: worktrees 321/32 (full, additions frozen); local branches 23/20 (only Coordinator-owned/remote names over; Local created none).
- **Next action stated before the work.** Correct `a4_pair_check` so rows behind the last ledger trial are compared and a differing or one-sided row is not comparable, while a Science CONTINUE on an acknowledged stop still passes; add tests, run affected tests, push the branch, and run the matched full suite on final code (already running before the 14:44 order, left to end; no other suite started).

## What changed (two files, branch `local-20261217-50-a4-confirmation-pair-check`)

- **`r1/c3/a4_pair_check.py`** sha256 `1017f046d01a2f9ec42eb228213485fec4767d3866f26282a43be89d49b4a0e1`. In `_compare_arm_pair`, at trial `max_trial + 1` (the first trial after the last common ledger trial) compare **every** action row present in either arm, up to the first differing action:
  - differing history/proposal on a shared row returns `history_mismatch`/`proposal_mismatch`;
  - a row present in one arm and missing in the other at a trial both arms reached returns `row_alignment_mismatch` (private `kind=missing_action_row`, `field=a4_row`);
  - a differing action (for example `stop` vs `continue`) sets divergence `execute_action` at that epoch and stops comparison there, so a Science CONTINUE on an acknowledged stop still passes;
  - a trial with rows in only one arm still ends that arm's common part (early-ended documented campaign), preserving the existing documented-early-end and complete-arm missing-row behavior.
- **`r1/tests/test_a4_v50_pair_check.py`** sha256 `863d393d7132abe1990cec42e1f52e990dbc566cba90b62d5ad00ce983389c53` (115 lines): five tests — partial rows with different histories behind the last trial are refused (`history_mismatch`), equal partial rows pass, one-sided partial row is refused (`row_alignment_mismatch`), acknowledged stop at next trial vs continue passes as `execute_action` divergence, both acknowledged stops with equal rows pass. No other file changed.

## Tests and branch

- **Base check:** on base `b4e7e76d6` (remote Linux copy) the two new refusal tests fail (2 failed, 3 passed in 1.39 s), reproducing the finding; the old `-46` finding test `test_a4_v46_attack.py::test_attack_histories_differ_behind_last_ledger_trial_is_a_finding` passes on the fix (1 passed in 1.32 s).
- **Affected tests on final branch `c26af63a36e56dd5e5a67fa0d0ff55acfcdaf0e1`:** Mac pinned venv Python 3.14.5, `AR_HARNESS_ROOT=.scratch/frozen18h`, fresh `TMPDIR`, no cache provider, files `test_a4_v50_pair_check.py test_a4_v7_points.py test_a4_v8_points.py test_a4_v6_code.py test_a4_pilot_batch.py test_a4_v40_independent.py test_a4_confirmation.py test_a4_confirmation_three_arms.py test_a4_confirmation_exports.py`: **173 passed, 17 skipped in 137.01 s**.
- **Linux affected tests:** `test_a4_v50_pair_check.py test_a4_v8_points.py` on deepthought Linux CPUs 8-23: **19 passed in 11.04 s**; new e65 tree baseline `test_a4_v8_tree.py test_a4_v8_points.py`: **25 passed in 34.68 s**.
- **Matched full suite on final code (already running before 14:44; allowed to end):** `c26af63a36e56dd5e5a67fa0d0ff55acfcdaf0e1`, pinned venv Python 3.14.5, `AR_HARNESS_ROOT=.scratch/frozen18h`, HOME `.scratch/card50-home`, fresh `TMPDIR`, `-q -p no:cacheprovider --continue-on-collection-errors r1/tests`: **127 failed, 5608 passed, 186 skipped, 56 errors, 61 subtests passed in 2404.66 s (0:40:04)**. The 183 unique failing/error IDs have sha256 `00737122a128cc1357a6014db5884dc6e235f614d26d8a406b9aa438f1f399dd`, **identical to the base known set (0 new, 0 missing)** in `.scratch/card43-artifacts/final_fail_ids.txt`; log sha256 `1f0a823ac3344e460210e2872f6434ddaefd3cf2cf1805828071cff9924778a4`; failing-ID list `00737122a128cc1357a6014db5884dc6e235f614d26d8a406b9aa438f1f399dd`.
- **Branch:** remote task branch **`local-20261217-50-a4-confirmation-pair-check`** at full SHA `c26af63a36e56dd5e5a67fa0d0ff55acfcdaf0e1` (base `b4e7e76d61b8e0f0262caea27c557f4e55728dd9`), pushed from detached HEAD without force; advertised SHA verified. Part A attack branch `local-20261217-50-a4-v8-attack` remains at `a25400c09fc1cd170326c4d4439079ec03d300e9` untouched. No local branch created.
- **Review verdict.** Tier 2 technical acceptance pending Coordinator; no Science review or extra signature requested. Part B waits behind §4A per the 14:44 order; do not merge before the pilot.

## Slots, jobs and release

- **Task slot release.** `.scratch/gate-wrapper-base-20261213` clean and detached at **`c26af63a36e56dd5e5a67fa0d0ff55acfcdaf0e1`**; `--check-reuse` passed. Untracked test caches preserved outside the checkout in `.scratch/preserved-pycache-20261217-card50-suite`; tracked files restored intact (status clean, including ignored). Dependencies remaining: **none** from Local — branch pushed, report published; the Coordinator may reuse the slot once technical acceptance is recorded and §4A allows. No inherited temporary local branch name.
- **Report slot.** `.scratch/local-report-20261213-90-storage-inventory` detached at `f1e7e9457`; this report pushed from detached HEAD to `HEAD:refs/heads/coord/local` without force; no force push anywhere.
- **Jobs.** Local full-suite job `bash-09702c0f2fc543dc` completed; no local background job remains. Linux tests ran foreground under `taskset`; no remote scheduler job, submission or billing ID created or changed. No new suite was started after the 14:44 note; next action on Local is to wait for Coordinator/Science per the published queue.
