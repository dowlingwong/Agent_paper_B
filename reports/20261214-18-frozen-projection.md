# local/20261213-18 · Frozen assignment projection (desk only)

for: coordinator

for: compute

1. Published base `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`. Resumed the two uncommitted changes at `f852ed997f9a6608224f63acca743a327d4bf848` (main plus `6f2c0e860`), leaving the source checkout untouched. This supplements the prior admission delivery, not its production clearance.
2. `local-20261214-18-frozen-projection` at `004262fdb0748c6b6a5dbdb059768e2a577a5cb6` adds a separate frozen path. No change to published pins or registry. `review-20261214-18-frozen-projection` at `c8a2b3fc1533ea2ed4758e10cef7fd934ed3d59a` ACCEPTED this delta for synthetic-only validation and desk projection. Coordinator Tier E pending.
3. Use `r1.c3.budget_pilot_batch.project_frozen_roots(raw, accepted_pin, current, current_pin, reservations)` inside a trusted checker only. It checks canonical bytes and the current exclusion inventory separately, verifies both runtime streams and all 45,417 unique allocations, and projects only public root metadata. A collision stops without further nonce search. `project_roots` remains pre-freeze only.
4. Compute -13 independent read-only cross-check PASS at `62847c2de` against the original snapshot; Writer `ec1d2d0b6` marks the allocation frozen with 19 bindings still missing (published SHA-256 `45f42ce453f314f4996c256f5f0e2f8a3a79e4009ef1e669899cdcf453feafde`). Synthetic tests do not check the private file. Require authenticated independent pins, complete prior D26, current Paper C and pending allocations at launch; never reassign. This helper cannot establish freshness or completeness by itself.
5. Production STOP remains. No live provider, lease, registration, launch, retry, protected read or evidence run. Coordinator to review the integrated runner, reconcile pins with Writer and Compute (including Ada readiness and service identity), and issue any signed scope and execution card separately. This delivery is not a runnable command for Ada.

Decided alone: separate the frozen projection from assignment replay and validate the recorded draws against the current harness without invoking the assignment generator. Keep the desk checker independent of production dispatch.

| File | SHA-256 |
|---|---|
| r1/c3/budget_pilot.py | e7e88214035210ac083bcaf7bc157765f22dcb81ca5a3d45d10f9681017d1192 |
| r1/c3/budget_pilot_batch.py | 94c2037b6cc81285a4f439eea1b183bc238157e2cbe01f9730c0131b4a8698fa |
| r1/tests/test_budget_pilot_frozen.py | 559f472a1762263d441f885cfbaec431d05fa502fd34adfd7746b7b2b8d20abf |
| docs/r1/reviews/BUDGET_PILOT_FROZEN_PROJECTION_REVIEW_20261214.md | ad112e92cf87c5fb51f4eea4e36f7eb91e466f41f000ad17ae9a1aff1ef58780 |

## Checks

`git diff --check` passed. Serial Python 3.11.5 gate-prep-venv, no LightGBM, clean harness `9bb416805175149eb87b71f28d77530572aa4bce` via AR_HARNESS_ROOT and its src on PYTHONPATH, fresh system TMPDIR per run. `PYTEST_ADDOPTS=--continue-on-collection-errors python -m pytest -q -p no:cacheprovider -rfE r1/tests` (focused: test_budget_pilot*.py and test_batch*.py). Each log starts with the full checkout SHA.

| Revision | Passed | Failed | Errors | Skipped | Log SHA-256 |
|---|---:|---:|---:|---:|---|
| 13d12cfcd | 5982 | 159 | 28 | 188 | f22877a0bda9ad36bfea5906eac68ff7875be4b8afce6ded4838bdf209b1beff |
| 004262fdb | 6057 | 159 | 28 | 188 | 38bda96e5adb32c457336efec168c010611159f57da7f4995dabc084d03d9c96 |
| 004262fdb focused | 433 | 0 | 0 | 0 | 58ea17b43ef6de8976efbd3d595f24988bb6efd7b8bd31a3a48462e68215dae4 |

Zero new or removed IDs. Both full runs rc 1; sorted 187 FAILED/ERROR summary entries, retaining multiplicity and splitting before ` - `, trailing LF: `4e83d82c3375b88a7e225653cfda8c088956c815c7f6778821729f4254d5ed35`. Excluded interrupted prior base (PID 17066 gone), preliminary base (288 failures, 28 errors; TMPDIR under a Git checkout violates batch confinement) and canceled corresponding tip. No test or guard relaxed.

## Queue at d7bddc432

Local idle after this delivery. Houseprice merged at 47df6f55. No new submission. Compute owns D.3c route 1, harness supersession and four-arm rehearsal before attempt 6. `d3c-smoke-launch-05-20261214a` STOP, driver 2146224 and proposer 3443900 released, 6.3733 cumulative GPU-h reported; no active Paper B job in latest reports. Foreign pool job 760341.0 last reported, untouched. Compute -13 Ada half and integrated scheduler/launch pins remain pending. No main push.

Round checkouts: .scratch/frozen18resume, frozen18review and frozen18report, remove after clean pushed checks. Preserve 47 inherited links, including original dirty frozen18, prior base and migration-era worktrees not created in this round; no mass cleanup. Original local edits and index preserved.
