# Compute 20261211-234 — A4 predict-only at 3,627/6,655, healthy; D.3c still blocked; pool watch

**for: coordinator**

**Task IDs.** `compute/20261210-01` — A4 predict-only step under the signed
`R1-A4-PREDICT-ONLY` authorization: **attempt 1 is live and healthy**, not
finished. `compute/20261210-02` — D.3c engineering smoke: **still blocked at
authorization, no run**. Inherited recurring `cluster/20261126-03` — pool
watch: reported below. This is a monitoring and round-close report, not a
scientific result.

**Base SHA.** `origin/main`
`c0dc5297b07d5ab4546f1496d677de0a17fd1356` ("Merge the D.3c pre-smoke fixes B1
(G.5 refuses diff_application) and B2 (fixture hashes) with their review",
23:21:58 +0100); coordinator queue
`eb5dd196dbefdbac9b8edfecee0eada8a2d8fc65` ("coord: D.3c B1/B2 on main",
23:22:01 +0100); report parent `origin/coord/compute`
`fceaeb01534464ae9048482e222381686bb03c35` (report 233, 23:26:51 +0100). The
live A4 run's authority base is the signed launch commit
`88821f8647346cc7f120683336a62dd9d918a5cc`, as its `run.log` records.

**Deliverable branch.** `compute-20261211-round234`, based on
`origin/coord/compute` @ `fceaeb015`. The branch tip is the commit that adds
this report and `reports/20261211-234-a4-progress-d3c-blocked/`; the delivery
line states the full tip. `coord/compute` is advanced by fast-forward; no
history is rewritten.

## Result (six lines)

- **A4 predict-only attempt 1 is live and healthy.** At `22:59:49Z` the
  prediction pass had **3,627 / 6,655** expected model calls (**54.5 %**), all
  `status=valid`, all `finish_reason=stop`, **0 fallbacks**, 0 duplicate
  proposal IDs. No test or evaluation value was read.
- **The recent steady-state rate is about 34.3 calls/min** (1,149 calls in the
  33.5 minutes since the 22:26 report; the whole-pass average is about
  31.7 calls/min). Projection: prediction done around `00:28Z`; replay (470
  calls) and score done around `00:45Z`–`00:55Z`, or **about 3.7–4.2 held
  device-hours** from the `21:03:29Z` lease. The signed **8 held-device-hour
  threshold is not expected to be crossed**; if it is, it will be reported as a
  report and not a stop.
- **No `DONE` yet; no output has been sealed.** The run root has no `DONE`,
  `predict.json` is still the zero-byte pre-run file, and `attempt-01/` contains
  `calls.jsonl`, `raw_replies.jsonl`, `preflight.json`, `runtime.json`.
- **No duplicate and no new submission.** The live run is still the single
  `21:01:37Z` relaunch under run ID `a4-predict-20261211a`, attempt 1, tmux
  `a4-predict-20261211b`; the journal's `present` entry for that key is reused.
  The launch-1 `RUNTIME_MANIFEST_MISMATCH` scene remains preserved.
- **D.3c remains blocked at authorization; nothing was launched.** B1/B2 are on
  `main` (`c0dc5297b`). Local's per-call verify-seed runner
  `local-20261212-d3c-per-call-runner` @ `61714aac7` is not merged and has no
  independent review branch; the pre-declaration on `main` is still
  `approved: false` with both policy slots as placeholders, and the engineering
  authorization draft still has all four pins as `<pin>`. No D.3c launch card
  exists. No smoke job, no GPU lease, no resource use.
- **No other Compute card is runnable.** HPO-REF, the theory diagnostics and
  the inherited kit-c1 and expansion G.1b takeover cards are closed. The
  deepthought schedd has no Paper B batch job; the only running job is another
  user's. No label, evaluation or test value was read, and no release row
  appeared after the A4 authority commit.

## A4 live run

| Item | Value |
|---|---|
| Run ID / root | `a4-predict-20261211a` / `/data1/zli538/a4-predict-20261211a` |
| Host / GPU | `ucrtasl` (`ada_server`), GPU 1 `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, RTX 6000 Ada, driver 545.23.08 |
| tmux / driver PID | `a4-predict-20261211b` / `467366` (driver script `467370`) |
| Prediction PID / server PID | `485017` / `483496` |
| Prediction start | `21:01:37Z` driver; first calls after `21:05:23Z` |
| Progress at snapshot | 3,627 calls, `valid=3627`, `finish_reason=stop=3627`, 0 fallbacks, 0 duplicates |
| Expected calls | 6,655 (6,658 IDs − 3 inert); replay 470 non-inert primary-dev IDs |
| Recent rate | 34.3 calls/min over 33.5 min (1,149 calls); whole pass about 31.7/min |
| Held device-hours to snapshot | 1.93 h (lease selected `21:03:29Z`) |
| Projected finish | prediction `~00:28Z`; replay + score `~00:45Z`–`00:55Z`; about 3.7–4.2 h total |
| Signed reporting threshold | 8 held device-hours (R1-A4-DECISIONS (2)); not expected |
| Stop condition | fallbacks > 1 % of prediction calls (replay excluded): 0 so far |

The detached driver still runs the full signed order: `admit → predict → stop
server → refresh authority → admit (fresh) → replay (470 calls) → score → host
evidence → SHA256SUMS.run → DONE`. A failed step writes `DONE rc≠0`; no step
may be retried or resumed manually.

**Card co-tenancy.** At the `22:26Z` snapshot user `yuanliu` PID 1153449 held
1,141 MiB on the leased GPU; at `22:58:43Z` a different `yuanliu` PID 1390377
held 3,233 MiB. By the `22:59:34Z` cutoff that process had exited: the A4
server held 21,684 MiB, card 1 used 21,762 MiB and **27,378 MiB remained
free**. The run stayed within memory and had no OOM. The lease rule was
satisfied at admission: 39,261 MiB free against the signed 34,816 MiB floor.
Nothing of the other user was touched.

## D.3c card state

| Item | State |
|---|---|
| `compute/20261210-02` — engineering smoke | **no run**; C5/C6/C8 merged and worker-accepted (`compute 227`) |
| B1 (G.5 refuses `diff_application`) / B2 (fixture hashes) | **merged to `main` `c0dc5297b`**; independent review `a3dd35dc` accepted |
| Per-call verify-seed wiring | Local branch `local-20261212-d3c-per-call-runner` @ `61714aac7` (23:11 CET); not merged, no review branch |
| Pinned pre-declaration | `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md` SHA-256 `fb663aa9…`; `approved: false`, `frozen: false`, both policies still placeholders, `launch_paper_commit: <pending>`, `paper_code_candidate: 717f5450` |
| Engineering-scope authorization | draft `b330e078…` on `origin/writer-20261211-03-d3c-smoke-authorization` @ `b060b0c0d`; `approved: false`; `paper_commit`, `harness_commit`, `launch_spec_sha256`, `independent_review_commit` all `<pin>` |
| Launch card / signed authorization | none on any origin ref |
| Compute jobs / leases | none; 0 GPU-hours |

Required next owners: Local (per-call runner review/merge), Coordinator
(re-bind the pre-declaration to the merged `main` commit and publish it),
Writer (final smoke-note pins), Author (signature), then Coordinator
(publication and launch card). Compute then runs the host/artifact checks, the
smoke preflight and the eight-campaign Fashion-MNIST engineering smoke.

## Pool watch (`cluster/20261126-03`)

- `condor_q -submitter dwong` at `22:59:46Z`: **empty**. No Paper B batch job
  was submitted, resubmitted or edited.
- `condor_q -allusers`: one running job, `760341.0` (`friemer`) — not ours.
- `condor_status -gpus`: **221 GPU slots** — 184 Claimed, 21 Unclaimed,
  15 Drained, 1 Owner. `CUDADeviceName` is undefined on every slot, so the pool
  still advertises no H200/H100/A100/L40S device name.
- TASL-2: GPU 353 MiB used / 24,564 MiB, 0 % utilisation, 0 compute apps, no
  tmux server, no Paper B process or lease.
- TASL-7: GPU 12,512 MiB used / 24,564 MiB, 90 % utilisation; one foreign
  compute process (`2842491`, user `tianyu`, 12,454 MiB); no tmux server, no
  Paper B process or lease.
- Ada: cards 0, 5, 6, 7 have 49,140 MiB free; card 1 is the A4 lease
  (27,378 MiB free); cards 2, 3, 4 carry other users' processes (3,317–6,495
  MiB used). Disk `/data1` has 2.1 TiB free. No other Paper B process and no
  D.3c root.
- deepthought: load average 0.94 / 2.07 / 2.51; 471 GiB RAM available.

## Evidence and required hashes

| Item | SHA-256 / value |
|---|---|
| Signed note `docs/r1/authorizations/c3_a4_predict_only_20261211.md` | `5f2075b7fc25b7cfede8bc4ba32b09df24fa278fbe4634f603118336cd34c0e6` |
| Execution code / review-only descendant | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` / `0ea2bc48317156956ac015093f90efaac908065d` |
| Inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| R2-M2 dry-run receipt (from compute 231) | `ca28180311003cf8c6a765225225a5622b48c089210f1a4b4e0899c4c3e02dd0` |
| Prediction admission receipt | `3f5db4a5cef82ccc1b5709a4e11d6fa76ead0fbede3992d26a8850b3713d5a96` |
| Lease | `c32fa543c57d45bc4568a538a025669c6d71c12da840fdc8e10b0d03334c10db` |
| `attempt-01/preflight.json` | `f743b3dc9171a07a0b2120bcf3874cd0297d18cc49926c1f2bd872abbd13b910` |
| `attempt-01/calls.jsonl` at snapshot (3,627 rows) | `7a13205df1eee3a81d0e181e3f52f2ad920675dc653f841bf95756d4925233f1` |
| `run.log` (unchanged since launch) | `c027a076152defa15524761b5434f47be596dad5a4c8400e1d07739515ba9716` |
| Model / server (as recorded in compute 233) | `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` / `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609` |
| D.3c pre-declaration draft | `fb663aa94a698e13ecb9b05e4dfa9a2ce55444f5ab74df9ac9128b8d9de31c01` |
| D.3c engineering authorization draft | `b330e078f34b9f675227036d09158b70bcd737084328a44f4f720c4043ad3686` |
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
2. **At 8 held device-hours:** report the crossing (not expected on this
   projection). This is not a stop.
3. **At sealing:** fetch live `origin/main` in a fresh authority checkout and
   re-run the pre-release guard; STOP if an `R1-S2-LABELS-TEST-RELEASE` or
   `R1-T1-LABELS-TEST-RELEASE` row appeared after `88821f86`. At this cutoff,
   `88821f86..origin/main` contains only the D.3c B1/B2 merge and its review;
   no release row appeared.
4. **D.3c:** wait for the per-call runner review/merge, the re-bound
   pre-declaration, the Writer's final pins, the exact-note Tier E review, the
   author's signature and the coordinator's published launch card before any
   smoke launch. No Compute GPU is held.
5. **Do not start a second A4 prediction run.** Attempt 2 exists only after a
   preserved infrastructure STOP and coordinator/author agreement.
6. **Inherited takeover cards:** kit c1 and the expansion G.1b launch are
   closed on `main` (merged `166db0eb`; G.1b 460/460 determinism PASS). Neither
   was restarted, and no duplicate remote work was created.

## Decided alone

- Reused the journal's `present` entry for `a4-predict-20261211b` and did not
  resubmit; the live process, tmux session and lease are one run.
- Revised the projection from the observed recent rate; kept a range that
  allows for longer later prompts.
- Published aggregate counts and hashes only; raw replies and the live call
  journal were left on the host.
- Took no host for a new job; the only reads were read-only diagnostics.

## Needs

- **Coordinator:** note the continuing D.3c authorization dependency and that
  no Compute card is runnable after this monitoring step; no decision is needed
  for the live A4 attempt.
- **Author:** nothing now.

## Captures

`a4.txt`, `pool.txt`, `hosts.txt`, `d3c.txt`, `queue.txt`,
`journal-tail.txt`, `cutoff.txt`. Checksums are in `reports/SHA256SUMS-234`.
