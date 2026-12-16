# compute/20261216-13 — P0 FIRST · run the one additional LeadingOnes B fit (tier 3, exact operation)

Authority: the author, 16 Dec 2026 (verbatim in `reports/20261216-leadingones-b-fit-stage-v3/ATTEMPT_LEDGER.md`); Science ACCEPT, case 20261216-b-leadingones-fit-v3-authority, request digest 5e626feefd1b9f40860fdc7a4d80cf14a6086ee091fb8cb45feb5fb8bf35dd27; PLAN §10 row R1-B-LEADINGONES-FIT-V3 on main at 77906ce5ec4f445de6b3231ea1e1d2ffa0b1f752. **One attempt, zero retries.** Everything is fixed; change nothing. Running jobs (GLiDE rescoring, Kev fit) continue.

1. Preconditions: no `PAUSED`; journal has no open intent for this key; `/work/dwong/paperb/dacbench_b_cpu_v1/70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839` does not exist; at least 7,516,192,768 B free on `/work/dwong`. Leave the v2 directory, clone and logs untouched.
2. On deepthought2 local disk (`/tmp/pbc-20261216-13-leadingones-fit/src`): a fresh ordinary full clone, detached at 1f905999d76082e8bb3665b0b5aabed4e1c0f066, `git status` clean. The clone needs `refs/remotes/origin/main`.
3. Outside the clone, `manifest.json` and `operator_fit.py.txt` from `coord/coordinator` commit 1fa31f19f767f6f243e794ccb1658000ba0112a2, directory `reports/20261216-leadingones-b-fit-stage-v3/` (`git show <commit>:<path> > file`). SHA-256:
   manifest 70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839; operator 807e0adc0e63af121624f67b1323b5bd43cccfe467144c4559e2a2cbe8e240bc.
4. Record the journal intent (kind tmux, key `pbc-20261216-13-leadingones-fit`), then in tmux, from the clone root:

       unset PAPERB_ADMISSION_ONLY
       export VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 CUDA_VISIBLE_DEVICES=""
       /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_fit.py.txt <dir>/manifest.json 70a1c23886e43001c2cf972d494655fa1dfff479e2ef5904ab7d2696a6943839

   Start it once. No trial run, no admission-only run, no other call of `write_predictions`. About 15 CPU minutes are planned; report at 60; there is no wall-clock limit. Your round may end while it runs: the job stays in tmux and the next round collects it.
5. DONE: read `attempt-01.terminal.json`. Copy **exactly three** files byte for byte to `docs/r1/reports/dacbench_b_cpu_v1/`: `prediction-receipt.json`, `SHA256SUMS`, `attempt-01.terminal.json`. Check that they hold metadata only (counts, runtime, seed ledger, digests), and that the digests in SHA256SUMS, the receipt and the terminal record agree with one another and with `sha256sum` of the sealed files on the host.
   **`screen.jsonl`, `training.jsonl` and `fits.jsonl` stay sealed on the host**: do not open, print, copy or commit them. This is narrower than the manifest, because the author excluded data release.
   Commit the three files alone, based on current `origin/main`, push to the remote branch `compute-20261216-13-leadingones-receipt` (no local branch), and report commit, digests, CPU seconds, RSS, bytes and free space. The Coordinator verifies and merges.
6. Any refusal, FAILED, drift, lost connection with an unclear state or partial directory: STOP, touch nothing, report. No second start under any circumstance.

Never compute, print or estimate gains, prices, labels or scores for lengths 16 or 32, also not as a check.
