# Independent tier-E review: P.4 phase-2 grid CUDA-visibility driver fix, smoke and relaunch plan

**Candidate.** Branch `compute-20261207-01-p4-grid-fix`, tip `34eef030706f17917383c800f427ddb4f5c91be8`
(one commit on `c163f9c2`; 52 files added, all under `docs/r1/reports/p4_phase2_grid_fix_20261207/`).
**Card.** `tasks/compute/20261207-01-p4-grid-cuda-fix.md` on `coord/coordinator`.
**Context read.** STOP record `compute-20261206-12-p4-phase2-stop` @ `e0ccd42e` (`STOP.md`,
`captures/fit-diagnostic.txt`, `captures/grid-events.txt`); launch record
`compute-20261206-12-p4-phase2-launch` @ `fa7ef29c` (`launch/run-grid.sh`, `run-learning.sh`,
`run-p4p2-all.sh`, `gen_jobs.py`); signed note `docs/r1/authorizations/trackp_p4_phase2_20261206.md`
and PLAN row `R1-P4-PHASE2-A5-LAUNCH` on `main`; `LAUNCH_HANDOFF.md`; the signed launcher
`r1/scripts/htcondor/trackp_p4/p4_phase2_launch.py` at `4b79adc3`; `r1/c3/train/run.py` and
`r1/scripts/htcondor/trackp_p4/p4_direct.py` at the data caller `a951e25c`; `AUTHOR.md` on
`coord/coordinator` (7 Dec 01:45 retry-disposition item).
**Method.** Committed bytes only, in a fresh scratch clone; no host access. Code paths were read, hashes
and the manifest recomputed, the driver diff regenerated, `bash -n` rerun.

## Verdict summary

The fix is correct, minimal and host-side only. With `CUDA_VISIBLE_DEVICES=$GPU` exported in the
backgrounded per-GPU worker before the launcher starts, the signed launcher's own checks bind the
physical `nvidia-smi` card and fail closed on any index/UUID disagreement; no cell can train on a card
other than the one it leased, and the lease receipt records the right physical index and UUID. The
smoke evidence (three full fits, two of them concurrent on GPUs 2 and 3) is committed and consistent.
The relaunch plan gives the seven stopped cells `attempt-02`, preserves their `attempt-01`
directories, skips the two completed cells and keeps the selector's one-completed-attempt rule. The
manifest verifies and is complete. The findings below are operational and accounting gaps to close in
the relaunch card; none affects result integrity.

## Check 1 — scope of the change

- `git show --stat 34eef030` lists only new files under `docs/r1/reports/p4_phase2_grid_fix_20261207/`.
  No file under `r1/`, `docs/r1/authorizations/`, `docs/r1/PLAN.md` or the launch proposal changed.
- `p4_phase2_launch.py` blob `ee778331…` and `p4_phase2_spec_20261206.json` blob `06dd480d…` are
  identical at `4b79adc3`, at the candidate tip and on `main` `f8c632f6`. The signed note on `main`
  hashes to `a86a3398…`, as bound.
- The committed originals `drivers/run-grid.sh` (`cac252d1…`) and `drivers/run-learning.sh`
  (`36e9f696…`) are byte-identical to the launch record's `launch/run-grid.sh` and
  `launch/run-learning.sh`. Regenerating `diff -u` between originals and `*.fixed.sh` reproduces
  `drivers.diff` exactly: one hunk in `run-learning.sh` (the export), one in `run-grid.sh` (export plus
  attempt selection). `bash -n` passes for both fixed files. Fixed hashes match the record
  (`c1899933…`, `9cfd0041…`) and `captures/driver-install.txt`.

**Result: PASS.**

## Check 2 — card binding with the export

Code path (launcher `4b79adc3`, `run.py` at `a951e25c`):

1. The worker is started with `worker "$i" … &`, so each lane is its own subshell; the `export` reaches
   only that lane's `$PY` children and does not leak into the parent's later `select`/`calibrate`
   calls or into other lanes.
2. The process starts with `CUDA_VISIBLE_DEVICES=N` (a physical index string). Any CUDA initialisation in
   `assets_and_runtime()` → `run.check_environment()` now sees exactly one device: CUDA ordinal `N`
   under the inherited `CUDA_DEVICE_ORDER` (the launcher never changes that variable).
3. `fit_lease()` calls `run._leased_card(gpu="N", visible="N")`. Because `visible` matches `GPU_INDEX`,
   `_cuda_uuid_for_visible_index()` launches a child Python with the same environment and reads the
   UUID of the single CUDA-visible device. `selector = "N"` (the `--gpu` value) is resolved by
   `nvidia-smi --query-gpu=index,uuid --id=N`, i.e. by the NVML/physical index. The function then
   requires the CUDA-side UUID to equal the NVML UUID for index `N`; otherwise
   `TrackPStop("selected GPU disagrees with CUDA_VISIBLE_DEVICES")` before any lock or lease.
   `--gpu` therefore stays the physical index, and the driver passes the same `$GPU` value to both, as
   the record says.
4. The lock is `lock_dir/gpu{index}.lock` with the physical index (unchanged namespace; `flock` is
   `LOCK_EX | LOCK_NB`). `p4_direct.query_card(index)` must return the same UUID, the reviewed card
   class and the free-memory floor. Then `CUDA_VISIBLE_DEVICES` is set to the UUID and
   `_check_cuda_card(uuid)` requires `device_count() == 1` with device-0 UUID equal to the lease UUID.
   Whether the process's CUDA context was created under the index mask (step 2) or later under the UUID
   mask, it is the same physical card, so the check passes; any mismatch fails closed.
5. `lease-start.json` / `lease-receipt.json` / `complete.json.lease` record the physical `gpu_index`, the
   UUID, the lock path and the device row from `nvidia-smi --id=index`.

Consequences: a cell cannot train on a card other than its leased one, nor on a card leased to another
lane (distinct physical index → distinct lock → distinct UUID check). If CUDA's default ordering were
to differ from NVML's for some index, that lane would STOP, not misbind (see MINOR-1 for the
operational cost of that). The committed smoke receipts agree with `host-start.txt`: GPU 1 →
`GPU-aa340032…`, GPU 2 → `GPU-f439cca8…`, GPU 3 → `GPU-5d61f1bc…`, locks `gpu1/2/3.lock`, zero foreign
processes at start and end, `stop: null`.

**Result: PASS.**

## Check 3 — smoke

- Root `…/smoke-gridfix-20261207` (outside `out/`); same caller, preflight, harness, assets and signed
  launch commit (`complete.json.launch.project_signed_launch_commit = 4b79adc3…`,
  `spec_sha256 = 184cf414…`).
- Single lane: `node:digits_mlp/pooled/kev-0.8b-lr1e-05-s0`, GPU 1, 00:47:15–00:51:21Z.
- Concurrent lanes: `node:openml_sonar/…` on GPU 2 and `node:tabular_mlp/…` on GPU 3, both
  `lease-start` at 00:53:24Z, ending 00:57:40Z and 00:57:36Z (overlapping held windows). Both rc 0,
  both passed `_check_cuda_card` (the pre-model-load point where production failed), loaded weights,
  trained and wrote `complete.json` with distinct tree/prediction/suites hashes.
- `smoke.log` records `cuda_visible=N` per fit; per-fit stderr shows weight loading and no STOP.
- STOP diagnostic 2 (same full `fit`, GPU 1, no export → the same STOP) is the negative control; with it
  the smoke shows the failure is removed by the export. The original failure was deterministic
  (diagnostic 2 failed in a single lane), so the single-lane PASS is the decisive result and the
  two-lane run shows lane independence.
- Smoke totals match `smoke-summary.json`: 0.13128 step GPU-h, 0.20969 held device-h.

**Result: PASS**, with MINOR-4 (smoke script not committed) and MINOR-1 (probe coverage).

## Check 4 — relaunch plan

- `gen_jobs.py` skips any cell with an `attempt-*/complete.json`; the two completed cells
  (`kev-0.8b-lr1e-05-s0`, `kev-4b-lr1e-05-s0`, both GPU 0, `stop: null`, zero foreign processes) are not
  repeated, and `fit_attempt()` independently refuses a cell that already has a completed fit.
- Grid size 2×4×9 (full) + 9×2×2×9 (other folds) = 396; 396 − 2 = **394** pending; 394 − 7 = **387**
  at `attempt-01`. Matches the record.
- The driver's `CELL` path uses `${RATE}` from `gen_jobs.py`, which writes `str(rate)`
  (`1e-05`, `3e-05`, `0.0001`); the launcher names cells with `f"{rate:g}"`, which gives the same
  strings, and both map `:` to `-`. `captures/attempt-selection.txt` shows exactly the seven stopped
  cells choosing `attempt=02` on the real tree.
- The launcher writes into `cell/attempt-02` only (`out.mkdir()` without `exist_ok`), so `attempt-01`
  of each stopped cell is untouched. A second failure at `attempt-02` would make a rerun hit
  `FileExistsError` → STOP rc 2, not an overwrite; this matches the proposed disposition of one retry
  per cell.
- Selector: `completed_attempt()` requires exactly one `attempt-*/complete.json`; `attempt-01` of a
  stopped cell has none, so a successful `attempt-02` leaves exactly one.
- Run ID, grid, rates, seeds, arms, folds, budgets and the 255 threshold live in the signed launcher and
  are unchanged; the driver diff touches only the export and the attempt value. Retry is gated on the
  author's confirmation of the disposition (pending `AUTHOR.md` item, 7 Dec 01:45) and a coordinator
  card, as the handoff requires ("retry only under its signed disposition").

**Result: PASS**, with MINOR-2 (driver logs in `run/` are overwritten), MINOR-3 (cost arithmetic) and
MINOR-5 (attempt rule broader than the disposition).

## Check 5 — manifest and committed files

`shasum -a 256 -c MANIFEST.sha256`: 51/51 OK. The manifest lists every file in the record directory
except itself; no extra or missing file. Every file the record cites (`captures/attempt-selection.txt`,
`cuda-probe.txt`, `driver-install.txt`, `production-after.txt`, `grid-before/…`, `smoke/…`,
`drivers/…`) is committed, except the smoke script (MINOR-4).

**Result: PASS.**

## Findings

### BLOCKING

None.

### MAJOR

None.

### MINOR

1. **CUDA ordinal vs NVML index verified on three of eight cards; the record overstates the probe.** The
   fix relies on CUDA ordinal `N` (default `CUDA_DEVICE_ORDER`) being NVML index `N`.
   `captures/cuda-probe.txt` shows indices 1, 2, 3 only and no `CUDA_DEVICE_ORDER` variant, while
   RECORD §Fix says the probe "passed for index 1 and index 3 with and without
   `CUDA_DEVICE_ORDER=PCI_BUS_ID`". STOP diagnostic 1 bound by UUID and does not test ordering. A
   mismatch on 0 or 4–7 would fail closed (no misbinding), but `fit()` creates `attempt-02` before
   `fit_lease()`, so such a lane would use up the one retry and stop the grid again. Before the
   relaunch, either run the same read-only probe on all eight indices and commit it, or also export
   `CUDA_DEVICE_ORDER=PCI_BUS_ID` in the worker (host-side only; matches `nvidia-smi` order). Also
   correct the RECORD sentence to match the capture.
2. **Relaunching overwrites part of the STOP-era `run/` tree.** RECORD step 2 says to keep `run/` as it
   is, but the fixed `run-grid.sh` writes to the same `$RUN`: it removes `GLOBAL_STOP`, overwrites
   `grid.status`, `all.status` (via `run-p4p2-all.sh`), `authorize-grid.json`, `jobs.json`, `jobs.0–7`
   and, for the seven retried cells, `run/fits/<TAG>.json` / `<TAG>.stderr` (the TAG has no attempt
   component). Those per-cell stderr files hold the original `STOP:` lines and are not in either
   committed record. The `attempt-01` lease receipts (which carry the stop message) survive, so this
   is a provenance gap, not lost evidence of a result. The relaunch card should first copy `run/` to a
   dated sibling (for example `run-stop-20261207/`, `cp -a`) and record its hash list.
3. **Cost arithmetic.** RECORD step 7 says the 0.687 held device-h "spent by the stopped lanes is
   additional" and projects about 254.76 held device-h. The 0.687 is the STOP record's 00:12Z
   snapshot total, which includes the completed `kev-0.8b` cell (0.1867) and the then-running
   `kev-4b-lr1e-05-s0` (≈0.50, finally 0.790) — both roster cells. The off-roster production cost of
   the seven failed leases is 7 × 0.000104 ≈ 0.0007 held device-h. Separately, the smoke used 0.2097
   held device-h (plus STOP diagnostics) that the record does not add to the stage tally. The handoff
   asks for stopped-attempt costs to be reported separately; the relaunch record should report roster
   actuals, stopped-lease cost and smoke/diagnostic cost as separate lines. The direction of the error
   is conservative and 255 is a reporting threshold (R1-NO-TIMEOUT), so this changes no decision.
4. **Smoke script not committed.** RECORD cites its sha256 (`024726c4…`) but the bytes are not in the
   record, so a reviewer cannot confirm that the smoke invoked the launcher exactly as the fixed
   worker does (same flags, export placement, `-IB`). `smoke.log` (`cuda_visible=N`) and the receipts
   make this very likely; commit the script with the relaunch record.
5. **The attempt rule in the driver is broader than the proposed disposition.** The disposition covers
   "infrastructure STOPs before model load", once per cell. The fixed `run-grid.sh` picks
   `attempt-02` for any cell whose `attempt-01` lacks `complete.json`, whatever the stop class. Today
   that is exactly the seven CUDA STOPs, but if the relaunch itself stops (for example an arm OOM on a
   fresh `attempt-01`) and the same driver is started again, that cell would retry at `attempt-02`
   automatically, which goes against RECORD step 6 ("do not retry it without a new disposition"). Either
   limit the rule to the seven listed cells (or to receipts whose `stop` is
   `CUDA does not expose exactly the leased GPU`), or have the relaunch card retire the `.fixed` attempt
   logic after this relaunch.

### NIT

1. The smoke exercised `kev-0.8b` only; the seven retried cells are `kev-4b` with gradient checkpointing.
   This is acceptable because the defect is before model load and `kev-4b-lr1e-05-s0` completed under
   the original driver.
2. The candidate is based on `c163f9c2`, not the current `main` (`f8c632f6`); it adds new files only, so
   it merges cleanly. Cells will record whatever `published_main` the data caller resolves at fit time
   (`bb65b23d` for the first two, `c163f9c2` in the smoke). This is launcher-designed and the selector
   does not compare it, but the relaunch record should list the `published_main` values seen.
3. Step 4 says to clear `run/GLOBAL_STOP` "only as part of the relaunch"; the driver already does
   `rm -f "$GLOBAL_STOP"` at start, so that happens automatically when the card starts it.
4. A pre-lock CUDA context: with the export, `check_environment()` may create a context on card `N`
   before `gpu{N}.lock` is taken. The grid's one-lane-per-card design makes this harmless, and it
   touches only one card instead of eight as before; noted for completeness.

## Conditions for the relaunch card (from the findings)

Before the production relaunch: (a) cover all eight indices with the probe or export
`CUDA_DEVICE_ORDER=PCI_BUS_ID` (MINOR-1); (b) snapshot `run/` (MINOR-2); (c) keep the seven-cell scope
of `attempt-02` (MINOR-5); (d) report costs as separate lines (MINOR-3) and commit the smoke script
(MINOR-4). None of these needs a change to the signed launcher, spec, note, caller or any repository
code.

FINAL VERDICT: ACCEPTED WITH MINORS @ 34eef030706f17917383c800f427ddb4f5c91be8
