# Independent review round 4 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `8a969c7ea153b2c84c356096538c6fdaf900a06e`
- **Base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Review branch:** `review-20261215-02-d3c-production-driver-r4`
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** round 3 review `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R3_20261215.md`
  (branch `review-20261215-02-d3c-production-driver-r3`, commit `d4601fb44`, ACCEPTED WITH
  MINORS); writer handoff `reports/20261215-01-r4-driver-candidate.md` at `origin/coord/writer`
  (`d9e3fa238`, `for: local`); writer-handoff fix commit `8a969c7ea`
  (`git diff fbbf58b80..8a969c7ea`, touching only `r1/c3/d3c_production.py` and
  `r1/tests/test_d3c_production.py`); the two changed files on this tip. **No production code was
  edited.**

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `898b0ea2635e9ae1acc15913ebaf1bfa045c50fac2351cde0ff902b01cdaa9ff` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `93cd9b439e1178c3d9f2952bf1bb4cc0b5b5bfb15ce954f16dec3de157080885` |

`r1/c3/d3c_runner.py` is unchanged from rounds 1–3 (same SHA-256). The handoff commit touches
only `r1/c3/d3c_production.py` (+34/−13) and `r1/tests/test_d3c_production.py` (+55/−4).

## Test evidence

- Focused lane (23 tests, 0 skips):
  `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs`
  → **23 passed in 55.68s**, exit 0, 0 skipped.
- Full `r1/tests` was **not** run (Local is running the matched base/tip suites in background).
- **Independent probe 1 — live factory/runner wiring** (real `build_production_campaign_factory`
  closure with the harness/manager/node modules and sidecar/deployment helpers stubbed, driving
  the real `TimedRunner.run` and `apply_production_resource_classification`):
  - Campaign 1 (`A5`, seed 71001): run 1 monitor saw a foreign process with **no** timeout/OOM;
    run 2 monitor saw no foreign process with an **exclusive OOM**. Result:
    `campaign_flags[("A5","mlab_cifar10",71001)] == {"card_to_itself": False, "foreign_seen": True,
    "runs_seen": 2}`, `shared_resource_loss_state["shared_resource_loss"] is True`,
    `infrastructure_failure is True`, classification
    `infrastructure_loss/shared_card_resource_loss`. This is the previously failing writer-table
    row `Foreign run 1 = yes / run 2 = no` (was `proposal_failure`, 0/8).
  - Campaign 2 (`A5`, fresh seed 71002): fresh `campaign_state` was created by `build_unit`; one
    exclusive A5 OOM run classified `proposal_failure/a5_oom_beside_own_sidecar`, campaign flag
    stayed `True`, `runs_seen == 1`, `shared_resource_loss` stayed `False`.
- **Independent probe 2 — classification table and recovery matrix** (helper level, shared
  `campaign_state` per pair, fresh monitor per call):
  - All 4 arms (`A0`, `A2`, `A3`, `A5`) × both losses (OOM, timeout) × the 3 writer-table rows
    (foreign on runs 1/2 = no/no, no/yes, yes/no): **24/24 matched** (no/no →
    `proposal_failure`; no/yes → `infrastructure_loss`; yes/no → `infrastructure_loss`). Each case
    was followed by a fresh next-campaign exclusive loss, which classified `proposal_failure`
    (`A5` OOM reason `a5_oom_beside_own_sidecar`).
  - Recovery matrix: all 5 allowlisted loss types × absent context / empty context → `STOP`,
    `eligible=false`; × explicit all-true context → `manual_recovery_required` with
    `complete_task_start_with_four_arms_and_audits`; × each one of the six checks false → `STOP`;
    `affected_work_only`/`automatic_retry` combinations → `manual_recovery_required` /
    `retry_affected_unit` / `retry_lost_work_only` as expected; `prior_losses_same_unit=1` with
    automatic retry → `STOP`; all 10 ineligible loss types → `STOP` even with all-true context.

## Disposition of the two writer handoff fixes

### 1. Campaign-level `card_to_itself=false` persistence — FIXED

- `apply_production_resource_classification` now accepts `campaign_state`
  (`d3c_production.py:2030-2032`) and computes `card_to_itself = prior_card and not foreign`
  (`:2044-2045`). It persists `card_to_itself = false` and `foreign_seen = true` in
  `campaign_state` on the first foreign observation, even when that run has no timeout/OOM
  (`:2046-2050`), and records both `card_to_itself` and `campaign_card_to_itself` on the result
  and co-tenancy records (`:2051-2055`). Later runs in the same campaign cannot clear the false
  flag; only a fresh campaign state starts `true`.
- `classify_resource_loss` receives the campaign-level flag (`:2056-2057`), so once a campaign has
  seen sharing, a later exclusive timeout/OOM is `infrastructure_loss`/`shared_card_resource_loss`
  (`:2059-2075`). The A5-only sidecar rule is preserved: an exclusive A5 OOM (campaign flag still
  true) returns `proposal_failure`/`a5_oom_beside_own_sidecar` (`:763-765`), and an exclusive
  timeout returns `proposal_failure` (`:766-768`).
- Live wiring is correct: `build_unit` creates a fresh
  `campaign_state = {"card_to_itself": True, "foreign_seen": False, "runs_seen": 0}` per
  `(arm, node, seed)` and stores it in `campaign_flags` (`:2296-2299, 2177`); it passes that dict
  to `make_runner_factory(node, arm, campaign_state)` (`:2237, 2330`), whose `TimedRunner.run`
  calls `apply_production_resource_classification(..., campaign_state=campaign_state)` on every
  run (`:2280-2281`). `factory.campaign_flags` is exposed (`:2353`) and each production admission
  row carries `campaign_card_to_itself` read from it (`:2829-2835`). Summary
  `admissions` and per-run `co_tenancy` rows therefore include the campaign flag.
- Tests added in `test_production_pd6_a5_oom_classification_is_wired_to_runner_helper`
  (`test_d3c_production.py:1164-1193`) cover shared-state false persistence and fresh-state
  clearing, and the 144-campaign synthetic test asserts all summary admissions are true
  (`:1397`). The A5 exclusive OOM proposal-failure assertions remain at `:1133-1138` and
  `:1186-1193`. Our live-wiring and classification probes above independently confirm the
  previously failing yes/no row and fresh-campaign clearing.
- Residual test-quality minor: the sequential helper test persists the false flag from a foreign
  *loss* run, not from a non-loss foreign observation followed by an exclusive loss (the row that
  actually matters, since a shared-resource loss stops the campaign). Our probes exercise both the
  non-loss foreign observation path and real `TimedRunner.run`; code behavior is correct, but an
  integrated `run_production` test with a synthetic pair, charge/STOP check and admission flag is
  still absent (see M4).

### 2. Recovery eligibility evidence — FIXED

- `production_loss_plan` now defaults all six reconciliation checks
  (`confirmed_terminal_state`, `charges_reconciled`, `leases_reconciled`, `inputs_unchanged`,
  `fresh_path`, `same_hardware_class`) to `False` when `recovery_context` is absent or empty
  (`d3c_production.py:1062-1077`). `plan_recovery` fails closed to
  `{"action": "STOP", "eligible": False, ...}` unless all six are true (`:1769-1774`).
- The `run_production` exception path passes `recovery_context={}` explicitly
  (`:2937-2938`), so any classified driver loss records a STOP/ineligible plan in `STOP.json`
  unless explicit evidence is supplied to the planner. No automatic retry path exists under this
  draft. Ineligible loss types (`INELIGIBLE_LOSSES` and anything not in
  `ALLOWLISTED_INFRA_LOSSES`) return STOP (`:1769-1770`).
- With explicit all-true context, the R2 default unit is
  `complete_task_start_with_four_arms_and_audits` / `manual_recovery_required` with
  `automatic=false`, `preserve_prior_stop=true`; `affected_work_only` selects `lost_work_only`
  and `automatic_retry=true` selects `retry_affected_unit` / `retry_lost_work_only`;
  `prior_losses_same_unit >= 1` stops automation (`:1775-1788`).
- Tests: `test_production_pd9_recovery_flag_defaults_r2_and_work_only`
  (`test_d3c_production.py:845-888`) covers absent/empty context STOP, explicit context manual
  unit, one missing check STOP, automatic retry units and second-loss STOP; the 144-campaign
  synthetic test (`:1406-1441`) covers explicit-context default/work-only plans, ineligible loss
  STOP, and a real `run_production` refusal whose `STOP.json` records
  `loss_type=manager_transport_loss` and `recovery_plan.action=STOP`, `eligible=false`. Our
  extended matrix probe passed all allowlisted/ineligible loss types and flag combinations.

## Remaining findings (none blocking)

Round 3 minors M1–M5 remain open; the handoff commit does not touch those areas.

### M1 — MINOR (evidence lane): production focused `watchdog` path points at the production test file, not the real watchdog test

- Unchanged from round 3: `PRODUCTION_FOCUSED_TESTS["watchdog"]` is
  `("r1/tests/test_d3c_production.py",)`; the real `tools/d3c_proposer_release_watchdog.py` and
  its focused test remain on unmerged `compute-20261215-10-watchdog-fix` (`8f137627e`). Live
  runtime still binds the real watchdog path/SHA-256. Before launch, merge that branch or bind
  its focused test path and reconcile the evidence producer.

### M2 — MINOR (round-2 F8): production matched-suite receipt `required_skips` schema/tooling handoff still open

- `_validate_production_matched_suite` requires `receipt.get("required_skips") == 0`, while the
  existing smoke receipt fixture/validator has no such key. Production receipt generator /
  launch-binding tooling must emit it.

### M3 — MINOR: `sidecar_idle` state update does not change production admission observations

- The factory updates `sidecar_state["forecast_active"]` around `timed_a5_forecast`, but
  admissions occur before/after campaigns, never while a forecast is running, so the admission
  observation remains effectively always `True` (pre-existing smoke-parity limitation).

### M4 — MINOR (updated): live-wiring test coverage still partial

- The new helper-level test covers campaign-state persistence in `apply_production_resource_classification`,
  but no committed test drives the live factory / `TimedRunner.run` with a synthetic foreign-then-
  exclusive pair, checks the shared-card `STOP.json` / charge record, or asserts a false
  `campaign_card_to_itself` admission from a real campaign. Our independent live-factory probe
  verifies the wiring (`factory -> make_runner_factory -> TimedRunner.run -> apply`), the
  false-flag persistence and the fresh next-campaign reset; this remains an evidence-lane gap
  rather than a code defect.

### M5 — LOW/COSMETIC: `ProductionStop` is an alias of `SmokeStop`; `ReleaseGuard.heartbeat` unguarded on non-dict JSON

- Unchanged from round 3: `ProductionStop = PUBLIC_ERROR` (`S.SmokeStop`), so the `STOP.json`
  error prefix reports `SmokeStop: ...`; `ReleaseGuard.heartbeat` calls `record.get("status")`
  without guarding a non-dict JSON response (`:1819-1821`), failing closed via `AttributeError`
  rather than `ProductionStop`. Neither affects tests or fail-closed behavior.

### Low observations on the new commit (non-blocking)

- The campaign flag is exposed in `summary["admissions"]` (`campaign_card_to_itself`) and in
  `summary["co_tenancy"]` run rows (`card_to_itself` and `campaign_card_to_itself`), but the
  sealed `campaign.json` / `summary["campaigns"]` records do not carry `card_to_itself`
  (production `validate_production_campaign_record` only validates identity and accounting, unlike
  smoke's `validate_smoke_campaign`, which sets `campaign["card_to_itself"]`). If downstream
  reports expect the campaign-record field for production as they do for smoke, the evidence
  producer should add it; the driver's classification behavior is correct.
- `campaign_state["runs_seen"]` is recorded but currently unused; harmless bookkeeping.
- `apply_production_resource_classification` keeps `campaign_state=None` as a backwards-compatible
  default that silently falls back to per-run classification; the live caller always passes it.

## Blocking summary

None. Both writer handoff fixes are implemented and independently verified: campaign-level
`card_to_itself=false` persists across runs (including the previously failing foreign-on-run-1 /
exclusive-loss-on-run-2 case), clears only for a fresh campaign, and preserves exclusive-A5-OOM
proposal failure; recovery eligibility now requires all six affirmative reconciliation checks via
absent-context STOP defaults, and the `run_production` exception path records a STOP/ineligible
plan. The focused lane passes 23/23 with 0 skips, and independent live-wiring/classification/
recovery probes pass. Remaining items are minor/low and non-blocking for this code review.

`ACCEPTED WITH MINORS`
