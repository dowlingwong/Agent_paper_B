# P.4 phase-2 grid — CUDA-visibility driver fix, smoke and relaunch plan

**Task ID.** `compute/20261207-01` — P.4 phase 2 grid: CUDA-visibility driver fix, smoke and relaunch prep
(Paper B mainline).
**Base.** `origin/main` `c163f9c2dc707b6f031f57713f1be46113ac0328`; queue
`origin/coord/coordinator` `5f0e819b825379835495d4637922d500a74019ea` (card sha256
`a26287f6d51bf495617087cb973287ba645035c378b622520da91e7ef214e9fc`).
**Predecessor.** STOP record `compute-20261206-12-p4-phase2-stop` @
`e0ccd42ede6428b640c242999e68ba83ef8d3846`; launch record
`compute-20261206-12-p4-phase2-launch` @ `fa7ef29c3d6149fbf864de4821bfe48d2c46e3c2`.
**Run ID.** `trackp-p4-p2-a5-20261206-a`. Nothing here changes the run ID, grid, budget,
signed note, spec, caller, preflight, assets or pinned harness.

## Result

- **Fix prepared, not installed into the live driver.** The host-side fit invocation now exports
  `CUDA_VISIBLE_DEVICES="$GPU"` before the launcher process starts, so its CUDA context contains only
  the leased card. The fixed copies sit beside the originals as `run-grid.sh.fixed-20261207` and
  `run-learning.sh.fixed-20261207`; the production driver was not replaced.
- **One-cell smoke PASS.** A full `fit` cell (`node:digits_mlp`, `pooled`, `kev-0.8b`, lr `1e-5`,
  seed 0, GPU 1) ran end to end in a temporary root outside `out/`: `_check_cuda_card` passed, the
  lease receipt names GPU 1's UUID, and `complete.json` is present.
- **Two-lane smoke PASS.** Two full `fit` cells on different cards (GPU 2 `node:openml_sonar`;
  GPU 3 `node:tabular_mlp`) started at the same instant, both passed the card check, and both
  completed with their own card UUIDs.
- **No production cell touched.** The smoke wrote only under `smoke-gridfix-20261207/`; the two
  completed production cells and the seven preserved `attempt-01` STOP directories are unchanged.
- **Relaunch plan below.** The seven stopped cells take `attempt-02`; the 387 never-attempted grid
  cells keep `attempt-01`. No relaunch until the coordinator cards it (author disposition pending).

## What happened (from the STOP record)

The grid driver started eight fit lanes at `23:42:10Z` on 6 Dec. Seven stopped at
`23:42:26Z` in `run._check_cuda_card` with `CUDA does not expose exactly the leased GPU`;
`full/pooled/kev-4b-lr1e-05-s0` continued on GPU 0 and completed at `00:29:51Z` (step GPU-h
`0.6044066769218382`, held `0.7901938030705787`, `lease.stop: null`, best tree
`4407caaf3cfd1a0b…`). `run/all.status` is `STOP grid rc=2` and `run/GLOBAL_STOP` exists. No tmux
server was running at `00:43Z`, and all eight cards were empty (5 MiB, 0 %).

The seven preserved attempts are

| Cell (`full/pooled`) | Attempt-01 receipt |
|---|---|
| `kev-4b-lr1e-05-s1` | `stop: CUDA does not expose exactly the leased GPU`, `stop_class: pending_disposition` |
| `kev-4b-lr1e-05-s2` | same |
| `kev-4b-lr3e-05-s0` | same |
| `kev-4b-lr3e-05-s1` | same |
| `kev-4b-lr3e-05-s2` | same |
| `kev-4b-lr0.0001-s0` | same |
| `kev-4b-lr0.0001-s1` | same |

The two completed cells are `kev-0.8b-lr1e-05-s0` (0.131006574… step GPU-h, held 0.186675418…)
and `kev-4b-lr1e-05-s0` above. Both have `lease.stop: null` and zero foreign processes at start
and end.

## Diagnosis (confirmed read-only)

`p4_phase2_launch.py` calls `assets_and_runtime()` at line 613, before the lease. That function
calls `run.check_environment()` (`run.py` line 355), which imports torch/transformers and
initialises a CUDA context while all eight cards are visible through NVML. `fit_lease()`
(line 282) only later writes `os.environ["CUDA_VISIBLE_DEVICES"] = uuid` (line 306). A CUDA
context cannot be narrowed after it exists, so `_check_cuda_card()` sees
`torch.cuda.device_count() != 1` and refuses. The one lane that passed is a timing race, not a
working multi-lane launch.

The reproduction in the STOP record also shows the inverse: a fresh process with
`CUDA_VISIBLE_DEVICES` set before it starts passes `fit_lease()` and reaches model load. The
defect is in the host orchestration, not in the signed launcher, the note, the data or the arms.

## Fix

Only the two host drivers change. In `run-grid.sh` and `run-learning.sh`, immediately before
`"$PY" -IB "$ENTRY" fit …`:

```diff
       log "fit start gpu=$GPU $TAG"
+      # compute/20261207-01: bind the card before this process imports torch/CUDA.
+      export CUDA_VISIBLE_DEVICES="$GPU"
       "$PY" -IB "$ENTRY" fit … --gpu "$GPU" --attempt …
```

`run-grid.sh` gains one more, separately marked, relaunch-only hunk: a cell whose `attempt-01`
directory exists without `complete.json` is retried at `attempt-02`; a never-attempted cell keeps
`attempt-01`. This changes no fresh-run behaviour and never resumes an old directory. The rule was
dry-run against the real tree: exactly the seven stopped cells select `attempt=02`, the two
completed cells select `attempt=01` (and `gen_jobs.py` skips them), and an unattempted cell selects
`attempt=01` (`captures/attempt-selection.txt`).

`--gpu` stays the physical index. With the mask already in force, `run._leased_card(gpu, visible)`
resolves the inherited CUDA ordinal 0 to the physical UUID, then checks that UUID against
`nvidia-smi --id=<physical index>`; both name the same card. A read-only probe on Ada passed for
index 1 and index 3 with and without `CUDA_DEVICE_ORDER=PCI_BUS_ID`; the driver does not need to
set the order on this host.

| Driver | Original sha256 | Fixed sha256 |
|---|---|---|
| `run-grid.sh` | `cac252d177a2a33f4c7bd2ca811c8300c4c2fe2059cda48368d7b1aa53a4a322` | `c18999332cf5960481f91d0008458b14e0dbb3578d4214c5100f148c215bfbec` |
| `run-learning.sh` | `36e9f696b656a475fcd37676ccc8c49ded5c8820a25b249592236d415eada001` | `9cfd004106aa389c2d6e8aff05528cca44e302607d7b6f4a2d4ca79cb068debb` |

The two original hashes are exactly the orchestration hashes in the launch record, so the diff is
against the bytes the production grid actually ran. The fixed copies are staged on Ada beside the
live files as `run-grid.sh.fixed-20261207` and `run-learning.sh.fixed-20261207` (mode 755); the live
`run-grid.sh` and `run-learning.sh` keep their original hashes (`captures/driver-install.txt`). The
relaunch card replaces the live files only after review.

## Smoke

Root `/data1/zli538/paperb_p4_phase2_20261206/smoke-gridfix-20261207` (outside `out/`); script
sha256 `024726c49bee7a289dd5125576c6b19dd81a86562467ea16fe4b5adadbf8980f`; detached tmux
`p4p2-gridfix-smoke-20261207`, pane pid `1852363`. Each fit is the reviewed launcher with the same
caller `a951e25c`, preflight `b0e87eb7…`, harness `897d83c8…` and assets; only the output root and
the card mask differ.

All three fits finished `EXIT=0`; `run/smoke.status` is `DONE smoke 2026-12-07T00:57:42Z`.

| Lane | Cell | Card | Step GPU-h | Held device-h | Outcome |
|---|---|---|---:|---:|---|
| Single | `node:digits_mlp / pooled / kev-0.8b / 1e-5 / s0` | GPU 1 `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f` | `0.04245497744194129` | `0.06830920940187449` | PASS, `stop: null` |
| Concurrent A | `node:openml_sonar / pooled / kev-0.8b / 1e-5 / s0` | GPU 2 `GPU-f439cca8-bd1d-d5c6-d15e-bbfbc02c8154` | `0.04466160792521098` | `0.07125655228401431` | PASS, `stop: null` |
| Concurrent B | `node:tabular_mlp / pooled / kev-0.8b / 1e-5 / s0` | GPU 3 `GPU-5d61f1bc-1a65-f322-6feb-3aeaf6051f94` | `0.04416429520481162` | `0.07012000445405848` | PASS, `stop: null` |
| **Total** | | | **`0.13128088057196388`** | **`0.2096857661399473`** | |

The two concurrent fits started at the same second (`00:53:24Z` lease start on both cards) and
finished `00:57:36Z` / `00:57:40Z`. The single fit ran `00:47:15Z`–`00:51:21Z`. The three
`complete.json` records carry distinct best-tree/prediction/suites hashes:
single `5d525ae8…` / `25ef8e01…` / `2f733f79…`; sonar `86492894…` / `ecd3da6e…` /
`86c7a9d1…`; tabular `263b8248…` / `0b4fc824…` / `efbeeb20…` (full values in
`captures/smoke/run/smoke-summary.json`).

Each cell's `lease-start.json` records `gpu_index`, `gpu_uuid`, `memory_free_mib: 48424.0` at
selection, and `other_processes_start: {count: 0, memory_mib: 0}`; each `lease-receipt.json` records
`stop: null` and zero foreign processes at the end; `complete.json` is present. `_check_cuda_card`
is the point at which the production lanes failed; all three smoke lanes passed it and wrote a full
checkpoint/prediction/suites record. The smoke's `complete.json` records `published_main`
`c163f9c2…` (the current docs-only descendant of the signed publication `14c48b21`), not the
`bb65b23d…` the production first cells recorded; this is the same docs-only-descendant rule the
production relaunch will use and changes no binding. None of the smoke output is production
evidence.

## Relaunch plan (do not execute before the card)

1. Author confirms the retry disposition in `AUTHOR.md` (7 Dec 01:45). The coordinator then cards
   the relaunch; this branch does not run it.
2. On Ada, keep the STOP tree as it is: `run/`, the seven `attempt-01` directories, the two
   completed `attempt-01` cells and `out/`. Install the reviewed fixed drivers beside the current
   ones as `run-grid.sh.fixed-20261207` / `run-learning.sh.fixed-20261207` first; replace the live
   files only when the relaunch card says so, keeping `.orig-20261207` copies.
3. No signed binding changes. The launch checkout stays `4b79adc3`, caller `a951e25c`, preflight
   `b0e87eb7…`, spec `184cf414…`, note `a86a3398…`, run ID and output root unchanged.
4. Clear the old `run/GLOBAL_STOP` only as part of the relaunch, under the new card. `gen_jobs.py`
   then emits **394** pending grid cells: the two completed cells are skipped; the seven stopped
   cells select `attempt-02`; the **387** never-attempted cells select `attempt-01`.
5. Start `run-p4p2-all.sh` detached under a **new** stable name, e.g.
   `p4p2-grid-retry-20261207`, and record intent/submitted before launch. Do not reuse
   `p4p2-grid-20261207`.
6. Monitor `run/all.status`, `run/grid.status`, `run/fit-failures.txt`, `run/GLOBAL_STOP`, each
   `attempt-*/lease-receipt.json`, and the first `select`/`calibrate` outputs. A non-CUDA failure
   is a new STOP: preserve the cell and do not retry it without a new disposition.
7. Cost: the roster's 203.25 step GPU-h / 254.07 held device-h already include these cells' work.
   The 0.687 held device-h spent by the stopped lanes is additional, so the expected total is about
   `254.76` held device-h — just under the signed 255-hour **reporting** threshold. Crossing 255 is
   reported to the author immediately and does not stop the work (R1-NO-TIMEOUT).
8. The 72 learning-curve fits stay after `select full`; they were never attempted, so
   `run-learning.sh` keeps `attempt-01`.

## Bindings and hashes

| Field | Value |
|---|---|
| Signed note | `docs/r1/authorizations/trackp_p4_phase2_20261206.md` sha256 `a86a33983bfb478c70cbac584ceae5ef92bf21fb4e9dfbe9ed359f1ffba38409` |
| Launch spec | `r1/scripts/htcondor/trackp_p4/p4_phase2_spec_20261206.json` sha256 `184cf4149f9dc6d3d4b66d3553837459275dcffb1ef931b738e7e41d3bad12ac` |
| Project-signed launch commit | `4b79adc34be97353213ea36217c6b3340f44c43f` (parent `5951ab04`; spec only) |
| Data caller | `a951e25c430c5626786829f87417dbf76c32fe60` |
| `DATA_SPEC.json` | `a978eb5efeb3e432b2ab1885f558cc26d1a90f95d385a6308fdf42d49c8f1cfb` |
| Final preflight | `b0e87eb7904f314281233be878f2a1ec242e8148d4ac14be8f453f69d18075df` |
| Grid STOP driver file | `run-grid.sh` `cac252d1…`; `run-learning.sh` `36e9f696…` |
| Fixed drivers | `run-grid.sh` `c1899933…`; `run-learning.sh` `9cfd0041…` |
| Smoke script | `024726c49bee7a289dd5125576c6b19dd81a86562467ea16fe4b5adadbf8980f` |

`MANIFEST.sha256` verifies every file in this record with `sha256sum -c`.

## Tests and checks

- `bash -n run-grid.fixed.sh` and `bash -n run-learning.fixed.sh`: PASS.
- Driver hashes match the launch record for the originals; the diff is the two hunks above.
- Smoke: three full fit cells end to end, one single-lane and two simultaneous; each passed
  `_check_cuda_card`, wrote `lease-start.json`, `lease-receipt.json` and `complete.json`, and named
  the expected card UUID. Logs and stderr are in `captures/smoke/`.
- Attempt-selection dry run on the real tree: exactly the seven stopped cells choose `attempt=02`;
  completed and unattempted cells choose `attempt=01` (`captures/attempt-selection.txt`).
- No repository code under `r1/` changed, so the `r1/tests` suite is not implicated by this
  records-only branch. The signed launcher and host config were read, not edited.
- The smoke used temporary roots and no label value, prediction body or private training row was
  copied off Ada; this record carries counts, device metadata and hashes only.

## Jobs and journal

The smoke is recorded in the compute journal as `intent` and `submitted` with task
`compute/20261207-01`, host `ada_server`, kind `tmux`, key `p4p2-gridfix-smoke-20261207`. There is
one session and one script; no HTCondor job and no duplicate. The production grid
`p4p2-grid-20261207` is gone (no tmux server) and was not resubmitted.

## What happens next

1. Independent review of this record, the fixed drivers and the smoke evidence (coordinator routes
   it). This branch does not self-approve.
2. Author confirms the retry disposition; coordinator cards the relaunch from this record.
3. On that card: install the reviewed drivers, relaunch 394 grid cells under the new name, monitor,
   then run the 72 learning fits and the final `select`/`calibrate` checks.
4. Until then: no production job is runnable. The arms freeze still needs the A5 artifacts from
   this stage; D.3b waits on the freeze and its own card.
