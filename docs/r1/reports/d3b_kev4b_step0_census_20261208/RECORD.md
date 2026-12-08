# compute/20261208-01 — Kev-4B step-0 agreement census (no GPU, dev aggregates only)

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), §5.1 of the independent
investigation `review-20261208-a5-kev4b-replay-deviation` @ `caa9b74f`; admitted by
`STATE.md` 03:45.
**Base.** `origin/main` `5766d5a092d496942997fb497d95d43d95ac63ba`; queue
`origin/coord/coordinator` `b8c4ea90e1817f9f497e46bf4c2c9a690a8a7f14`.
**Report parent.** `origin/coord/compute` `ccc44cd4717b29f9db60e110c537b8115896e95f`
(report 84).
**Delivery branch.** `compute-20261208-01-kev4b-step0-census`; the tip is the commit
that adds this record and its captures.
**Scope.** Read-only, no GPU. The script reads the sealed `stage_s/metrics.jsonl`
aggregate dev rows, verifies each file against
`docs/r1/reports/p4_phase2_exports_20261207/seal/SEAL_MANIFEST.sha256`, and prints only
equality classes and spreads. It does not read a test proposal, test label, evaluation
value, ledger or prediction file.

## Result (five lines)

- **All 18 sealed full-fold Kev-4B cells verified and compared.** 18 `metrics.jsonl`
  files hash-match the phase-2 seal (`SEAL_MANIFEST.sha256`
  `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`); 18 unsealed
  `metrics.jsonl` files outside the seal were skipped. No step-0 eval row is missing.
- **Kev-4B step 0 has exactly two states, 10 cells vs 8 cells.** The split does **not**
  follow the GPU card, the 02:21:29Z first wave, attempt-01/02, memory mode, learning
  rate, seed or `published_main` (join in `captures/classes-vs-grid.txt`). The maximum
  spread across the 18 cells is `val_nll` 2.9802322387695312e-05, `val_rps`
  3.577377352806388e-06 and `val_mean_pred_sd` 8.354025665324727e-05.
- **The D1 discriminator as worded is not met.** The other warm-start arm, Kev-0.8B,
  also splits into three states (15 / 2 / 1 cells, `val_nll` spread
  1.65e-04); the Qwen arms split mainly by seed, as expected for their seed-dependent
  starting weights, with two Qwen-4B process outliers. So "Kev-4B differs while the
  controls are bit-identical" is false.
- **What D1 does establish.** At step 0 the Kev-4B model is the same warm-started
  released adapter and pointer head in every cell, and its evaluation data and order are
  the same; two exact states therefore confirm **per-process numerical
  non-reproducibility** (H-A's broad mechanism) from data that already existed. It does
  **not** single out the eight-way contended launch: the 10/8 split looks like a
  per-process runtime choice, not a load-timed one.
- **§5.2 is the next step, but it is not run here.** The probe candidate
  `r1/scripts/htcondor/trackp_p4/p4_a5_replay_probe.py` on
  `local-20261208-01-a5-replay-probe` @ `64e45a3ed51bc56338b3c0f86c5d6e09a9b1bdda`
  is routed by Local for independent review. Compute did not run unreviewed code on a
  GPU; the admitted §5.2 run waits for that review verdict.

## Census output

`captures/step0_census.json` is the exact output. Per arm:

| Arm | n cells | distinct step-0 states | classes (cells) | max spread, `val_nll` | max spread, `val_rps` |
|---|---:|---:|---|---:|---:|
| **Kev-4B** (A5) | 18 | **2** | 10 / 8 | 2.9802322387695312e-05 | 3.577377352806388e-06 |
| Kev-0.8B | 18 | 3 | 15 / 2 / 1 | 1.652240753173828e-04 | 1.4159832080647139e-05 |
| Qwen3.5-4B-base | 18 | 5 | 6 / 5 / 5 / 1 / 1 | 0.09985685348510742 | 0.00492819713395045 |
| Qwen3.5-0.8B-base | 18 | 3 | 6 / 6 / 6 (one per seed) | 0.12340664863586426 | 0.012175376517575956 |

The Qwen spreads are dominated by the seed-dependent starting weights; the Qwen-0.8B
classes are exactly the three seeds. The Kev cells use one warm start across all seeds
and learning rates, so their classes are process-level.

Kev-4B class membership (cell list in `captures/step0_census.json`):

- class 1 (10): `pooled` `lr0.0001` s0/s1/s2, `pooled` `lr3e-05` s0/s1/s2,
  `sweep2_only` `lr0.0001` s0/s2, `sweep2_only` `lr1e-05` s0,
  `sweep2_only` `lr3e-05` s0.
- class 2 (8): `pooled` `lr1e-05` s0/s1/s2, `sweep2_only` `lr0.0001` s1,
  `sweep2_only` `lr1e-05` s1/s2, `sweep2_only` `lr3e-05` s1/s2.

The 02:21:29Z/30Z first wave contributes six cells to class 1 and two to class 2; the
lone 6 Dec 23:42Z pre-fix cell is in class 2. No card appears in only one class.

## Reading, and what it changes in the investigation

The investigation's §5.1 decision rule offered two triggers: (a) Kev-4B has more than
one class while Kev-0.8B and Qwen have one each, or (b) the eight first-wave cells split
from the lone pre-fix cell. Neither holds exactly. However, the underlying mechanism
test is still positive in the useful direction: two different **exact** evaluations of
the same warm-started Kev-4B model in the same fold, on the same dev rows, cannot come
from the data or the checkpoint. The most economical explanation remains a per-process
runtime choice (Triton/fla autotuning) — H-A's mechanism. The split is roughly balanced
and uncorrelated with load, which weakens the specific "eight processes contending at
once" story but not the per-process-numerics conclusion.

The magnitude caveat matters: the step-0 spread is a `val_nll` difference of about
3e-05, while the A5 replay deviation is `max |Δp| = 0.004279`. D1 establishes that the
starting forward is not bit-reproducible; it does not prove that this alone produces the
0.0043 probability gap after 150 training steps. §5.2, with
`TRITON_PRINT_AUTOTUNING=1` and the sealed `pred_val_logits.npy`, is still required to
identify the configuration and try to reproduce the sealed logits bit-for-bit. The
investigation's fix path (pin the kernel configuration for all four arms) is unchanged;
the D1 split makes pinning for every arm more, not less, important.

## What was run

```bash
cd /data1/zli538/paperb_p4_phase2_20261206
PY=/data1/zli538/paperb_p4_20261127/venv/bin/python
SEAL=/data1/zli538/paperb_d3b_dev_replay_20261208/code-28fc6676/docs/r1/reports/p4_phase2_exports_20261207/seal/SEAL_MANIFEST.sha256
"$PY" -I - "$SEAL" > step0_census.json   # script in this directory
```

The only additions to the investigation's script are the `skipped_unsealed` and
`missing_step0` counters and the offline join to the published grid
(`p4_phase2_grid_final_20261207/captures/grid.json`, SHA-256
`b29567276a6b8172bdf2c971799923b6326f131af7126afae3b5a966cd21fc9d`). No metric value
is printed: the JSON holds membership lists and max-minus-min spreads only.

## Host and hashes

| Item | Value |
|---|---|
| Host / account | `ucrtasl` / `zli538` |
| Time | `2026-12-08T02:30:47Z` → `02:30:48Z` |
| GPU state | all eight cards 5 MiB / 0 %; no compute apps; no GPU job started |
| Code checkout | `/data1/zli538/paperb_d3b_dev_replay_20261208/code-28fc6676` @ `28fc6676b8540e99f67d72a58b94400353be1fd5` |
| Phase-2 run root | `/data1/zli538/paperb_p4_phase2_20261206/out/trackp-p4-p2-a5-20261206-a` |
| Seal manifest SHA-256 | `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3` |
| Census script SHA-256 | `acbc79aa61ac21ccfcd0013ec78c88dbe6d6e816444dfdceabbd6c5329649590` |
| Census JSON SHA-256 | `e17f8b474e63e20a369da8b364287fd6f408bd8e9f52109a63d7f3529840e060` |
| Host metadata SHA-256 | `6239b071ed2c17a6099077f7413b1fc9ac52598dabccb41fe1f6e3081fac4bcd` |
| Grid join SHA-256 | `b982164d10e3a1df236164d661b20e97b1dab6c7e72d3cc225905ec85cc1fcad` |

`captures/SHA256SUMS` covers every file under `captures/`.

## Tests and review

- **No repository code, spec, pin, note or signed file changed.** No `r1/tests` suite was
  run because there is no code diff. The script is a read-only diagnostic and hash-checks
  every input.
- **No GPU, no label, no test proposal, no evaluation value.** Only sealed aggregate dev
  metrics were read; only class membership and spreads are reported.
- **Independent review: pending.** The coordinator routes it. This is engineering
  evidence for the Kev-4B investigation, not a result record.

## What happens next

1. Coordinator routes the independent review of this census.
2. Coordinator routes the independent review of Local's probe
   `local-20261208-01-a5-replay-probe` @ `64e45a3ed`. On an accepted verdict, Compute runs
   §5.2 on idle Ada cards 0 and 5 with `TRITON_PRINT_AUTOTUNING=1`, per the admitted card,
   and reports the leg-to-leg and sealed-logit comparison. No test data and no rerun of A5
   evidence.
3. If the probe names the phase-2 configuration, Local's reviewed runner change pins it
   for all four arms; the four-arm dev measurement is then repeated in a new attempt and
   the 0.001 ceiling stays.
4. Gemma attempt 2 stays stopped; no relaunch by Compute.

## Decided alone

Used Local's admitted `28fc6676` checkout and its published seal manifest; added the
skip/missing counters and the offline grid join; did not print metric values; did not run
the unreviewed §5.2 probe; did not retry A5, change a tolerance or touch a signed file.
