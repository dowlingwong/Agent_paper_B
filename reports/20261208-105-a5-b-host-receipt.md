# Compute 20261208-105 — A5 `-b` result accepted and merged; protected-host receipt PASS (13/13); freeze record still unpublished, no new Compute card

**for: coordinator**

**Task ID.** `compute/20261208-01` (D.3b first priority), card sections
"AUTHORIZED (8 Dec 14:25): A5 predict-only reissue -b — launch now" and the
freeze assembly's protected-host step
(`docs/r1/proposals/arms_frozen_assembly_20261208/README.md` step 3).
**Base.** `origin/main` `b322b6f9a0ca0c0202450c617aa7b162d13fddb2` (advanced
from `04de8763` during this round); queue tip read at start
`origin/coord/coordinator` `463d75b2ee3ba6c432d3e1b50fd432d9378c1205`. At
`15:37` the coordinator published `6ec8881d` (amendment frozen, Run II
dispatched) and main advanced to `c67cbd9d`; that new card is handled next.
**Report parent.** `origin/coord/compute` `50ee5ee924e2b12f794928d7e251c431a8d976b3`
(report 104).
**Report branch.** `coord-compute-report-20261208-105` (this commit).

## Result (five lines)

- **At the start of this round no new Compute card had been published; at
  `15:37` the coordinator added the arms-frozen Run II card and froze A§13 on
  main `c67cbd9d` (`6ec8881d`).** The D.3b critical path now runs through
  Local's Run II wrapper/command list, then Compute's Run II on deepthought.
- **The A5 `-b` result is accepted and merged.** The coordinator merged the
  result (`9a56fd6a`, now an ancestor of main `b322b6f9a`) with the staged A3 +
  A5-family freeze draft (`d11dbd7d`) under the independent review
  `201d6ab5` (ACCEPTED WITH MINORS for both; no blocking or major finding).
- **Protected-host receipt PASS: 13/13 sealed `-b` arms reconcile on Ada.**
  Exactly one `attempt-01` per arm; every `complete.json` / `predictions.json` /
  Qwen `qwen-bin-logits.json` hash equals the accepted result; authority, counts,
  `missing_for_gate == []`, `autotune_lines == 0`, P.4 arm pin, checkpoint tree,
  calibration temperature and PRE-SELECT all equal the `d11dbd7d` draft.
- **The draft's 13 A5-family bindings were also cross-checked against the run
  manifest:** 13/13 completion, prediction and bin-logit digests identical, with
  no draft-only or manifest-only arm.
- **Nothing of ours is running and no submission was made.** Journal: 271
  events, **0 pending intents**; the last event is the recovered `-b` aggregate
  seal. No GPU job, lease, campaign, smoke or install was started this round.

## Deliverable

| Item | Value |
|---|---|
| Branch | `compute-20261208-01-a5-b-host-receipt` |
| Tip | `51c3566d089de52c5f2ad170fd8434eca76e6830` |
| Record | `docs/r1/reports/a5_predict_only_b_host_receipt_20261208/RECEIPT.md` (sha256 `4b98072a2c74ebeafb746317913a3d85c6a76dffe247d0f19c33161ad6eb4df8`) |
| Receipt JSON | `…/captures/a5b_host_receipt.json` (sha256 `8e1fa509db1fe645f7a8fa80cf01e4cfec329515035224d0891c759ddf5561fe`; verdict PASS, `n_pass` 13, `n_fail` 0) |
| Verifier | `…/captures/verify_host.py` (sha256 `eda9bba873507cec379d008418b575fbcdcd804ddb2696f1856e05aed08f54f1`) |
| Expected table | `…/captures/expect.json` (sha256 `52d0d49d59eebacdd0df61418b16db828bf8ecdbb8e34e5b7bfb94a21b852851`) |
| Checksums | `…/captures/SHA256SUMS` — all four entries verify (`shasum -a 256 -c`) |

## Receipt evidence

Run root
`/data1/zli538/paperb_p4_phase2_20261206/trackp-p4-p2-a5-predict-20261208-b`;
driver scratch root
`/data1/zli538/paperb_d3b_dev_replay_20261208/predict-20261208b` (its `status`
file still reads `RUNNING 2026-12-08T13:19:28Z`, the disclosed finalizer
deadlock evidence). Host `ucrtasl`, user `zli538`, check generated
`2026-12-08T14:36:17Z`; all eight Ada cards 5 MiB / 0 % with no compute apps.

| Arm | n | complete sha256 (prefix) | predictions sha256 (prefix) |
|---|---:|---|---|
| `A5` | 6658 | `70ca23895782f5a2` | `662991fa1ee027a2` |
| `A5-kev-0.8b` | 6658 | `00b7ce0061b35c80` | `8e3b4987a07b5a5a` |
| `A5-qwen3.5-0.8b-base` | 6658 | `7329a039af6f5287` | `e4e745ae0c41cfd0` |
| `A5-qwen3.5-4b-base` | 6658 | `9759a26f04f2e540` | `0e3dc66c5a626647` |
| `A5@lono:digits_mlp` | 684 | `75354f86c812aeac` | `a33e0c5cb5a6e0a9` |
| `A5@lono:openml_breast_w` | 596 | `f91cc31ff8e169c4` | `316eca9a7ba98bd2` |
| `A5@lono:openml_climate` | 600 | `bf3b45f6b505f8cf` | `f4279061a3d9f378` |
| `A5@lono:openml_credit_approval` | 585 | `b7ff385cbff8f735` | `78430bd4b74c395e` |
| `A5@lono:openml_ionosphere` | 610 | `9f9a6f8abdfd39c4` | `cba93aa4068246f6` |
| `A5@lono:openml_sonar` | 637 | `a1791f7981c55279` | `59f22f839e3ce770` |
| `A5@lono:tabular_mlp` | 684 | `c3c83c8aa01e497c` | `38951474e063727e` |
| `A5@loso:MLAgentBench` | 541 | `017e1d1d5ce94999` | `de1041acd865d6b2` |
| `A5@loso:MLGym` | 1105 | `2b7cec0c47a8ea8e` | `8a86ef90558ef0ce` |

Every receipt's `authority` is note `2a7de336…`, code `eba246c2…`, inputs
`1447c879…`, run id `trackp-p4-p2-a5-predict-20261208-b`, tolerance `0.0001`,
published main `04de8763…`; total predictions 32,674. The four full arms replay
371 dev rows at `max |Δp| = 0.0` with `dev_prompt_sha256 = 50961a5d…`.

**Scope.** This is the A5-family protected-host receipt only. It does not
render/check the arms-frozen record, does not stage into the artifact root, and
does not replace the `arms_freeze check` (which needs A§13 `frozen: true` and
the rendered record). It adds live checkpoint/temperature/pin/PRE-SELECT
verification that the accepted review `201d6ab5` did not perform on the host.

## Tests and review

- **No repository code, signed file, pin, tolerance, budget or environment
  changed.** The verifier is read-only; it hashes prediction files without
  parsing vectors and projects only scalar `complete.json` fields. No label,
  test/evaluation value, G.5 seal or signed-file body was read. No GPU job,
  lease, campaign, smoke or install was started.
- No `r1/tests` suite applies: the branch adds one report, one receipt JSON,
  the read-only verifier, its expected-value table and a checksum list. All
  four checksum entries verify.
- **Review verdict: the deliverable is pending independent review.** The
  accepted review `201d6ab5` covers the A5 `-b` result and the staged freeze
  draft only. Please route
  `compute-20261208-01-a5-b-host-receipt` @ `51c3566d` for a fresh reviewer
  before the receipt is cited at freeze.

## Idle, running elsewhere and blocked

- **Running (ours):** none. No tmux session on Ada, TASL-2, TASL-7 or
  deepthought; no HTCondor request of ours.
- **Idle for us:** Ada cards 0–7 (5 MiB / 0 %, no compute apps), TASL-2
  (353 MiB / 0 %, load 0.17), TASL-7 (45 MiB / 0 %, load 0.99), deepthought
  (load 1.19, 471 GiB available).
- **Running elsewhere:** deepthought HTCondor `760193.0` is held (Paper A, not
  ours); TASL-7 carries only foreign CPU history, no compute app. Pool: NEMO2
  `g3526` 4 GPUs and `g4401`/`g4402` H200 slots are Unclaimed but every one
  reports `Start=false`; deepthought/deepthought2 are `Owner`. Nothing is
  startable; no request was edited or queued.
- **Blocked, with dependency:**
  1. **Host-side `arms_freeze check`** — waits for the coordinator to set A§13
     `frozen: true`, render the arms-frozen record under `docs/r1/arms_frozen/`
     and publish it. No Compute card yet; the command is Local's scripted
     invocation.
  2. **Arms-frozen Run II on deepthought** — the new card (`6ec8881d`) says to
     start when Local publishes the updated wrapper/command list. Compute has
     the read-only host receipt ready; the full Run II (STATIC, 10 A3
     artefacts, 13 A5 checkpoint trees + temperatures, 13 `-b` predictions and
     receipts, two Qwen bin-logit files, `postfreeze-fields`, render and
     `check.sh` with the three release roots) still waits on that list.
  3. **Official D.3b same-job smoke** — after the freeze and the coordinator's
     `arms_freeze check`; its step 5 supplies the per-call positive
     prompt/completion-token measurement. The rehearsal/isolation check is
     already delivered (report 85) and is not repeated.
  4. **D.3b launch** — the author's launch line after the smoke.
  5. **Gemma attempt 3** — author decision; stays stopped at
     `corrected/33210104`.

## What happens next (the next round checks this)

1. Re-fetch `origin/coord/coordinator` and `origin/main`; take any new Compute
   card first.
2. Take the Run II card when Local's wrapper/command list is published: fresh
   clone at the then-current main on deepthought, pass II-P1..P7, stage the
   private artefacts, run the receipt/bin-logit and II.2 coverage checks,
   `postfreeze-fields`, render and `check.sh`; report the record sha256 and both
   check outputs. If the list is not published, keep staging read-only and
   report the dependency.
3. After the freeze, run the official same-job smoke only when carded; include
   the per-call token measurement.
4. Keep the routine host/pool watch; do not edit a pool request and do not
   retry Gemma or A5.

## Decided alone

Treated the protected-host reconciliation as independent of the unpublished
freeze record and ran it read-only while the freeze waits; based the branch on
the new main `b322b6f9a` after it advanced mid-round; hashed private prediction
files without parsing them; staged, copied and deleted nothing; did not run the
`arms_freeze check`, the official smoke or any A5 arm again.
