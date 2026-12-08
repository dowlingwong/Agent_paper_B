# D.3b production run `d3b-prod-20261208-a` — chunk log (attempt 02)

Run root on Ada: `/data1/zli538/paperb_d3b_prod_20261208/run-20261208a-attempt-02`.
Session `d3b-prod-20261208-a-a02`, supervisor pid 946998, tmux pane `%33`;
one pinned RTX 6000 Ada card 7 (`GPU-3719bd35-06de-4674-7c7a-e56136fed589`).
Paper commit `ee80538c2ce5d21ee5118b7f9a5a3c0a1a9d14d3`; signed note
`3410b8dd…`; 14 sequential chunks, 18 campaigns each.

## Chunk 01 — A3 / digits_mlp — INVALID (erratum 9 Dec)

**This chunk is not valid campaign evidence.** All 360 charged worker
runs failed; the chunk's rc 0 and 18 campaign summaries record budget
exhaustion, not successful campaigns. See
`ERRATUM_CHUNK01_20261209.md`.

| Field | Value |
|---|---|
| start–end | 2026-12-08T21:37:41Z – 22:11:06Z |
| wall | 2,004.373 s |
| held device-hours | 0.55677 |
| campaigns | 18, all ended on `worker_runs`; no valid trial |
| proposals / charged worker runs | 372 / 360 |
| successful worker runs | **0** (`success=False`, empty metrics) |
| no-op structured edits (no worker run) | 12 |
| LLM calls | 372 |
| prompt tokens | 388,641 |
| completion tokens | 47,436 |
| rule / value / unfundable skips | 0 / 0 / 0 |
| rc | 0 (budget consumed; not a validity verdict) |
| chunk seal (`SHA256SUMS`) | `6d0d6a16d779aa84ed0ce76d2d4b5f324ed6a258e542bc6bf34ceac8ae2e0be5` |
| files under chunk | 976 |
| failure | `ModuleNotFoundError: numpy._core._multiarray_umath` under `/usr/bin/python3` 3.10; wrapper did not set `PATH` |

Per-campaign counts are in
`captures/attempt-02/chunks/01-A3-digits_mlp-summary.json` (sha256
`d3020ccce73942313682f61155e590400d61a06d0c42168a4f52c2c9406dcb5e`).
Only counts, exception class and interpreter path were extracted; no
score, label or evaluation value is in this record.

The driver sealed the chunk before releasing card 7, verified the seal
digest in the driver log, then admitted the same empty card for chunk 02
(A5 / digits_mlp) at 22:11:10Z.

## Chunk 02 — A5 / digits_mlp — STOP before any campaign

| Field | Value |
|---|---|
| start–end | 2026-12-08T22:11:10Z – 22:13:30Z |
| wall | 140.409 s |
| held device-hours | 0.039002 |
| campaigns | 0 (only `digits_mlp__s6201/node/{train.py,benchmark.py}` written) |
| manager calls / worker runs | 0 / 0 |
| rc | 2 |
| chunk seal (`SHA256SUMS`) | `60818f549d95d2072d0e1caef5a9f6686008abc2d9c3e68309506d0758704812` |

The A5 factory called `pool_tokenizers(local_files_only=True)` before
`run_chunk`; the campaign process inherited Ada's
`HF_HOME=/data1/zhixu/.cache/huggingface`, which lacks the six tokenizer
snapshots. No ledger, events, runs, summary or chunk record exists. The
driver wrote `STOP.json` code 90 at 22:14:32Z and sealed the attempt root
`78f79fbeed6387bd9a75fe570a77c381dfd63bd2e66aadbf38d2d2b81de6bc73`.
Full analysis: `captures/attempt-02/CHUNK-02-STOP_20261208.md`.

## Held time and threshold

| Attempt | Held | Source |
|---|---|---|
| attempt 01 | 0.0203 h | `card_admitted` 21:31:08Z to STOP 21:32:21Z |
| attempt 02 | 0.595772 h | `usage.json` (0.556770 + 0.039002) |
| total | 0.616072 h | sum |

`THRESHOLD_45` is absent. The signed reporting threshold is reached at a
total of 45.000000 h, i.e. when an attempt-03 total reaches 44.383928 h.

## Remaining chunks

Chunks 02–14 remain, and chunk 01 must be re-run if the classification is host loss. Attempt 03
must use a fresh root and attempt id, and waits on the coordinator's
classification of the chunk-02 environment failure and an independent
review of the wrapper diff. The terminal audit waits for all 14 sealed
chunks.
