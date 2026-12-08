# Compute 20261208-01 — A5 predict-only reissue `-b`: launch record (running)

**Task ID.** `compute/20261208-01` (D.3b / A5 first priority), card section
**"AUTHORIZED (8 Dec 14:25): A5 predict-only reissue -b — launch now"** on
`origin/coord/coordinator` `d4be22479` (card text dispatched at `57ad0d751`).

**Base.** `origin/main` `04de87637c377080a5b77553ebc835851aae2a04` (the signed `-b` row and note
are merged at `44880c720`; `04de87637` is the next merge and contains both).
**Authority.** `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md`, sha256
`2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659`; PLAN row
`R1-P4-PHASE2-A5-PREDICT-ONLY-B` (PLAN §10, "8 December 2026 (b)").
**Code.** `eba246c2a8788a862f0577f4c9b5ad0622fac1a3`; run id
`trackp-p4-p2-a5-predict-20261208-b`.

## Result (five lines)

- **Launched.** `tmux` session `a5-predict-20261208b` on Ada (`ucrtasl`, `zli538`), pane `%25`,
  pane pid `2329044`, started `2026-12-08T13:19:28Z` from the prepared, unchanged driver
  sha256 `a22133b7c6da1b89d718b409a9e375781905876d3b1f1c31e754042a4faac4e6`.
- **Authority gate PASS.** `authorize` in the clean `eba246c2` checkout returned rc 0 and bound the
  published note `2a7de336…`, code `eba246c2…`, inputs `1447c879…`, tolerance `0.0001`, threshold 12
  and `published_main` `04de8763…` (`captures/authorize.json`).
- **All four lanes admitted and started** on Ada cards 0–3 (UUIDs `GPU-9be33fd1…`, `GPU-aa340032…`,
  `GPU-f439cca8…`, `GPU-5d61f1bc…`), after a per-card preflight of 5 MiB used / 0 compute apps.
  Cards 4–7 were not touched. No STOP at launch.
- **Running.** At the capture snapshot the four production processes were live (pids 2329372,
  2329660, 2329908, 2330198; `A5`, `A5-kev-0.8b`, `A5-qwen3.5-0.8b-base`, `A5-qwen3.5-4b-base`).
  The 13 arms are distributed 3/3/3/4 across the four lanes.
- **Nothing merged; no evidence value read.** No prediction vector, label or evaluation value is in
  this record. Private predictions stay under the run roots on Ada.

## Launch evidence

| Item | Value |
|---|---|
| queue tip read this round | `origin/coord/coordinator` `d4be22479` (A5 `-b` row/note dispatched at `57ad0d751`) |
| `origin/main` | `04de87637c377080a5b77553ebc835851aae2a04` |
| signed note sha256 | `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659` |
| code commit / HEAD | `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` (clean, `status --porcelain` empty) |
| inputs manifest sha256 | `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` |
| driver | `/data1/zli538/paperb_d3b_a5_b_prelaunch_20261208/run_a5_predict_20261208b.sh` |
| driver sha256 | `a22133b7c6da1b89d718b409a9e375781905876d3b1f1c31e754042a4faac4e6` |
| tmux session / pane | `a5-predict-20261208b` / `%25` (pane pid `2329044`) |
| driver run root | `/data1/zli538/paperb_d3b_dev_replay_20261208/predict-20261208b` |
| private run root | `/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-predict-20261208-b` |
| harness / caller pins | harness `897d83c8…`, replay caller `a951e25c…` (both clean and matching) |
| start / status | `RUNNING 2026-12-08T13:19:28Z`; preflight OK `13:19:29Z`; first step `13:19:31Z` |
| cards | 0–3, one process per card; each `CUDA_VISIBLE_DEVICES=<leased UUID>`; PID-on-leased-card watcher active |
| lane layout | card 0: `A5`, `A5@lono:openml_credit_approval`, `A5@loso:MLAgentBench`; card 1: `A5-kev-0.8b`, `A5@lono:openml_ionosphere`, `A5@loso:MLGym`; card 2: `A5-qwen3.5-0.8b-base`, `A5@lono:openml_sonar`, `A5@lono:tabular_mlp`; card 3: `A5-qwen3.5-4b-base`, `A5@lono:digits_mlp`, `A5@lono:openml_breast_w`, `A5@lono:openml_climate` |
| capture hashes | `authorize.json` `e8c9515c…`; `driver-head.log` `d4f4fc5e…`; `gpu-start.csv` `aa64553f…`; `apps-start.csv` `e3b0c442…` (empty); `ps-snapshot.txt` `65a98a61…`; `tmux-pane.txt` `62e0abc2…` |

`captures/driver-head.log` is the ordered driver log up to the four `STEP_START` lines.
`captures/apps-start.csv` is empty: no compute process existed before admission, as the per-card
check records.

## Tests and review before this launch

- `r1/tests/test_trackp_p4_predict_only.py`: **24 passed / 0 skipped** at `eba246c2…` in the Ada
  Track P venv (torch present), stdout sha256 `47543cd0…`; merged as `ea63463d` (PREP record
  `docs/r1/reports/d3b_a5_b_prelaunch_20261208/RECORD.md`).
- Fix review `P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md`: **ACCEPTED** (M1 + minors) at
  `a7215f6c`; author-bound code commit `eba246c2`.
- Pre-launch `authorize` at launch: rc 0 (`captures/authorize.json`); no test-release row is
  published (the gate refuses if one is).
- No repository code changed in this round, so no `r1/tests` suite applies to this record.

## Decided alone

- Reused the prepared driver byte-for-byte (same sha256) rather than editing its header
  placeholder: the run binds by authority, and changing reviewed bytes is not a level-0 choice.
- Chose the stable remote name `a5-predict-20261208b` and recorded the intent before submission;
  no `-b` run root or journal event existed.
- Took cards 0–3 in the prepared mapping; cards 4–7 were left untouched even though they were idle.

## Deepthought and pool check (card step 3; read-only, 2026-12-08T13:21Z)

- **Deepthought is free for the terminal audits:** 40 CPUs, load 0.74/0.88/1.24, 471 GiB available,
  `/work` 774 G and `/ceph` 335 T free; no `d3a`/`audit`/`paperb` process of ours; `condor_q` has one
  held job (`760193.0`, Paper A, not ours).
- **Batch GPU still not startable:** `condor_status` shows `g3606.nemo` L40S Unclaimed `Start=false`,
  `g4401.nemo` H200 Claimed/Retiring, `g4402.nemo` H200 Drained, and the Owner slots on
  deepthought/deepthought2 `Start=false`. No request was edited and nothing was queued.

## What happens next

1. The driver writes one private attempt per arm under the private run root, then a
   `run-manifest.json` with per-arm receipt/prediction/bin-logit digests, dev-replay max |Δp|,
   autotune lines and held device-hours.
2. On completion (or any STOP) Compute publishes the per-arm aggregates, the manifest digest and
   the seal here, and reports to `coord/compute`. A protocol STOP stays pending for the coordinator;
   only an infrastructure STOP with verified card loss permits one fresh attempt per arm.
3. The arms-frozen record then binds these prediction digests; the official D.3b same-job smoke and
   the D.3b launch line follow. Nothing else is taken on Ada while this run is live.
