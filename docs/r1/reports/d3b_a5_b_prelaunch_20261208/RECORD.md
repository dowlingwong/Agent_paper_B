# Compute 20261208-01 — A5 predict-only reissue -b: pre-launch test PASS + driver prepared (not launched)

**Task ID.** `compute/20261208-01` (D.3b/A5 first priority), card section
**"Pre-launch test for reissue -b (8 Dec 13:40) — run now (no GPU job, test only)"** on
`origin/coord/coordinator` `dab8a7933121bd43f1cf5fd39f006edf9e642524`.

**Base.** `origin/main` `483a6f42594af3d638118c2db1be226c933b2cd0`.
**Fix under test.** `eba246c2a8788a862f0577f4c9b5ad0622fac1a3`
(`local-20261208-04-a5-predict-fix`; author-bound code commit for run `-b`).
**Host.** `ucrtasl` / `zli538` (Ada), CPU only.

## Result (five lines)

- **PASS — 24 passed, 0 skipped, rc 0** for `r1/tests/test_trackp_p4_predict_only.py` in a
  **clean git checkout of exactly `eba246c2…`** with the Ada Track P venv
  (`/data1/zli538/paperb_p4_20261127/venv/bin/python`, Python 3.12.10,
  `torch 2.6.0+cu124`, `pytest 9.0.3`). Stdout sha256 `47543cd0…`; stderr empty
  (`e3b0c442…`).
- **The 24/0 matters:** the production CLI tests
  (`test_production_cli_writes_predictions_and_completion`, `test_qwen_uses_one_forward_for_primary_and_native_logits`)
  use `pytest.importorskip("torch")`; without torch they skip. Torch is present in this
  venv, so they **ran** and passed.
- **`-b` driver prepared, not launched.** `run_a5_predict_20261208b.sh`
  (sha256 `a22133b7…`) pins `COMMIT=eba246c2…`, `RUN_ID=trackp-p4-p2-a5-predict-20261208-b`,
  a **new** code checkout (`…/paperb_d3b_a5_b_prelaunch_20261208/code-eba246c2`) and a new
  run root (`predict-20261208b` / private `trackp-p4-p2-a5-predict-20261208-b`). The `-b`
  note path (`docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md`) and the
  `R1-P4-PHASE2-A5-PREDICT-ONLY-B` row are bound in `p4_predict_only.py` at that commit
  (the driver's authority comment names the note); the driver preflights the exact commit.
  `bash -n` passes. It was **not** executed.
- **No GPU job, no CUDA allocation, no campaign, no prediction file.** The test is CPU
  only; no card was leased or used. The prepared driver's `authorize` gate would refuse
  until the coordinator publishes the author's re-signed `-b` note and row.
- **Setup artifact disclosed.** A first attempt from a `git archive` export (no `.git`)
  failed 2 tests whose `git show` calls need the repository
  (`a951e25c…:r1/c3/arms.py` and `5766d5a0…:docs/r1/PLAN.md`); the same commit in a
  real git worktree passes 24/0. The archive-attempt output is preserved as a superseded
  setup artifact, not a code result.

## Test evidence

| Item | Value |
|---|---|
| checkout | `/data1/zli538/paperb_d3b_a5_b_prelaunch_20261208/code-eba246c2` |
| HEAD | `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` |
| working tree | clean (`git status --porcelain` = 0 paths) |
| test | `python -B -m pytest -q r1/tests/test_trackp_p4_predict_only.py` |
| result | **24 passed, 0 skipped**; rc 0 |
| stdout sha256 | `47543cd080f82b7f06ad4c20affc27ed2cc43f1a42918e6043b2fcd4f77b6fe7` |
| stderr sha256 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (empty) |
| interpreter | `/data1/zli538/paperb_p4_20261127/venv/bin/python` |
| interpreter sha256 | `8a652c48c5e74e4d635e9d8d37bb075dab25c336c6b14223b7eb2e3be52171e9` |
| Python / torch / pytest | 3.12.10 / 2.6.0+cu124 / 9.0.3 |
| `AR_HARNESS_ROOT` | `/data1/zli538/paperb_p4_20261127/harness` |

The clean worktree was created from the fetched
`github/local-20261208-04-a5-predict-fix` branch; the archive attempt at the same commit
is in `captures/archive-checkout-attempt.out` (`5f57c67c…`, 2 failed / 22 passed) and is
explicitly **not** the result: the two failures are `git show` calls on a checkout without
`.git`, not the fix.

## Prepared `-b` driver

| Item | Value |
|---|---|
| driver | `captures/run_a5_predict_20261208b.sh` |
| driver sha256 | `a22133b7c6da1b89d718b409a9e375781905876d3b1f1c31e754042a4faac4e6` |
| syntax | `bash -n` rc 0 |
| COMMIT | `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` |
| RUN_ID | `trackp-p4-p2-a5-predict-20261208-b` |
| code checkout | `/data1/zli538/paperb_d3b_a5_b_prelaunch_20261208/code-eba246c2` |
| driver run root | `/data1/zli538/paperb_d3b_dev_replay_20261208/predict-20261208b` |
| private run root | `/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-predict-20261208-b` |
| note | `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md` |
| PLAN row | `R1-P4-PHASE2-A5-PREDICT-ONLY-B` |
| state | `NOT_LAUNCHED` (marker sha256 `cfcfd03f…`) |

The note path and PLAN row are values bound in `p4_predict_only.py` at `COMMIT`; the
driver's authority comment names the note and its preflight pins the exact commit.

The driver keeps the reviewed 13-arm lanes, one Ada card per process on cards 0–3, the
`CUDA_VISIBLE_DEVICES` + PID-on-leased-card checks, the single infrastructure retry rule
and the private-prediction handling from run `-a`. It differs only in the authority
(`-b` row/note), `code_commit`, `RUN_ID` and new code/run roots; `INPUTS.json` is
unchanged (`1447c879…`).

## What this does not establish

- It does **not** launch `-b`, produce predictions, or claim any A5 evidence. The `-b`
  note is unsigned; `authorize` is expected to refuse.
- It does **not** merge or modify the fix. The coordinator merges `eba246c2…` after its
  own suite; this record is documentation only.
- It does **not** touch the D.3b environment receipt, the same-job smoke, the arms freeze
  or any signed file.

## What happens next

1. **Coordinator:** finish the fix merge and publish the author's re-signed `-b` note and
   PLAN row. Then the prepared driver can be launched (after a fresh journal/lease check
   and a new run root).
2. **Compute (next round):** on publication, reconcile the journal (no `-b` event yet),
   verify `authorize` at `eba246c2…` on Ada, then run the 13 arms with fresh `attempt-01`
   directories. Do not reuse run `-a` directories.
3. The D.3b environment receipt successor is a separate deliverable on
   `compute-20261208-d3b-env-receipt`; the same-job smoke still waits for the arms-frozen
   record.

## Decided alone

Used a real git worktree (not an archive) after the archive attempt exposed the `git show`
dependency; kept torch present so the five torch-gated cases (four production-CLI
parametrizations plus the Qwen one-forward test) ran rather than skipping; prepared the
driver by exact-string substitution from the run-`-a` driver rather than retyping it; left
the driver unexecuted and marked `NOT_LAUNCHED`; recorded the superseded archive attempt
instead of hiding it.
