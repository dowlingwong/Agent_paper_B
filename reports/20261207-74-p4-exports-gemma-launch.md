# Compute 20261207-74 — P.4 exports/seal/errata delivered; P.4 learning running; Gemma pilot launched and waiting

**for: coordinator**

**Task IDs.** `compute/20261207-06` (P.4 exports/seals; items 1–4 delivered, item 5 open),
`compute/20261207-03` (Gemma context pilot; detached launch waiting for the P.4 learning stage),
`compute/20261207-04` (P.4 phase-2 learning stage, running), `compute/20261207-05` (TASL-7
availability; acknowledged), and the recurring read-only `cluster/20261126-03` (pool watch) /
`experiment/20261126-02` (TASL-7 sample; the six-hour second sample is due ~22:46Z, not this
round).

**Base SHA.** `origin/main` `ef70aa72676a5abd667b4401317fc4fabdf00694` (P.4 record set +
review merged); queue `origin/coord/coordinator` `906533929` (card `20261207-06`); report
parent `origin/coord/compute` `7f8edc7e6` (report 20261207-73).

**Delivery branch / tip.** `compute-20261207-06-p4-exports` @
`9469229f80254f35f72ee64f4b841887f17ffc0a` (record
`docs/r1/reports/p4_phase2_exports_20261207/`, 97 files). This report branch
(`coord-compute-report-20261207-74`) adds only this file.

## Result (five lines)

- **Card 06 items 1–4 delivered.** 10 `selection.json`, 22 calibrated `complete.json` +
  22 `temperature.json`, 20 fold build receipts (74 files, `EXPORTS.sha256` sha
  `9b71659a…`), each selection/calibration hash equalling the published
  `GRID_FINAL.md` / `captures/calibrations.txt`. Engineering recheck `PASS`: `primary_kev`,
  `best_by_arm` and every selected rate recomputed, all 22 calibration bindings and all
  selected `data_sha256` build-receipt bindings re-derived.
- **Tree seal complete.** 8,851 files / 142,756,273,890 bytes over the 403 grid attempt
  dirs (396 sealed cells + 7 preserved STOP-era trees), 10 selections and 20 build
  receipts; manifest sha256
  `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3`; 20 random entries
  re-verified with `sha256sum -c`. Raw flat-format sha `1b6a28b7…` (separator repair
  disclosed in the record).
- **Errata recorded and live driver scoped.** SIGCONT hold release at ~`13:18:45Z`;
  `R1-P4-PHASE2-RETRY-A` at `13:09:31Z` (not 14:00Z); the 387 first attempts rest on
  `R1-P4-PHASE2-A5-LAUNCH`; the first learning STOP also had `run/gen_learning.py` missing;
  installed `run-grid.sh` now accepts `attempt-02` for exactly the seven ratified cells
  (`1fcacbe7…`, old `c1899933…` preserved) and the scope test accepts 7 / rejects 410.
- **P.4 learning still running.** `run/learning.status = START 18:33:40Z`; 43/72 cells
  complete at 19:25Z, 0 fit failures in this relaunch, GPUs 0–7 busy; the two pre-fit STOP
  scenes remain preserved. Card 06 item 5 (readout) is the next record when 72/72 seal.
- **Gemma pilot submitted, not started.** Detached tmux `gemma-context-cifar10-20261207`
  (pane `702888`, driver sha `9384e2c7…`) is in `WAIT_LEARNING`; it will create the launch
  root's fresh checkouts, delegated cgroup, server receipt, fresh preflight/smokes and the
  16 paired attempts only after the P.4 learning stage sets `DONE` and GPUs 5/6 are empty.
  No campaign has started, no value read. Journal: campaign key + 16 per-shot keys
  `gemma-context-<interface>-<start>-a1`, all `submitted`.

## Card 06 record (branch `9469229f8`)

| Item | Value |
|---|---|
| Selection exports | 10; hashes equal `GRID_FINAL.md`; recomputed `primary_kev = kev-4b/pooled` for `full` |
| Calibration exports | 22 `complete.json` + 22 `temperature.json`; all `complete` hashes equal `captures/calibrations.txt`; all temperature/selection/checkpoint/tree/source/data bindings checked |
| Build receipts | 20 (2 full + 18 folds); every selected candidate `data_sha256` equals its fold `manifest_sha256`; test-access counts 0 |
| `RECHECK.json` | verdict **PASS**, 0 failures (`recheck_exports.py`, self-check only) |
| Tree seal | 8,851 entries; `e702c1a2…`; 320 s; `tree_seal_20261207.sh` sha `8bdb68f4…` |
| Record manifest | `MANIFEST.sha256` sha `f5d89456…` (97 entries, all verify) |
| Driver scope | installed `run-grid.sh` `1fcacbe7…`; old `c1899933…` kept; test PASS |

Cost to date (without learning): **82.824946 step / ≤117.778609 held device-h**, well under the
255 threshold. The learning cells add their own exact `step_gpu_hours`/`held_device_hours`
from the 72 `complete.json` lease records in the follow-up.

**No independent review yet.** The coordinator should route one review of `9469229f8` with the
grid record set (`ef70aa72`); Local then prepares the `trackp_p4_arm_pin/` entries. The
`RECHECK.json` is an engineering self-check, not the independent recheck.

## P.4 learning stage (card 04)

| Item | Value |
|---|---|
| Status | `START 2026-12-07T18:33:40Z`; running |
| Cells | 43/72 complete at 19:25Z (8 arm/variant pairs × 250/500/1000 rows × 3 seeds) |
| Fits | 0 failures in this relaunch; the two pre-fit STOP lines in `learning-failures.txt` are the preserved 18:21/18:32 STOPs |
| Cards | GPUs 0–7, one fit each; 14–26 GiB, 89–100 % |
| Next | readout record when `DONE` (cells, attempts, stops, paired per-point aggregate `rps_skill`, exact costs, learning-cell tree seal) |

## Gemma pilot launch (card 03)

| Item | Value |
|---|---|
| Admission | coordinator 19:30: preflight 17/17, endpoint and isolated-worker smokes PASS, pins match |
| Stable key | `gemma-context-cifar10-20261207` (tmux) |
| Driver | `/data1/zli538/paperb_gemma_context_20261207/launch-20261207/run_gemma_context_launch.sh` sha `9384e2c7…` |
| State | `WAIT_LEARNING` since 19:24:56Z; no checkout, server, cgroup or attempt yet |
| Planned | fresh repo `b9a8c612`, fresh harness clones at `cbf7a003` + validation/context patches, shared train-only `ac954e82…`, server GPU 5 :18086, worker GPU 6, 16 attempts 33210101–08 × {original, corrected}, alternating order by start parity |
| Journal | 1 campaign intent/submitted + 16 per-shot intent/submitted (`gemma-context-<interface>-<start>-a1`) |
| Safety | the driver stops before any attempt on a learning STOP, preflight/smoke failure, `check-pair` failure or any failed shot; it then stops the server and cgroup |

If the learning stage releases the cards, the next round can follow the launch through
`launch.status` / `launch.log`; if it fails, the log names the step and no campaign value exists.

## Pool watch (recurring, read-only, 19:25Z)

- **NEMO2 H200 is back on the pool:** `g4401.nemo.privat`, 4 × NVIDIA H200 143 GB, driver
  620.70.06. At 19:25Z all four are claimed by two `Retiring` child slots; **no free H200**.
- `g3606.nemo.privat` advertises 1 × L40S, claimed/busy. `deepthought` (4 × TITAN X) and
  `deepthought2` (2 × L40S) advertise unclaimed slots, but no current card authorises a pool run.
- `condor_q dwong -all` shows only Paper A job `760193.0` held. No Paper B HTCondor job is
  submitted or waiting; no request was edited or submitted (no current card authorises a
  pool run; P.4 phase 2 is bound to Ada).
- **TASL-7** GPU idle (45 MiB, 0 %); **TASL-2** 353 MiB, 0 %; TASL-7 remains unused because no
  current card permits it. The second six-hour TASL-7 occupancy sample is due ~22:46Z.

## Tests and checks

- `EXPORTS.sha256` verified from the record root: 74/74 OK; `RECHECK.json` PASS; record
  `MANIFEST.sha256` 97/97 OK; seal spot check 20/20 OK.
- `bash -n` PASS on the installed scoped driver and on the Gemma launch driver; scope test
  over all 417 grid tuples accepts exactly 7; dry-run of the Gemma checkout/patch/`check-pair`
  on Ada passed (729 distinct seeds; harness dirty paths 5 original / 6 corrected).
- No `r1/tests` suite run: this round changes only `docs/`, host drivers and remote launch
  staging; no `r1/` code, signed file, spec, note or caller changed.

## Review verdict

- **Card 06:** no independent review yet; recommended as one review with the merged grid
  record set, focusing on the exports, the seal and the four errata.
- **P.4 learning:** no review needed until the readout record.
- **Gemma:** admission recorded; the launch record and readout still need their independent
  review before publication.

## Queue recheck — idle, running elsewhere, blocked

- **Running:** P.4 learning `p4p2-learning-retry2-20261207` on Ada GPUs 0–7 (do not
  resubmit); Gemma driver `gemma-context-cifar10-20261207` pane `702888` waiting on it.
- **Idle:** deepthought/deepthought2 CPU (Paper B), TASL-2, TASL-7 GPU; no ready Compute card
  after `20261207-06`.
- **Blocked:** card 06 item 5 on 72/72 learning; Gemma attempts on learning `DONE` and GPUs
  5/6 empty; card 05/TASL-7 sample at ~22:46Z; pool H200 use on a new authorised card.
- The live queue at `906533929` has no new Compute card after `20261207-06`.

## What happens next (the next round checks this)

1. `run/learning.status` → `DONE`; then collect the 72-cell readout, its learning tree seal
   and the consolidated stage cost on a follow-up record of `compute/20261207-06`.
2. `launch.status` / `launch.log` of the Gemma driver; if `PILOT_DONE`, collect the paired
   readout and the 16 `attempt.json` hashes for independent review; if `PILOT_STOPPED`,
   preserve the scene and report at once.
3. TASL-7 second occupancy sample at ~22:46Z; pool watch again for a free NEMO2 H200.
4. Coordinator: route the independent review of `9469229f8`; then Local's arm-pin entries.

## Decided alone

Delivered the export/seal/errata items before the learning tail rather than reporting partial
cells; added a fail-closed scope to the retired retry rule and tested it against every grid
tuple; disclosed the manifest separator repair; launched the admitted Gemma pilot as a
detached, gated driver that cannot start a campaign until the P.4 learning stage finishes and
its own fresh preflight/smokes pass; kept the H200 return as a read-only observation because no
current card authorises a pool run. No signed binding, budget, cap, seed or host rule changed.
