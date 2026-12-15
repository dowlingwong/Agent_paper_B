# Independent review round 12 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `origin/local-20261215-02-d3c-production-driver`
- **Target tip:** `bd38a5cef6a1986749e33da046dfb56b538a7983` (parent `7be7d860b2534aedb947fb8c6d5c48d85cb0f050`, R11)
- **Target tree:** `02843d9d136d768bf6261ea47d0ab2b9d65e255c` (verified)
- **Base main:** `25c9355c9397dbaee27ee41f5073632fd9524faf` (branch base merge `3ab5a3be`; the only difference is `docs/r1/PLAN.md`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r12` at `/private/tmp/pb-local-review-20261215-02-r12` (child of `bd38a5cef`)
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** coordinator card `origin/coord/coordinator:tasks/local/20261215-02-d3c-production-driver.md` (15 Dec ~13:55 integrated Tier-E REVISE); new Writer handoff `origin/coord/writer:reports/20261215-01-r6-audit-sharing.md` and five-case note `docs/r1/reports/D3C_R6_AUDIT_SHARING_CHECK_20261215.md` at `394dd994e`; unsigned R6 `origin/coord/writer:docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261215_R6.md` at `10088a000` §§6.2 and 8.2; prior independent reviews R10 (`d4f99a266`, REVISE) and R11 (`4a9557fe`, ACCEPTED WITH MINORS), including R11 doc `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R11_20261215.md`; R5 §8.2–§8.5; PLAN §10 15 Dec `R1-D3C-PRODUCTION-AUTHOR-RULINGS`; canon README/PAPER_B_PLAN/COMPUTE/local SOUL. **No code under review was modified; the assigned dirty worktree and all other worktrees were left untouched.**

## Files and hashes at the target tip

| File | SHA-256 at `bd38a5cef` | Change vs `7be7d860b` |
|---|---|---|
| `r1/c3/d3c_production.py` | `5facdc1f4a5c2957875fe25349d2b2f3d8467cb8e8c4fa39d577a493a430c961` | modified |
| `r1/tests/test_d3c_production.py` | `39180beab44a69765fbaecb8d137330fd6c19220913cad55ffeec63242556cbc` | modified |
| `r1/tests/test_d3c_production_wrapper.py` | `a17dcf8ea1e5ec8279ebc1b58e9a87ebed85f6aee6036b1423a2b41d12046873` | unchanged vs R11 |
| `tools/d3c_production_wrapper.py` | `6c63600b934c335df9a2f85cdfd5b4d129f64660065b74ecc374abde22a8ba9c` | unchanged vs R11 |
| `tools/d3c_proposer_heartbeat.py` | `d6efa291844eff864b691b9768d5686eef4e6df016611b42044220f143d04c91` | unchanged vs R11 (accepted sender change) |
| `tools/d3c_proposer_release_watchdog.py` | `9f76088f9613c79dc5d02e80ef4b4049f66239b20e3616c08025f30401b38f05` | exact match to R5/`8f137627` |
| `r1/tests/test_d3c_proposer_release_watchdog.py` | `80ce7de15102e56cf00420f64dcbd76fb5bdffd92a03a99843cb142be8978a33` | unchanged; Darwin-only shim hash verified |

## Scope / diff checks

- `git diff --name-status 7be7d860b bd38a5cef` shows exactly the two intended files:
  `r1/c3/d3c_production.py` and `r1/tests/test_d3c_production.py`. Against `1e7ea0d32`
  the seven intended files are present (the five wrapper/heartbeat/watchdog files are
  unchanged from R11). `git diff --check` is clean for both ranges.
- No pinned driver/paper/runtime path changed: `d3c_audit.py` `dc7493f2...`,
  `d3c_outcome.py` `da298be1...`, `d3c_runner.py` `6ca8b0db...`, `d3c_smoke.py`
  `5fdb5744...`, the watchdog tool `9f76088f...`, wrapper tool `6c63600b...`, and
  `docs/r1/PLAN.md` all match R11. The sender file remains the R11-accepted modification
  `d6efa291...`.
- AST parse / `py_compile` passes for both changed files. No hard-coded 40/64-hex commit
  literal was added. No launch, lease, model, host, label or protected-partition read was
  added. New tests use only local synthetic fixtures, temp trees and dummy processes.
- New schema fields (audit-monitoring flag, audit sharing flags, `audit_seed`, recovery
  audit carry) are additive; existing analysis-inputs, summary and STOP schemas remain
  compatible with this driver's prior records.

## Focused test lane

Ran exactly as specified in the clean review worktree:

```
cd /private/tmp/pb-local-review-20261215-02-r12
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
-m pytest -q -p no:cacheprovider -rs \
r1/tests/test_d3c_production.py r1/tests/test_d3c_production_wrapper.py \
r1/tests/test_d3c_proposer_release_watchdog.py r1/tests/test_d3c_audit.py \
r1/tests/test_d3c_final_fixture_receipt.py
```

→ **71 passed, 0 skipped, 0 failed in 182.12 s (exit 0)**. This matches the expected
Local count. The full `r1/tests` suite and host Gate A were **not** run by this review.

## Primary R6 §8.2 scope verification at `bd38a5cef`

### 1. Carry sharing through audits and reset only at a new campaign attempt — PASS

- `_MonitoredAuditRunner` (`r1/c3/d3c_production.py:3094-3229`) receives the campaign's
  mutable sharing state, recomputes foreign presence from raw samples, and updates both
  the state and the record:
  `card_to_itself = prior_card and not foreign`, `foreign_seen = prior_foreign or foreign`
  (`:3185-3212`). Once an audit sighting clears the campaign flag, every later physical
  audit record in that attempt carries `card_to_itself=false`/`campaign_card_to_itself=false`
  even when its own samples are clean; `run_card_to_itself` keeps the per-run value.
- `run_production` threads the factory's `campaign_flags` entry into the monitored audit
  runner (`:3655-3665`), requires it to be present and a dict, and passes
  `audit_foreign` from the validated audit slice into `resolve_campaign_card_to_itself`
  (`:3686-3692`). The resolver fails closed on missing/malformed/conflicting flags
  (`:2341-2492`). A shared campaign is still written to `analysis_inputs.campaigns` with
  `card_to_itself=false` and counted in `card_to_itself_false` (full analysis keeps it;
  the including/excluding sensitivity consumer uses the flag).
- A fresh campaign attempt builds a fresh per-key `campaign_state`
  (`build_production_campaign_factory: build_unit`, `:2800-2803`); completed shared
  campaigns imported by recovery retain their stored row and records (see §4).
- Tests: `test_production_r6_audit_sharing_carries_flag_and_prior_sighting_loss`
  (`r1/tests/test_d3c_production.py:1123-1229`) checks Writer case 1 (exclusive),
  case 2 (sighting in audit 1, all audits pass: row false, all 20 records false, no
  classification), and case 5 flags; `_install_fake_audit_monitor` (`:461-553`) mirrors
  the Writer desk adapter.

### 2. Prior sighting → later audit timeout/OOM — PASS

- `classify_resource_loss(..., card_to_itself=card_to_itself)` in `_MonitoredAuditRunner`
  (`:3213-3228`) treats a timeout/OOM with a prior worker or audit sighting as
  `infrastructure_loss` / `shared_card_resource_loss`, even when the failing audit's own
  `foreign_seen=false`; the state records `prior_shared=not prior_card` and
  `shared_resource_loss=true`, and the wrapper raises before any audit row can complete.
- An exclusive-card audit timeout/OOM keeps `card_to_itself=true` and
  `foreign_present=false`, so `classify_resource_loss` returns `proposal_failure`; the
  wrapper returns the base result unchanged and the C6 audit path still raises its
  evidence STOP (`run_production_audit`). Baseline/exclusive audit STOP rules are
  preserved (`test_production_pd7...` at `:1040-1120` and
  `test_production_shared_card_audit_loss...` continue to pass).
- Tests: Writer cases 3, 4 and 5 plus carry-OOM (`r1/tests/test_d3c_production.py:1123-1229`);
  worker-only sighting followed by a clean-sample audit timeout
  (`:1234-1268`, asserts `prior_shared=true`, record/flag false, state shared loss).

### 3. Audit reconciliation against the C6 execution record — PASS (with minor hardening gaps below)

- `validate_audit_co_tenancy` (`:3298-3378`) is called for every completed monitored
  campaign in `run_production` (`:3671-3691`) and for every completed prior campaign in
  recovery (`:1791-1814`). It derives the expected physical run count from the sealed
  campaign hashes: `N.AUDIT_K` (10) when `start_config_hash == final_config_hash`,
  otherwise `2 * N.AUDIT_K` (20) (`:3309-3313`); matches C6 `audit_campaign`'s reuse rule.
  Imported records are also filtered to completed units (`:3480-3486`), preventing stray
  failed-unit records from being reused.
- It enforces exact record identity, unique non-empty run ids, no monitor errors, raw
  sample recomputation (`_sample_list_foreign`) and agreement with `foreign_seen`,
  agreement of `card_to_itself`/`campaign_card_to_itself`, no `card_to_itself` true while
  raw samples show a foreign process, no cumulative flag reset inside a campaign attempt,
  valid start/end observations, and per-seed counts (once for reused, twice for distinct)
  when seeds are present (`:3321-3376`). Missing/physical-count mismatch, duplicated run
  id, malformed raw samples, contradiction and reset all STOP.
- `resolve_campaign_card_to_itself` returns false (never exclusive) for malformed,
  missing, conflicting or audit-contradictory sharing inputs; `run_production` requires
  the campaign sharing state before monitored audits and does not default exclusive in
  the production path (`:3655-3664`).
- New validator test (`r1/tests/test_d3c_production.py:1271-1334`) covers 20 distinct
  vs 10 reused physical runs, missing/extra count, duplicate run id, raw/flag conflict,
  reset inside an attempt, and reused-wrong-count STOPs.
- **Minor gaps found by probes:** see m2 and m3 below (all-`audit_seed=None` records
  bypass seed-count reconciliation; optional-run-flag/observation cross-checks; STOP path
  does not run the full validator).

### 4. Recovery — PASS

- `_validate_prior_attempts_data` (`:1791-1827`) now validates each completed campaign's
  prior audit record group with `validate_audit_co_tenancy`, recomputes expected sharing
  from `audit_foreign or any_card_shared`, and STOPs if the stored analysis row disagrees
  with the prior audit records. It preserves the prior audit and worker co-tenancy lists
  in `attempt_info`.
- `run_production` imports only prior audit records belonging to already completed units
  (`:3480-3486`), keeps the stored analysis rows unchanged (completed campaigns are
  immutable sealed inputs verified through `_verify_prior_completed_campaign`), and
  appends new campaign records to the same audit pool. A recovery attempt therefore keeps
  a previously completed shared-audit campaign's `card_to_itself=false` row and its
  physical audit records through the new STOP/summary seal, while rerunning only the
  interrupted campaign and its audits from its start in the fresh attempt output.
- Test: `test_production_recovery_preserves_shared_audit_flag_and_records`
  (`r1/tests/test_d3c_production.py:1337-1443`): attempt 1 completes a shared-audit
  campaign then stops at the next campaign; recovery attempt 2 refuses to rerun
  completed work, preserves the false analysis row/count and all 20 prior audit records.
  Existing recovery/immutability tests still pass.
- **Minor gap found by probe:** see m1 (missing `audit_monitoring` on a prior terminal
  record defaults to false and skips prior audit reconciliation).

### 5. R10/R11 regression check — PASS

- Only the two driver/test files changed vs `7be7d860b`, so B1 non-executed ledger
  exclusion, M1 STOP ledger/worker-id reconciliation, M2 wrapper/sender identity on every
  beat, duplicate-ID rejection, wrapper tests and watchdog tests are unchanged and the
  complete focused lane (71 tests) passes.
- `tools/d3c_proposer_release_watchdog.py` remains exact `9f76088f...`; the Darwin-only
  watchdog test shim remains exact `80ce7de1...`; the sender file remains the
  R11-accepted modified `d6efa291...`; wrapper tool and tests remain `6c63600b...` /
  `a17dcf8e...`.
- R11 residual minors are not changed by this commit (see residual caveats).

## Synthetic probes (outside the commit, `/private/tmp/pb-r12-probes`)

- `probe_validation.py` (direct `validate_audit_co_tenancy` calls): baseline distinct 20
  records and reused 10 records accepted; reset and missing `foreign_samples` STOP with
  `SmokeStop`; **all-`audit_seed=None` 20-record list accepted**; **missing
  `run_card_to_itself` accepted**; **contradictory start observation `foreign_count=9`
  accepted**; all-card-false-with-no-samples accepted as `any_card_shared=true` (valid as
  a prior worker sighting, but not distinguishable from a malformed record).
- `test_probe_prior_audit.py` (2 passed): with a sealed, re-sealed prior attempt whose
  audit records were tampered to look exclusive and whose analysis row was changed to
  exclusive, a prior terminal record with `audit_monitoring=true` STOPs with
  `a production prior analysis row marks an audit-shared campaign exclusive`; the same
  prior record **with `audit_monitoring` removed is accepted without audit
  reconciliation** and recovery proceeds with the exclusive row.
- `test_probe_audit_edges.py` (2 passed): an audit monitor error (three retry failure)
  STOPs via `ProductionStop` but leaves `failed_unit.card_to_itself=true` with no reason
  (`loss_type=null`, no analysis campaign row); an audit runner that omits `train_seed`
  writes 20 records with `audit_seed=null`, passes validation and exports the campaign
  exclusive.

## Findings

### Blocking findings

None.

### Major findings

None.

### Minor findings

- **m1 (new, recovery fail-closed gap).** `r1/c3/d3c_production.py:1791-1794`:
  `audit_monitoring = terminal_payload.get("audit_monitoring", False)` treats a missing
  (or explicit false) flag as unmonitored and skips every prior audit reconciliation;
  `run_production` then imports that prior `audit_co_tenancy` list without validation and
  can preserve an exclusive analysis row for an audit-shared completed campaign. Probe
  `test_probe_prior_audit.py` confirms a tampered prior record is accepted when the field
  is removed, whereas `audit_monitoring=true` STOPs it. Non-blocking for a fresh attempt-1
  launch because every live attempt created by this driver sets `audit_monitoring=true`
  (`:3480`, `:3815`, `:3923`) and no production attempt existed before this commit, but
  before signing or recovering from any legacy/injected attempt, the live recovery path
  should require `audit_monitoring=true` (or STOP when completed campaigns exist and audit
  records/flags are absent) and update injection-test fixtures explicitly.
- **m2 (new, validator hardening).** `r1/c3/d3c_production.py:3341-3343` allows a record
  without `run_card_to_itself`; `:3355-3361` checks only types of start/end observations,
  not their `foreign_count` against raw samples; and `:3362-3376` only performs per-seed
  reconciliation when at least one record has a non-None `audit_seed`, so an
  all-`audit_seed=None` list passes the 10/20 physical-count check without
  seed-by-seed C6 execution reconciliation. Live `HarnessTreeRunner` always supplies
  `train_seed`, so current production output is unaffected; fabricated/sealed prior
  records or a future runner wrapper could slip through. Recommend requiring non-None
  `audit_seed` on every record, requiring `run_card_to_itself`, and cross-checking
  observation counts against raw samples.
- **m3 (new, STOP-path fail-closed gap).** On an exception, the STOP handler
  (`r1/c3/d3c_production.py:3883-3903`) only scans `current_audit_slice` for malformed
  raw sample lists and foreign samples/`foreign_seen`; it does not check monitor `errors`
  or audit card flags. Probe `test_probe_audit_edges.py` shows an audit monitor error STOP
  records `failed_unit.card_to_itself=true` with no reason instead of false/reason.
  Non-blocking because the interrupted campaign is not added to `analysis_inputs` and
  recovery reruns it, but R6 §8.2 says missing records must withhold sharing
  classification. Recommend running the full audit-record validation or failing closed
  to false with a reason for incomplete audit records on the STOP path.
- **m4 (documentation / API robustness).** `_MonitoredAuditRunner` (`:3185-3187`) falls
  back to a fresh `{"card_to_itself": True, "foreign_seen": False}` state when
  `campaign_state` is omitted, which resets sharing on every physical run if the private
  helper `_default_audit_runner` is called directly. `run_production` always supplies
  the campaign state (`:3655-3664`) and rejects its absence, so this is not reachable in
  the production path; making `campaign_state` required (or failing closed when absent)
  would remove the latent trap.

### Residual R11 minors (unchanged by this commit)

- R11 **m1**: wrapper release check still accepts `None`/missing `lease_lock_free`,
  `remaining_pids` and `errors` proof fields on a `RELEASED` response
  (`tools/d3c_production_wrapper.py:191-205`); recommend strict field checks before Gate A.
- R11 **m2**: recovery summary/STOP top-level worker `co_tenancy` still covers only the
  current attempt while imported completed campaigns' worker rows stay in
  `admissions[*].co_tenancy`; the new top-level `audit_co_tenancy` is now cumulative for
  completed campaigns. Analysis-input flags are unaffected.
- R11 **m4**: the manual recovery attempt gate still checks only the latest prior STOP's
  allowlisted loss/terminal state and completed count, not prior losses on the same unit
  from `attempt_info`; clarify/wire the second-loss stop.
- R11 **m5**: some test gaps remain (end-to-end recovery rerun after an audit loss,
  STOP-path probes for the other Writer inconsistencies, full `TimedRunner.run`
  `executed=false` path, several wrapper signal/release/identity-unavailable tests,
  positive sender beat assertion); this commit adds the R6 audit-sharing and positive
  recovery-preservation tests but does not close those remaining items.
- R11 **n1/n2**: non-executed proposal monitor errors/observations still skipped before
  classification; wrapper non-object JSON release body can raise `AttributeError` instead
  of structured alert; heartbeat docstring still describes only liveness.

## Integration / validity assessment

- Only the intended two files changed vs R11 (`7be7d860b`) and only the intended seven
  files vs `1e7ea0d32`; no pinned paper/driver/watchdog file was touched, no new
  launch/lease/model/protected read was added, no commit literal was hard-coded, and
  AST/compile and `git diff --check` pass.
- The R6 §8.2 Writer five cases are addressed in code and focused tests: a clean worker
  search plus a single audit sighting now exports `card_to_itself=false`; sightings carry
  through all later audit records/flags within the campaign attempt; a prior audit or
  worker sighting makes a later timeout/OOM `shared_card_resource_loss` infrastructure
  loss even with the foreign process gone; exclusive audit timeout/OOM stays an evidence
  STOP; audit physical runs reconcile as 10 reused / 20 distinct with unique ids and raw
  sample checks; recovery preserves completed shared-audit rows and records and keeps the
  campaign+audits as one unit.
- **Verdict: ACCEPTED WITH MINORS.** No blocking or major issue prevents a fresh live
  attempt-1 launch from this commit. The new minors are hardening/fail-closed gaps in
  prior-validation, STOP-path and validator edge cases; the R11 minors remain as
  recorded. Tighten m1–m3 (or explicitly accept them) before relying on recovery from
  legacy/fabricated prior attempts or signing the final launch binding.

## Residual caveats / follow-ups outside this commit

- This review ran the focused lane only (71 passed, 0 skipped); Local/the coordinator
  must run the matched full `r1/tests` suite at the rebound/accepted tip and report zero
  new FAILED/ERROR IDs and no required skip. The Darwin-only watchdog shim was exercised
  on macOS; Linux must still exercise the non-empty marker path.
- R5/R6 still need the launch-binding updates for the accepted tip (production driver
  commit/tree/driver hash, runner/paper hashes, sender hash `d6efa291...`, exact
  wrapper/sender argv including `--wrapper-identity`/`--driver-identity`, watchdog hash
  `9f76088f...`, updated tests receipt and import-closure maps); this review does not
  modify signed or launch files.
- Host Gate A (R5 §8.3–§8.5) has not been run: measured SIGKILL-wrapper/driver-loss/
  stalled-client/failed-release release ≤ 60 s, clock-driven validity, attestation
  boundaries, sidecar call-80 peak, Breakout no-data/scope/fork-join, 3×4 stub rehearsal
  through C6, and the R5 §6.2 sensitivity estimator/pre-signature items remain before
  signature. TASL hosts/leases/labels/credentials were untouched by this review.
