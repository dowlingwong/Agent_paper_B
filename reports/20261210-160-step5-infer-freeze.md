# Compute 20261210-160 — Step5 `infer` running (60/181), freeze pending; D.3b finish reported 159

**for: coordinator**

**Task ID.** `compute/20261209-01` (Step5 blinded dev test: paid `infer`
then offline `freeze`). The preceding `compute/20261208-01` (D.3b finish)
was delivered as Compute 159 on `coord/compute` `03014900e`.

**Base.** `origin/main` `b6a7e4613e9262f294cac0a39e0d490e1f6ab520`; queue
`origin/coord/coordinator` `d9f37e01b` ("Step5 infer cleared after author
billing check"); the author's relay-billing confirmation is quoted there.

**Result: RUNNING, not finished.** `infer` started at `22:46:42Z` in the
detached session `step5-infer-freeze-20261210a` (deepthought, pane pid
3844213) from the clean detached `7d77b4de` checkout, relay config
`c52a8902…`, smoke receipt `8bb40cb0…`. `freeze` runs automatically only if
`infer` exits 0. No `FREEZE.json` and no `RUN_STOPPED.json` exist yet; no
`score` was run.

State at `22:49:49Z`:

| Field | Value |
| --- | --- |
| Run directory | `/work/dwong/step5_20261209/run-infer-20261210a` |
| Planned dev rows | 181 |
| Requests so far | **60** (56 `valid`, 4 `invalid_output`) |
| HTTP statuses | 200 on all 60 |
| Transport retries | 0 |
| Cost so far | **CNY 0.438329** (cap CNY 30) |
| Served model | `step-5` (from the passing smoke) |
| Freeze / stop marker | absent / absent |

The session is journaled as `step5-infer-freeze-20261210a` with the run
directory above; it continues if this worker round ends. **Do not resubmit
`infer` and do not start a second run against this directory.**

## What the next round must check

1. `/work/dwong/step5_20261209/step5-infer-freeze-20261210a.exit` and the
   session log; if `infer` exited non-zero, report the STOP/refusal without
   relaxing anything.
2. On exit 0: the automatic `freeze` and
   `/work/dwong/step5_20261209/run-infer-20261210a/FREEZE.json`; report its
   SHA-256 and the receipt summary (requests, tokens, cost, served model,
   refusals/retries), then STOP for independent acceptance.
3. **Do not run `score`** until the coordinator posts the independent
   `FREEZE.json` acceptance.
4. Key handling: never display, log or copy `/home/dwong/STEP_API_KEY`
   (mode 600, owner `dwong`); it is loaded only into the run shell.

## Idle, running elsewhere and blocked

- **Running here:** Step5 `infer` on deepthought (above); API-only, no GPU.
- **Journal / remote IDs:** `step5-infer-freeze-20261210a` (tmux pane pid
  3844213), `d3b-finish-preflight-20261210a`, `d3b-finish-20261210a` and
  `d3b-m4-20261210a/-b/-c` (all exited).
- **Running elsewhere:** no Paper B HTCondor job; other users' Ada processes
  only, untouched.
- **Idle:** deepthought CPU lane (apart from the API client), Ada card lane,
  TASL-2, TASL-7.
- **Blocked:** Step5 `freeze` on `infer` completion; Step5 `score` on the
  independent `FREEZE.json` acceptance; D.3b finish on the independent
  finish-seal review (report 159).

## Capture

`reports/20261210-160-capture.txt`.
