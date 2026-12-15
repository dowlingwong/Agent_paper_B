# Independent review round 5 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `ee61745c33d7785e67b15570b914d3e4f40a3746`
- **Base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Review branch:** `review-20261215-02-d3c-production-driver-r5`
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** round 4 review `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R4_20261215.md`
  on branch `review-20261215-02-d3c-production-driver-r4` (`33a0dbcea`, ACCEPTED WITH MINORS);
  writer handoff `reports/20261215-01-r4-first-campaign-stop.md` on `origin/coord/writer`
  (`b5b223c1f18944e8bf15c1e019487a24c873592f`, `for: local`); writer fix commit `ee61745c3`
  (`git diff 8a969c7ea..ee61745c`, touching only `r1/c3/d3c_production.py` (+24/−1) and
  `r1/tests/test_d3c_production.py` (+94/−0)); the three pinned files on this tip.
  **No production code was edited.**

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `d43649cebd825c15a27f5c688dcbe8bb2041c1dd4235706ab7a0327d2997cdb7` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `3675b7ecc3ccddb3dd40705e3d977beb4b5b6d09e1f762bec7329ea6bea8af0e` |

All three SHA-256 values match the round-5 handoff pins. `r1/c3/d3c_runner.py` is unchanged from
rounds 1–4.

## Test evidence

- Focused lane (24 tests, 0 skips):
  `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs`
  → **24 passed in 61.79s**, exit 0, 0 skipped (including the new `test_production_driver_first_campaign_stop_keeps_loss_state_and_records` at `test_d3c_production.py:1444`).
- Full `r1/tests` was **not** run by this review (Local runs the matched base/tip suites in
  background).
- **Independent probe 1 — monitor/classification sanitization** (real `S._CoTenancyMonitor` with a
  mocked `nvidia-smi` row for foreign PID `9999`, then real `apply_production_resource_classification`):
  - Monitor `record()` contains `foreign_seen=True`, `peak_foreign_count=1`, and a `foreign_samples`
    row with only `sample/time_s/time_utc/count/memory_mib/unknown_memory_count`; the foreign PID
    `9999` appears nowhere in the record, classification entry, `result.record`, or loss state.
  - Classification `infrastructure_loss/shared_card_resource_loss`, `state["shared_resource_loss"]`
    set, and the persisted entry carries `omitted_foreign_pids: True`.
- **Independent probe 2 — `run_production` interruption matrix** (real `R.run_campaign`,
  `SnapshotRecorder`, `PX._gate_a_campaign`, real `apply_production_resource_classification` and
  `apply`-produced run records; fake sidecar/lease/host-probe only, as in the committed test):
  - **Case A, 0 prior completions, timeout:** STOP `loss_type=shared_card_resource_loss`,
    `recovery_plan.action=STOP`, `eligible=false`, `campaigns_done=[]`, `admissions=[]`,
    `failed_unit=A0/mlab_cifar10/71001`, `failed_target` ends
    `A0/mlab_cifar10/mlab_cifar10__s71001`, one sanitized `partial_co_tenancy` row (`run_id=s001`),
    `resource_classifications[0].reason=shared_card_resource_loss`; interrupted run snapshot
    `snapshots/runs/s001.json` outcome reason is also `shared_card_resource_loss` (run/attempt
    agree); no foreign PID leaked.
  - **Case B, 0 prior completions, OOM** (`run.log` "CUDA out of memory"): same STOP/recovery/fields
    with `resource_classifications[0].oom=true`; run snapshot and attempt STOP both say
    `shared_card_resource_loss`.
  - **Case C, 1 prior completion (`A0` sealed, `A2` interrupted, timeout):** STOP `loss_type` and
    recovery unchanged; `campaigns_done=["d3c:A0:mlab_cifar10__s71001"]`, one admission with
    `campaign_card_to_itself=false`; `A0` keeps `run.json`/`campaign.json`, has no `STOP.json`;
    `failed_unit=A2`, `failed_target` ends `A2/mlab_cifar10/mlab_cifar10__s71001`;
    `A2` run snapshot agrees (`shared_card_resource_loss`); no retry.
  - **Case D, exception between campaigns (admission failure before `A2` after `A0` completed):**
    exposed the metadata edge noted in N1 below.

## Disposition of the first-campaign finding — FIXED

1. **Loss state is bound before the first campaign.** `run_production` now initialises `state`
   from `campaign_factory.shared_resource_loss_state` before the `try` block (`d3c_production.py:2694-2696`),
   re-binds it after the live factory is built and before the campaign loop (`:2733-2735`), and the
   exception path also reads the factory state when non-empty (`:2950-2952`). Therefore
   `classify_driver_loss(exc, state)` (`:2953`) sees `shared_resource_loss=true` on a first-campaign
   interruption and emits `shared_card_resource_loss`; with `recovery_context={}` the plan is
   `STOP` / `eligible=false` (`:2954`, `production_loss_plan:1062-1077`). Probe cases A/B and the
   committed test's 0-prior case confirm.
2. **STOP payload preserves the interrupted unit and evidence.** The payload now records
   `failed_unit` (`arm`/`node`/`instance_seed`/`target`), `failed_target`,
   `partial_co_tenancy`, and `resource_classifications` (`:2964-2968`), alongside `campaigns_done`,
   `admissions`, and `root_checks` (`:2962-2963`). `current_unit`/`current_target` are set before
   `R.run_campaign` (`:2794-2797`); `partial_co_tenancy` takes the current campaign slice
   (`:2807-2808`) and on exception reads the factory records (`:2955-2956`).
3. **Sanitization holds.** `S._CoTenancyMonitor.record()` (`d3c_smoke.py:1520-1537`) records only
   counts/memory/times, never PIDs; `apply_production_resource_classification` appends entries with
   `omitted_foreign_pids: True` and no PID (`d3c_production.py:2058-2063`). Probe 1 injected a
   foreign PID and found it in no sealed payload.
4. **Completed campaigns stay closed and the shared flag survives admissions.** `R.run_campaign`
   seals each completed campaign; the success path appends the campaign/admission and clears
   `current_unit` (`:2840-2848`). Admissions read `campaign_flags[(arm,node,seed)]["card_to_itself"]`
   (`:2844-2846`), which is the same mutable `campaign_state` updated by the runner/apply on the
   shared-resource path (`:2177, 2296-2299, 2330, 2277-2282`). Probe case C kept `A0` intact and
   recorded `campaign_card_to_itself=false` in the surviving admission. The committed test also
   verifies the 0-prior and 1-prior cases (A0 sealed, A2 interrupted) and STOP fields.
5. **No round-4 regression.** The diff since `8a969c7ea` touches only the state binding, the
   interrupted-unit bookkeeping, the STOP payload fields, and the new test. Campaign-level
   `card_to_itself=false` persistence, the all-six-checks recovery evidence gate, and the
   `run_production` STOP/ineligible exception path are byte-identical; the focused file passes
   24/24 with 0 skips (including the round-4 tests).

## Remaining findings (none blocking)

### N1 — MINOR (new): interrupted-unit metadata is not reset between campaigns

- `current_target` is set before each campaign (`:2797`) but never reset after a campaign
  completes; only `current_unit` is cleared (`:2848`), and `current_co_tenancy` also retains the
  completed campaign's slice. In addition, the exception path replaces
  `current_co_tenancy` with **all** `factory.co_tenancy_records` whenever `current_target` is not
  None (`:2955-2956`), not just the current campaign slice.
- Consequences from probe case D: if an exception occurs between campaigns after one completion
  (e.g. an admission/host-probe failure before the next `R.run_campaign`), the attempt `STOP.json`
  reports `failed_unit=null` but `failed_target` = the **completed** prior campaign target, and
  `partial_co_tenancy` = that completed campaign's records. In probe case C (interruption during
  A2 after A0 completed), `partial_co_tenancy` had length 3: two archived A0 rows plus the A2 row.
- This over-inclusion/edge case is fail-closed and loses no data; the sealed completed campaign
  remains authoritative. Suggested cleanup: reset `current_target = None` and
  `current_co_tenancy = []` after `current_unit = None`, and slice
  `co_tenancy_records[co_before:]` in the exception path.

### N2 — MINOR (evidence lane, updates round-4 M4): committed new test asserts STOP fields but not run/attempt snapshot agreement

- `test_production_driver_first_campaign_stop_keeps_loss_state_and_records`
  (`test_d3c_production.py:1444-1535`) covers 0 prior completions and 1 prior completion, verifies
  STOP fields and the sealed A0/admissions state, but:
  - does not inspect the interrupted run snapshot (`snapshots/runs/s001.json`), so run/attempt
    agreement is not asserted by the committed test;
  - exercises only the timeout path (no OOM/reclassification) and injects a hand-written co-tenancy
    row and manually sets `state["shared_resource_loss"]` rather than calling real
    `apply_production_resource_classification` / `_CoTenancyMonitor`;
  - does not assert `failed_target` in the 1-prior (A2) case.
- Independent probe 2 covers both timeout and OOM through real classification and confirms the run
  snapshot outcome reason equals the attempt STOP `loss_type`; probe 1 confirms monitor-record
  sanitization. This is an evidence-lane gap, not a code defect.

### Carried round-4 minors (unchanged)

- **M1 (evidence lane):** `PRODUCTION_FOCUSED_TESTS["watchdog"]` still points at
  `r1/tests/test_d3c_production.py`; the real watchdog module/test remain unmerged on
  `compute-20261215-10-watchdog-fix`.
- **M2:** production matched-suite receipt still requires `required_skips == 0`; the launch-binding
  receipt generator must emit it.
- **M3:** `sidecar_idle` admission observation remains effectively always true (pre-existing
  smoke-parity limitation).
- **M5 (low/cosmetic):** `ProductionStop = PUBLIC_ERROR` (`SmokeStop` prefix in `STOP.json` error)
  and `ReleaseGuard.heartbeat` unguarded on non-dict JSON.

## Blocking summary

None. The first-campaign finding is fixed: the factory `shared_resource_loss_state` is bound before
the campaign loop and at exception time, so a first-campaign interruption classifies as
`shared_card_resource_loss` with a STOP/ineligible recovery plan; the STOP payload preserves the
interrupted unit/target, sanitized co-tenancy monitors, resource classifications, completed
campaigns/admissions, and a false `campaign_card_to_itself` admission; completed campaigns remain
closed. The focused lane passes 24/24 with 0 skips, and independent probes confirm timeout and OOM
run/attempt agreement, sanitization, prior-completion behavior, and no foreign-PID leakage. The
remaining items are minor metadata edge cases, evidence-lane test gaps, and previously open minors.

`ACCEPTED WITH MINORS`
