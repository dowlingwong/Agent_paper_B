# compute/20261219-75 add. 138 · clock-map ruling: T1 as an accounting version (inactive on the default path), W1 race tests

Ruling `reports/20261219-sci-packets/B4F_CLOCK_MAP_SCIENCE_RULING.md` (coord/coordinator a6b94e500). Code at
**`f53db98779445f701f9e946ac10108fdb5d7ed1d`** on `compute-20261219-75-b4f-launch-binding`. This is a fast-forward
from `1b9ba6e89`, with 2 files changed: `r1/c3/b4f_runner.py` and the new `r1/tests/test_b4f_clock_map_138.py`.
**No execution change:** CPU only, no launch, no contact, no spending. For Local's next -80 addendum.

## T1 (prospective; every existing charge stays v1)

- `B4FUnitRunner(accounting_version=…)`, with `ACCOUNTING_V1 = "b4f-acct-v1-pre-release-sample"` and
  `ACCOUNTING_V2_T1 = "b4f-acct-v2-t1-through-confirmed-release"`.
  - **The default path defaults to v1**, so its behaviour is unchanged (inactive). An authorized change selects v2-t1.
  - The exclusive path is v2-t1 only: it has charged through the release since add. 133. v1 there is refused,
    and so is an unknown version.
- **v2-t1 on a confirmed release:** the charge is max(the telemetry-inclusive sample, cards × (confirmed release − `started_at`)).
  - `evidence.t1_release_charge` always keeps both values, plus `started_at`, `release_confirmed_at` and the
    basis (`through_release` or `telemetry_sample`), next to `release_result`.
- **The accounting version is recorded** in every settlement's evidence, in the unconfirmed-release record and in
  `clock_state()`, so costs and headroom are compared within one version.
- **Unchanged:**
  - `BudgetGuard.settle` keeps the charges for uncertain, deadline-triggered and unconfirmed units at
    max(observed, the 3,660 bound), and v2-t1 can only raise a charge;
  - the 3,600 card-s deadline (`_deadline_card_seconds`) is not touched by v2-t1, so a release that runs past it
    is charged and does not extend it.
- **Not done here:** the next stage's segment carry-over is Local -83's integration (`clock_state` exposes what
  it needs). The no-retroactive rule holds: no ledger, receipt or charge was rewritten.

## W1 (no code change; the inner timeout is documented as a shadowed safeguard)

The tests drive the real `_SearchLimitWorker` with a real forked child. A controlled parent clock and `waitpid` view
make the instants exact.

| Case | Result |
|---|---|
| exit observed just before the expiry (599.999 s) | on time, result returned |
| exit observed **at** the expiry (elapsed = 600 s) | on time: the boundary as coded (`now >= deadline` expires only a call not yet done; the late check is `elapsed > limit`). Documented, unchanged |
| exit observed after the expiry (600.001 s), a **competing completion** with a written result: late success, late inner-timeout failed trial, late exception | `WorkerLimitHit` in all three cases (arm STOP `limit_hit`) |
| **delayed parent handling**: the child exited, the parent's `waitpid` misses it and reaches the expiry check (600.5 s) | `WorkerLimitHit` (conservative), with success or failed trial in the result file |
| `SEARCH_RUN_LIMIT_S` | still 600.0, the outer limit |

So an expired call cannot escape STOP. The only way a result is returned is an exit observed by the expiry
instant.

## Tests (tier 2)

- New `test_b4f_clock_map_138.py`: **14 passed**.
- Affected modules (clock map 138 and 133, ladder r4, controller, Local add. 45 FINDING tests, timing fixtures r1–r3,
  b4f): **166 passed, 2 failed** (`t-aff.log`). Both failures predate this change: they are the same 2 Local add. 45
  check tests (`test_check_ladder_arithmetic_matches_the_report_and_release_label`,
  `test_check_scope_table_unknown_is_span_and_dead_entry`) that fail at 01e23e4cc and 1b9ba6e89, because they assert
  values that add. 129 changed. Local to update.
- Full b4f suite on `f53db9877`: started detached at about 18:36Z, not awaited. It is reported with the attempt-2 read.

**Running remote job (unchanged by this commit):** Ada CPU A/S/δ attempt 2,
`tmux:pbc-20261220-75-r178-ladder-a2-01e23e4cc 3229493` (b1e5a3322), read on the next turn.
