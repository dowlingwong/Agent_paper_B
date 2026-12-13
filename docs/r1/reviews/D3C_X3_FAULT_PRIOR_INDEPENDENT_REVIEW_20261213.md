# D.3c X3 fault-prior fix — independent review

- **Task:** `local/20261213-09`
- **Candidate branch:** `review-20261213-09-d3c-x3-fault-prior`
- **Candidate SHA:** `3388f7471a6abf3f32cfa514de693ebc8b2f1a4f`
- **Base SHA:** `31d574636d58b815de6787d6174a93a0d761a32e` (accepted X1)
- **Reviewer:** fresh independent agent `d3c-x3-reviewer`; no candidate code was written or modified
- **Candidate `r1/c3/d3c_smoke.py` SHA-256:** `d44cb10f11953c87c22d85747f6cb5ab3e1015dac29d8cf059fd46c3d046d0f4`

## Scope and checks

Read the coordinator task card at `origin/coord/coordinator:tasks/local/20261213-09-d3c-x3-fault-prior.md`, the complete `base..HEAD` diff, and `docs/r1/reports/d3c_x3_fault_prior_20261213/`. The candidate is one commit above the stated base and changes only the smoke driver, its tests, and the X3 evidence report.

- **Deployment-bound prior restored.** `_fault_forecaster` now returns `lambda prior: d3c_sidecar.forecast_online(deployment, prior, online)` together with the pinned A1 fallback. This satisfies the real `forecast_online` guard, which requires a `D3SidecarPrior` named `A5` whose expected and actual digests equal the deployment digest.
- **Fallback wiring is complete.** `run_smoke` unpacks the forecaster/fallback pair and passes that A1 prior as `fallback_prior` to `exercise_sidecar_faults`. All four stub `D3SidecarPrior` instances use it; the synthetic uniform `_FallbackPrior` is removed. The malformed-reply path therefore records the pinned A1 version/digest, while digest mismatch and disconnect retain their protocol-STOP and infrastructure-loss classifications.
- **Regression uses the real composition path.** `test_fault_forecaster_uses_real_forecast_online_and_pinned_a1` does not mock `forecast_online`, `D3SidecarPrior`, or the stub. It replaces only the tokenizer pool with a local whitespace tokenizer, builds the fixed online fixture, calls the real `forecast_online` against the malformed loopback stub, checks the A1 fallback identity, and then exercises all four replies. The previous lambda that ignored its `prior` argument would fail the real binding guard.
- **`_prior_constants` is necessary and correctly scoped.** `build_constants` deliberately returns the smoke's node-keyed `vectors={node: {A1: ..., A2: ...}}`, whereas `adapter.build_prior` reads `constants.vectors[arm][node]`. Passing the unadapted object raises `KeyError` for both A1 and A2. The adapter transposes only the smoke node's A1/A2 vectors and preserves `noise` and `ladder`; it does not alter the pinned constants, add arms/nodes, or change prior semantics. It is applied at all three and only the three `adapter.build_prior` sites in the smoke driver: the campaign A1 fallback, the A2 controller prior, and the fault-injection A1 fallback. Without the two campaign-site applications, the live path would encounter the same contract error after fault injection.
- **Independent contract check.** Using the public reviewed constants file, the unadapted object produced `KeyError: 'A1'` and `KeyError: 'A2'`; the adapted object built both priors, returned exactly the source A1/A2 vectors, and preserved the `noise` and `ladder` objects.
- **Diff hygiene.** `git diff --check 31d574636d58b815de6787d6174a93a0d761a32e..3388f7471` is clean.

## Independent verification

Both lanes used fresh temporary directories, `AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560`, the prepared gate Python, `COPYFILE_DISABLE=1`, `PYTHONDONTWRITEBYTECODE=1`, one-thread `OMP_NUM_THREADS`/`MKL_NUM_THREADS`/`OPENBLAS_NUM_THREADS`/`NUMEXPR_NUM_THREADS`, and `-p no:cacheprovider`.

- Focused: `r1/tests/test_d3c_smoke.py` — **40 passed, 1 skipped in 28.44s**, exit 0; `TMPDIR=/tmp/pb-d3c-x3-review-focused.5Lbk5M`.
- All D3c: `r1/tests/test_d3c_*.py` — **202 passed, 3 skipped in 51.64s**, exit 0; `TMPDIR=/tmp/pb-d3c-x3-review-all.EU6h76`.

These independently reproduce the candidate report's counts. No live smoke, host job, remote job, SSH, credential, or sealed-data access was used.

## Findings

**Blocking findings: none.**

Non-blocking evidence note: the candidate README records the base and test results but does not itself print the requested new `d3c_smoke.py` SHA-256 or candidate tip; both are recorded above from the reviewed Git objects. This does not affect the code verdict.

This acceptance is a source/test review only and does not authorize a live smoke launch.

FINAL VERDICT: ACCEPTED
