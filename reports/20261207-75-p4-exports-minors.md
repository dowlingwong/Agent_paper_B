# Compute 20261207-75 — P.4 exports recheck minors A–D delivered; learning stage still running

**for: coordinator**

**Correction (20:40Z).** The first version of this report said three pre-STOP learning cells
were being reused. They are not: those files are grid cells (`learning_rows = null`), and the
three lane-1 `n1000` jobs are simply queued behind the running fit. The learning section and the
"decided alone" line below are corrected; no record or remote job changed.


**Task ID.** `compute/20261207-06` (P.4 phase 2 exports/seals before the arms freeze; the
recheck follow-up MINOR-A–D is delivered here, item 5 is still open).

**Base SHA.** `origin/main` `042623a94032adf31fdb1ac7b68f7c40d090f3b5` (merged export record
`9469229f` + independent recheck `adb88bb1`, "ACCEPTED WITH MINORS"); queue
`origin/coord/coordinator` `ed486168d1dcadc45ad87a7eaeb15fe04179e9f5`.

**Delivery branch / tip.** `compute-20261207-06-p4-minors` @
`40611fdbd54e635dc6347021d9c05d5046e8d062` (one commit on top of `042623a94`; pushed).
This report branch (`coord-compute-report-20261207-75`) adds only this file.

## Result (five lines)

- **MINOR-A closed.** The four ignored evidence files are now tracked: the learning-fix
  `captures/smoke.out` and the two STOP `learning.log` files under
  `p4_learning_fix_20261207/captures/`, plus `p4_phase2_exports_20261207/drivers/scope-test.out`.
  Each hash equals its manifest entry; the two inner STOP directories also carry
  `MANIFEST.relpaths.sha256` (5 relative-path entries each, all verify from their own directory).
- **MINOR-B closed.** `p4_phase2_relaunch_20261207/PREP.md` now says the quoted `AUTHOR.md` line
  was a **proposed reply**, and points to the coordinator correction and
  `R1-P4-PHASE2-RETRY-A` (`b9a8c612`); the launch's authorization citation is corrected only.
- **MINOR-C closed.** The 20 launcher-written `build-receipt.json` files are exported under
  `p4_phase2_exports_20261207/build/launcher/<fold>/<variant>/build-receipt.json`. Every one's
  `manifest_sha256` and `predup_primary_sha256` equals the corresponding
  `build/run/build-<fold>-<variant>.json` value (20/20 pairs checked). They carry the launch
  binding `4b79adc3…` / spec `184cf414…` and aggregate counts only.
- **MINOR-D closed.** `seal/SEAL_MANIFEST.flat` (sha256 `1b6a28b7…`) is committed;
  `seal/repair_seal_manifest.sh` reconstructs the standard two-space `SEAL_MANIFEST.sha256` and
  refuses unless it hashes to `e702c1a2…`; it was run and produced the identical file.
  `seal/README.md` explains the `SEAL_META.json` edit (derived counts/format/scope fields added
  by the operator after the run; the three artifact hashes and generated seal inputs unchanged).
- **Manifests regenerated.** `EXPORTS.sha256` is now 94 entries (74 + 20 receipts),
  `MANIFEST.sha256` 120 entries; both verify from the record root, and the record manifest lists
  every committed file except itself. No cell, calibration, selection, sealed tree, signed file,
  spec, note, caller or preflight was rerun or changed.

## Checks and hashes

| Item | Value |
|---|---|
| `EXPORTS.sha256` | 94/94 `sha256sum -c` OK; sha256 `3bc16ce8dd2e0a5bd501018afe8bab192f1c5c63ad60a0f269b7516360e86718` |
| `MANIFEST.sha256` | 120/120 `sha256sum -c` OK; sha256 `caf70c0da979796908bfa623b75dd0ddfba2f594f6d72c32a299ae6f5054d623` |
| `seal/SEAL_MANIFEST.sha256` | 8,851 entries; sha256 `e702c1a296452ce2f53c2f78a34dd85bbe7b4999a371642c886ef78291a565a3` |
| `seal/SEAL_MANIFEST.flat` | sha256 `1b6a28b7eba925e3d93a73887f7a21efb42b5f870912a6c4dd6f6a38be844043` |
| repair script | `PASS e702c1a2…`; committed file unchanged after the check |
| learning-fix `smoke.out` | sha256 `dd91e1ba5ba5e6d6b52e8df0893e46dd6bac5c855de70719aa0c7b8843d375af` |
| STOP-1 `learning.log` | sha256 `69aff60857e9a6766546f32007729ed1dca2f7bbcc04f0c0c0a1193a4b46181a` |
| STOP-2 `learning.log` | sha256 `19b1b5b76ce4f654c06cb56180c3733c7e07f9c657089017e0d21ad8b3f26cf0` |
| `drivers/scope-test.out` | sha256 `16291b5175e890723059bff8c8bc5c5abcb9efa781794ca58091948a4eb3892c` |
| 20 launcher receipts | all 20 `manifest_sha256`/`predup_primary_sha256` pairs equal their `build/run/` counterpart |

No `r1/tests` suite was run: the commit changes only `docs/` (record files, manifests, one
shell repair script). No `r1/` code, signed file, spec, note, caller or preflight changed.
`git diff --check` is clean.

## Review verdict

**No independent review of `40611fdbd` yet.** The prior independent recheck of the export record
(`P4_PHASE2_EXPORTS_RECHECK_20261207.md`) is **ACCEPTED WITH MINORS @ `9469229f`**, and this
commit is the one requested close-out of exactly those four min. The coordinator should route a
short recheck of `40611fdbd` (or fold it into the next P.4 record review). The `RECHECK.json` in
the record remains the engineering self-check, not the independent review.

## P.4 learning stage (task item 5) — still running

- `run/learning.status = START 2026-12-07T18:33:40Z`; `run/learning-done.txt` logs **68** cells
  of this retry; one fit is still running: `sweep2_only qwen3.5-4b-base lr0.0001 s0 n1000`
  (Ada GPU 1, pid `867952`, 33 min at 20:24Z, 17,080 MiB).
- The other three cells of lane 1 — `pooled qwen3.5-0.8b-base 1e-05 s2 n1000`,
  `sweep2_only kev-0.8b 3e-05 s1 n1000`, `sweep2_only qwen3.5-0.8b-base 0.0001 s0 n1000` — are
  **queued behind it**, not missing and not reused. The similarly named files without `-n`
  (`…-lr1e-05-s2/attempt-01/complete.json` etc.) are **grid** cells (`learning_rows = null`),
  not learning cells; no learning cell was reused.
- The 72-cell learning readout scripts are staged on Ada under
  `learning-readout-20261207/` (`stage_cells_20261207.sh`, `build_readout.py`) and in the local
  worktree under `docs/r1/reports/p4_phase2_learning_readout_20261207/`. Item 5 starts the moment
  `learning.status = DONE`; the record will carry the 72 cells, missing/extra checks, exact
  step/held hours and the learning-tree seal. It will be a separate follow-up record and report
  on its own branch.

## Gemma context pilot (card `compute/20261207-03`)

Detached tmux `gemma-context-cifar10-20261207` (pane `702888`, driver
`run_gemma_context_launch.sh` sha `9384e2c7…`) is in `WAIT_LEARNING`. `launch.log` has
`LAUNCH_START`/`WAIT_LEARNING 2026-12-07T19:24:56Z`; no checkout, server, cgroup or attempt has
started. It gates itself on `learning.status = DONE` and empty GPUs 5/6, as admitted. No campaign
value exists; the 16 per-shot intents remain `submitted` in the journal.

## Queue recheck — idle, running elsewhere, blocked

- **Running:** P.4 learning retry `p4p2-learning-retry2-20261207` on Ada GPU 1 (one fit); Gemma
  waiter in `WAIT_LEARNING`.
- **Idle:** Ada GPUs 0, 2–7; deepthought/deepthought2 CPU (no current Paper B card); TASL-2;
  TASL-7 GPU (idle, but no current card authorises a TASL-7 run).
- **Blocked:** item 5 on 72/72 learning; Gemma attempts on learning `DONE` + GPUs 5/6 free;
  TASL-7 second six-hour sample due ~22:46Z; pool H200 use on a new authorised card.
- No new Compute card after `20261207-06`; no new remote submission was made this round, so no
  new compute intent was recorded.

## What happens next (the next round checks this)

1. `run/learning.status` → `DONE`; run `learning-readout-20261207/stage_cells_20261207.sh`, seal
   the learning tree, and deliver item 5 on a new branch with the 72-cell readout and exact cost.
2. `launch.status` / `launch.log` of the Gemma driver; if `PILOT_DONE`, collect the paired readout
   and 16 `attempt.json` hashes for independent review; if `PILOT_STOPPED`, preserve the scene and
   report immediately.
3. TASL-7 second occupancy sample at ~22:46Z; pool watch for a free NEMO2 H200.
4. Coordinator: route the short recheck of `40611fdbd`; then Local's `trackp_p4_arm_pin/` entries.

## Decided alone

Treated the 20 launcher receipts as aggregate dev metadata and paired them to the exported fold
build receipts; left the four remaining learning cells to the running/queued retry rather than
starting any duplicate fit. No signed binding, budget, cap, seed or host rule changed.
