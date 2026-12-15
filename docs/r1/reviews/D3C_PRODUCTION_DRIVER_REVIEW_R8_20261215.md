# Independent review round 8 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `origin/local-20261215-02-d3c-production-driver`
- **Target tip:** `39099775bfd5cfc5742721bd2a3e780fb44a5895` (parent `512a10b7a`)
- **Original base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Reviewed delta:** `git diff 512a10b7a..39099775b` (commit `39099775b`, +336/−34 across
  `r1/c3/d3c_production.py` and `r1/tests/test_d3c_production.py`)
- **Review branch:** `review-20261215-02-d3c-production-driver-r8`
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** coordinator task card
  `origin/coord/coordinator:tasks/local/20261215-02-d3c-production-driver.md` (through the
  15 Dec ~12:10 addendum); Writer handoff
  `origin/coord/writer:reports/20261215-01-r5-driver-512a10b7.md` (both spellings and the
  four injected factory-flag cases table); context commit `512a10b7a`; the full branch diff
  `3ab5a3be6..39099775b`; round-7 review
  `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R7_20261215.md` on
  `origin/review-20261215-02-d3c-production-driver-r7`; and the three pinned files at the
  target tip. **No production code was edited.**

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `36948390a6d85f167e4fb226101bc06eb22464425ecaccb0600dea61ed7bca3e` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `86dc197cb6eb4fcc3a33bb5e5be0accddb2da296b4c7276eb04aa05d858a5707` |

## Branch/pinned-file scope

- `git diff --name-status 512a10b7a..39099775b` → only `M r1/c3/d3c_production.py` and
  `M r1/tests/test_d3c_production.py`.
- `git diff --name-status 3ab5a3be6..39099775b` → exactly `A r1/c3/d3c_production.py`,
  `M r1/c3/d3c_runner.py`, `A r1/tests/test_d3c_production.py`. No other path changed; no
  review docs are committed on the driver branch (the R7 review doc lives on the R7 review
  branch, not on this branch). `git merge-base 3ab5a3be6 39099775b` = `3ab5a3be6`.
- `r1/c3/d3c_runner.py` is unchanged from the previously reviewed R7 hash
  (`6ca8b0db…`); its 15-line production-stage change predates this round. No pinned file
  was edited in this delta.

## Focused test result

Command (exactly as specified):

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
-m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs
```

→ **27 passed in 67.64s (exit 0, 0 skipped, 0 failed)**. The full `r1/tests` suite was not
run by this review.

## Independent synthetic probes (no host/network/model/live data)

Run on the review worktree tip with the production test module's synthetic world, stub
leases/admission/audits/sidecar, and monkeypatched whitespace tokenizer.

### 1. Canonical campaign key (Writer finding 1)

- `canonical_campaign_key` maps both `d3c:A0:mlab_cifar10__s71001` and
  `A0:mlab_cifar10:71001` to `d3c:A0:mlab_cifar10__s71001`; rejects empty, whitespace-padded,
  tab/newline-padded, wrong-case `D3C:`, unknown-prefix, missing separator, bad seed, and
  trailing-junk spellings (`None` → STOP).
- `plan_recovery` with all six reconciliation fields true:
  - Completed canonical with affected legacy; completed legacy with affected canonical;
    both canonical; both legacy; mixed completed spelling → all **STOP**, `eligible=false`,
    reason `recovery cannot reopen a completed campaign`, `completed_campaigns` returned as
    the canonical key only.
  - Rerun list naming the completed campaign under either spelling, or alongside the
    affected unit → **STOP** `recovery cannot reopen a completed campaign`.
  - Rerun of a non-affected unit → **STOP** `recovery may rerun only the affected lost unit`
    with canonical `unexpected_campaigns`.
  - Valid non-completed legacy affected unit `A2:mlab_cifar10:71001` (with legacy rerun or
    with no rerun, while `A0` is completed) → `recover_affected_unit`, `eligible=true`,
    `affected_unit=d3c:A2:mlab_cifar10__s71001` (canonical).
  - Whitespace-only `affected_unit` → **STOP** `the affected lost unit is not identified`;
    other invalid/spaced spellings → **STOP** `... identifier is not canonical`.
  - Invalid completed identifier or invalid rerun identifier → **STOP** fail-closed.
- `production_loss_plan` inherits the same results: canonical/legacy completed + legacy/
  canonical affected or rerun all **STOP**; whitespace/invalid affected **STOP**; valid legacy
  affected returns canonical `affected_unit=d3c:A2:mlab_cifar10__s71001`.
- Handler exception path (`run_production` synthetic: A0 completes, A2 interrupted via
  `RunnerStop` with shared co-tenancy loss): `campaigns_done=["d3c:A0:mlab_cifar10__s71001"]`;
  `failed_unit.campaign_id="d3c:A2:mlab_cifar10__s71001"` (canonical, not the legacy handler
  spelling); `failed_unit.card_to_itself=false` with a fail-closed reason because the synthetic
  factory did not publish an A2 flag; `recovery_plan.action=STOP`; `analysis-inputs.json`
  equals `STOP["analysis_inputs"]`.

### 2. Sharing flag fail closed (Writer finding 2)

Reproduced the Writer table with the production synthetic world: base monitor/co-tenancy row
for A0 `mlab_cifar10` seed 71001 has `foreign_seen=true`, `card_to_itself=false`, all other
factory flags literal `true`, A2 admission refused after A0.

| Injected factory flag | Exported `card_to_itself` | Reason in analysis/STOP row | `failed_unit` | Any `card_to_itself=true` in STOP/file | file == STOP analysis |
|---|---|---|---|---|---|
| Boolean `false` (consistent shared) | `false` | absent (consistent) | `null` (STOP at A2 admission) | none | yes |
| Absent key | `false` | `campaign card_to_itself sharing flag is missing` | A0 canonical, `false` + reason | none | yes |
| Boolean `true` (conflicts shared row) | `false` | `campaign card_to_itself conflicts with run sharing records` | A0 canonical, `false` + reason | none | yes |
| String `"false"` (malformed type) | `false` | `campaign card_to_itself sharing flag is malformed` | A0 canonical, `false` + reason | none | yes |

Additional probes:

- **Missing `campaign_flags` attribute entirely** in the synthetic factory → STOP after A0;
  analysis row and `failed_unit` both `card_to_itself=false` with reason
  `campaign sharing flags are missing or malformed`; no `true` exported; `analysis-inputs.json`
  == STOP `analysis_inputs`.
- **Malformed co-tenancy row** (missing `card_to_itself`) → STOP after A0; analysis row and
  `failed_unit` both `card_to_itself=false` with reason
  `co-tenancy card_to_itself sharing flag is missing`; no `true` exported; file == STOP analysis.
- **Resolver matrix** (`resolve_campaign_card_to_itself`): missing/non-mapping flags, missing
  key, malformed/None entry, missing flag, non-bool flag (`"false"`, `0`), non-bool
  `foreign_seen`, entry `foreign_seen=true` with flag `true`, flag `true` + shared row,
  flag `false` + exclusive row, flag `true` + `shared_resource_loss=true`, malformed
  co-tenancy container (`dict`, `str`), non-mapping row, row missing flag, row non-bool
  flag/foreign_seen — all return `(False, <reason>)` or `(False, "conflicts…")`; never
  `(True, …)` for inconsistent/malformed inputs. Flag `true` + exclusive row or no rows
  returns `(True, None)`; flag `false` + shared row returns `(False, None)`; flag `false` +
  mixed shared/exclusive rows returns `(False, None)` (conservative, not exclusive).
- **`apply_production_resource_classification`**: missing/malformed `campaign_state`
  (`None`, `{}`, `{"card_to_itself":"false"}`, `{"card_to_itself":1}`,
  `{"card_to_itself":true,"foreign_seen":"no"}`) all raise `ProductionStop`; missing/None/
  string/int `monitor.foreign_seen` all raise `ProductionStop`; valid exclusive run persists
  `card_to_itself=true`, valid foreign/sticky-shared run persists `false`.

### 3. Normal consistent cases

- Flag `false` + shared row → conservative `card_to_itself=false`, no reason, counts
  `false=1, true=0`.
- Flag `true` + exclusive row → `card_to_itself=true`, no reason, counts `true=1`; file ==
  STOP analysis. Same with flag `true` + no co-tenancy row (consistent exclusive) → exported
  `true`, no reason. These are the intended exclusive exports; no bad-flag case reaches them.

## Disposition of Writer findings

### Writer finding 1 — canonical campaign-ID key everywhere: **FIXED**

- `canonical_campaign_key` (`d3c_production.py:1764-1784`) validates one regex plus
  `O.campaign_id` roster validation and normalises both canonical and legacy handler
  spellings to `d3c:<arm>:<node>__s<seed>`.
- `plan_recovery` (`:1805-1837`) canonicalises completed and rerun lists and the affected
  unit before comparing, STOPs on any unparseable identifier (fail-closed), and returns the
  canonical affected unit on success. `production_loss_plan` (`:1062-1082`) forwards through
  this path unchanged.
- `run_production` now writes canonical IDs into `done`, `current_unit["campaign_id"]`,
  analysis rows and the STOP `failed_unit` (`:2927-2929`, `:2974`, `:2984`, `:3117-3128`);
  the handler no longer constructs the legacy `arm:node:seed` spelling. Ledger/runner IDs were
  already canonical through `R.campaign_id`/`O.campaign_id`.
- Probes confirm refusal under either spelling on either side and in rerun lists, canonical
  output for valid legacy units, whitespace/invalid STOP, and canonical handler
  `failed_unit.campaign_id`.

### Writer finding 2 — sharing flags fail closed: **FIXED**

- `resolve_campaign_card_to_itself` (`:2102-2155`) treats missing/malformed flags, malformed
  or missing co-tenancy rows, campaign/row disagreements, and `shared_resource_loss`
  disagreement as `(False, reason)`; it never silently returns exclusive on malformed input.
- `run_production` calls the resolver on the completed campaign (`:2975-2993`): a conservative
  reason still records the campaign row with `card_to_itself=false` + `card_to_itself_reason`
  and admission reason, then raises `ProductionStop`; consistent shared stays `false` without
  reason. The exception handler re-resolves for `failed_unit` using the current campaign's
  co-tenancy slice (`:3111-3125`). `analysis-inputs.json` is written from the same
  `analysis_inputs` object as the STOP record (`:3140-3157`), and probes confirm exact
  equality in every case.
- `_validate_campaign_sharing_state` (`:2088-2099`) and
  `apply_production_resource_classification` (`:2171-2180`) now raise `ProductionStop` on
  missing/malformed `card_to_itself`/`foreign_seen` rather than defaulting to `True`.
- All four Writer-injected factory-flag cases now export `card_to_itself=false` with no
  `true` anywhere in the STOP record or analysis file; the absent/true/string cases carry a
  reason and STOP.

## Nonblocking minors (none blocking)

- **R8-N1 (carried R7-N1, cosmetic):** the test module docstring still says "recovery policy
  flag" (`test_d3c_production.py:6`), and the test name
  `test_production_pd9_runtime_binds_explicit_retry_and_recovery_policy` remains; no
  behavioural impact.
- **R8-N2 (carried r5 N1, partial cleanup):** `current_target` is still not reset after a
  campaign completes, so an exception between campaigns can record the previous completed
  campaign's `failed_target` and its co-tenancy slice alongside `failed_unit=null`. The new
  `current_co_before` slicing improves per-campaign attribution; the stale target remains
  fail-closed with no data loss.
- **R8-N3 (new, low/defense-in-depth):** `_validate_campaign_sharing_state` accepts a
  conflicting synthetic state `{"card_to_itself": true, "foreign_seen": true}` without
  stopping at classification time. The final export resolver still fails closed on that
  conflict (`card_to_itself=false` + reason), and the live factory initializes/updates flags
  consistently, so no exclusive row can be exported from it; rejecting the conflict earlier
  would be optional hardening. Also `resolve_campaign_card_to_itself` returns `(False, None)`
  for a `false` flag with mixed shared/exclusive rows — conservative, not exclusive, so no
  fail-open.
- **R7-N2 fixed:** whitespace-only `affected_unit` now STOPs (`the affected lost unit is not
  identified` / not canonical), confirmed by probe.

## Blocking summary

None. Both Writer findings are fixed at the target tip: canonical campaign keys are used and
validated across planner, handler and analysis/STOP outputs, and all four injected inconsistent
sharing-flag cases plus missing/malformed flags, co-tenancy rows and campaign sharing state
fail closed without ever exporting `card_to_itself=true`. The focused lane passes 27/27 with
0 skips, the three pinned SHA-256 values are recorded above, and only the two reviewed files
changed in this delta (full branch diff touches only the expected production driver, runner and
focused test files).

`ACCEPTED WITH MINORS`
