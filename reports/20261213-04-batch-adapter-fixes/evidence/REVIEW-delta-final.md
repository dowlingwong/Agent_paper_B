# Final review — compute/20261213-04 batch adapter fixes

**Reviewer:** fresh independent reviewer (`reviewer-delta-04`); did not write the code.
**Delivery branch:** `compute-20261213-04-batch-adapter-fixes`, worktree `.compute-supervisor/wt-20261213-04`, clean working tree.
**Reviewed tip:** `95722c4fc9ddcdf4b76463e9503f3bba04db3375`
**Previous tip:** `bb4d6e539750389cad0879f09a5660740bffecc3` (delta review: ACCEPTED WITH CONDITIONS, conditions 1–5).
**Base:** `21a47d9e57a950e120a118b487a4549dbbe65db3` (compute/20261213-02).
**Initial review:** `read-pb-1797142063/compute/reports/20261213-04-batch-adapter-fixes/evidence/REVIEW-initial.md` (CHANGES REQUIRED at `4a9098068`).
**No remote host, scheduler, GPU, lease, credential or sealed input was touched. No file in the delivery branch was modified.**

## FINAL VERDICT

`FINAL VERDICT: ACCEPTED @ 95722c4fc9ddcdf4b76463e9503f3bba04db3375`

No blocking findings. Conditions 1–3 from the `bb4d6e539` review are closed and mutation-verified. The required batch run is **122 passed**. The delta `bb4d6e539..95722c4fc` changes only the tier-E test file and one in-repo documentation line; no production file changed. Condition 4 (the coord/compute report refresh to the new tip/count) is administrative and the author states it will follow this verdict. Condition 5 is acceptable as a documented non-blocking residual, provided the report does not claim the CUDA environment pinning is covered.

## Delta scope (verified)

`git diff --name-status bb4d6e539..95722c4fc` returns exactly:

- `M docs/r1/reports/batch_adapter_20261213/README.md`
- `M r1/tests/test_batch_tier_e_fixes.py`

`git diff bb4d6e539..95722c4fc -- r1/batch` is empty. The previous delta was also production-empty, so `r1/batch` is still byte-identical to `1fccc1ca1`; no production behaviour changed silently in either delta. `git status --porcelain` in the worktree is empty. The in-repo docs line was correctly updated from 21/121 to **22 new regression tests / 122 batch tests**.

## Condition 1–3 closure (each mutation-checked)

1. **B1 refill hold (condition 1) — CLOSED.**
   - Test: `r1/tests/test_batch_tier_e_fixes.py:42-65`; the new assertion is at lines 58–60 and checks the later roster root C's stable name is `absent` on the held tick.
   - Mutation: in a scratch copy I removed the `_retry_blocked_by_gap(...)` break at `r1/batch/monitor.py:460-463`. The test then failed with `AssertionError: assert 'running' == 'absent'` at test line 60. Unmutated, it passes. This now genuinely covers the "later submissions" half of B1, not just the retry.

2. **B2 adapter-verified terminal guard (condition 2) — CLOSED.**
   - Test: `r1/tests/test_batch_tier_e_fixes.py:126-140`. It records a terminal without `adapter_verified`, then calls `monitor._maybe_retry(...)` and asserts the freeze reason contains `adapter-verified terminal state` and that the attempt remains 1.
   - Mutation: removing the guard at `r1/batch/monitor.py:380-387` made the test fail with `assert (None)` at test line 139. Unmutated, it passes. The guard is now directly regression-covered.

3. **B5 pin comparison (condition 3) — CLOSED.**
   - Test: `r1/tests/test_batch_tier_e_fixes.py:348-378`. It now asserts the correct pins validate (`validate(doc).roots[0].executable_sha256`, line 369) and matches the two exact refusals (`executable_sha256 must be the 64-character` at line 371; `does not match the on-disk executable` at line 377).
   - Mutation: removing the `expected_executable` requirement/comparison block at `r1/batch/manifest.py:443-457` made the test fail with `DID NOT RAISE <class 'r1.batch.manifest.ManifestError'>` at test line 371. Unmutated, it passes. The in-root executable reaches the pin comparison rather than failing root confinement.

## Test evidence

Exact requested command, from a clean `95722c4fc` worktree:

```
cd /Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-20261213-04
PYTHONPATH=. PYTHONDONTWRITEBYTECODE=1 python3.11 -m pytest -q -p no:cacheprovider r1/tests/test_batch_*.py
```

Result: **122 passed in 6.28s**.

Supporting counts:

- Six-file batch set (the report's 100-test set, excluding tier-E): **100 passed in 5.55s** (24 + 1 + 6 + 11 + 19 + 39).
- Tier-E file: **22 passed** (21 at `bb4d6e539`, plus the new B2 test).
- This matches the updated in-repo docs claim (22 new tests, 122 batch tests, six-file 100).

## Previously verified findings (unchanged by this delta)

- **B4 `scan_duplicates` unreachable branch**: the `bb4d6e539` test sets attempt 2 with an `unreachable` earlier `-a01` status, calls `Monitor.scan_duplicates`, and asserts the returned name/state. It failed on `4a9098068` with `assert ([])` where the tuple omitted `unreachable`; it passes on this tip.
- **B4 tmux fence**: removing the second `fence_check()` immediately before `tmux new-session` makes `test_b4_tmux_rechecks_the_fence_before_new_session` fail with `DID NOT RAISE Fenced`, and no `new-session` is attempted. The test is a real regression for the first-round fix.
- **B1 late-success pair**: deleting the adjacent-pair check makes `test_b1_late_success_of_an_earlier_root_cannot_erase_the_pair` fail (the stage still freezes via `assess_retry`, but with the wrong reason `two distinct roots ...` instead of the B1 reason `two consecutive distinct roots`).
- **B5 old test**: the pre-delta `sys.executable` version passed for the wrong reason (`command executable ... is outside the stage run/code roots`); the current version is the meaningful test.
- **B2/B3/B6**: charge gating/waiver, `unknown`/`unreachable` and `has-session`, and launch-record token/PID identity all retain their tests and pass. B3's subprocess-`unknown` conservative wedge is still a wedge, not a safety hole.

## Conditions 4–5 and residual notes

4. **Coord report refresh (administrative).** The coord/compute report still names `1fccc1ca1`/120 tests and its `evidence/batch-tests.txt` is the 120-pass capture; it must be updated to `95722c4fc` / 122 / 22 tests after this verdict. The in-repo docs are already correct. This is a report/evidence refresh, not a code blocker.
5. **GPU `CUDA_VISIBLE_DEVICES` residual (acceptable as documented non-blocking).** `r1/batch/wrapper.py:247-250` sets `CUDA_VISIBLE_DEVICES` only when `args.gpu_uuid` is present and does not clear an inherited value for a root with no UUID; `test_gpu_one_lane_per_card_per_tick` does not assert the environment. I accept this as a documented non-blocking residual for this test/docs delta: no code change is required here, but the report must not list the environment pinning as covered. It should say the one-lane/`blocked_cap` half is tested and the inherited-CUDA case is a known limit (or the one-line clear can be added separately). It is not a reason to reject this delta.
- The matched full-suite capture remains an open prior-report dependency; this review only covers the batch tests, as requested. Production enablement remains a separate coordinator decision.

## Disposition

The `95722c4fc` delta does exactly what it claims: it closes the three test-coverage conditions with mutation-sensitive tests, adds one test (122 total), and changes no production code. Both the B1 refill hold and the B2 terminal-evidence guard now fail when their production branch is removed, and the B5 test is positive and message-locked. No blocking findings. The branch may proceed to the coordinator's tier-E re-review and the promised report refresh.
