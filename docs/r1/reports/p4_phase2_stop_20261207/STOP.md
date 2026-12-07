# P.4 phase 2 / A5 grid — STOP at the per-cell CUDA visibility check

**Task ID.** `compute/20261206-12` — P.4 phase 2 / A5 launch on Ada.
**Base SHA.** `origin/main` `bb65b23dffac512a2103af6a27e686eb18ac4816`.
**Launch record.** `compute-20261206-12-p4-phase2-launch` @
`fa7ef29c3d6149fbf864de4821bfe48d2c46e3c2` (the launch record is still awaiting its independent review).
**This record.** Branch `compute-20261206-12-p4-phase2-stop`; the tip is the commit that adds this file
(the worker report on `coord/compute` carries the exact tip).
**Run ID.** `trackp-p4-p2-a5-20261206-a` on Ada, tmux `p4p2-grid-20261207` (pane pid `1412272`).

## Result (five lines)

- **STOP.** Seven of the eight grid lanes failed closed at `run._check_cuda_card` with
  `CUDA does not expose exactly the leased GPU` at `23:42:26Z`, before any model load or training.
- **One cell is complete.** `full/pooled/kev-0.8b-lr1e-05-s0/attempt-01`: `0.131006574` step GPU-h,
  `0.186675419` held device-h, `stop: null`.
- **One lane is still active.** `full/pooled/kev-4b-lr1e-05-s0/attempt-01` (GPU 0, pid `1516666`), started
  `23:42:25Z`; at `00:12Z` it had 230 step rows, `0.3876` step GPU-h, about `0.50` held device-h. It is a
  valid in-progress cell; the grid has not been killed.
- **The grid is globally stopped.** `run/GLOBAL_STOP` exists; seven `STOP fit … rc=2` lines are in
  `run/fit-failures.txt`; 387 cells remain pending. `run/all.status` and `run/grid.status` still say
  `START` only because the active lane has not returned; when it does, `run-grid.sh` writes
  `STOP grid rc=2` and exits 2. **No select, calibrate or learning-curve step has run.**
- **No value read.** No prediction, training row, dev metric or label was copied off Ada. The record
  contains counts, device metadata and hashes only.

## Timeline

| UTC | Event |
|---|---|
| 23:24:18Z | `full/pooled/kev-0.8b-lr1e-05-s0/attempt-01` finishes `EXIT=0`; accepted as the first grid cell (`0.186675419` held device-h). |
| 23:25:15Z | `run-p4p2-all.sh` starts; `run-grid.sh` builds the admitted folds. |
| 23:42:10Z | Builds finish; `gen_jobs.py` reports 395 pending fits; eight lanes start. |
| 23:42:25Z | Eight `lease-start.json` files are written; the leased cards are empty of foreign processes. |
| 23:42:26Z | Seven lanes STOP with `CUDA does not expose exactly the leased GPU`; the eighth (GPU 0) continues. |
| 00:12Z | GPU 0 is at 230 step rows; `GLOBAL_STOP` is set; no other lane is running. |

## Exact failure

The stop is raised in `r1/c3/train/run.py`:

```python
def _check_cuda_card(uuid: str) -> None:
    ...
    actual = str(torch.cuda.get_device_properties(0).uuid) if torch.cuda.device_count() == 1 else ""
    ...
    if f"GPU-{actual.removeprefix('GPU-')}" != uuid:
        raise TrackPStop("CUDA does not expose exactly the leased GPU")
```

The seven failed attempts have no `stage_s/`, no `predictions.json` and no `complete.json`; their
`lease-receipt.json` records `stop_class: "pending_disposition"` and `other_processes_start/end` of
zero. The failed cells are the seven `full/pooled/kev-4b` cards other than `lr1e-05-s0`:

`kev-4b-lr1e-05-s1/s2`, `kev-4b-lr3e-05-s0/s1/s2`, `kev-4b-lr0.0001-s0/s1`.

## Diagnosis (read-only, outside the evidence tree)

The full fit path binds the card too late. `fit_lease()` sets
`os.environ["CUDA_VISIBLE_DEVICES"] = uuid` at line 306, but the process has already run
`assets_and_runtime()`; `run.check_environment()` there imports torch/transformers/peft and initializes
CUDA with all eight cards visible. The later variable assignment cannot change that context.

Reproduction, all on Ada with a temporary output root outside `out/`:

1. `fit_lease` alone, one fresh process per GPU 1–7: **PASS** on every card.
2. Full reviewed `fit` command on GPU 1, no `CUDA_VISIBLE_DEVICES` exported before the process:
   **the same STOP**, `CUDA does not expose exactly the leased GPU`.
3. `run.check_environment(config)` followed by `fit_lease(config, "1", …)`: **FAIL**; a control that
   loads the phase-2 data and calls `fit_lease` without the environment probe **PASSes**. The probe is
   the trigger.
4. Full reviewed `fit` command on GPU 2 with `CUDA_VISIBLE_DEVICES=2` exported **before** the process:
   the lease check **passes** and model loading starts (the 30 s diagnostic timeout then killed it; no
   training result).

This isolates a launcher/CUDA-visibility defect, not a data, authority or arm problem. It does not
explain why exactly one of the eight simultaneous lanes passed; that lane is consistent with a timing
race in the pre-lease CUDA initialization and is not evidence that the multi-lane launch works.

**Candidate fix, not applied.** Export `CUDA_VISIBLE_DEVICES=$GPU` in `run-grid.sh` before invoking
`$PY` (or otherwise bind the card before any torch/transformers import); `fit_lease()` then resolves
the visible index to the UUID and the check passes. This changes the reviewed launcher, so it needs an
independent review and a new attempt/launch record. The worker did not patch the launch checkout, the
signed spec, the note or the production run.

## Accounting

| Item | Step GPU-h | Held device-h |
|---|---:|---:|
| Completed `kev-0.8b` cell | 0.131006574 | 0.186675419 |
| Seven failed leases (7 × 0.000104013) | 0 | 0.000728091 |
| Active `kev-4b` lane at 00:12Z | 0.3876 | ≈0.50 |
| **Total to 00:12Z** | **≈0.519** | **≈0.687** |

The signed stage threshold is 255 held GPU-h; this is a report, not a stop. The run is far below it.

## Authority and bindings

| Field | Value |
|---|---|
| Signed note | `docs/r1/authorizations/trackp_p4_phase2_20261206.md` sha256 `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Decision row | `R1-P4-PHASE2-A5-LAUNCH`, published `14c48b21`; main at `bb65b23d` |
| Launch spec | sha256 `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Project-signed launch commit | `4b79adc34be97353213ea36217c6b3340f44c43f` |
| Data caller | `a951e25c430c5626786829f87417dbf76c32fe60` (clean) |
| `DATA_SPEC.json` | sha256 `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| Final preflight | sha256 `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` (14/14 guard PASS) |
| First-cell hashes | `best_tree_sha256 c5d50921…`, `prediction_sha256 39594c34…`, `suites_sha256 5ec6df00…` |
| Launch record tip | `fa7ef29c3d6149fbf864de4821bfe48d2c46e3c2` |

## Evidence files

`captures/status-and-grid-log.txt` (raw statuses, seven failure lines, grid-log tail),
`captures/grid-events.txt` (build/fit events), `captures/failed-attempt-lease-receipt.json`
(a representative failed lease), `captures/running-attempt-lease-start.json`, and
`captures/first-cell-complete.json` (hashes only). `MANIFEST.sha256` lists every file in this record.

## Jobs, journal and duplication

The grid was already recorded: `intent` at `23:24:54Z`, `submitted` at `23:25:06Z`, task
`compute/20261206-12`, host `ada_server`, kind `tmux`, key `p4p2-grid-20261207`, pane pid `1412272`.
There is one tmux session and one grid driver; no HTCondor job, no second host, no duplicate. The
active lane is the only process; the seven failed attempt directories are preserved and must not be
rerun under `attempt-01`.

## Tests and review

- This unit is records-only: no code, spec, note, pin or input changed. The full `r1/tests` suite is
  not implicated; `bash -n` and the driver hashes were already recorded in the launch record.
- **Independent review pending.** The launch record `fa7ef29c` is still pending its review, and this
  STOP record is a new unit. The worker cannot self-approve. The coordinator should route a fresh
  reviewer for this record, and a separate reviewer for any launcher fix.
- `STOP` is a result: the failed cells are kept, not worked around.

## What happens next

1. The next round looks up tmux `p4p2-grid-20261207`, `run/all.status`, `run/grid.status`,
   `run/fit-failures.txt`, `run/GLOBAL_STOP` and the GPU 0 cell. It must not resubmit the grid.
2. When GPU 0 finishes, `run-grid.sh` writes `STOP grid rc=2` and exits. The completed 4B cell (if
   `complete.json` is present and `stop: null`) is a valid cell; the seven failed attempts stay sealed
   as failed pre-training attempts.
3. Coordinator/author decision: a reviewed launcher fix (bind the card before the process/imports)
   plus a new attempt for the seven cells is the recommended route. If the fix changes the reviewed
   launcher, a new launch record and possibly a new signed binding are required; the old directory is
   not resumed. A decision to stop and rebind the stage is equally valid.
4. Until that decision, the A5 artifacts needed by the arms freeze are incomplete. No other Compute
   card is runnable this round.

## Decided alone

Preserved the seven failed attempts instead of rerunning them; kept the valid GPU 0 lane running;
ran the diagnosis only in temporary output roots outside evidence; did not patch the reviewed
launcher or the signed checkout; recorded the STOP on its own branch so the launch-record review tip
does not move. No signed condition, cap, host binding, input or pin changed. No sealed value was read.
