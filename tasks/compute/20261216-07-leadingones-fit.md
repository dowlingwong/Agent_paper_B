# compute/20261216-07 — P0 FIRST · run the one approved LeadingOnes B fit (tier 3, exact operation)

Authority: Science ACCEPT, case 20261216-b-leadingones-fit-v2, request digest 697749cb…; PLAN §10 row R1-B-LEADINGONES-FIT on main at 33d1492ff1f3860139c7884c7f529d36474be4fc. One attempt, no retry. Everything needed is fixed; change nothing.

1. Preconditions: journal has no open intent; no project process on deepthought2 uses `/work/dwong/paperb/dacbench_b_cpu_v1/6ee1dc79…` (the directory must not exist); the venv `venv-20261216-03` is unchanged.
2. On deepthought2 local disk: a fresh ordinary full clone, detached at 1f905999d76082e8bb3665b0b5aabed4e1c0f066, `git status` clean. The clone needs `refs/remotes/origin/main`.
3. Outside the clone, put `manifest.json` and `operator_fit.py.txt` from `coord/coordinator` commit 1cc2cc015d98e23082a5ea9f99943cec0944f246, directory `reports/20261216-leadingones-b-fit-stage-v2/` (use `git show <commit>:<path> > file`). Check:
   manifest SHA-256 = 6ee1dc7974b30c4262c57aa5d5c1591dbb433121c0f5d4a9d99c727aaff121c2; the operator's SHA-256 = the manifest field `operator_sha256`.
4. Record the journal intent (kind tmux, key `pbc-20261216-07-leadingones-fit`), then in tmux, from the clone root:

       export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
       /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_fit.py.txt <dir>/manifest.json 6ee1dc7974b30c4262c57aa5d5c1591dbb433121c0f5d4a9d99c727aaff121c2

   Do not run it once "to test". Do not call `write_predictions` any other way. The planned cost is about 15 CPU minutes; `/work` is slow, so wait for the process, there is no wall-clock limit.
5. DONE: read `attempt-01.terminal.json`. Copy exactly four files byte for byte to `docs/r1/reports/dacbench_b_cpu_v1/`: `screen.jsonl`, `prediction-receipt.json`, `SHA256SUMS`, `attempt-01.terminal.json`. Check the digests of the copies against SHA256SUMS and the terminal record. `training.jsonl` and `fits.jsonl` stay sealed on the host.
   Commit them alone, based on current `origin/main`, push to the remote branch `compute-20261216-07-leadingones-predictions` (no local branch) and report commit, digests, CPU seconds, RSS, bytes and free space. The Coordinator verifies and merges. The commit must exist before anyone computes any validation number.
6. Any refusal, FAILED, drift, lost connection with an unclear state or partial directory: STOP, touch nothing, report. The attempt is then spent; a new attempt needs Science.

Never compute, print or estimate gains, prices, labels or scores for lengths 16 or 32, also not as a check. Then continue with compute/20261216-06.
