# P.4 phase-2 grid — final record (396/396 sealed)

**Task ID.** `compute/20261207-04` — P.4 phase 2 grid/relaunch, Paper B mainline.
**Worker base.** `origin/main` `b9a8c6120bf8465f5019e6aad10f261c56dfb925`; queue
`origin/coord/coordinator` `4ece80428`.
**Branch.** `compute-20261207-04-p4-grid-final`; this record resumes the in-progress
`p4_phase2_grid_final_20261207/` directory from the previous round (its read-only
`drivers/collect-final.sh` was kept and run unchanged).
**Predecessors.** Launch `compute-20261206-12-p4-phase2-launch` @ `fa7ef29c`; grid STOP
`compute-20261206-12-p4-phase2-stop` @ `e0ccd42e`; grid-fix `compute-20261207-01-p4-grid-fix`
@ `34eef030`; relaunch `compute-20261207-04-p4-relaunch` @ `7abcf5d5`; hold
`compute-20261207-04-p4-grid-hold` @ `6922fb56`.
**Run identity.** Signed note `a86a3398…`; spec `184cf414…`; caller `a951e25c…`; final
preflight `b0e87eb7…`; project-signed launch commit `4b79adc3…`; output root
`trackp-p4-p2-a5-20261206-a`.
**Learning stage.** Its STOP and host-driver fix/relaunch are a separate record
(`compute-20261207-04-p4-learning-fix`, `p4_learning_fix_20261207/STOP_AND_RELAUNCH.md`); the 72
learning-curve cells are not part of this 396-cell grid count.

## Result (five lines)

- **Grid complete: 396/396 cells sealed, 0 non-null stops, 0 cells with a foreign process** at
  start or end; the released driver reached `grid.status = DONE grid+select+calibrate
  2026-12-07T18:21:23Z`.
- **All 396 record the same authorised identity:** launch commit `4b79adc3…`, spec `184cf414…`;
  `published_main` is 181 cells at `19c40f6b`, 213 at `b9a8c612`, 2 at `bb65b23d` (the two
  pre-relaunch cells); the three `main` commits differ only under `docs/`/`canon/`.
- **Attempts:** 389 `attempt-01` + exactly the 7 ratified `attempt-02` cells
  (`full/pooled/kev-4b` lr1e-05-s1/s2, lr3e-05-s0/s1/s2, lr0.0001-s0/s1), valid under
  `R1-P4-PHASE2-RETRY-A`; no `attempt-03`; the seven preserved STOP-era `attempt-01` trees carry
  no `complete.json` and are untouched.
- **Held/step device time: 116.968017 held device-h, 82.693946 step GPU-h** (sum over the 396
  sealed cells), far below the 255 GPU-h reporting threshold; no label value read.
- **`select` and `calibrate` completed for all 10 folds**: 10 `selection.json` (full sha
  `4fa03146…`, `primary_kev = kev-4b/pooled`) and 22 calibration outputs (four `full` arms plus
  both Kev arms on each other fold; hashes in `captures/calibrations.txt`).

## Cell accounting

| Fold | Cells |
|---|---:|
| `full` | 72 |
| `node:digits_mlp` | 36 |
| `node:openml_breast_w` | 36 |
| `node:openml_climate` | 36 |
| `node:openml_credit_approval` | 36 |
| `node:openml_ionosphere` | 36 |
| `node:openml_sonar` | 36 |
| `node:tabular_mlp` | 36 |
| `suite:MLAgentBench` | 36 |
| `suite:MLGym` | 36 |
| **total** | **396 = 389 attempt-01 + 7 attempt-02** |

The two pre-relaunch cells (`full/pooled/kev-0.8b-lr1e-05-s0`,
`full/pooled/kev-4b-lr1e-05-s0`) are inside the 72 full cells; the relaunch's 394 pending cells
plus those two give 396 distinct `complete.json` (report `20261207-72`). The 22
`attempt-*/calibrated/complete.json` files are calibration outputs, not extra grid cells.

## Per-cell `published_main` (card requirement)

| `published_main` | Cells | Note |
|---|---:|---|
| `19c40f6b4683b1025297370fbf7783cb3eb5621a` | 181 | authorize/base for the relaunch; later first-launch cells also recorded it |
| `b9a8c6120bf8465f5019e6aad10f261c56dfb925` | 213 | cells sealed after the `14:00Z` `R1-P4-PHASE2-RETRY-A` row; only `docs/r1/PLAN.md` differs |
| `bb65b23dffac512a2103af6a27e686eb18ac4816` | 2 | the two pre-relaunch cells |

The full per-cell table (fold, variant, arm, rate, seed, attempt, `published_main`, launch commit,
spec, held device-h, GPU UUID, start/end, stop, foreign-process counts, `complete.json` sha256) is
`captures/grid.json` (396 rows). Every row records launch commit `4b79adc3…` and spec
`184cf414…`.

## Selection and calibration (select/calibrate DONE)

| Fold | `selection.json` sha256 | `primary_kev` |
|---|---|---|
| `full` | `4fa03146c2a7f87808888615e64bc100549b0bd2c2226687ae47cb4956d342ce` | kev-4b/pooled |
| `node:digits_mlp` | `2ef281015624e15f3f5ce75902a76667069d17498d494ac4df455a87d8d31970` | kev-4b/sweep2_only |
| `node:openml_breast_w` | `f16f8c21606aabb9660550a8ff906ccd95c56ad77edc926d9da7d4daac584b45` | kev-0.8b/sweep2_only |
| `node:openml_climate` | `877561fa85657e93973a6b2aea62e40f2a843226629f3fdc07c28a28522a2a9f` | kev-4b/pooled |
| `node:openml_credit_approval` | `51a26c4c7210db6d078b1324a6215d8d522e0ccb2d05dba6abb370aebf830778` | kev-4b/sweep2_only |
| `node:openml_ionosphere` | `dca8d4da73cdc3a9e455b73b7584dd05b5f1d74f71c5038fba9f2ee42a539990` | kev-4b/sweep2_only |
| `node:openml_sonar` | `4ad1736256666269c810c2c50b1e417b32806937f6bfd0ac200040f64c0c0e2e` | kev-0.8b/pooled |
| `node:tabular_mlp` | `f6b00c6abbe29a98450b6ea31d211cd4e4b2f9ff164677034fd7a6fedbba75a7` | kev-4b/pooled |
| `suite:MLAgentBench` | `457f551a145e6fdf1acc21144ba4e4a636793ab65d344613aede72654863096f` | kev-4b/pooled |
| `suite:MLGym` | `c0918e2861408c86fac185a28ced5adb9072fc41fa52d238426bb3969165c98a` | kev-4b/pooled |

`full` `best_by_arm`: kev-0.8b/pooled, kev-4b/pooled, qwen3.5-0.8b-base/sweep2_only,
qwen3.5-4b-base/pooled. The 22 calibration output sha256 values are in
`captures/calibrations.txt`; the `run/select-*.json` and `run/calibrate-*.json` files are empty
by design (the launcher writes the JSON result through its own files), so the selection and
calibration `complete.json` hashes are the evidence. No label value was read: the record carries
aggregate dev scores, file hashes and metadata only.

## Review conditions M1–M5 (`compute/20261207-04`)

| Condition | State |
|---|---|
| M1 all-8 CUDA-order coverage | **CLOSED** (report `20261207-66`): cards 0–7, one visible device each, UUID matches the `nvidia-smi` index; production binding 8/8 PASS |
| M2 preserve STOP-era `run/` | **CLOSED**: `run.before-relaunch-20261207/` present, manifest `528441f5…`; seven preserved trees still without `complete.json` |
| M3 cost tally | corrected pre-relaunch 254.2805 plan+failed leases+smoke; live grid tally above; learning stage adds its own |
| M4 commit smoke script | **CLOSED**: `drivers/smoke-grid-fix.sh` sha `024726c4…` in the relaunch record; live copy matched |
| M5 restrict `attempt-02` | **CLOSED**: exactly the seven ratified `full/pooled/kev-4b` STOPped cells; no `attempt-03`; all other cells `attempt-01` |

## Host, capture and driver integrity

Ada `ucrtasl`, user `zli538`; run root `/data1/zli538/paperb_p4_phase2_20261206`. The grid driver
`run-grid.sh` sha `c1899933…` finished and exited after select/calibrate; tmux
`p4p2-grid-retry-20261207` (pane `2772796`, driver pid `2772800`) is gone and no grid process
remains. Read-only captures (`drivers/collect-final.sh`, resumed from the previous round):

| Capture | Content |
|---|---|
| `captures/host.txt` | host, CPU/memory, eight RTX 6000 Ada GPUs with UUIDs/driver, disk, uptime, process and tmux read |
| `captures/grid.json` | 396 rows + counts, held-time sum, attempts, `published_main`, launch/spec, foreign-process check, per-cell `complete.json` sha256 |
| `captures/status.txt` | `grid.status`/`all.status`, fit-done/fit-failures, selection hashes, calibration run files, receipts, driver hashes |
| `captures/calibrations.txt` | 22 calibration output sha256 values |

`status.txt` shows `all.status = STOP learning`; that is the **separate** learning stage stopping
after the grid had already finished, not a grid stop (`grid.status = DONE grid+select+calibrate`).
It also shows 15 `kev-4b` `attempt-01` directories without `complete.json` at capture time: the
seven preserved grid trees plus eight learning-curve cells that were running at that moment (the
learning record has the learning tally). `fit-failures.txt` is still the eight pre-relaunch lines
(md5 `9703ed9f…`), unchanged. The `gen_learning.py: syntax error` line in `status.txt` comes from
the collector running `bash -n` on a Python file; it is a collector artefact, not a driver failure
(the driver is `run-learning.sh`, checked separately).

## Review verdict

No independent review of this final grid record yet. The coordinator should route one review
covering this record together with the launch, STOP, relaunch and hold records and the learning
STOP/fix/relaunch record. Nothing here changes a signed binding; the seven `attempt-02` cells are
valid under `R1-P4-PHASE2-RETRY-A` and the seven preserved stopped trees are intact.

## What happens next

1. Independent review of the combined P.4 grid + learning records.
2. The 72 learning-curve cells continue under `p4p2-learning-retry2-20261207`; their readout is the
   next record.
3. Gemma `compute/20261207-03` stays blocked until the learning stage releases the eight Ada cards.

## Decided alone

Resumed the previous round's in-progress final-record collector unchanged, captured metadata only,
and published the final grid state without reading a label value, rerunning a cell, resuming a
directory, touching another user's process or changing any signed file. Kept the learning stage's
STOP and fix in its own record rather than folding it into this grid count.
