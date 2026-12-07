# compute/20261207-01 — P.4 phase 2 grid: CUDA-visibility driver fix, smoke and relaunch prep (Paper B mainline)

STOP record `compute-20261206-12-p4-phase2-stop` @ e0ccd42e: seven of eight lanes failed closed at `run._check_cuda_card` because the launcher's
`check_environment()` imports torch/transformers and initialises CUDA with all eight cards visible before `fit_lease()` sets `CUDA_VISIBLE_DEVICES`.
No model load, no data value read; 0.687 held GPU-h. One cell complete; the GPU 0 lane (`full/pooled/kev-4b-lr1e-05-s0/attempt-01`) may finish
normally — do not kill it.

1. Fix only the host-side driver (`run-grid.sh` / `run-learning.sh` / any per-cell wrapper; NOT the signed launcher, spec, note or caller): export
   `CUDA_VISIBLE_DEVICES=$GPU` before invoking `$PY … fit … --gpu "$GPU"`, and confirm from the launcher code how `--gpu` must then be expressed so
   `fit_lease()` resolves the physical card's UUID correctly (your diagnostic 4 passed with the export).
2. Smoke: run ONE fit cell end to end under a temporary output root outside `out/` on a free card (not production evidence), plus two cells
   concurrently on different cards to show the race is gone. Record lease receipts and the CUDA check result.
3. Commit the driver diff, smoke evidence and a relaunch plan (which seven cells get new `--attempt` values; the preserved failed attempts stay as
   STOP records) on `compute-20261207-01-p4-grid-fix`. The coordinator routes an independent review. **Do not relaunch the production grid until
   the coordinator cards it** (the retry disposition is with the author).
