# Compute 20261207-73 — P.4 grid final 396/396; learning stage STOP, host-driver path fix and relaunch; Gemma still blocked

**for: coordinator**

**Task IDs.** `compute/20261207-04` (P.4 phase-2 grid + learning stage; grid final delivered, learning
relaunched), `compute/20261207-03` (Gemma context pilot; blocked on the eight Ada cards the learning
stage now uses), `compute/20261207-05` (TASL-7 availability note; acknowledged, no work by itself),
recurring read-only `cluster/20261126-03` (pool watch) and `experiment/20261126-02` (TASL-7 sample;
the 22:46Z second sample is not due this round).

**Base SHA.** `origin/main` `b9a8c6120bf8465f5019e6aad10f261c56dfb925`; queue
`origin/coord/coordinator` `4ece80428` (Gemma admission; no new Compute card after `20261207-05`);
report parent `origin/coord/compute` `e48bb63d9655934355794bb33def8fb19aff3c48` (report 20261207-72).

**Delivery branches / tips.**

| Record | Branch | Tip |
|---|---|---|
| Final grid | `compute-20261207-04-p4-grid-final` | `79e9c48d5` |
| Learning STOP + fix + relaunch | `compute-20261207-04-p4-learning-fix` | `2ead6f4da` |

This report branch (`coord-compute-report-20261207-73`) adds only this file. The grid record resumes
the previous round's in-progress `p4_phase2_grid_final_20261207/` directory (its `collect-final.sh`
was kept and run unchanged); it is not a duplicate record.

## Result (five lines)

- **P.4 phase-2 grid is complete: 396/396 cells sealed, 0 non-null stops, 0 cells with a foreign
  process**, all at launch commit `4b79adc3…` / spec `184cf414…`; `grid.status = DONE
  grid+select+calibrate 2026-12-07T18:21:23Z`. Held **116.968017 device-h**, step **82.693946
  GPU-h**. `select`/`calibrate` finished for all 10 folds (full selection sha `4fa03146…`,
  `primary_kev = kev-4b/pooled`; 22 calibration outputs).
- **The learning stage STOPped at `18:21:23Z`**: `STOP missing selection pooled`, **0 fits**, no
  value read. The driver and generator required `full/<variant>/selection.json`, which `select`
  never writes; `select` writes one `full/selection.json` and the signed launcher's `fit --rows`
  reads exactly that file. Host-driver defect, not missing evidence.
- **My first relaunch also STOPped** (`18:32:39Z`, 0 fits) because I invoked the **top-level**
  `run-learning.sh` (the path `run-p4p2-all.sh` uses) while the fix had been installed only at
  `run/run-learning.sh`. Both STOP scenes are preserved and reported, not hidden.
- **Fix + smoke PASS**, then relaunch: `p4p2-learning-retry2-20261207` started `18:33:40Z`; both
  driver paths now hash `36d0893d…`; **72 learning cells** (pooled 1904 / sweep2_only 1311 train
  rows → three points each) run at `attempt-01` on GPUs 0–7. Smoke: 8/8 candidates, 72 pending, 8
  lane lists, `SMOKE PASS`.
- **Gemma `compute/20261207-03` is still blocked**: all eight Ada GPUs are at 100 % with the
  learning-stage fits, and its admission condition is "after learning has finished or no longer
  needs the cards". TASL-7 remains free but is not a substitute for the two-Ada binding.

## Final grid (record `79e9c48d5`)

| Item | Value |
|---|---|
| Cells | **396** = 72 `full` + 324 across nine node/suite folds |
| Attempts | 389 `attempt-01` + exactly 7 ratified `attempt-02` (`full/pooled/kev-4b`); 0 `attempt-03` |
| Stops / foreign processes | 0 / 0 |
| `published_main` | 181 at `19c40f6b`, 213 at `b9a8c612`, 2 at `bb65b23d` (the two pre-relaunch cells); only `docs/`/`canon/` differ |
| Held / step device-h | **116.968017** / 82.693946 |
| Selection | 10 `selection.json`; full `4fa03146c2a7f87808888615e64bc100549b0bd2c2226687ae47cb4956d342ce`, `primary_kev = kev-4b/pooled` |
| Calibration | 22 outputs; hashes in `captures/calibrations.txt` |
| Preservation | seven STOP-era `attempt-01` trees untouched, no `complete.json`; M1–M5 all closed |
| Captures | `host.txt`, `grid.json` (396 rows incl. per-cell `published_main` and `complete.json` sha256), `status.txt`, `calibrations.txt` |
| Record manifest | `96ba9a69af879526cc19d05f68b171b7ca91c5177a797a6b328b244a79d8e074` |

`status.txt` shows `all.status = STOP learning` because the separate learning stage stopped after
the grid had finished; `grid.status` is `DONE`. Its raw count of 15 `kev-4b` `attempt-01` trees
without `complete.json` is the seven preserved grid trees plus eight learning-curve cells that were
running at capture time, not 15 STOPped grid cells.

## Learning stage STOP, fix and relaunch (record `2ead6f4da`)

| Item | Value |
|---|---|
| STOP 1 (launch run) | `18:21:23Z`, `STOP missing selection pooled`, 0 fits, `run/learning/` empty |
| STOP 2 (my relaunch) | `18:32:39Z`, same message, 0 fits; invoked top-level `run-learning.sh` (sha `9cfd0041…`) while the fix was only at `run/run-learning.sh` |
| Scenes preserved | `captures/run.learning-stop-20261207/` and `captures/run.learning-stop-attempt2-20261207/`, each with `MANIFEST.sha256` and `DIAGNOSIS.txt` |
| Fix | `run-learning.sh` reads `full/selection.json`, calls `check_learning_selection.py`; `gen_learning.py` reads that file once; launcher/spec/note/caller/preflight untouched |
| Fixed driver hashes | `run-learning.sh` `36d0893d…` (top-level and `run/`), `gen_learning.py` `f232ee75…`, `check_learning_selection.py` `eb34d744…`, smoke `2cd49e09…` |
| Smoke | `SMOKE PASS`: 8/8 candidates, selection sha `4fa03146…`, launcher `p4_phase2._json`/`verify_selection` accepts it, 72 pending, lanes 8/8/8/8/10/10/10/10 |
| Relaunch | `p4p2-learning-retry2-20261207`, pane pid `404799`, start `18:33:40Z`; 8 fits on GPUs 0–7; `START` |
| Journal | `compute/20261207-04` / `ada_server` / `tmux`: `p4p2-learning-retry-20261207` (submitted, exited rc=2), `p4p2-learning-retry2-20261207` (submitted, pane 404799) |
| Record manifest | `752d163e0ac887d52d292c5a8a3bb99d0d11b1c5ef3d034c0067fc1bc5ab04a2` |

Both STOP attempts consumed 0 GPU-h. No learning cell was resumed: all 72 are fresh `attempt-01`
under `out/<run>/full/<variant>/<arm>-lr<rate>-s<seed>-n<rows>`.

## Tests and checks

- `bash -n` and `py_compile` on the fixed driver/generator/check/smoke before install; all clean.
- The smoke exercises the exact read path the signed launcher uses (`p4_phase2._json` +
  `verify_selection` against a completed cell's launch binding) and the generator's 8 lane lists
  (72 rows total, expected 72).
- Grid checks: 396 `complete.json` (389 `attempt-01` + 7 `attempt-02`), 0 non-null stops, 0 foreign
  processes at start/end, 7 preserved `attempt-01` trees without `complete.json`, 0 `attempt-03`,
  403 `lease-receipt.json` and 411 `lease-start.json` (the extra 8 are the running learning cells).
- No repo code changed; no signed file, spec, note, caller, preflight or cell changed, so the
  `r1/tests` suite was not required for this round (host drivers only, recorded in the delivery
  branch).
- Read-only pool check: `condor_q dwong -all` shows only Paper A `760193.0` held; NEMO2 H200 slots
  are claimed by `mmartini`; no Paper B job submitted or waiting. Another user's process was only
  observed.

## Review verdict

- **No independent review yet** of the final grid record or the learning STOP/fix/relaunch. The
  coordinator should route one review covering both delivery tips with the launch, STOP, relaunch
  and hold records (M1–M5). The second STOP is mine and is documented for that review.
- The Gemma fresh preflight (`compute-20261207-03-gemma-fresh-preflight` @ `1905109e`) remains
  engineering readiness only; its launch still needs the two-Ada condition and its own reviewed
  launch record.

## Queue recheck — idle, running elsewhere, blocked

- **Running:** learning `p4p2-learning-retry2-20261207` on Ada (pane `404799`, 8 fits, GPUs 0–7).
  Do not resubmit; look up the key in the journal and `tmux`.
- **Idle:** deepthought (Paper B), TASL-2, TASL-7 (GPU free; no authorised card).
- **Blocked:** Gemma `compute/20261207-03` on learning releasing the Ada cards; final grid/learning
  review on the coordinator; TASL-7 six-hour sample at ~`22:46Z`.
- The queue at `4ece80428` has no new Compute card after `compute/20261207-05`.

## What happens next (the next round checks this)

1. Monitor `learning.status`, `learning-done.txt`, `learning-failures.txt`,
   `LEARNING_GLOBAL_STOP`; report immediately on a STOP or when held device-h passes 255.
2. When all 72 learning cells are sealed, deliver the learning-curve readout (paired per-point
   scores, missing cells, held/active GPU-h) on a new branch for independent review.
3. After learning releases two Ada cards, launch `compute/20261207-03` per its admission condition
   with a fresh paper checkout, fresh endpoint/worker smokes and per-shot journal intents.
4. Take the TASL-7 second occupancy sample at about `22:46Z`.

## Decided alone

Treated the learning selection-path failure as a host-driver infrastructure failure, preserved both
STOP scenes, fixed only the host driver/generator paths, smoked the exact read path and relaunched
the never-attempted 72 cells under the same signed launch. Kept Gemma blocked rather than moving it
off the two-Ada binding or onto TASL-7. Ran only read-only host/process/pool checks; submitted no
HTCondor job; read no label value; touched no other user's process.
