# local/20261217-53 addendum 1 — §4A confirmation advice on the card -50 branch (tier 2)

for: coordinator

## Stated before the work

- **Task ID.** `local/20261217-53` addendum 1 (Coordinator judgement of 16:00 CET) on the confirmation branch of card `local/20261217-50` part B: put findings 1, 3, 4 and 5 (advice) on `local-20261217-50-a4-confirmation-pair-check` after merging candidate `614999267`, with tests, affected tests only, no full suite. Finding 2 was disproved on the released path and is unchanged. Tier 2 only; no Science review or extra signature requested.
- **Pause and holder.** Checked before the work and again before delivery: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names session `76a2b79d`; latest `STATE.md` (16:32) read. No blocker.
- **Base SHAs.** `origin/main` `b29bb3b0b02259b6ed0d644709dce6035413495a` (code pin `61499926743081aa83d500a1870dc566721a8db9`); `origin/coord/local` `51689d645905eb356141e39ea48a5c818f9fd7dd`; task branch base `26f749ae77d27c29252f88a6469ea2db61f5cdb2`; merge of `614999267` into it `aa79a96d0ddf9211433bd2159b3132a106a14f3a`. `origin/coord/coordinator` at delivery `f36be088f32afe871657702acaf44bf36a96918d`.
- **Slots and counts.** Reused the owner-released detached task slot `.scratch/gate-wrapper-base-20261213` (was clean at `b80d529a4` from card -53; `--check-reuse` passed) and the released report slot `.scratch/local-report-20261213-90-storage-inventory` at `51689d645` (`--check-reuse` passed). Zero local branches created; no worktree added, removed or pruned. Shared counts before/after: worktrees **321/32** (full, additions frozen), local branches **24/20** (Local created none).
- **Next action stated before the work.** Merge `614999267` into the confirmation branch, implement advice findings 1, 3, 4 and 5 with tests, run affected tests only, push the branch, and report.

## What changed (branch `local-20261217-50-a4-confirmation-pair-check`)

- **Merge commit** `aa79a96d0ddf9211433bd2159b3132a106a14f3a`: candidate `614999267` merged into `26f749ae7`; no conflict. The A2 `not_fit` remedy and the pair-check correction remain intact.
- **`r1/c3/a4_audit_runner.py`** sha256 `6c37c73ae2e1b3ed76d56a909399f74c045debe434bb11e4d8c7a8c78191372c`:
  - Finding 1: new `_ensure_fit_state` retries a failed state write once and, if it still fails after an uncertain fit end (`AuditEndUncertain`), removes the state file so admission cannot rely on the pre-fit reservation; the durable all-remaining charge is persisted when the retry succeeds.
  - Finding 3 (in `audit.py` below).
  - Finding 4: the pre-fit state write records `next_used` before `audit_fits_used` is advanced, so a failed pre-fit write leaves records and durable state on the same started count.
  - Finding 5: the CPU-limit branch sets `budget_stopped`/`cpu_stopped` before persisting the charge and retries a failed state write once, keeping `BUDGET_STOP` and the charge bound.
- **`r1/c3/d3/audit.py`** sha256 `3ca1b1be458d3cdf07ecf982a9c9447814de649aa29383f13cc952c237a4beac` (finding 3): `harness_runner` checks that each row's seed is one of the requested seeds before the `changed_files` and training-failure branches; a foreign or malformed seed raises `AuditStop`, not `AuditFitFailed`, so it cannot be treated as an allowed worker failure.
- **New test file** `r1/tests/test_a4_v53_confirmation_advice.py` sha256 `67e5fa1c5aa45f5640632bb5fa1ca8631fb709d241ba250ea8628aa029292808` (4 tests, one per advice finding). The invalid finding-2 stub test is not carried over.

## Tests and branch

- **New advice tests on final tip** `8ac70a0e1dcf966fe1cbb47c477fd90b90dca00a`: **4 passed in 1.95 s** (Mac pinned venv Python 3.14.5, `AR_HARNESS_ROOT=.scratch/frozen18h`, fresh `TMPDIR`, `-q -p no:cacheprovider`).
- **Affected tests on final tip:** `test_a4_v53_confirmation_advice.py test_a4_v9_stop.py test_a4_v50_pair_check.py test_a4_v50_confirmation_runner.py test_a4_v7_points.py test_a4_v8_points.py test_a4_v8_tree.py test_a4_v6_code.py test_a4_pilot_batch.py test_a4_confirmation.py test_a4_confirmation_three_arms.py test_a4_confirmation_exports.py test_d3_audit_g6.py` — **197 passed, 27 skipped in 96.70 s**, rc 0; log sha256 `25b08a2bf5cd32b3c536fecfc6b57ec7ad20fab6959bd8a13c41cf34c21a5f91` (`/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/card53-advice-final-20261217-163139.log`). No full suite was run per the card. `test_d3_hpo_runner.py` was not collected in the pinned Mac venv (missing PyYAML); it was not in the prior affected set.
- **Branch:** remote task branch **`local-20261217-50-a4-confirmation-pair-check`** fast-forwarded from `26f749ae7` to full SHA **`8ac70a0e1dcf966fe1cbb47c477fd90b90dca00a`**, pushed from detached HEAD without force; advertised SHA verified. No local branch created or moved.
- **Review verdict.** Tier 2 technical acceptance pending Coordinator. No Science review or extra signature requested. This branch remains confirmation work behind the §4A pilot; it is not the pilot pin.

## Slots, jobs and next

- **Task slot release.** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213` clean/detached at full SHA `8ac70a0e1dcf966fe1cbb47c477fd90b90dca00a`; `--check-reuse` passed. Remaining dependencies: none from Local; the branch stays for Coordinator review/merge, and the slot may be reused once acceptance is recorded and §4A allows.
- **Report slot.** `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` detached at the report tip; this report pushed from detached HEAD to `HEAD:refs/heads/coord/local` without force.
- **Inherited temporary local name.** `mac-screen-arff-content-20261127` at full SHA `cb684870f939eec3a32b499a11a6bcce44d4dd57` remains in the role-home worktree `/Users/wongdowling/Documents/agent_paper_B-workers/local` with uncommitted changes: 5 modified tracked files under `sweep2/t1_tasl/` and 12 untracked proposal/review/test/addendum files dated 2026-11-27. Not released; preserve dirty work; Coordinator collection/detach must wait until its dependencies are settled.
- **Jobs.** No local background job remains; all tests ran foreground. No remote scheduler job, submission, attempt or billing ID was created or changed; no production root, real seed, protected data or run root touched.
- **Next action.** Coordinator technical acceptance/read of the diff and affected-test receipt; merge of the confirmation branch remains after the §4A pilot starts per card -50 part B. Local has no other ready card at the fetched 16:32 queue and waits for the next card.
