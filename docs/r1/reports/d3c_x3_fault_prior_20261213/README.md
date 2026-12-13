# D.3c X3 fault-prior fix — synthetic desk evidence

Task: `local/20261213-09`. Base: `31d574636d58b815de6787d6174a93a0d761a32e` (accepted X1 tip).
No host job, lease, model run, label/test/evaluation read or smoke launch was performed.

## Change

- `_fault_forecaster` now returns the real `forecast_online(deployment, prior, online)` callable and the pinned A1 fallback separately.
- `exercise_sidecar_faults` requires that fallback and uses it for every stub `D3SidecarPrior`; the synthetic uniform `_FallbackPrior` is removed.
- `_prior_constants` adapts the smoke's reviewed node-keyed constants to the D.3 adapter's arm-keyed `Constants` contract. The same adaptation is used for the A1 fallback and A2 controller so the live path does not fail after fault injection.
- The regression test calls the real `forecast_online` against the loopback stub and verifies the malformed-reply fallback version/digest come from the pinned A1 prior.

## Commands

```bash
TMPDIR=<fresh> AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 \
  COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
  -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_smoke.py
```

Result: **40 passed, 1 skipped**. Log: `focused.log`.

```bash
TMPDIR=<fresh> AR_HARNESS_ROOT=/Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/harness-100dd560 \
  COPYFILE_DISABLE=1 PYTHONDONTWRITEBYTECODE=1 \
  OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 \
  /Users/wongdowling/Documents/agent_paper_B-workers/local/.scratch/gate-prep-venv/bin/python \
  -m pytest -q -p no:cacheprovider -rfE r1/tests/test_d3c_*.py
```

Result: **202 passed, 3 skipped**. Log: `all-d3c.log`. The temporary directories are recorded in `tmpdirs.txt`.
