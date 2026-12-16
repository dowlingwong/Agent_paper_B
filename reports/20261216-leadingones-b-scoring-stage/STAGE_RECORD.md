# Stage record · LeadingOnes B · one formal validation scoring (v1, 16 Dec 2026)

Stage 20261216-b-leadingones-scoring-v1, Paper B only. It is the scoring supplement named in the ruling of case 20261216-b-leadingones-fit-v1. The scientific text stays the pinned draft `0cdeba2d` ("Exact test") and definitions v1.1. Nothing has been scored.

## 1. Authority and operation

The author approved, 16 Dec 2026 (PLAN row R1-B-LEADINGONES-SCORING, main `910f19f98abf7804943dbc82645086e3f1794ef3`): publication of the frozen `screen.jsonl`, and after Science ACCEPT and a complete PLAN record one formal scoring on deepthought2, one CPU lane, at most 30 CPU minutes, zero retries; methods, criteria and failure rules unchanged; all results kept.

Operation: one start of `operator_score.py.txt` with `manifest.json`, SHA-256 `369233badfa6f1b0918a013f08e876540c43ddd3c436221c0ca59d109edf3f1c`. It runs the unchanged scorer `r1/c3/leadingones_b_scoring.py` once.

## 2. Order of events

| UTC, 16 Dec 2026 | Event |
|---|---|
| 10:22:05 to 10:24:27 | fit v3, the only formal fit that computed anything: DONE, files sealed |
| 10:31:50 | receipt with the forecast digest on main, `218bf1daaad0fb51d788d930e55b1c5b5d7558af`. Metadata only, so it is NOT the prediction commit |
| 11:47:58 | **prediction commit** `c5770f95b981e9d1149601964d4080588409b0fb` with `screen.jsonl`, 3,072 rows, 533,411 B. Push complete and bytes read back from main by 11:48:01. Digest equal to the terminal record of 10:24 |
| after that | scorer commit `910f19f98abf7804943dbc82645086e3f1794ef3`: descends from the freeze source `1f905999d76082e8bb3665b0b5aabed4e1c0f066` and from the prediction commit; adds only the PLAN row |

**Exposure.** Between seal and prediction commit the forecasts were hashed, copied and checked for field names, types, lengths and row counts. No gain, price tag, action, error or verdict at lengths 16 or 32 was computed. This statement covers the project's recorded code and reports. `training.jsonl` and `fits.jsonl` stay sealed and are not read by the scorer.

## 3. What the one run computes (all frozen in the scorer)

96 cells (lengths 16, 32; lists (1,3), (2,7); every score below n), 32 refits, 3,072 forecast rows. Seven price tags with duplicates kept: 0.02, 0.10, 0.20, exact lower gain, mean, higher gain, midpoint of lower and mean. Rational comparisons, execute only if forecast > price, ties skip. Exact rules first, then learned forecasts, integrated over both offers and the full gain law.

**Primary:** at the exact mean price on strict straddles; scores equal within a configuration, four configurations equal. Two contrasts: context minus informed squared error, informed minus context net payoff. All 32 refit values, mean, sample SD, 10,000 resamples of whole refits, sorted means 250 and 9,750. Lower endpoint above 0: supported. Upper endpoint at or below 0: contradicted. Otherwise inconclusive. Both verdicts always reported. An empty configuration makes the test unavailable.

**Kept as well:** unrestricted summaries, agreements, both switch directions, squared errors, execution, charges, gaps to the exact policies, all tags. 49,152 replay offers check the path and give no interval. The interval is conditional on this grid and measures training variation only; joint power is not established.

## 4. Command

Fresh full clone on deepthought2, detached at the scorer commit, clean. Operator and manifest outside the clone. Four thread variables = 1, `CUDA_VISIBLE_DEVICES` empty, `PYTHONDONTWRITEBYTECODE=1`.

    cd <clone>
    /work/dwong/paperb/dacbench_b_cpu_v1/venv-20261216-03/bin/python -B <dir>/operator_score.py.txt <dir>/manifest.json 369233badfa6f1b0918a013f08e876540c43ddd3c436221c0ca59d109edf3f1c <case id> <request digest> <PLAN commit>

Before it, the same command once with `PAPERB_ADMISSION_ONLY=1`, which checks every pin and writes nothing.

**Cost.** Measured on deepthought2 with random forecasts at the development lengths, 160 cells and 512 roots, a larger job than this one: 332 CPU seconds, 230 MiB; one bootstrap contrast 0.3 s. Limit 1,800 CPU seconds in total, enforced by the kernel on the scorer process.

## 5. Failure rules

- A refusal before the private directory exists is not a start. Everything after it is the one start. The directory is named by the manifest digest, so a second start is impossible.
- **One gap closed outside the scorer.** The scorer records failed development checks and replay mismatches but still writes SCORED. The operator runs the development checks before scoring and refuses; afterwards it requires them true, 49,152 offers, zero mismatches and complete coverage. Otherwise the terminal status is FAILED and no verdict is used. Scorer code, statistics and criteria are unchanged.
- Any digest difference, drift, exit code, CPU limit or seal fault: FAILED, files kept and locked, stop, report. No retry, replacement or imputation.
- The operator prints and records metadata only.

Tests: 10 scorer tests; `operator_test.py.txt` runs the real scorer end to end at development lengths 10 and 20 with random forecasts: 12 of 12 on the Mac and on deepthought2 (good run, second start, changed forecasts, untracked file, failed check, replay mismatch, crash, CPU limit, coverage).

## 6. Custody and what follows

Sealed under `/work/dwong/paperb/dacbench_b_cpu_v1/scoring/<manifest sha256>/`. After DONE the Coordinator checks the metadata, then reads the result and reports both verdicts to the author and to Science for the support verdict, whatever the sign. Proposed for the paper record, for Science to confirm: publish `scoring-result.json` unchanged, or if it is too large its primary block, counts and summaries with its digest. It holds only numbers derived from the public forecasts and the known kernel.

**Claim limit.** One-step screening in a known kernel at oracle-placed prices. Nothing about terminal gain, transfer, Kev or the gate.
