# A5 predict-only reissue `-b`: 13/13 arms complete and sealed; the driver finalizer hung after the last arm

**Task.** `compute/20261208-01` (D.3b first priority), card sections
"AUTHORIZED (8 Dec 11:50): A5 predict-only production run" and
"AUTHORIZED (8 Dec 14:25): A5 predict-only reissue -b — launch now" on
`origin/coord/coordinator` (`57ad0d751`, queue tip read this round
`ce69b943e`).
**Base.** `origin/main` `04de87637c377080a5b77553ebc835851aae2a04`.
**Authority.** `docs/r1/authorizations/trackp_p4_predict_only_b_20261208.md`,
sha256 `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659`;
PLAN §10 row `R1-P4-PHASE2-A5-PREDICT-ONLY-B` ("8 December 2026 (b)").
**Code.** `eba246c2a8788a862f0577f4c9b5ad0622fac1a3`; inputs
`1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f`; run id
`trackp-p4-p2-a5-predict-20261208-b`.
**Host.** Ada `ucrtasl` / `zli538`, RTX 6000 Ada cards 0–3 only.

## Result (five lines)

- **PASS on the measurement.** All 13 arms exited `rc=0`; each wrote
  `attempt-01/complete.json` with the exact signed authority, the expected
  population count, a prediction file whose sha256 equals the receipt, zero
  autotune lines, unchanged FLA kernel assignments and an empty
  `missing_for_gate`. All 13 counts match the bound A3 totals (4 × 6,658; seven
  LONO 684/596/600/585/610/637/684; two LOSO 541/1,105).
- **Dev replay PASS for the four full arms.** Each compared 371 rows at
  `max |Δp| = 0.0` (tolerance `0.0001`), with the sealed Phase-2 calibrated
  digest recorded per arm. The two Qwen native bin-logit files also hash to
  their receipts.
- **Cost: 0.711493 held device-hours**, below the 12-hour reporting threshold,
  over 18 min 31 s wall time (start `13:19:28Z`, last arm `13:37:59Z`). No
  foreign process appeared on any leased card; every process ran one per card
  under `CUDA_VISIBLE_DEVICES` and the PID-on-leased-card check.
- **Driver finalizer defect, not an arm failure.** After the last `LANE_DONE`
  the prepared driver deadlocked in `wait`: the bare `wait` waits for the
  `exec > >(tee -a driver.log)` process substitution, whose `tee` waits for
  EOF on the stdout pipe the main shell still holds. All 13 receipts were
  already written. The aggregate manifest was therefore reconstructed from the
  sealed receipts in a separate recovery session, with 169 checks PASS and
  manifest sha256 `01943d4a…`; no arm was rerun and no prediction was read or
  rewritten.
- **No test label, evaluation value or G.5 seal was read; the run used exactly
  the authorized gate-source test proposal features. No signed byte changed.** Predictions
  and Qwen logits stay private on Ada; this record and its captures contain
  aggregate counts and digests only. The deadlocked finalizer was captured and
  then terminated; its `status` file remains `RUNNING 2026-12-08T13:19:28Z` as
  evidence, and it held no GPU.

## Arms and digests

Full per-arm values (complete-receipt sha256, prediction-file sha256, leases,
GPU UUIDs, dev-replay fields and all 169 checks) are in
`captures/run-manifest.json` (sha256 `01943d4a…`). Prefixes:

| Arm | n | complete.json sha256 | predictions sha256 | dev max | autotune | held h |
|---|---:|---|---|---:|---:|---:|
| `A5` | 6658 | `70ca23895782f5a2…` | `662991fa1ee027a2…` | 0.0 | 0 | 0.214340 |
| `A5-kev-0.8b` | 6658 | `00b7ce0061b35c80…` | `8e3b4987a07b5a5a…` | 0.0 | 0 | 0.054788 |
| `A5-qwen3.5-0.8b-base` | 6658 | `7329a039af6f5287…` | `e4e745ae0c41cfd0…` | 0.0 | 0 | 0.055873 |
| `A5-qwen3.5-4b-base` | 6658 | `9759a26f04f2e540…` | `0e3dc66c5a626647…` | 0.0 | 0 | 0.212161 |
| `A5@lono:digits_mlp` | 684 | `75354f86c812aeac…` | `a33e0c5cb5a6e0a9…` | — | 0 | 0.022911 |
| `A5@lono:openml_breast_w` | 596 | `f91cc31ff8e169c4…` | `316eca9a7ba98bd2…` | — | 0 | 0.006418 |
| `A5@lono:openml_climate` | 600 | `bf3b45f6b505f8cf…` | `f4279061a3d9f378…` | — | 0 | 0.020134 |
| `A5@lono:openml_credit_approval` | 585 | `b7ff385cbff8f735…` | `78430bd4b74c395e…` | — | 0 | 0.020153 |
| `A5@lono:openml_ionosphere` | 610 | `9f9a6f8abdfd39c4…` | `cba93aa4068246f6…` | — | 0 | 0.020520 |
| `A5@lono:openml_sonar` | 637 | `a1791f7981c55279…` | `59f22f839e3ce770…` | — | 0 | 0.007121 |
| `A5@lono:tabular_mlp` | 684 | `c3c83c8aa01e497c…` | `38951474e063727e…` | — | 0 | 0.022756 |
| `A5@loso:MLAgentBench` | 541 | `017e1d1d5ce94999…` | `de1041acd865d6b2…` | — | 0 | 0.018933 |
| `A5@loso:MLGym` | 1105 | `2b7cec0c47a8ea8e…` | `8a86ef90558ef0ce…` | — | 0 | 0.035387 |

Total held device-hours `0.711493249`. All four full arms carry the same
developer prompt digest
`50961a5d1cba902f98e801e62b4f16a4da4e6e669098dd6b53f5fa2f6bea4473`,
equal to the signed measurement manifest's per-arm `dev_prompt_sha256`
(`b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7`).
The Qwen bin-logit receipts are
`741928d10f256e12b0c74631d5e660fe6727736262cb894d0e2d44ef1705ac5f`
(A5-qwen3.5-0.8b-base) and
`4216c9da0d7bb6196d9165dd29e75545c033e6b0ced69654538662972c02983b`
(A5-qwen3.5-4b-base), each equal to its file hash.

## Driver finalizer defect and recovery

The run started `2026-12-08T13:19:28Z` from driver
`/data1/zli538/paperb_d3b_a5_b_prelaunch_20261208/run_a5_predict_20261208b.sh`,
sha256 `a22133b7c6da1b89d718b409a9e375781905876d3b1f1c31e754042a4faac4e6`,
after `authorize` rc 0 and the four-card 5 MiB / 0-app preflight. The four lanes
completed all 13 steps by `13:37:59Z` (`13 × STEP_END rc=0`, `4 × LANE_DONE`,
no `A5PREDICT_FAIL`, every per-leg `rc` file `0`). The driver then stopped at
post-processing:

| Item | Value |
|---|---|
| Deadlocked process | main bash pid `2329044`, `wchan=do_wait` |
| Child chain | process-substitution shell `2329049` (`do_wait`) → `tee` `2329051` (`pipe_read`) |
| Cause | bare `wait` waits for the `tee` process substitution; `tee` waits for EOF on the pipe main still holds |
| `driver.log` sha256 | `0c37061698505b1dc4b42f92833994ef6bbbfa7b8b07f60e19c22ff00dc3e50e` |
| `status` at recovery | `RUNNING 2026-12-08T13:19:28Z`, sha256 `5b740eb59512bfde16f95f60927e345325d5dfc5dc090123382a34b6dfe1839a` |
| Capture | `captures/driver-hang.txt`, sha256 `efc8514e17289cebb2691ed59514c3bd097004d33e68a31a1c13b6f72318b89c` |

Recovery was a separate CPU-only seal of the already-written receipts, not a
rerun:

- Attempt 1 (`a5-predict-b-seal-20261208T1358Z`) produced a manifest but its
  own shallow check compared each leg `rc` file against the string `rc=0`; the
  files contain `0`. It reported FAIL for that bookkeeping reason only. The
  directory is preserved on Ada.
- Attempt 2 (`a5-predict-b-seal-20261208T1358Z-a2`, script sha256
  `a8803d3654532fa54aecc667b20f52092530fd23a086e496d9b98f295129c4f4`)
  corrected that check and returned **PASS** with 169/169 checks, manifest
  sha256 `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4`.
- The recovery reads `complete.json` and hashes private files; it never prints
  a vector, label or evaluation value. `private-SHA256SUMS` (sha256
  `7fda54cb…`) seals the private tree; `run-SHA256SUMS` (sha256 `35abcc3d…`)
  seals the driver tree.
- After the capture, `tmux kill-session -t a5-predict-20261208b` retired the
  deadlocked finalizer at about `13:57Z`. No GPU process was present before or
  after; Ada cards 0–7 were 5 MiB / 0 %.

**Fix for any future reuse of this driver:** do not use a bare `wait` with
`exec > >(tee …)`; record the four lane PIDs and `wait "${lane_pids[@]}"`, or
write the aggregate manifest before entering the `tee` pipeline.

## Evidence and hashes

| Item | Value |
|---|---|
| `origin/main` / queue tip | `04de87637c377080a5b77553ebc835851aae2a04` / `ce69b943e59760d2cc1aeec47b8c9631bac45595` |
| Signed note | `2a7de336725d5eece4f8c0438b1e8ad27278d7196496fe2717a605635760d659` |
| Code / inputs / run id | `eba246c2a8788a862f0577f4c9b5ad0622fac1a3` / `1447c8793cdbbfe8055330a2b03d3b3ed010fe4e4abbbaf382d7bff461cbe50f` / `trackp-p4-p2-a5-predict-20261208-b` |
| Driver script / log | `a22133b7c6da1b89d718b409a9e375781905876d3b1f1c31e754042a4faac4e6` / `0c37061698505b1dc4b42f92833994ef6bbbfa7b8b07f60e19c22ff00dc3e50e` |
| Signed dev measurement manifest | `b780654f529d48491fae8777585b140cfba05464d24d777a2e230afa926023f7` |
| Recovery manifest | `01943d4a21eb9cd82ef63c5421447b5b5736e51f02fdace7fbfc1e71c9d605a4` |
| `private-SHA256SUMS` / `run-SHA256SUMS` | `7fda54cbab3c1abf939eb0022c0f25764e26e223750a6d0940705840cf70e6de` / `35abcc3dac8cbb76befdc809c964512b9f3fbb8d3686b1b289ae6e85c56fdf07` |
| `driver-hang.txt` / `recovery-SHA256SUMS` | `efc8514e17289cebb2691ed59514c3bd097004d33e68a31a1c13b6f72318b89c` / `7d1686dd58a2d2fe940b5a9a46356e008382ffd1be0cd53c8f008bcd69b4704a` |
| A5 complete / predictions | `70ca23895782f5a21e91f96fd032e3e3ad77f277b2a3745f4544d993875fae1f` / `662991fa1ee027a20b268f5e0527b510e957417ab22d033645f268caa6bad701` |
| A5-kev-0.8b complete / predictions | `00b7ce0061b35c805df3906e1b313de3fc8cb2b6e7505bfa48a7c18828a60b93` / `8e3b4987a07b5a5aa730c25c85b84d5c803af82bb11bfe76e686688eb7be078f` |
| A5-qwen3.5-0.8b-base complete / predictions | `7329a039af6f5287446d0077183b8b56bb15c80668d0e5e5776634fee02c43d9` / `e4e745ae0c41cfd052fd00bdae02997377b0e3c01ceb0519d14ab6d1ac997598` |
| A5-qwen3.5-4b-base complete / predictions | `9759a26f04f2e540d5bb5785629cd7c0e20b669034e148df3f77561a28628f1c` / `0e3dc66c5a626647ca176d8f7a9121af2df5acdf470c4af7aadc450fe8ad1442` |

## Tests and review

- **No repository code changed.** This delivery adds the record, the recovered
  aggregate manifest and capture hashes only; no `r1/tests` suite is required
  for a code diff.
- The executed code is the reviewed `eba246c2` bytes. Its production-path test
  passed **24/0** in the Ada torch venv before launch (merged `ea63463d`), and
  the fix review `P4_A5_PREDICT_FIX_CLAUDE_REVIEW_20261208.md` is **ACCEPTED**
  at `a7215f6c`. The launch record is at `f8616887` on
  `compute-20261208-a5-predict-b-launch`.
- **Independent review of this result record: pending.** Compute claims no
  verdict on its own record; a fresh reviewer should re-hash the 13 receipts
  against `captures/run-manifest.json` and check the recovery's 169 checks.
- No test label, evaluation value or G.5 seal was read by this record; the
  run used exactly the authorized gate-source test proposal features. No
  signed note, pin, tolerance, environment or cap changed.

## Idle, running elsewhere, blocked

- **Running (ours):** none. The A5 session is gone; Ada cards 0–7 were idle
  (5 MiB / 0 %, no compute apps) after the finalizer was retired.
- **Idle for us:** Ada cards 0–7, TASL-2 (353 MiB / 0 %, no tmux), TASL-7
  (45 MiB / 0 %, no tmux), deepthought (load 1.19, 471 GiB available, `/work`
  773 G and `/ceph` 335 T free).
- **Running elsewhere:** TASL-2 and TASL-7 host sessions only; deepthought
  `760193.0` is Paper A's job and is in Error (not ours); no HTCondor request
  of ours. Pool watch: `g4402.nemo` L40S Unclaimed but `Start=false`;
  `g4401.nemo` H200 Claimed/Retiring; the Drained slots report
  `Start=undefined`; deepthought/deepthought2 Owner slots `Start=false`.
  Nothing is startable and no request was edited or queued.
- **Blocked, with dependency:** the arms-frozen record needs these 13 receipts
  and the independent review of this record; the freeze confirmation is the
  coordinator/author's; the D.3b same-job smoke waits for the freeze and the
  coordinator's host check; the D.3b launch line is the author's. Gemma
  attempt 3 remains stopped at `corrected/33210104` for the author.

## What happens next (next round checks)

1. Re-fetch `origin/coord/coordinator` and take any new Compute card first.
2. Route this record and `captures/run-manifest.json` for a fresh review; on
   ACCEPTED, Local/coordinator bind the 13 `complete.json` and prediction
   digests into the arms-frozen record. Do not rerun any A5 arm; no retry is
   needed.
3. After the freeze and host-side arms-freeze check, run the official D.3b
   same-job smoke only when carded; then wait for the D.3b launch line.
4. Keep the routine host/pool watch; no batch GPU is startable for our work.

## Decided alone

- Treated the finalizer deadlock as an engineering defect, not a measurement
  STOP, and reconstructed the aggregate seal from the already-written receipts
  without rerunning an arm or touching a prediction vector.
- Preserved the first recovery attempt with its FAIL bookkeeping result and ran
  one corrected second attempt; kept the two attempts separate.
- Captured the hung process scene, then retired the deadlocked finalizer after
  sealing; left the run's `status` file untouched as evidence.
- Changed no signed file, pin, tolerance, budget, environment or evidence
  output; started no campaign and no D.3b smoke.
