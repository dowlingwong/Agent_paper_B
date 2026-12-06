# Kev-0.8B paired distillation pilot — Exp 2 run record

Task `compute/20261206-04` (priority 1b). Development only. Branch base
`f43b8e6b7a1167230f76da8b557a55d90cfc0dde` (task card pinned the package at
`03f9b247…`; the branch is docs-only on current `main`). Protocol:
`docs/r1/proposals/QWEN4_KEV_EXP2_DISTILLATION_20261206.md`
(sha256 in `run-record.json`).

## Result

Both student arms completed for all three registered seeds (0, 1, 2), each on the identical
**540 paired training rows** with a valid Qwen4 teacher forecast. No run was stopped, no
optimizer schedule differed, and no dev result was used for fitting or selection. All six dev
prediction files have **181/181 valid forecasts**. Local owns the dev score.

| seed | arm | steps | train incl. setup s | total s | dev predictions sha256 |
|---:|---|---:|---:|---:|---|
| 0 | direct | 68 | 101.55 | 110.37 | `fe454919ff3e33972e6aeee45cb843c52964062378197c4d8ec7ca983a8712f5` |
| 0 | distill | 68 | 76.74 | 81.94 | `d0da0a80bd4a897df8c338d620291448aae1ce91e9daf9a720a2396c8a4ae85c` |
| 1 | direct | 68 | 100.26 | 109.09 | `a2e9173b0ada91bd88dfcbc14f0f647ccf73399a219117c3546b5eef43ac6e51` |
| 1 | distill | 68 | 75.20 | 80.33 | `7a16f8638ace930cdf791b35f4c8e3a453ab93f71d1175c767b5f465d7a400a1` |
| 2 | direct | 68 | 100.55 | 109.35 | `a9bb42142371996203111d984249fe9ecd6a1bada56671e17af92fe66bd556d3` |
| 2 | distill | 68 | 76.00 | 81.13 | `d59672d8172d296c5722b5856fc7e1154811401ee716d04c22c98346c598611f` |

`train incl. setup s` is the `train_seconds_including_setup` field: it includes model
construction and checkpoint load. `total s` is the recorded per-run wall time including setup
and dev prediction. All six runs together used **572.211 s = 0.1589 GPU-h** on three
concurrent Ada cards. Teacher-only inference was **0.1979 GPU-h** (Exp 1 train split), so the
teacher-plus-student pilot used **0.3568 GPU-h** before scoring. `direct` ran first for every
seed, so the wall-time difference is confounded with a cold start; the packaged contrast is
distill − direct per seed: **−24.81, −25.06, −24.55 s** (total **−74.41 s**). It is not a
designed compute-matched contrast.

## Frozen inputs

- Roster manifest `dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b`:
  757 train / 181 dev rows, 42 / 21 starts, seven primary nodes.
- Teacher train predictions
  `69620f090ead6e55f88f43c2b194204f90bd1e038325c54a26ea7273f3104b36`: 540 valid,
  216 `invalid_output`, 1 `truncated`; missing/invalid targets have the same consequence for
  both arms, leaving 540 paired rows.
- Kev-0.8B Phase 1 pins: base revision `dc7cdfe2…`, checkpoint manifest
  `a0503eb533f99fff74c0e1d97b2ce897371b03cc8b6e4f04d63d7faf8e060b59`, checkpoint tree
  `f5ffa25ce1979d96bbeefd7b19d7d97600a82c50677184cd412461231d2634be`; base manifest
  `71c11afca0d80886ee9cc0f2ad0fbeaa47fcbfad803975a8196234d056fbb321`.
- Training config, identical for both arms and all seeds: 2 epochs, micro-batch 8,
  gradient accumulation 2, effective batch 16, LoRA and belief-head LR 3e-5, AdamW/cosine,
  final-step selection, BF16, SDPA, pointer temperature 1. Distillation adds
  `0.5 × KL(teacher || student)`; direct uses the standard audit RPS + cross-entropy.
- Per-seed shuffle/order and optimizer schedule are identical between the two arms
  (`fit.json` records the config digest).

## Where it ran

Ada, three idle RTX 6000 Ada 48 GiB cards (GPUs 0, 1, 2), driver 545.23.08. Each seed held
its card under `gpu_lease`; no foreign process was present at lease start/end
(`gpu-lease.jsonl`). TASL-2 and deepthought2 were not used, and no T1 resource was touched.
The code is the accepted package at `03f9b247`; this branch changes no code.

## Handoff (no predictions committed)

Fit records (small, committed): `fit-seed-0.json`, `fit-seed-1.json`, `fit-seed-2.json`
with SHA-256 `33899cde…`, `8aa7018b…`, `1282a3ff…`.
Host files for Local:

```
/data1/zli538/paperb_qwen4_20261206/exp2/seed-0/{fit.json,direct.dev.predictions.jsonl,distill.dev.predictions.jsonl}
/data1/zli538/paperb_qwen4_20261206/exp2/seed-1/{fit.json,direct.dev.predictions.jsonl,distill.dev.predictions.jsonl}
/data1/zli538/paperb_qwen4_20261206/exp2/seed-2/{fit.json,direct.dev.predictions.jsonl,distill.dev.predictions.jsonl}
```

Score after this record is accepted (Local, on the data host; dev targets stay there):

```sh
python -m r1.c3.train.kev_distill_pilot score \
  --roster /work/dwong/qwen4_20261206/roster-20261206 \
  --roster-sha256 dd10715af6c5b79fd81c16ed65a5be7654a89e0669a6c05d2b794db08573eb9b \
  --fit 0 <seed-0-dir> 33899cdec914345f0812c7f1e07dfb3109b93764ac577fd612b6ab832a59800f \
  --fit 1 <seed-1-dir> 8aa7018b76f95c48c57c114f61b8596b614e3a6df370009f1faf9f2b7fbb36d2 \
  --fit 2 <seed-2-dir> 1282a3ff197da47407a9d5aa66d7a4d46c1fcb66b545e4d57d647a53a98ebddf \
  --out <fresh-score.json>
```

## Verification performed

- Every `fit.json` was read back and checked for seed, roster, teacher and model pins.
- Each arm emitted exactly 181 dev predictions; IDs are unique and the file SHA-256 matches
  the hash recorded in `fit.json`.
- Both arms have `steps=68`, the same roster and the same teacher hash; no dev-based
  retuning or early stopping occurred.
- GPU lease records show exclusive cards and clean start/end occupancy.
- The training package is the accepted code at `03f9b247`; this branch adds no code, so the
  Exp 2 tests are the accepted package's tests (Local reviewed 11/11 with torch; the Mac
  skips the torch test).

## Decision taken alone

I ran the three seeds concurrently on separate free Ada cards, each seed training direct then
distill, rather than serially on one card. This keeps each arm's schedule identical and does
not change any input, seed, config or selection rule.

## Caveats

- The teacher coverage loss (216 invalid + 1 truncated of 757) excludes 217 training rows from
  both arms by design; the 540-row paired set is the registered comparison.
- Wall times are not a compute-matched contrast. The designed estimate is the paired dev RPS
  difference from Local's score.
- The `direct` arm trained slower than `distill` in wall time on every seed; this is recorded,
  not interpreted.

## Independent-review corrections (record-only; no rerun)

These corrections answer `review-20261206-qwen4-exp12-runs` (M3, m5, m6). They change no
checkpoint, prediction, seed, config or selection rule.

### M3 — `gpu-lease.jsonl` committed

`gpu-lease.jsonl` is now committed (6 lines, 1,533 bytes, sha256
`c8acdba82f097cbc53dad1c3a8b5ec59062c10d83aea2c0f8d963ca491ab8a8d`), byte-identical to
`/data1/zli538/paperb_qwen4_20261206/logs/exp2-lease.jsonl` on Ada. `shasum -a 256 -c
MANIFEST.sha256` now verifies all six listed files, including this one. The file was
force-added because `*.jsonl` is ignored.

### m5 — training tokens

The accepted package did not log token counts. The frozen 540 paired rows were re-tokenized
with the same Kev-0.8B base tokenizer and the same record grouping and encoding call as
`PointerWrapper.forward` (`kev.model.encode`, `max_state=1024`, `max_branch=1664`,
`strict=True`); this is deterministic and is not a rerun.

| Quantity | Value |
|---|---:|
| Paired training records | 540 |
| Epochs | 2 |
| Model-visible prompt tokens per epoch (unpadded) | 338,260 |
| State tokens / branch tokens per epoch | 190,402 / 147,858 |
| Two-epoch total (unpadded) | **676,520** |
| State truncations | 0 |
| Per-record tokens, min / mean / max | 445 / 626.407 / 876 |

Inputs: roster `/data1/zli538/paperb_qwen4_20261206/roster-20261206` (sha256
`dd10715a…`), teacher train file `pred-qwen4-train.jsonl` (sha256 `69620f09…`), base
`/data1/zli538/paperb_p4_20261127/jobs/trackp-p4-p1-20261122-a/kev-0.8b/20261129T022312Z-699270-a13cfd/models/qwen3.5-0.8b-base`.
Per-batch padding is not included; the padded model-visible count may be higher. The count
is a tokenizer-side measurement of the frozen rows, not a logged training counter.

### m6 — timing boundary and the packaged contrast

`train_seconds_including_setup` includes model construction and checkpoint load (the timer
starts before `seed_everything` and `make()`). `direct` ran first for every seed, so its
excess over `distill` is confounded with a cold-start and order effect. The packaged
contrast is distill − direct per seed: **−24.81 s** (seed 0), **−25.06 s** (seed 1),
**−24.55 s** (seed 2), total **−74.41 s**. The 302.350 s / 227.936 s figures are per-arm
totals, not increments.

## Next

Local scores Exp 2 and returns the paired dev RPS readout, per task and with the seed mean.
Exp 3 server provisioning is in progress on Ada; its collection waits for the synthetic
endpoint smoke, isolation preflight and coordinator admission.
