# Independent review round 7 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `512a10b7acadca1c5845e222a14a7ab3a61120dc`
- **Base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Review branch:** `review-20261215-02-d3c-production-driver-r7`
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** round-6 review `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R6_20261215.md`
  on `review-20261215-02-d3c-production-driver-r6` (`d50486b35`, ACCEPTED WITH MINORS); round-5
  review `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R5_20261215.md` on
  `review-20261215-02-d3c-production-driver-r5` (`1e7463464`, ACCEPTED WITH MINORS); updated
  coordinator card `tasks/local/20261215-02-d3c-production-driver.md` on
  `origin/coord/coordinator`; PLAN §10 row `R1-D3C-PRODUCTION-AUTHOR-RULINGS` on `origin/main`
  (`docs/r1/PLAN.md:2310`); the round-7 fix commit `512a10b7a`
  (`git diff 5120cb499..512a10b7a`, touching only `r1/c3/d3c_production.py` and
  `r1/tests/test_d3c_production.py`, +23/−5); the three pinned files on this tip.
  **No production code was edited.**

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `eaf3e9910870dc88b7c8e5b0f7435426be96b277826939fc131be4ae9a99a2e6` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `dc22d97a1dadc370a3c95e5424a173fbe479aa3eba09adc2cd701ba0a68b7d3a` |

All three SHA-256 values match the round-7 handoff pins. `r1/c3/d3c_runner.py` is unchanged
from rounds 1–6.

## Test evidence

- Focused lane (24 tests, 0 skips):
  `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs`
  → **24 passed in 61.64s**, exit 0, 0 skipped.
- Full `r1/tests` was **not** run by this review (Local runs the matched base/tip suites in
  background).
- **Independent probe — R6-N1 planner/runtime matrix** (real `PX.plan_recovery`,
  `PX.production_loss_plan`, `PX.validate_recovery_policy` on the tip):
  - `hasattr(PX, "RECOVERY_MODES")` is `False`; `"recovery_policy" in PX.REQUIRED_RUNTIME` is
    `False`; `inspect.signature(PX.plan_recovery)` has no `policy`, `affected_work_only` or
    `automatic_retry` parameter.
  - `affected_unit` is the completed campaign (`completed_campaigns=(A2,)`) with **no**
    `rerun_campaigns` → `STOP` `eligible=False`, reason `recovery cannot reopen a completed
    campaign`, `completed_campaigns=[A2]`. Same STOP when `rerun_campaigns=[A2]` or `[A3]`.
  - Missing/empty/non-string `affected_unit` (`None`, `""`, `0`, `1`, `[]`, `{}`, `["x"]`) →
    `STOP` `eligible=False`, reason `the affected lost unit is not identified`.
  - Requested rerun touching a completed campaign (`A0`) → `STOP` `recovery cannot reopen a
    completed campaign`; requested rerun of a non-affected campaign (`A3`) or a mix
    (`[A2, A3]`) → `STOP` `recovery may rerun only the affected lost unit` with
    `unexpected_campaigns=[A3]`; `rerun_campaigns=[A2]` or `[]` with non-completed `affected_unit=A2`
    → `recover_affected_unit`, `eligible=True`.
  - Normal allowlisted reconciled loss with explicit affected unit (`A2`, including with a
    different completed campaign `A0`) → `action=recover_affected_unit`, `eligible=True`,
    `recovery_unit=affected_lost_unit_only`, `rerun_completed_campaigns=False`,
    `completed_campaigns_immutable=True`, `automatic=False`, `affected_unit=A2`.
  - `prior_losses_same_unit=1` → `STOP`; ineligible `operator_error` → `STOP`; any false
    reconciliation flag (`charges_reconciled=False` probed) → `STOP`.
  - `production_loss_plan` inherits all of the above: valid context + `affected_unit=A2` →
    `recover_affected_unit`; context without `affected_unit` → `STOP` not identified; completed
    `affected_unit` → `STOP` completed campaign; non-affected rerun → `STOP`; completed rerun →
    `STOP`; no context → `STOP` not reconciled. A retired `recovery_policy` key raises
    `ProductionStop("recovery_policy options are retired; affected-unit recovery is the only
    behaviour")`; `validate_recovery_policy({})` returns `{"mode": "affected_unit_only",
    "rerun_completed_campaigns": False}`.

## Disposition

### R6-N1 — FIXED

- `plan_recovery` (`d3c_production.py:1764-1807`) now rejects a missing/empty `affected_unit`
  (`:1783-1785`), then rejects `affected_unit in completed_campaigns` regardless of
  `rerun_campaigns` (`:1786-1790`), then rejects any requested rerun intersecting
  `completed_campaigns` (`:1791-1794`), and rejects a requested set that differs from
  `{affected_unit}` (`:1795-1798`). An allowlisted, reconciled first loss with an explicit
  non-completed affected unit and no rerun (or only that unit) returns the affected-lost-unit-only
  plan (`:1802-1807`).
- `production_loss_plan` forwards `affected_unit` unchanged into `plan_recovery`
  (`:1080-1082`), so the driver-facing helper inherits the guards; the driver exception path
  still passes `recovery_context={}` and the interrupted unit's id (`:2993-2996`), so its recorded
  plan remains `STOP`/ineligible.
- Committed tests cover the new edges: `already_done` affected-unit completed with no rerun list
  and missing affected unit (`test_d3c_production.py:866-871`), `production_loss_plan` with
  explicit affected unit vs missing (`:891-895`), and the full synthetic recovery-plan checks
  (`:1433-1444`).
- No driver path can reopen completed work: the planner is the only recovery-plan producer and
  the driver never executes a recovery plan.

### R6-N2 — partially cleaned; cosmetic remnants remain (non-blocking)

- Dead `RECOVERY_MODES = ("r2_card_share_unit", "affected_work_only")` is removed from
  `d3c_production.py` (probe confirms the name is gone).
- Production-side comments/docstring describe affected-unit-only recovery with immutable completed
  campaigns (`d3c_production.py:11-12`, `:1770-1775`).
- The test-side stale policy wording remains: module docstring still says "recovery policy flag"
  (`test_d3c_production.py:6`), the full-synthetic comment still says
  "recovery policy flag (R2 default vs work-only/auto)" (`:1422`), and the test name
  `test_production_pd9_runtime_binds_explicit_retry_and_recovery_policy` (`:1025`) is retained.
  Recorded as R7-N1 below; no behavioural impact.

### Author-ruling follow-up — no regression

- `git diff 5120cb499..512a10b7a` touches only the recovery planner and tests; the
  `recovery_policy` retirement refusal (`d3c_production.py:1260-1261`, `:1758-1761`),
  per-campaign `card_to_itself` analysis rows/sealed `analysis-inputs.json`
  (`:2868-2875`, `:2924-2932`, `:2970`, STOP path `:3011-3019`), and the writer-handoff
  loss-state/interrupted-record paths are unchanged.
- The focused lane includes and passes the author-ruling coverage:
  `test_production_pd9_recovery_affected_unit_only_and_completed_immutable` (`:844`),
  `test_production_pd9_runtime_binds_explicit_retry_and_recovery_policy` (`:1025`, asserts the
  retirement error), `test_production_driver_full_synthetic_144_campaign_loop_and_recovery_plan`
  (`:1339`, 144 `card_to_itself` rows + sealed `analysis-inputs.json`), and
  `test_production_driver_first_campaign_stop_keeps_loss_state_and_records` (`:1471`).

## Remaining findings (none blocking)

### R7-N1 — MINOR (cosmetic, partial R6-N2): stale test-side recovery-policy wording/test name

- `test_d3c_production.py:6`, `:1422`, and the test name at `:1025` still refer to the retired
  "recovery policy flag" / "R2 default vs work-only/auto" modes. The dead constant is gone and
  production comments are current; only cosmetic test wording remains.

### R7-N2 — MINOR (low/cosmetic, new observation): whitespace-only `affected_unit` is accepted

- `plan_recovery` checks `isinstance(affected_unit, str) and affected_unit`
  (`d3c_production.py:1783`), so `affected_unit="   "` returns
  `recover_affected_unit/eligible=True` (probe confirmed) rather than STOP. `None`, `""` and
  non-string values STOP. The driver constructs `affected_unit` from `arm:node:instance_seed`
  and never executes a recovery plan, so there is no driver path; `.strip()` would close this
  defence-in-depth edge if hardening is desired.

### Carried round-5 minors (unchanged)

- **r5 N1:** `current_target` is still not reset after a campaign completes, and the exception
  path still replaces `current_co_tenancy` with all `factory.co_tenancy_records` rather than the
  current slice (`d3c_production.py:2998-2999`); a between-campaign exception can therefore
  report the completed prior campaign's target/co-tenancy alongside `failed_unit=null`.
  Fail-closed, no data loss.
- **r5 N2 (evidence lane):** the committed first-campaign test still does not inspect the
  interrupted run snapshot for run/attempt agreement, exercises only the timeout path with a
  hand-written co-tenancy row (no real classification/OOM), and omits the `failed_target`
  assertion in the 1-prior-completion case. Independent probes cover those sides.
- **r5 M1:** `PRODUCTION_FOCUSED_TESTS["watchdog"]` still points at
  `r1/tests/test_d3c_production.py`; the real watchdog module/test remain unmerged on
  `compute-20261215-10-watchdog-fix`.
- **r5 M2:** production matched-suite receipt still requires `required_skips == 0`; the
  launch-binding receipt generator must emit it.
- **r5 M3:** `sidecar_idle` admission observation remains effectively always true (pre-existing
  smoke-parity limitation).
- **r5 M5 (low/cosmetic):** `ProductionStop = PUBLIC_ERROR` (`SmokeStop` prefix in `STOP.json`
  error) and `ReleaseGuard.heartbeat` unguarded on non-dict JSON.

## Blocking summary

None. R6-N1 is fixed in `plan_recovery` and inherited by `production_loss_plan`: an affected unit
that is itself completed STOPs even without a rerun list, missing/empty affected units STOP,
any requested rerun touching a completed campaign or differing from the affected lost unit STOPs,
and a normal allowlisted reconciled loss with an explicit affected unit returns the
affected-unit-only plan; second losses, ineligible types and unreconciled evidence still STOP.
R6-N2's dead constant is removed with production comments current, leaving only stale test
wording/test name (R7-N1) and a whitespace-only affected-unit edge (R7-N2); the author-ruling
follow-up and writer handoffs are unchanged and pass. The focused lane passes 24/24 with 0 skips
and the three pinned SHA-256 values match. No production code was edited.

`ACCEPTED WITH MINORS`
