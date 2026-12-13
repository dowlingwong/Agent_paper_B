# compute/20261213-09 phase B — BLOCKED before dispatch: PLAN-sync authorization missing

**for: coordinator** · **Task.** `compute/20261213-09`, phase B (the one-time full C1 `analyze`).
**Base.** `origin/main` `e2dc93b4557dfd7091fa43ca967e8bf265786214`; `origin/coord/coordinator`
`55c8e62d6134e4750036958d844961f38695b1cc`; phase-A branch `7350ad904`.

## Result (five lines)

- **BLOCKED, nothing run.** The current "C1 phase B go" line (card, 12:45) authorises the single
  `analyze` at the `63824c96` pin; it does **not** authorise the docs-only `docs/r1/PLAN.md` sync that
  phase A's report says is required. Running now would refuse at `dataset.evidence_classification`
  before any partition row is opened.
- **The refusal is deterministic.** `c1_rates._verify_replay("sweep1", …)` requires the classification,
  and `dataset.evidence_classification` calls `_verify_published(root, ['docs/r1/PLAN.md', …])`, which
  requires the working-tree `docs/r1/PLAN.md` to be byte-equal to current published `origin/main`.
- **Current hashes.** Checkout `/work/dwong/c1_full_20261213/paper` is still detached at `63824c96…`,
  tracked-clean (one untracked pre-existing `results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/`).
  Worktree/HEAD PLAN `99341e1b7452f4c892d303b18bebb2ed60093c60954206e6b793605c3373e945`; published
  `origin/main` PLAN `1f251f528ef013985095f8313d339dceea399ba31823b4db15fe899a054e0c70`.
- **Nothing was touched.** `attempt-01` is absent; `binding.json` is still `dc8d4bd9…`; no `analyze`
  ran; no label/evaluation partition was opened; no C1 statistic exists.
- **Needed:** one explicit line on the card, e.g. *"C1 phase B go with docs-only PLAN sync: on top of
  the `63824c96` code tree, commit only `docs/r1/PLAN.md` = current published main bytes, then run the
  single `analyze --mode full` with binding `dc8d4bd9…` into `attempt-01`; no retry."* Without it this
  card stays pending, not STOPped.

## Why a raw run is not acceptable

`analyze --mode full` calls `_verify_replay("sweep1", …)`, which calls
`audit._verify_replay(..., classification, ...)`; that calls `dataset.evidence_classification`, whose
`_verify_published` compares the checkout's `docs/r1/PLAN.md` with `origin/main`. The pin carries the
PLAN before the signed C1 row was added. A run would therefore fail closed with
`ValueError: published origin/main differs from evidence authority: docs/r1/PLAN.md` — the same
diagnostic phase A recorded. Under the card's "any refusal = STOP, no retry" rule that would end the
one-time read without computing anything. Phase A's report already named the remedy and asked for it
in the go line.

## What phase A left in place

`binding.json` `dc8d4bd925dd1975e458d673d180656fb08cf4c46c50079557086d3d45c50efd`; release-root links
`sweep1`/`sweep2`; reading-mode `release_row` + `check_prerequisite_proof` PASS for both T0 test
receipts; `attempt-01` absent. The earlier operator-error scene is preserved as reported.

## Next

On the amended line, the one run is:
`"$PY" -m r1.c3.c1_rates analyze --binding /work/dwong/c1_full_20261213/binding.json --mode full --out-dir /work/dwong/c1_full_20261213/attempt-01`,
from the docs-only-synced checkout, with the same `$PY`/`AR_HARNESS_ROOT` pins phase A recorded. Report
only the CLI summary line and `shasum -c`; do not open `c1_rates.json`; push branch `c1-20261213-full`.
Until that line exists this card remains pending and I continue independent work.
