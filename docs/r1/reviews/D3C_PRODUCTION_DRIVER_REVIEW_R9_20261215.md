# Independent review round 9 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `origin/local-20261215-02-d3c-production-driver`
- **Target tip:** `1e7ea0d327cdccd4b3f71ec03997393aba5f33a1` (parent `39099775b`)
- **Original base:** `3ab5a3be680971647a19a05becb8754b35161139` (branch merge-base)
- **Reviewed delta:** `git diff 39099775b..1e7ea0d32` (commit `1e7ea0d32`, +204/−25
  across `r1/c3/d3c_production.py` and `r1/tests/test_d3c_production.py`)
- **Review branch/worktree:** `review-20261215-02-d3c-production-driver-r9` at
  `.scratch/review-20261215-02-d3c-production-driver-r9`
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** coordinator task card
  `origin/coord/coordinator:tasks/local/20261215-02-d3c-production-driver.md`; Writer
  handoff `origin/coord/writer:reports/20261215-01-r5-driver-r8.md` at
  `ed04dc256`; prior review
  `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R8_20261215.md` on
  `origin/review-20261215-02-d3c-production-driver-r8` (`110762ff5`); target parent
  `39099775b`; and the full branch diff `3ab5a3be6..1e7ea0d32`. **No production
  code was edited.**

## Files reviewed (SHA-256 at target tip)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `25a4eab1a772e188c366aaef56ff672f03c9bbc0e971f139703161109ffe3c24` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `fd051712cd8c0ef91be8500c7b07671b36ad2f40f3dfaf4b0aefb7539757265d` |

The runner hash is unchanged from the R8-reviewed value and matches the Writer
handoff's Runner binding (`6ca8b0db…`); its 15-line production-stage change
(`01dbac13…` at base → `6ca8b0db…`) predates this delta and is unchanged here.

## Branch/pinned-file scope

- `git diff --name-status 39099775b..1e7ea0d32` → only `M r1/c3/d3c_production.py`
  and `M r1/tests/test_d3c_production.py`.
- `git diff --name-status 3ab5a3be6..1e7ea0d32` → exactly `A r1/c3/d3c_production.py`,
  `M r1/c3/d3c_runner.py`, `A r1/tests/test_d3c_production.py`. No other path changed;
  no review docs or other pinned files were modified on the driver branch.
- `git merge-base 3ab5a3be6 1e7ea0d32` = `3ab5a3be6`. `git diff --check
  39099775b..1e7ea0d32` is clean. (`git diff --check 3ab5a3be6..1e7ea0d32` reports the
  pre-existing extra blank line at EOF in `d3c_production.py`, already present at
  `39099775b`; not introduced by this delta.)

## Focused test result

Command ran exactly as specified from the clean review worktree:

```
AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness \
PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src \
/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
-m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs
```

→ **28 passed in 74.25s (exit 0, 0 skipped, 0 failed)**. The full `r1/tests` suite was
not run by this review. The new test
`test_production_sharing_export_reconciles_monitor_ids_and_cumulative_flag` and the
existing 144-campaign test
(`test_production_driver_full_synthetic_144_campaign_loop_and_recovery_plan`) are both
in this 28-test lane.

## Independent synthetic probes (no host/network/model)

Run on the review worktree tip with the production test module's `_world` /
`_full_launch`, stub lease/audit/sidecar, refusal before A2, and monkeypatched
whitespace tokenizer. Probe script and raw log are under
`.scratch/r9-review-inputs/` (`probe_r9.py`, `probe_r9.log`); all assertions passed.

### 1. Writer's four monitor-evidence cases (full `run_production`)

Factory flag for `("A0","mlab_cifar10",71001)` was
`{"card_to_itself": true, "foreign_seen": false, "runs_seen": 1}`.

| Monitor evidence | Exported A0 `card_to_itself` | Reason recorded | `failed_unit` / `failed_target` | `partial_co_tenancy` | `analysis-inputs.json == STOP analysis_inputs` |
|---|---|---|---|---|---|
| Consistent row (`run_id="base"`, both flags `true`, `foreign_seen=false`) | `true` | none | `null` / `null` | `[]` | yes (counts `true=1`, `false=0`) |
| No row despite one run | `false` | `campaign runs_seen conflicts with co-tenancy run records` | A0 canonical, `false` + reason / A0 target | `[]` | yes (counts `true=0`, `false=1`) |
| Row `campaign_card_to_itself=false` against row `card_to_itself=true` | `false` | `co-tenancy sharing flags disagree` | A0 canonical, `false` + reason / A0 target | row retained | yes (counts `true=0`, `false=1`) |
| Row `campaign_card_to_itself="false"` | `false` | `co-tenancy campaign_card_to_itself sharing flag is malformed` | A0 canonical, `false` + reason / A0 target | row retained | yes (counts `true=0`, `false=1`) |

In the three inconsistent cases no exported flag (`analysis_inputs` campaign rows,
`admissions[*].campaign_card_to_itself`, `failed_unit.card_to_itself`, or counts) is
`true`. The raw monitor observation retained in `partial_co_tenancy` keeps its input
`card_to_itself: true` for the contradictory/malformed cases; the exported campaign
flag is `false` with its reason. In the consistent case the STOP after A0 carries
`failed_unit: null`, `failed_target: null` and `partial_co_tenancy: []` (R8-N2 fixed).

Additional full-run probes, all STOP with A0 canonical `false` + reason and no
exported `true`:

- Missing `runs_seen` → `campaign runs_seen sharing count is missing`.
- Malformed `runs_seen="1"` → `campaign runs_seen sharing count is malformed`.
- Duplicate `run_id="base"` rows → `co-tenancy monitor run id is duplicated`.
- Empty `run_id=""` → `co-tenancy monitor run id is missing or malformed`.
- Missing row `campaign_card_to_itself` →
  `co-tenancy campaign_card_to_itself sharing flag is missing`.
- Conflicting campaign `foreign_seen=true` with `card_to_itself=true` →
  `campaign card_to_itself conflicts with foreign_seen`.
- Row `card_to_itself=true` with row `foreign_seen=true` →
  `co-tenancy card_to_itself conflicts with foreign_seen`.
- Campaign `foreign_seen=false` against a `foreign_seen=true` shared row →
  `campaign foreign_seen conflicts with run sharing records`.

Resolver-level edge matrix (22 cases): missing/malformed `runs_seen` (`"1"`, `True`,
`-1`, `1.0`, `None`, `False`, `[]`), duplicate ids, empty/whitespace/`None`/int run id,
missing/malformed `campaign_card_to_itself` (`"false"`, `1`, `None`), entry/row
`card_to_itself`/`foreign_seen` conflicts, and `foreign_seen` mismatches all return
`(False, <reason>)`; never `(True, …)`.

### 2. Planner literal-true proofs and handler canonical id

- Direct `plan_recovery` and `production_loss_plan`: each of the six reconciliation
  fields (`confirmed_terminal_state`, `charges_reconciled`, `leases_reconciled`,
  `inputs_unchanged`, `fresh_path`, `same_hardware_class`) set to string `"false"` or
  integer `1` → **12/12 STOP** at both entry points (`eligible=false`, reason
  `… not reconciled`). Literal `True` for all six → `recover_affected_unit`.
- Completed campaign under both canonical (`d3c:A0:mlab_cifar10__s71001`) and legacy
  (`A0:mlab_cifar10:71001`) spellings, with affected unit under either spelling and in
  `rerun_campaigns`: all **STOP** with `recovery cannot reopen a completed campaign`.
  Completed A0 with a distinct affected A2 under either spelling remains accepted and
  returns canonical `d3c:A2:mlab_cifar10__s71001`.
- Handler exception path (`run_production`, A0 completes, A2 raises `RunnerStop` with a
  missing A2 factory flag): STOP `failed_unit.campaign_id =
  d3c:A2:mlab_cifar10__s71001` (canonical), `failed_unit.card_to_itself=false` with
  `campaign card_to_itself sharing flag is missing`, `loss_type=lost_verification_run`,
  `recovery_plan.action=STOP`, and `analysis-inputs.json == STOP.analysis_inputs`.

### 3. Live-consistent sharing logic and normal path

`resolve_campaign_card_to_itself` returns `(False, None)` for a false campaign flag
with a shared row (`card_to_itself=false`, `foreign_seen=true`), and `(True, None)` for
a true flag with an exclusive row (`card_to_itself=true`, `foreign_seen=false`). Also
verified: a shared campaign with an early exclusive row followed by a shared row →
`(False, None)`; multiple exclusive runs → `(True, None)`; zero-run consistent true and
false entries retain their respective flags when `runs_seen=0`. The focused lane's
144-campaign synthetic path passed with its expected `false=1, true=143` analysis
counts.

## Disposition of Writer handoff findings

### 1. Three missing/inconsistent monitor-evidence cases: **FIXED**

`resolve_campaign_card_to_itself` (`d3c_production.py:2103-2201`) now validates both
sharing flags on every monitor row, requires each row's unique non-empty `run_id`,
rejects malformed/missing `foreign_seen`, reconciles row count against cumulative
`runs_seen` when exclusive use is exported, and fails closed on conflicts.
`run_production` (`:3021-3039`) records conservative `false` + reason and STOPs; the
synthetic export probes confirm the Writer table: only the consistent case exports
`true`/no reason, and the other three export `false` + reason with
`analysis-inputs.json` equal to the STOP analysis inputs.

### 2. Planner string `"false"` proof: **FIXED**

`production_loss_plan` (`:1070-1082`) now maps each recovery-context field with
`is True`, and `plan_recovery` (`:1801-1805`) requires every six-field proof to be
literally `True`. All six fields × `"false"`/`1` STOP at both entry points; literal
`True` is accepted; legacy/canonical completed-campaign spellings still STOP; handler
STOP `failed_unit.campaign_id` is canonical.

### 3. Clear previous target/monitor slice (R8-N2): **FIXED**

After a campaign's sharing flag resolves without a reason, `run_production`
(`:3040-3043`) resets `current_unit`, `current_target`, `current_co_tenancy` and
`current_co_before`. The refusal-before-A2 probe after a consistent A0 now records
`failed_unit=null`, `failed_target=null`, `partial_co_tenancy=[]`, while a
sharing-reason STOP deliberately retains the failed A0 unit/target/slice.

## Nonblocking minors (none blocking)

- **R9-M1 (carried R8-N1, cosmetic):** the test module docstring still says "recovery
  policy flag" (`test_d3c_production.py:6`) and the test name
  `test_production_pd9_runtime_binds_explicit_retry_and_recovery_policy` remains.
  No behavioural impact.
- **R9-M2 (carried R8-N3, optional hardening):** `_validate_campaign_sharing_state`
  still accepts a synthetic state `{"card_to_itself": true, "foreign_seen": true}`
  without stopping at classification time. The final export resolver rejects that
  conflict as `false` + reason, and the live producer writes consistent state, so no
  exclusive row can be exported from it.
- **R9-M3 (new, conservative/hardening):** for a campaign flag of `false`, the resolver
  rejects rows beyond `runs_seen` but still returns `(False, None)` when rows are
  fewer than `runs_seen`, when `runs_seen` is absent, or when entry
  `foreign_seen=true` has zero rows. This is conservative — it never exports
  `card_to_itself=true` — so it is nonblocking; exact-count reconciliation/reasoning
  for shared campaigns would be optional hardening.
- **R9-M4 (hygiene, pre-existing):** `git diff --check` on the delta is clean; the
  full branch diff retains pre-existing extra blank lines at EOF in
  `d3c_production.py`, present at `39099775b` and untouched by this delta.

## Blocking summary

None. All three Writer handoff follow-ups are fixed at the target tip: monitor
evidence is reconciled and fails closed with a reason except for the consistent
exclusive case, the planner requires literal `True` reconciliation proofs, and the
previous campaign's target/monitor slice is cleared between campaigns. The focused
lane passes 28/28 with 0 skips; the full branch diff touches only the expected
production driver, unchanged runner and focused test file; no pinned file changed.

`ACCEPTED WITH MINORS`
