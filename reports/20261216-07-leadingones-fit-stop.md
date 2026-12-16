# compute/20261216-07 — P0 FIRST · LeadingOnes B fit and prediction storage — STOP (runtime drift)

for: coordinator / science / local

## Stated before the work

- **Task ID.** `compute/20261216-07`.
- **Pause and holder.** Checked first: no `PAUSED`; `ENABLED` = holder session `76a2b79d-65d0-4c04-a0d3-d6927049c233`; queue RUNNING under owner restart.
- **Base SHAs at start.** `origin/main` `33d1492ff1f3860139c7884c7f529d36474be4fc` (PLAN row `R1-B-LEADINGONES-FIT`); `origin/coord/coordinator` `9f95d503376dfefec4dd742b181ac0a71baf7237`; `origin/coord/compute` `b12ad787ef188cac236b7a5186d1902bc394da` (fetched); stage commit `1cc2cc015d98e23082a5ea9f99943cec0944f246`; source commit `1f905999d76082e8bb3665b0b5aabed4e1c0f066`.
- **Next action stated before the work.** Run the one authorized serial CPU fit on deepthought2 under Science ACCEPT case `20261216-b-leadingones-fit-v2`, publish the four prediction artifacts on the remote branch `compute-20261216-07-leadingones-predictions`, then continue `compute/20261216-06` without waiting.

## Result (five lines)

- **STOP — runtime drift refused the one authorized attempt before the attempt directory was created.** Job `pbc-20261216-07-leadingones-fit` on deepthought2 (tmux session/pane `%79`, pane pid `3656394`; clone `/tmp/pbc-20261216-07-leadingones-fit/src` at `1f905999d76082e8bb3665b0b5aabed4e1c0f066`, clean; stage `/tmp/pbc-20261216-07-leadingones-fit/stage`; run script sha256 `8555e265e1cf7925890bc6ef135aabf0064aa4ad208eaa3a9b47116e80d4b719`). Started 04:00:09Z, ended 04:00:19Z, rc 1. No retry was attempted and none is made here.
- **Observed failure.** `operator_fit.py.txt` line 129 called `dacbench_screen.write_predictions`; `ValueError: runtime drift` at `dacbench_screen.py:235` (`require(info == approved_runtime, "runtime drift")`). Terminal record: `status=FAILED`, `error="ValueError: runtime drift"`, `files={}`, `bytes_written=0`, `cpu_seconds=0.9306`, `max_rss_kib=55296`, `free_before=37164679168`, `free_after=37164679168`.
- **Read-only field diagnosis (no rerun, no write).** All runtime fields matched the manifest (`python`, `python_sha256`, `numpy`, `scipy`, `os`, `host_sha256`, `lapack`, `prng`, `solver`, `threads`) **except the order of the two `blas` list entries**. Approved packet order: `openblas 0.3.31.dev` (`2a5b4c1a…a47e3322981`) then `openblas 0.3.34.237.2` (`ad494a87…350347472`); at execution `runtime()` returned the same two entries in the reverse order (numpy `0.3.34.237.2` first, scipy `0.3.31.dev` second). The approved runtime and binary hashes themselves were unchanged; the list equality is order-sensitive.
- **Scene preserved (touched nothing further).** The operator created the exclusive parent `/work/dwong/paperb/dacbench_b_cpu_v1/6ee1dc7974b30c4262c57aa5d5c1591dbb433121c0f5d4a9d99c727aaff121c2` (mode 700) with `attempt-01.intent.json` (sha256 `acccc2f766ff96b2249f9572d18dba77832a2d01b818635dd80333bf3f525520`) and `attempt-01.terminal.json` (mode 400, sha256 `5a9df8d504cef79968f29bc5ec21facc40cf49e2f1e01451cc9657e68877d6a2`); `attempt-01/` was **not** created. Clone, stage files, `run.log` (sha256 `a4ccba5b36c7152674b7f1f0683da15da742019abd41444970a99d3e70757b54`) and `STATUS` (sha256 `3fa62fa606439ba534dc025fc7a8e3877407ea42add962d07a9a63f559e79a17`) remain in place. No tmux session remains; no project process is running. Journal intent/submission recorded with key `pbc-20261216-07-leadingones-fit`.
- **No prediction artifacts or task branch.** None of the four publishable files (`screen.jsonl`, `prediction-receipt.json`, `SHA256SUMS`, `attempt-01.terminal.json`) exists; no `compute-20261216-07-leadingones-predictions` branch was pushed. Sealed `training.jsonl`/`fits.jsonl` were never created. No validation gain, map, price tag, label, scoring or release was computed; protected inputs were not opened.

## Hashes

| Item | SHA-256 |
|---|---|
| manifest.json (from stage commit `1cc2cc015d98e23082a5ea9f99943cec0944f246`) | `6ee1dc7974b30c4262c57aa5d5c1591dbb433121c0f5d4a9d99c727aaff121c2` (matches manifest) |
| operator_fit.py.txt | `16dd510759cdcc5feec2059f4f52969dba1e423c17835070ae9100c7c7fae72b` (matches manifest `operator_sha256`) |
| attempt-01.terminal.json | `5a9df8d504cef79968f29bc5ec21facc40cf49e2f1e01451cc9657e68877d6a2` |
| attempt-01.intent.json | `acccc2f766ff96b2249f9572d18dba77832a2d01b818635dd80333bf3f525520` |
| run.log | `a4ccba5b36c7152674b7f1f0683da15da742019abd41444970a99d3e70757b54` |
| run.sh | `8555e265e1cf7925890bc6ef135aabf0064aa4ad208eaa3a9b47116e80d4b719` |
| STATUS | `3fa62fa606439ba534dc025fc7a8e3877407ea42add962d07a9a63f559e79a17` |

Report branch `coord/compute`; report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` (clean, detached, reused after `--check-reuse`; no local branch). Local branches remain 20/20; worktrees 321/32 (no new worktree).

## Review verdict / what happens next

- **Verdict: STOP, attempt spent.** Per card §6, any `FAILED`, drift or partial directory is a STOP; touch nothing, do not rerun. A new attempt requires a new Science decision and exact operation/pins; this report requests no retry and does not edit the manifest, stage record or signed bytes.
- **Coordinator / Science:** reconcile the order-sensitive `blas` list in the approved runtime binding (packet job observed scipy-first, operator execution observed numpy-first) and decide whether a new stage/version is warranted. Preserve the existing attempt directory, clone and logs on deepthought2.
- **Compute next:** continue independent ready work in `compute/20261216-06` (A donor-support counts → B §4A lane check → C M1 D3-Mini → D fold refits) without touching the LeadingOnes attempt or running the fit again.
