# Independent review round 6 — D.3c production driver (`local/20261215-02`)

- **Target branch:** `local/20261215-02-d3c-production-driver`
- **Target tip:** `5120cb499793c6a1d6b3659e388c587dc27a958a`
- **Base:** `3ab5a3be680971647a19a05becb8754b35161139` (`origin/main`)
- **Review branch:** `review-20261215-02-d3c-production-driver-r6`
- **Review date:** 2026-12-15
- **Verdict:** **ACCEPTED WITH MINORS**
- **Reviewed inputs:** updated coordinator card `tasks/local/20261215-02-d3c-production-driver.md`
  on `origin/coord/coordinator` (`1671894b1377aca2b5e38803aebfaf1230f5baf9`, including
  `5c3e2d91f` and `1671894b1`); PLAN §10 row `R1-D3C-PRODUCTION-AUTHOR-RULINGS` on
  `origin/main` (`25c9355c9397dbaee27ee41f5073632fd9524faf`); round-5 review
  `docs/r1/reviews/D3C_PRODUCTION_DRIVER_REVIEW_R5_20261215.md` on
  `origin/review-20261215-02-d3c-production-driver-r5` (`1e7463464`, ACCEPTED WITH MINORS);
  follow-up commit `5120cb499` (`git diff ee61745c3..5120cb499`, touching only
  `r1/c3/d3c_production.py` and `r1/tests/test_d3c_production.py`, +154/−83); the three
  pinned files on this tip. **No production code was edited.**

## Files reviewed (SHA-256)

| File | SHA-256 |
|---|---|
| `r1/c3/d3c_production.py` | `8873b3d1741b6e7523732668dda62cb6eb55297e675d5801ce7606aa161d7ba3` |
| `r1/c3/d3c_runner.py` | `6ca8b0db2b70256d7dda8c25c0b30e5b333c30313ed8180862ce39622532110d` |
| `r1/tests/test_d3c_production.py` | `1194d8b0d4b21643a676e3dec8a0e6ec6580cb8aee7f8e47c4baccdb3bc25536` |

All three SHA-256 values match the round-6 review pins. `r1/c3/d3c_runner.py` is unchanged
from rounds 1–5.

## Test evidence

- Focused lane (24 tests, 0 skips):
  `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness PYTHONPATH=/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-route1-harness/src /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python -m pytest -q -p no:cacheprovider r1/tests/test_d3c_production.py -rs`
  → **24 passed in 62.60s**, exit 0, 0 skipped.
- Full `r1/tests` was **not** run by this review (Local runs the matched base/tip suites in
  background).
- **Independent probe 1 — recovery planner and runtime validation matrix:** real
  `PX.plan_recovery`, `PX.production_loss_plan`, `PX.validate_recovery_policy`:
  - `inspect.signature(PX.plan_recovery)` has no `policy`, `affected_work_only` or
    `automatic_retry` parameter; `"recovery_policy" in PX.REQUIRED_RUNTIME` is `False`.
  - All five allowlisted loss types with reconciled context return `action=recover_affected_unit`,
    `eligible=True`, `recovery_unit=affected_lost_unit_only`, `rerun_completed_campaigns=False`,
    `completed_campaigns_immutable=True`, `automatic=False`, and no `affected_work_only` /
    `automatic_retry` keys.
  - Explicit rerun of a completed campaign → STOP `recovery cannot reopen a completed campaign`;
    rerun of a non-affected campaign → STOP `recovery may rerun only the affected lost unit`.
  - `prior_losses_same_unit=1` → STOP; all ineligible/unknown loss types
    (`operator_error`, `refusal`, `ambiguous_acknowledgement`, `unknown_job_state`,
    `conflicting_receipt`, `nonfinite_or_failed_audit`, `signed_stop`, `unreconciled_charge`,
    `scientific_failure`, `invalid_proposal`, unknown string) → STOP `eligible=False`; each of the
    six unreconciled context flags false → STOP `eligible=False`.
  - `production_loss_plan` and `validate_recovery_policy` with `recovery_policy` present raise
    `ProductionStop("recovery_policy options are retired; affected-unit recovery is the only behaviour")`;
    `validate_production_runtime_files` does the same at `d3c_production.py:1261-1262`.
  - `production_loss_plan(..., recovery_context={}, completed_campaigns=done, affected_unit=...)`
    returns `action=STOP, eligible=False` (absent reconciliation context), as recorded in the
    driver STOP payload.
- **Independent probe 2 — driver STOP path, analysis inputs and seal:** real
  `PX.run_production` with the committed first-campaign synthetic harness (`_world`/`_full_launch`
  helpers reused in a temp directory outside the checkout):
  - 0 prior completions: STOP `failed_unit.card_to_itself=False`, `analysis_inputs.campaigns=[]`,
    `counts={"total":0,"card_to_itself_false":0,"card_to_itself_true":0}`,
    `recovery_plan.action=STOP/eligible=False`; sealed `analysis-inputs.json` equals
    `STOP.json["analysis_inputs"]` (SHA-256
    `0e5091b871764e8ffc7955e03c866359e6ca35af5b559d5cd01ddcfd57876683`), is listed in
    `SHA256SUMS`, and `d3c_tree.verify_seal` passes.
  - 1 prior completion (`A0` shared, `A2` interrupted): STOP records the completed `A0` row
    `{"campaign_id":"d3c:A0:mlab_cifar10__s71001","arm":"A0","node":"mlab_cifar10","instance_seed":71001,"card_to_itself":false}`
    with `counts={"total":1,"card_to_itself_false":1,"card_to_itself_true":0}`,
    `failed_unit.arm=A2` with `card_to_itself=False`, no `A0/.../STOP.json`;
    sealed `analysis-inputs.json` equals the STOP reservation (SHA-256
    `211c7164c388bcd9d98262a37ab18e6d8ac9e9895b9ff226500ef9c2fc94d3e7`), is listed in
    `SHA256SUMS`, and `d3c_tree.verify_seal` passes.
  - The runtime fixture contains no `recovery_policy` key and passes validation.

## Disposition of PLAN `R1-D3C-PRODUCTION-AUTHOR-RULINGS` (coordinator follow-up) — IMPLEMENTED

### 1. `recovery_policy` options removed; affected-unit-only recovery fixed

- `recovery_policy` is absent from `REQUIRED_RUNTIME` (`d3c_production.py:1098-1103`); the
  missing-key validation is a subset check, so a runtime that omits it validates, while a runtime
  that still carries it STOPs at `validate_production_runtime_files` (`:1261-1262`) and
  `validate_recovery_policy` (`:1759-1762`). `production_loss_plan` also calls
  `validate_recovery_policy` (`:1071`), so a retired policy cannot be supplied through that path.
- `plan_recovery` (`:1765-1805`) takes no policy/flags, reads no `affected_work_only` or
  `automatic_retry`, and always returns the affected-lost-unit-only plan
  (`recovery_unit="affected_lost_unit_only"`, `rerun_completed_campaigns=False`,
  `completed_campaigns_immutable=True`, `fresh_path=True`, `automatic=False`) for an allowlisted,
  reconciled first loss. Completed campaigns are immutable inputs: a plan naming a completed
  campaign in `rerun_campaigns` STOPs, and a per-campaign explicit rerun set containing anything
  other than the affected unit STOPs (`:1783-1794`).
- Prior/second-loss (`prior_losses_same_unit >= 1`), ineligible/unallowlisted loss types, and any
  unreconciled terminal-state/charge/lease/input/fresh-path/hardware-class flag all return
  `action=STOP, eligible=False` (`:1776-1795`); the committed
  `test_production_pd9_recovery_affected_unit_only_and_completed_immutable` (`test_d3c_production.py:844`)
  covers each of these, and probe 1 extends the matrix.
- `run_production`'s exception path calls `production_loss_plan(..., recovery_context={},
  completed_campaigns=done, affected_unit=...)` (`:2987-2991`), so the recorded recovery plan is
  STOP/ineligible because reconciliation context is absent; probe 2 and the committed
  first-campaign test confirm it in the sealed `STOP.json`.
- Retired-policy validation is covered by `test_production_pd9_runtime_binds_explicit_retry_and_recovery_policy`
  (`test_d3c_production.py:1015`), which now expects the retirement error.

### 2. `card_to_itself` carried per campaign into sealed analysis inputs

- The success path appends one row per completed campaign
  (`{"campaign_id", "arm", "node", "instance_seed", "card_to_itself"}`, `:2857-2868`) using the
  same `campaign_flag` stored in the admission (`:2854-2867`); the summary's
  `analysis_inputs` has schema `r1_d3c_production_analysis_inputs/v1`, the ordered 144-row
  `campaigns` list (keyed by `campaign_id`, matching `campaign_ids`) and counts
  `total`/`card_to_itself_false`/`card_to_itself_true` (`:2918-2929`, `:2944`).
- `analysis-inputs.json` is written once under the attempt root before `T.seal(out)`
  (`:2964-2966`), so it is covered by `SHA256SUMS`; the exception/STOP path writes the same
  completed-campaign analysis rows (`:3004-3014`) to `analysis-inputs.json` before sealing when
  absent (`:3020-3022`) and includes them in the STOP payload. The `failed_unit` row also carries
  its campaign `card_to_itself` flag (`:2983-2987`), defaulting to false on a shared-card loss.
- The committed full synthetic test (`test_d3c_production.py:1329`) sets one false campaign
  (`A0`/`mlab_cifar10`/71001), verifies 144 rows in `campaign_id` order, the single false row,
  counts `{total:144, card_to_itself_false:1, card_to_itself_true:143}`, and that
  `analysis-inputs.json` equals `summary["analysis_inputs"]`. The first-campaign test
  (`test_d3c_production.py:1459`) verifies the first STOP has empty analysis rows and
  `failed_unit.card_to_itself=False`, while the one-prior-completion STOP carries the completed
  `A0` row with `card_to_itself=False`, its counts, and the sealed `analysis-inputs.json`.
  Probe 2 additionally verified file/STOP equality and `SHA256SUMS` seal coverage.
- No regression observed: the focused file passes 24/24 with 0 skips, and the diff since
  `ee61745c3` touches only `d3c_production.py` and `test_d3c_production.py`.

## Remaining findings (none blocking)

### R6-N1 — MINOR (new, defence-in-depth): planner guard relies on `rerun_campaigns` to know what is rerun

- `plan_recovery` computes `requested = set(rerun_campaigns or ())` (`:1784`), so when
  `rerun_campaigns` is omitted:
  - `affected_unit="c1"` that is itself in `completed_campaigns=("c1",)` returns
    `action=recover_affected_unit, eligible=True` (probe confirmed), even though the plan's
    affected unit is a completed campaign;
  - a non-empty `rerun_campaigns` with `affected_unit=None` skips the non-affected-campaign check
    (`:1789`) and returns `recover_affected_unit, eligible=True`.
- In `run_production` the recorded plan always has `recovery_context={}` and therefore STOPs at
  the unreconciled check before reaching these lines, and the driver never executes a recovery
  plan; completed campaigns also cannot be the affected unit in the normal success path. So no
  driver path reopens completed work; this is an API/defence-in-depth gap only.
- Suggested cleanup: derive the effective requested set from `rerun_campaigns` or `{affected_unit}`
  and STOP if `affected_unit` is in `completed_campaigns`.

### R6-N2 — MINOR (cosmetic): stale recovery-policy remnants

- `RECOVERY_MODES = ("r2_card_share_unit", "affected_work_only")` at `d3c_production.py:154` is now
  dead and still names the retired modes.
- Test module docstring and the full-synthetic comment still say "recovery policy flag"
  (`test_d3c_production.py:5`, `:1412`), and the test name
  `test_production_pd9_runtime_binds_explicit_retry_and_recovery_policy` is retained although it
  now asserts retirement.

### Carried round-5 minors (unchanged)

- **r5 N1:** `current_target` is still not reset after a campaign completes, and the exception
  path still replaces `current_co_tenancy` with all `factory.co_tenancy_records` rather than the
  current slice (`d3c_production.py:2993-2994`); a between-campaign exception can therefore report
  the completed prior campaign's target/co-tenancy alongside `failed_unit=null`. Fail-closed, no
  data loss.
- **r5 N2 (evidence lane, partially addressed):** the committed first-campaign test now asserts
  `failed_unit.card_to_itself` and analysis-inputs rows/counts/file existence, but still does not
  inspect the interrupted run snapshot for run/attempt agreement, still exercises only the
  timeout path with a hand-written co-tenancy row (no real classification/OOM), and still omits
  the `failed_target` assertion in the 1-prior-completion case. Independent probes cover the
  runtime/classification/seal side.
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

None. The coordinator follow-up is implemented and verified: `recovery_policy` is retired and
refused if present, recovery is fixed to the affected lost unit only with completed campaigns
immutable, and all studied STOP/ineligible cases are covered. Per-campaign `card_to_itself`
reaches the summary and sealed `analysis-inputs.json` (schema
`r1_d3c_production_analysis_inputs/v1`, 144 rows, counts) and the STOP/partial reservations and
`failed_unit`, as confirmed by the committed tests and independent probes. The focused lane passes
24/24 with 0 skips, and all pinned SHA-256 values match. Remaining items are a defence-in-depth
edge in the planner API, dead/stale policy remnants, and previously open minors.

`ACCEPTED WITH MINORS`
