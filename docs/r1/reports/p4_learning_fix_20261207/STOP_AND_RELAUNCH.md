# P.4 phase-2 learning stage — STOP, host-driver path fix, relaunch

**Task ID.** `compute/20261207-04` — P.4 phase 2 grid/relaunch, Paper B mainline.
**Worker base.** `origin/main` `b9a8c6120bf8465f5019e6aad10f261c56dfb925`; queue
`origin/coord/coordinator` `4ece80428` (Gemma admission; P.4 learning stage still expected to run).
**Report parent.** `origin/coord/compute` report `20261207-72`.
**Branch.** `compute-20261207-04-p4-learning-fix`.
**Predecessors.** Launch `compute-20261206-12-p4-phase2-launch` @ `fa7ef29c`; grid STOP
`compute-20261206-12-p4-phase2-stop` @ `e0ccd42e`; grid-fix `compute-20261207-01-p4-grid-fix`
@ `34eef030`; grid relaunch `compute-20261207-04-p4-relaunch` @ `7abcf5d5`; hold
`compute-20261207-04-p4-grid-hold` @ `6922fb56`.
**Run ID, signed note, spec, caller, preflight and launch commit are unchanged.**
Note `a86a3398…`; spec `184cf414…`; caller `a951e25c…`; final preflight
`b0e87eb7…`; project-signed launch commit `4b79adc3…`; output root
`trackp-p4-p2-a5-20261206-a`.

## Result (five lines)

- **STOP 1 (launch run).** The learning stage stopped at `2026-12-07T18:21:23Z` with
  `STOP missing selection pooled`, **0 learning fits started**, no value read, after the grid,
  `select` and `calibrate` finished successfully (396/396 grid cells, 0 stops).
- **Cause.** The learning driver and `gen_learning.py` required
  `full/pooled/selection.json` and `full/sweep2_only/selection.json`; `select --fold full` writes
  one `full/selection.json` holding all eight arm/variant candidates, and the signed launcher's
  `fit --rows` reads exactly that file (`group.parent / "selection.json"`). No selection was
  missing — the check path was wrong.
- **STOP 2 (my first relaunch).** My `18:32:39Z` relaunch invoked the **top-level**
  `run-learning.sh` (the path `run-p4p2-all.sh` uses) while the fix had been installed only at
  `run/run-learning.sh`; that attempt stopped on the same old check, **0 fits**, no value read.
  The scene is preserved separately and reported rather than hidden.
- **Fix + smoke PASS.** The driver now reads `full/selection.json` once, fails closed on the same
  file through `check_learning_selection.py`, and `gen_learning.py` reads that file; the read path
  is exercised with the launch's own `p4_phase2._json`/`verify_selection`. Smoke: 8/8 candidates,
  selection sha256 `4fa03146…`, **72 pending** learning cells, 8 lane lists, `SMOKE PASS`.
- **Relaunch (attempt 3) running.** `p4p2-learning-retry2-20261207` started `18:33:40Z` on Ada;
  top-level and `run/` driver copies both hash `36d0893d…`; 8 fits run on GPUs 0–7 at
  `attempt-01`, `learning.status` = `START 2026-12-07T18:33:40Z`. No value read; held device-hours
  are tallied with the final learning readout.

## What the STOP was (attempt 1, launch run)

`run/learning.log` (preserved byte-for-byte):

```
2026-12-07T18:21:23Z learning driver start caller=/data1/zli538/paperb_p4_phase2_20261206/paper launch=/data1/zli538/paperb_p4_phase2_20261206/launch-4b79adc3
2026-12-07T18:21:23Z GLOBAL STOP missing selection pooled
```

`learning.status` = `STOP missing selection pooled 2026-12-07T18:21:23Z`; `LEARNING_GLOBAL_STOP`
touched; `run/learning/` empty; no cell with `learning_rows` non-null existed. The grid stage had
already written `grid.status = DONE grid+select+calibrate 2026-12-07T18:21:23Z`. The stage never
reached `gen_learning.py`, so the old driver's `learning-jobs.json` was never produced.

## Why the path check was wrong

| Reader | Path it uses |
|---|---|
| `select --fold full` (`p4_phase2_launch.py::select`) | `write(root / "selection.json")` → `out/<run>/full/selection.json` |
| `fit --rows` (`p4_phase2_launch.py::fit`) | `p4_phase2._json(group.parent / "selection.json")` → `out/<run>/full/selection.json` |
| old `run-learning.sh` precheck | `out/<run>/full/<variant>/selection.json` — never written |
| old `gen_learning.py` | `out/<run>/full/<variant>/selection.json` — never written |
| `calibrate` | `out/<fold>/selection.json` — correct |

Observed: `full/selection.json` sha256
`4fa03146c2a7f87808888615e64bc100549b0bd2c2226687ae47cb4956d342ce`, with
`fold = "full"`, `primary_kev = "kev-4b/pooled"` and 8 candidates; neither
`full/pooled/selection.json` nor `full/sweep2_only/selection.json` exists. So the selection was
present all along and the STOP is a host-driver defect, not a missing-evidence or authority
problem.

## STOP scenes preserved

| Scene | Location | Manifest sha256 |
|---|---|---|
| Attempt 1 (18:21:23Z) | `captures/run.learning-stop-20261207/` | `MANIFEST.sha256` (5 files) |
| Attempt 2 (18:32:39Z) | `captures/run.learning-stop-attempt2-20261207/` | `MANIFEST.sha256` (5 files) |

Each holds the untouched `learning.log`, `learning.status`, `learning-failures.txt`,
`LEARNING_GLOBAL_STOP`, the invoked `run-learning.sh` and a `DIAGNOSIS.txt`. The live scene before
either relaunch is also captured in `captures/state.txt`
(`95f068ada5b2e765293f15a332f869da4e9d6c49da551a36f59f772b54e2551f`, 91 lines) and the
`run.learning-stop-*` manifests record the per-file hashes.

## STOP 2 — my relaunch error, preserved

`run-p4p2-all.sh` calls `bash "$ROOT/run-learning.sh"` (top level). I first installed the fixed
driver at `$ROOT/run/run-learning.sh`, then launched `bash $ROOT/run-learning.sh`; the top-level
copy was still the original `9cfd0041…`, so it stopped again at `18:32:39Z` on the same check.
That attempt also started 0 fits and read no value. It is recorded as submitted in the journal
(`p4p2-learning-retry-20261207`, remote id states the immediate `rc=2`). The fix now covers the
invoked path and the `run/` copy:

| Path | sha256 |
|---|---|
| `$ROOT/run-learning.sh` (invoked) | `36d0893d4b75cc18553441bd8da726e1e1892629d2b5dfbae95d94ca17f5ab26` |
| `$ROOT/run/run-learning.sh` | `36d0893d…` (identical) |
| `$ROOT/run/gen_learning.py` and `$ROOT/gen_learning.py` | `f232ee75c7364141eb28f744d1709afccfe116a121b340deeb77ab117bbbfa09` |
| `$ROOT/run/check_learning_selection.py` | `eb34d7443a64113e9e5ae0e41699b9f487525c0179f12b33ec16905cc7608d6c` |

## The fix (host-side only; no signed file changed)

1. `drivers/run-learning.fixed.sh` (sha256 `36d0893d…`) replaces the two per-variant checks with
   `[ -f "$SEL" ]` on `full/selection.json` and a fail-closed
   `check_learning_selection.py` call before `gen_learning.py`. The rest of the driver — preflight,
   caller, entry, assets, attempt `01`, per-GPU lane lists, `CUDA_VISIBLE_DEVICES` binding before
   torch — is byte-identical to the reviewed grid-fix driver (`9cfd0041…`).
2. `drivers/gen_learning.fixed.py` (`f232ee75…`) loads `full/selection.json` once instead of
   `full/<variant>/selection.json`; the candidate lookup, 250/500/1000/2000 points, three seeds,
   cost-weighted lane assignment and skip-completed rule are unchanged.
3. `drivers/check_learning_selection.py` (`eb34d744…`) requires `fold == "full"`, all eight
   `arm/variant` candidates, one of the three rates, and three seed scores; it exits non-zero
   otherwise.
4. `drivers/smoke_learning_fix.sh` (`2cd49e09…`) and `drivers/summarise_grid.py` (`5d43bb4c…`)
   are the smoke and the grid summary driver.

No launcher, spec, note, caller, preflight, grid cell or recorded value changed. This is an
infrastructure retry with a new stage log and fresh `attempt-01` cells; no cell was resumed.

## Smoke PASS before the relaunch

`captures/smoke.out` (`SMOKE PASS`, `rc=0`, `18:32:13Z`):

- `check_learning_selection.py`: `fold=full`, 8 candidates, 8 checked,
  `primary_kev = kev-4b/pooled`.
- Launcher read path: `p4_phase2._json(out/full/selection.json)` and `verify_selection()` accept
  the selection with a completed cell's launch binding
  (`spec 184cf414…`, project-signed launch `4b79adc3…`); selection sha `4fa03146…`.
- `gen_learning.py`: **72 pending** (pooled train 1904, sweep2_only train 1311 → three points
  each), 8 lane lists totalling 72 rows, lane loads `23,23,23,23,22,22,22,22`, jobs
  `8,8,8,8,10,10,10,10`.

## Relaunch (attempt 3)

| Field | Value |
|---|---|
| Journal | intent then submitted, task `compute/20261207-04`, host `ada_server`, kind `tmux`, key `p4p2-learning-retry2-20261207` |
| Remote id | tmux session `p4p2-learning-retry2-20261207`, pane pid `404799`, driver `bash /data1/zli538/paperb_p4_phase2_20261206/run-learning.sh` |
| Start | `2026-12-07T18:33:40Z` |
| Driver | top-level `run-learning.sh`, sha `36d0893d…`; 8 worker subshells; 8 `p4_phase2_launch.py fit --rows` on GPUs 0–7 |
| Selection | `full/selection.json` sha `4fa03146…`; check output `learning-selection-check.json` |
| Job list | 72 pending; `captures/learning-jobs.json` and `captures/learning-jobs.0..7` |
| Cells | `attempt-01` under `out/<run>/full/<variant>/<arm>-lr<rate>-s<seed>-n<rows>`; none resumed |
| State snapshot | `captures/relaunch-state.txt` (`99579a2e…`) at `18:34:53Z` |
| Status at snapshot | `START 2026-12-07T18:33:40Z`; 8 fits running |

Cost: both STOP attempts started 0 fits and held **0 GPU-h**; attempt 3 was 8 fits in progress at
the snapshot. The final learning tally and paired readout are the next record.

## Review verdict

No independent review exists yet for this STOP, the two host-driver fixes, or the relaunch. The
coordinator should route one review covering this record with the final grid record
(`compute-20261207-04-p4-grid-final`), the launch/STOP/relaunch/hold records and the final
learning readout. The STOP is inside `compute/20261207-04`; no signed note or binding changed.

## What happens next

1. Monitor `run/learning-done.txt`, `learning-failures.txt`, `LEARNING_GLOBAL_STOP`,
   `learning.status`; report immediately on a STOP or when held device-h passes 255.
2. When all 72 learning cells are sealed, deliver the learning-curve readout (per-point paired
   scores, missing cells, held/active GPU-h) for review.
3. Gemma `compute/20261207-03` stays blocked until the learning stage releases the eight Ada
   cards, per its admission condition.

## Decided alone

Treated the learning-stage path mismatch as a host-driver infrastructure failure, preserved both
STOP scenes, fixed only the host driver/generator paths, smoked the exact read path, and relaunched
the never-attempted 72 cells at `attempt-01` under the same signed launch. Did not edit the
launcher, spec, note, caller, preflight or any cell; did not touch another user's process; read no
label value. Reported my own wrong-path relaunch as a second STOP rather than omitting it.

## Follow-up on the exports-recheck MINOR-A (7 Dec 2026)

The three evidence files that this record's `MANIFEST.sha256` already listed but `.gitignore`
had kept out of the commit are now committed: `captures/smoke.out` (`dd91e1ba…`) and the two
STOP `learning.log` files (`69aff608…`, `19b1b5b7…`). Each STOP directory also gains a
`MANIFEST.relpaths.sha256`, a relative-path copy of its five manifest entries, verified with
`sha256sum -c` from that directory. The top-level `MANIFEST.sha256` is regenerated and lists
every committed file except itself. No STOP, driver, cell or value changed; no rerun.
