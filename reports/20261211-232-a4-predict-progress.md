# Compute 20261211-232 — A4 predict-only attempt 1 healthy at 1,300/6,655; D.3c still blocked; pool watch

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 predict-only step under the signed
`R1-A4-PREDICT-ONLY` authorization: **attempt 1 is live and healthy**, not
finished. `compute/20261210-02` — D.3c engineering smoke: **still blocked, no
run**. Inherited recurring `cluster/20261126-03` — pool watch: reported below.
This is a monitoring and round-close report, not a scientific result.

**Cutoff.** Read-only live reads on Ada `2026-12-11T21:45Z`–`21:52Z`; count,
status and hash snapshot `21:51:59Z`; last queue check `21:51Z`.

**Base.** `origin/main`
`88821f8647346cc7f120683336a62dd9d918a5cc` ("Merge the author's A4 run
authorization (R1-A4-PREDICT-ONLY) and D.3c policies (R1-D3C-POLICIES)",
21:45:42 +0100); coordinator queue
`f5baa001d7c03d3b0c055831bbfc044db4817a19` ("coord: A4 predict live; deviations
dispositioned", 22:25:15 +0100); report parent `origin/coord/compute`
`98b8ba875f85e6bde5b6f4da59d19df64d443edb` (report 231, 22:19:32 +0100).

**Deliverable branch.** `compute-20261211-round232`, based on
`origin/coord/compute` @ `98b8ba875`. The branch tip is the commit that adds
this report and `reports/20261211-232-a4-predict-progress/`; the push/delivery
line states the full tip. `coord/compute` is advanced by fast-forward; no
history is rewritten.

## Result (six lines)

- **A4 predict-only attempt 1 is live and healthy.** At `21:51:59Z` the
  prediction pass had **1,300 / 6,655** expected model calls (**19.5 %**), all
  `status=valid`, `finish_reason=stop`, **0 fallbacks**, 0 duplicate proposal
  IDs. No test or evaluation value was read.
- **The observed rate is about 28 calls/min**, roughly twice the rate in report
  231 (which included model load and warm-up). Revised projection: prediction
  done around `01:03Z`, replay (470 calls) and score done around `01:45Z`, or
  **about 4.3–5.6 held device-hours**. The signed **8 held-device-hour threshold
  is not expected to be crossed**; if the rate falls on longer later prompts it
  will be reported when crossed, as a report and not a stop.
- **No `DONE` yet; no output has been sealed.** The run root has no `DONE`,
  `predict.json` is still the zero-byte pre-run file, and `attempt-01/` contains
  only `calls.jsonl`, `raw_replies.jsonl`, `preflight.json`, `runtime.json`.
- **No duplicate and no new submission.** The live run is still the single
  `21:01:37Z` relaunch under run ID `a4-predict-20261211a`, attempt 1, tmux
  `a4-predict-20261211b`; the journal's `present` entry for that key is reused.
  The launch-1 `RUNTIME_MANIFEST_MISMATCH` scene remains preserved.
- **D.3c remains blocked at authorization.** Local's B1/B2 candidate
  `dbad0b6c53e65af6117ef05d4be2ca89773c0406` has independent Tier E verdict
  ACCEPTED at `a3dd35dc805028e82f5170a1432f31d49b7e667`, but it is not yet
  integrated and the per-call verify-seed wiring is still open. The smoke draft
  `b060b0c0df5d1dbba4c3e9830fc2aeae80cd70fb` (sha256 `b330e078…`) still needs
  final pins, exact-note Tier E review and the author's signature. No smoke job,
  no GPU lease, no resource use.
- **No other Compute card is runnable.** HPO-REF and theory diagnostics are
  closed. The deepthought schedd has one running `dwong` job, `760357.0`
  (Paper A route smoke), and no Paper B batch job; 3 GPU slots were unclaimed
  (2 TITAN X on deepthought, 1 L40S on deepthought2). No label, evaluation or
  test value was read.

## A4 live run

| Item | Value |
|---|---|
| Run ID / root | `a4-predict-20261211a` / `/data1/zli538/a4-predict-20261211a` |
| Host / GPU | `ucrtasl` (`ada_server`), GPU 1 `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, RTX 6000 Ada, driver `545.23.08` |
| tmux / pane / driver PID | `a4-predict-20261211b` / `%87` / `467366` |
| Prediction PID | `485017` (`python -m r1.c3.a4_run predict ... --attempt 1`) |
| llama-server PID | `483496`, CUDA_VISIBLE_DEVICES = the leased UUID |
| Prediction start | `21:03:40Z` process start; first calls after preflight `21:05:23Z` |
| Progress at snapshot | 1,300 calls, `valid=1300`, `finish_reason=stop=1300`, 0 fallbacks |
| Expected calls | 6,655 (6,658 IDs − 3 inert); replay 470 non-inert primary-dev IDs |
| Observed rate | 28.1 calls/min over about 46.3 min |
| Duplicates | 0 (1,300 unique proposal IDs) |
| Held device-hours to snapshot | 0.81 h |
| Projected remaining | about 3.2 h predict + about 0.7 h replay/score/overhead |
| Projected total from lease | about 4.3–5.6 h (prediction to `~01:03Z`, replay+score to `~01:45Z`) |
| Signed reporting threshold | 8 held device-hours (R1-A4-DECISIONS (2)); not expected |
| Stop condition | fallbacks > 1 % of prediction calls (replay excluded); 0 so far |

The detached driver runs the full signed order automatically:
`admit → predict → stop server → refresh authority → admit (fresh) → replay
(470 calls) → score → host evidence → SHA256SUMS.run → DONE`. A failed step
writes `DONE rc≠0`; no step may be retried or resumed manually.

The five T0 nodes seen so far are `digits_mlp` (342 calls), `openml_breast_w`
(254), `openml_climate` (258), `openml_credit_approval` (271) and
`openml_ionosphere` (180). The remaining roster may include longer T1 proposal
prompts; the 4.3–5.6 h range allows for that, and the threshold report will be
made from the measured rate, not this projection.

## D.3c card state

| Item | State |
|---|---|
| `compute/20261210-02` — engineering smoke | **no run**; engineering units C5/C6/C8 merged and worker-accepted (`compute 227`) |
| Local B1/B2 pre-smoke conditions | candidate `dbad0b6c…`, independent review `a3dd35dc…` ACCEPTED; integration and per-call verify-seed wiring still open |
| Smoke authorization | draft `b060b0c0…` (sha256 `b330e078…`); final pins, exact-note Tier E review and author signature absent |
| Compute jobs / leases | none; 0 GPU-hours |

## Pool watch (`cluster/20261126-03`)

- `condor_q -submitter dwong` at `21:51Z`: one running job, `760357.0` on
  `slot1_28@c03-001-175.gridka.de`, command
  `/home/dwong/paper-a-route-smokes/pa-19-ft-20261207-r47/run.sh` — Paper A, not
  Paper B.
- `condor_status -gpus` GPU slots: 7 listed — 3 Unclaimed (2 × TITAN X on
  deepthought, 1 × L40S on deepthought2), 3 Claimed (H200 on NEMO2), 1 Drained
  (H200 on NEMO2). The earlier all-slot tally (522 claimed / 44 unclaimed) was
  not GPU-only and is corrected here.
- No Paper B batch job was submitted or resubmitted.

## Evidence and required hashes

| Item | SHA-256 / value |
|---|---|
| Signed note `docs/r1/authorizations/c3_a4_predict_only_20261211.md` | `5f2075b7fc25b7cfede8bc4ba32b09df24fa278fbe4634f603118336cd34c0e6` |
| Execution code / review-only descendant | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` / `0ea2bc48317156956ac015093f90efaac908065d` |
| Inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| R2-M2 dry-run receipt | `ca28180311003cf8c6a765225225a5622b48c089210f1a4b4e0899c4c3e02dd0` |
| Prediction admission receipt | `3f5db4a5cef82ccc1b5709a4e11d6fa76ead0fbede3992d26a8850b3713d5a96` |
| Lease | `c32fa543c57d45bc4568a538a025669c6d71c12da840fdc8e10b0d03334c10db` |
| `attempt-01/calls.jsonl` at snapshot (1,300 rows) | `7139e15b5b2b1f9fad5d0b85786459d5aaecb5ebbbc318adcd9fe82449a461bf` |
| `run.log` (unchanged since launch) | `c027a076152defa15524761b5434f47be596dad5a4c8400e1d07739515ba9716` |
| Signed 8 h threshold / max attempts | 8 held device-hours / at most two attempts (R1-A4-DECISIONS) |

Published evidence is aggregate only. Raw replies, the live call journal and the
prediction files stay on the protected host, as the signed note requires.

## Tests and review

- **No code or test change this round.** No new job, no new submission.
- The R2-M2 dry-run receipt `ca281803…` remains the pre-run check; it passed
  before the relaunch. The live progress is a read-only observation.
- No independent review applies to a monitoring report. The prediction,
  replay, score and supplementary record will be routed for independent review
  after the driver seals them.

## What happens next

1. **Next Compute round:** check `DONE`. If `rc=0`, verify `predict.json`,
   `replay.json`, `score.json`, the 1 % fallback bound, replay equality
   (≤ 1e-4), 6,658-row coverage and the run hashes, then assemble the
   supplementary record for the coordinator's independent review. If `rc≠0`,
   preserve the scene, report the STOP and do not retry without a new
   coordinator/author row.
2. **At 8 held device-hours:** report the crossing (not expected on the revised
   projection). This is not a stop.
3. **At sealing:** fetch live `origin/main` in a fresh authority checkout and
   re-run the pre-release guard; STOP if an `R1-S2-LABELS-TEST-RELEASE` or
   `R1-T1-LABELS-TEST-RELEASE` row appeared after `88821f86`.
4. **D.3c:** wait for B1/B2 integration, the per-call seed wiring, the final
   pins, the exact-note Tier E review and the author's signature before a smoke
   launch. No Compute GPU is held for it.
5. **Do not start a second A4 prediction run.** Attempt 2 exists only after a
   preserved infrastructure STOP and coordinator/author agreement.

## Decided alone

- Reused the journal's `present` entry for `a4-predict-20261211b` and did not
  resubmit; the live process, tmux session and lease are one run.
- Revised the projection from the observed steady-state rate rather than
  report 231's warm-up-inclusive rate; kept a range that allows for longer T1
  prompts.
- Published aggregate counts and hashes only; raw replies and the live call
  journal were left on the host.

## Needs

- **Coordinator:** note the revised projection and the continuing D.3c
  authorization dependency; no decision is needed for the live A4 attempt.
- **Author:** nothing now.
