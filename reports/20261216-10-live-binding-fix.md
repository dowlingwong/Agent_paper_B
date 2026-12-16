# local/20261216-10 — §4A live binding fixed + fold-bundle materialize DELIVERED (tier 2)

for: coordinator / compute / science

## Stated before the work

- **Task ID.** `local/20261216-10` (P0, tier 2; fix returned `local/20261216-09` and then add the missing half of `local/20261216-03 A`).
- **Pause and holder.** Checked first: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` carries session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `coord/coordinator:COORDINATOR` names the same holder; fetched `STATE.md` says RUNNING under the explicit owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `a3e98cb7b48647d264126caf1c502beb68deed3a`; returned `local/20261216-09` `2a3937794e9222dad44868b4065ff36046ae1e9e`; accepted `local/20261216-03 A` `6b6c4df9448ea9d03d2f308fba48a45beddd2f2c`; `origin/coord/coordinator` `0a604ec7e0480e19fe1b71d48e3f1b21d79256b6`; `origin/coord/local` `93ac86486fa792e08505fb40aa3ca4d8643de653`.
- **Next action stated before the work.** Fix the four returned §4A points, add the fold-bundle `materialize` command + tests, run one matched full suite on final code, push the detached remote task branch, and report.

## Result (five lines)

- **Delivered on remote task branch** `local-20261216-10-live-binding-fix` @
  `0235d6b3444b9084a1ed99dae8e39f5e990bcbfc` (tree
  `e70076aa79fb9afad12fa0b8095769dbb91ef8b2`); pushed and advertised SHA verified. The commit is based on the returned `-09` `2a3937794`, with `origin/main` `a3e98cb7b` and accepted `-03 A` `6b6c4df94` merged in the detached task slot at base merge commit `f387c9a9096429518fc502faeb0edeb1c5276b56`. No local branch was created; no existing branch or pinned file was changed.
- **Temperature applied once by the released sidecar.** `F` now supplies the sidecar reply unchanged via `ReleasedSidecarPrior` in the policy and every shadow record; the second scaling is removed (`apply_temperature_once` is kept as an offline diagnostic helper only). A test runs known logits through `FrozenA5Loader._probabilities`, a local service and the F arm and shows the vector reaching the rule equals the released service reply exactly. Bin 0 is recorded in every F decision (`f_bin0` in decision detail and `original_bin0`/`supplied_bin0` in the ledger; shadow F records carry `shadow_bin0`). **Open question for Science, not decided:** the frozen temperature was fitted on the 11 non-inert bins, the released server scales all 12 logits, and offline calibration zeroes bin 0 on material edits; the conditional 11-bin forecast is the same in all three and only the factor `(1 - bin0)` in execution value differs. The live F record preserves bin 0 so Science can rule.
- **Live X predictor + pre-action-ledger history.** `XLivePredictor` loads `model.json` with its full SHA-256 checked and predicts from the frozen reduced model. It uses the shared `r1/c3/a4_x_context.py` parser on the live prompt state head and derives the history fields from the featurizer state + pre-action ledger (shared by the fit and live paths; no second parser). Proposal length does change history truncation (tested; `compute/20261216-06` reported the 27 inferable dropped-line training rows), so the reduced-X fit now reads the cleared Sweep 2 train/dev table via `grouped_dev_audit` (allowlist-before-decode) and derives full pre-action history instead of the truncated prompt state. Tests show the same state text gives the live row equal to the training row field by field, changing the proposal alone leaves the X vector byte-identical even when the prompt truncates history, and missing fields / digest mismatches refuse.
- **Shadows on both histories.** F campaigns compute the CPU shadow X after the action ledger record is sealed; X campaigns compute the shadow F sidecar after sealing. Fresh E2 forecasts are shadowed too; cached E1 forecasts are not duplicated. Tests prove shadow vectors differ while policy rows/actions/charges stay identical, shadow entries point to the sealed ledger hash, and E1 and E2 shadows work on both histories.
- **Single-campaign runner + fold-bundle materialize.** `r1/c3/a4_campaign_runner.py` runs one `(start, arm)` campaign from a digest-pinned frozen manifest via the released `run_real_campaign` path with `intent.json` before and `terminal.json` after, fresh attempt directories only, and a new attempt admitted only from an explicit prior `INFRASTRUCTURE_STOP` with `retry_allowed: true`, same manifest digest, next attempt number and `max_attempts`; no resume, no automatic retry, partial outputs preserved. Synthetic proposer/worker/fake-sidecar tests cover F/X/L and infrastructure-STOP retry; no real campaign ran. `r1/c3/kev_fold_materialize.py` builds the cleared rows bundle for `kev_fold_inputs build` with the `grouped_dev_audit` allowlist-before-decode table reader, `release.traindev_labels` pinned receipts, pinned `dataset.sweep_replay_inputs` + `sft_data.sweep_prompts`, the exact requested fields, refusal of any root outside the 72, no overwrite, prompt/label/identity refusals, and an integration test feeding the bundle into `kev_fold_inputs build`.

## Files changed / added (sha256)

| File | SHA-256 |
|---|---|
| `r1/c3/a4_live_binding.py` | `99be8e1c7afad1d1cf4b676b28a3ae6dd475ef1868ef6f110d7c2458e38451a8` |
| `r1/c3/a4_reduced_x_fit.py` | `55edfe1c9895f5b60c1655d31cd602324237b3bdd54ad42b31a46541b90aa2f0` |
| `r1/c3/live_ablation.py` | `5cc86051172089814a66d09a180d2381a14fb8ed45801e6f5fd5289b2dbe632a` |
| `r1/c3/a4_x_context.py` (new) | `10c084562f43a1c0c36aa3452b2b31a0f223b819ab8c7d101d63ed9e13857161` |
| `r1/c3/a4_campaign_runner.py` (new) | `235e6de7c0dda78de4281d8a47d0abd0b14c3c5261ebb7729a57f600dd170d98` |
| `r1/c3/kev_fold_materialize.py` (new) | `dbae0cfddbd7cabad5e39ba81d367814d1c96e71b419b3e43ee7c2d455a84a95` |
| `r1/tests/test_a4_live_binding.py` | `cced8ed61548b50ee17f072d2b3532470131e2b0f0c612a1637ac84d65d0b0d2` |
| `r1/tests/test_a4_reduced_x_fit.py` | `2ab0e559dd6a21ab3720d71aae13ba52cc56d906c47751d1e4eeb1eaef282d15` |
| `r1/tests/test_a4_live_x.py` (new) | `3754e5a202c0fef7323be2c80a244d09d8ded4c6adcf2a84bd0a1dfccb77b304` |
| `r1/tests/test_a4_campaign_runner.py` (new) | `426f8b111957a6f3e2c71506271c49a3d605050f9cfe830607d111e95027e9e8` |
| `r1/tests/test_kev_fold_materialize.py` (new) | `3145360a9140c4f8473a53f7e3d51602419f8ea58054034de3502bbe9e134098` |

## Tests and review

- **Focused affected files (final tree).**
  `AR_HARNESS_ROOT=... PYTHONPATH=.../src PYTHONDONTWRITEBYTECODE=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 <venv>/bin/python -B -m pytest -q -p no:cacheprovider -rfE r1/tests/test_live_ablation.py r1/tests/test_kev_fold_inputs.py r1/tests/test_grouped_dev_audit.py r1/tests/test_a4_live_binding.py r1/tests/test_a4_reduced_x_fit.py r1/tests/test_a4_live_x.py r1/tests/test_a4_campaign_runner.py r1/tests/test_kev_fold_materialize.py`
  → **43 passed, 0 failed** (10.06 s, Python 3.14.5 / NumPy 2.5.5 / SciPy 1.18.1 / pytest 9.2.0, LightGBM absent).
- **Matched full suite (final code).** One run at the base merge `f387c9a90` and one at final candidate `0235d6b34`, same Python 3.14.5 venv, harness env, BLAS threads=1, LightGBM absent, fresh TMPDIR, `--continue-on-collection-errors`.
  - Base `f387c9a90`: **138 failed / 5,309 passed / 163 skipped / 56 errors / 61 subtests in 1,273.56 s**; log `.scratch/card10-suite-20261216/base-f387c9a90.log` sha256 `aec20e5c4d480c439c2d674fead1805c8af0cf5d6d5d262a5779a3d3bf1f957f`.
  - Final `0235d6b34`: **138 failed / 5,324 passed / 163 skipped / 56 errors / 61 subtests in 1,288.22 s**; log `.scratch/card10-suite-20261216/final-0235d6b34.log` sha256 `7190b21f7b2ab364244781b1d42a7aef41db57582e821f6bf1ab1300fdbae5d1`.
  - Sorted FAILED/ERROR IDs identical: **192 IDs**, sha256 `7502cd4803d41ee3bcf57cf095df07a3e9cf4f06f64255a3e0a4763ed724cafa` for both; new and missing lists empty (sha256 `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855`). The +15 passed are exactly the new tests; zero new failures, zero missing IDs.
- **Review verdict.** Tier 2: no Science review, formal review loop or author signature. Coordinator technical acceptance owns the verdict. No D.3c work (P2), no real campaign, no model service, no protected data opened, no remote job/submission/billing ID created. Accepted besides: `-08` scorer, `-05` Paper C checks, `-03 A` fold builder.

## Compute handoff — exact commands

Run from a clean full clone at `0235d6b3444b9084a1ed99dae8e39f5e990bcbfc` with the audited harness environment and cached pinned tokenizers; fresh output directories, one attempt each, no automatic retry; preserve partial/refused attempts.

1. **Frozen reduced-X fit (history now from the cleared pre-action table; requires `--sweep2-table`):**

```sh
PYTHONDONTWRITEBYTECODE=1 /home/dwong/anaconda3/bin/python3 -B -m r1.c3.a4_reduced_x_fit \
  --roster /ceph/dwong/qwen4_20261206/roster-decision-20261207 \
  --sweep2-table /work/dwong/s2_audit_20261122/table \
  --out /work/dwong/paperb/a4_reduced_x_v1/attempt-01
```

   Reads the pinned 757-row Sweep 2 roster (`manifest dd10715a…`, absent `exclusions.jsonl` recorded) and the cleared Sweep 2 train/dev proposal table via `grouped_dev_audit.read_table_train_dev`; fits reduced X once (`k=20`, shrinkage 10), writes `model.json` + `fit_receipt.json`. No score, comparison, tuning, validation map or model service.

2. **Materialize the fold rows bundle for the 72 roots:**

```sh
PYTHONDONTWRITEBYTECODE=1 /home/dwong/anaconda3/bin/python3 -B -m r1.c3.kev_fold_materialize \
  --folds /work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json \
  --sweep1-table /ceph/srv/dwong/paperb/b2-ab79b4ce-20261119T002306Z/table \
  --sweep1-release /work/dwong/s2_release_20261123/release_sweep1_traindev \
  --sweep1-receipt f06e37a95266aa3267f978dd1d471722f418c1b6b34f6212df6dfd2b7eb665c1 \
  --sweep1-index /work/dwong/s2_audit_20261122/paper/results/r1/pilot/C3_sweep_index_20261028T033315Z.json \
  --sweep1-paper-root /work/dwong/s2_audit_20261122/paper \
  --sweep1-classification /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep_classification_20261028.json \
  --sweep2-table /work/dwong/s2_audit_20261122/table \
  --sweep2-release /work/dwong/s2_release_20261122/release_sweep2_traindev_v2 \
  --sweep2-receipt de95b218486e39369f5143637de904d1f73ae18c13d31a9a1aebaa4072ed2d9c \
  --sweep2-index /work/dwong/s2_audit_20261122/paper/results/r1/evidence/C3_sweep2_batch_s2ev-20261119-a/C3_sweep2_index_s2ev-20261119-a.json \
  --sweep2-paper-root /work/dwong/s2_audit_20261122/paper \
  --out /work/dwong/paperb/kev_fold_rows_v1/attempt-01
```

3. **Then the existing fold-input builder on that bundle:**

```sh
PYTHONDONTWRITEBYTECODE=1 /home/dwong/anaconda3/bin/python3 -B -m r1.c3.kev_fold_inputs build \
  --folds /work/dwong/paperb/grouped_dev_audit_v1/attempt-01/folds.json \
  --rows-jsonl /work/dwong/paperb/kev_fold_rows_v1/attempt-01/rows.jsonl \
  --out /work/dwong/paperb/kev_fold_inputs_v1/attempt-01
```

## State, slots, jobs, next

- **No Local job active; no remote job/submission/billing ID created.** D.3c remains P2 and untouched. Existing remote jobs are untouched.
- **Slots on release.** Task work slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-recovery-20261213` is clean and detached at full SHA `0235d6b3444b9084a1ed99dae8e39f5e990bcbfc`; matched base slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-wrapper-base-20261213` is clean and detached at `f387c9a9096429518fc502faeb0edeb1c5276b56`; report slot `/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/local-report-20261213-90-storage-inventory` carries this report. Both work slots were reused after `--check-reuse` and owner release; no worktree was added, removed, pruned, or had its index touched. Local branches remain **20/20**; worktrees remain **321/32**.
- **Inherited temporary local name:** none. Remote task branch: `local-20261216-10-live-binding-fix`; report destination `coord/local` (fast-forward, no force).
- **Next.** Coordinator technical acceptance and publication to `main`; Compute runs the reduced-X fit and materialize/fold-input commands; Science resolves the bin-0 question for the §4A stage. Then populate the §4A stage record/pilot; publication belongs to the Coordinator.
