# compute/20261219-75 add. 119 · occupancy module: Local -80 add. 41 F1–F4 (and M1, M2) fixed, still inactive (CPU only)

for: coordinator (to send the code to Local for one re-check)

- **Task.** compute/20261219-75, add. 119 (14:35 CET). The card is from origin/coord/coordinator c39d4551f
  (re-fetched 3c5e77fc2 before publishing). The review is `coord/local` 5508cd649,
  `reports/20261220-80-add41-occupancy-review.md`. The report is based on origin/coord/compute 5d5ed57b6.
- **Code:** `compute-20261219-75-b4f-launch-binding` **3ad517e9c → 182da5b23a8201c23903b05b6068bb3e3c22cb3a**
  (fast-forward, one commit, two files):
  - `r1/c3/b4f_occupancy.py` sha256 `d124ae0b32c784e1b9096b3cfa392af86b5b8bfbfcc56f5b2d1e756d4df47bdb`
  - `r1/tests/test_b4f_occupancy.py` sha256 `e752956ce127a392bc410705e09169701e6324251acca08d705cb299d134d63e`
- **GPU: none. Ada: no contact.** No submission, lease or journal intent. Ledger unchanged by this addendum.
- **Rev 3 of the missing-data rule** (add. 118) was published separately at 5d5ed57b6 a minute before this card
  arrived, and Science has accepted it (3c5e77fc2). It is not changed here. One note for filling F1: the code now
  runs on `CLOCK_MONOTONIC` with the wall clock recorded beside it (Local F3), so the F1 candidate in rev 3
  ("Ada `CLOCK_REALTIME`") should be filled as the monotonic clock when the fields are frozen.

## The fixes

| Finding | Fix at 182da5b23 |
|---|---|
| **F1** pid reuse → false `foreign` / `own_resources_released` | The sampler reads `/proc/uptime` immediately before the compute-apps query (`card["uptime_s"]`). A listed pid whose start tick is not strictly before that instant's tick is `unknown`, never `own` or `foreign`. This also covers the mirror case: our new lane process taking a foreign pid after the listing would otherwise hide foreign memory as ours. No instant → no pid can be `own` or `foreign` (fail closed). |
| **F2** restarted monitor hides the hole; log not bound | (1) The monitor creates its log with `O_EXCL` and refuses an existing file. (2) The rule needs exactly one `start` (first record) and one `end` (last), and the frozen `uuid`, `cadence_s`, `tolerance_mib` and `idle_memory_mib` must be **supplied and equal** the start record (unsupplied → invalid; the 16 MiB constant is no longer a rule default). (3) Coverage is **recomputed** from the samples with the `cadence + slack` threshold; recorded gaps stay an extra reason. |
| **F3** wall-clock gaps | Cadence, gaps and rule intervals use `time.monotonic()`. Every record carries both clocks (`t0/t1` and `m0/m1`, `at/at_mono`). A change of the wall − monotonic offset above the slack is a `clock_step` and invalidates. Failed samples are recorded as a `failed samples` gap. |
| **F4** edge overlap | The last sample wholly before `a` and the first wholly after `b` are part of the decision. A missing or failed bracketing sample invalidates. Occupancy anywhere else in the same log also invalidates: after the interval, late detection needs independent onset evidence that a poll log cannot supply (rev 3 item 4); before it, the log shows no verified clean reset (item 2). Gaps outside the bracketed window do not invalidate (they do not overlap the span). |
| **M1** | The rule output carries `occupancy_invalidates` and `establishes_isolation: false`. `timing_valid` is kept for compatibility. |
| **M2** | `binding_whole_card` is a deep copy. |

The schemas are bumped to v2. The module is still imported by nothing outside its tests.

## Tests (Tier 2)

- **Compute `test_b4f_occupancy.py`: 64 passed** (35 → 64). It includes the flipped forms of all five FINDING
  tests, the F1 tick boundary, the F2 frozen-value and start/end checks, a monotonic stall under a wall step,
  and re-assertions of the changed CHECK properties under the new interface. Log:
  `test_b4f_occupancy-182da5b23.log`.
- **Local's add. 41 file, unchanged: 18 passed, 13 failed** (`test_local_80_add41_occupancy-182da5b23.log`):
  - **5 FINDING tests fail for the fix reason** (F1 → `unknown`; F2 → `OccupancyError` on the existing log;
    F3 and both F4 → `timing_valid` False).
  - **4 NOTE tests flip:** M1 (`establishes_isolation` present), M2 (copy), F2 binding (unsupplied frozen
    values invalidate), and the foreign-absorb note (the fixture has no sample instant, so the pid is `unknown`).
  - **4 CHECK tests change; none is a regression of the property it checks:**
    - `diagnostic_has_no_pass_field…`, `na_memory…` (foreign part) and `no_foreign_pid…` (`own_pids [100]`):
      their fixtures give **no sample instant**, so after F1 no pid can be `own` or `foreign`. The other
      assertions (no pass field, the binding row unchanged, privacy) still hold. The same properties pass with an
      instant in Compute's file (`test_diagnostic_2b_like_foreign_only`,
      `test_foreign_na_memory_fails_closed_via_unattributed`, `test_monitor_privacy_…`).
    - `failed_samples_and_late_samples…`: its interval is on the test's fake wall clock while the monitor now
      measures on the real monotonic clock, so the reasons name coverage instead of the failed samples. The rule
      still returns invalid. With a monotonic interval, both reasons appear
      (`test_failed_samples_are_gaps_and_invalidate_on_the_monotonic_interval`).
- **b4f suite once on the final code (Mac, sandbox): 691 passed, 5 skipped, 39 failed.** The 34 failing IDs are
  **identical to 3ad517e9c** (the set already attributed to this sandbox at add. 115/116; none is an occupancy
  test). Passed rose
  by 29, the new occupancy tests. Files: `b4f-suite-summary-182da5b23.txt`, `b4f-suite-nonpass-182da5b23.txt`.

## Open for wiring (not changed now)

- The Ada kernel's `/proc/<pid>/stat` start time and `/proc/uptime` must share the boot clock (true on Linux
  ≥ 3.17). This needs one read-only check on Ada at wiring; no Ada contact was made now.
- `unattributed` still subtracts every listed pid's memory, not only verified own memory (rev 3 item 2's `U`),
  and the tolerance `T` (F6) is OPEN. These stay on the implementation-gap list of rev 3.

## Housekeeping and next

- Zero new local branches and zero worktrees. The code was edited and committed in the existing standalone clone
  `.compute-supervisor/work-rbc-75-add116` (not a shared worktree) and pushed by SHA. The report was published
  from the fetched origin/coord/compute tip through a private index. The worker home stays on its inherited branch,
  and its staged changes are untouched.
- **Next:** Local re-checks 182da5b23 (the add. 41 file plus Compute's tests). Add. 120 (owner decision
  B4F-2B-180: ledger line and the read-only isolation check) follows in its own report.
