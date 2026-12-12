# Compute 20261212-236 — A4 prediction at 6,162/6,655, 0 fallbacks; D.3c still blocked; pool watch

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
`80059ff822d7e9a41436671d91f73c5716fc14ad` ("coord: daily backup; cleanup
round; Local storage rule first", 00:31:25 +0100; no new Compute card);
report parent `origin/coord/compute`
`3944be70cd54990efea715a0c158fb5c218552b5` (report 235, 00:34:03 +0100).
The live A4 run's authority base is the signed launch commit
`88821f8647346cc7f120683336a62dd9d918a5cc`, as its `run.log` records.

**Deliverable branch.** `compute-20261211-round236`, based on
`origin/coord/compute` @ `3944be70`. The branch tip is the commit that adds
this report and `reports/20261212-236-a4-progress-d3c-blocked/`; the delivery
message states the full tip. `coord/compute` is advanced by fast-forward; no
history is rewritten.

## Result (six lines)

- **A4 predict-only attempt 1 is live and healthy.** At `00:07:50Z` the
  prediction pass had **6,162 / 6,655** expected model calls (**92.6 %**), all
  `status=valid`, all `finish_reason=stop`, **0 fallbacks**, 0 duplicate
  proposal IDs. No test or evaluation value was read.
- **Recent rate about 40 calls/min** (1,373 calls since the 23:33:25Z snapshot;
  the whole-pass average is about 33.7/min). Projection: prediction done around
  `00:20Z`; replay (470 calls) and score done around `00:32Z`–`00:40Z`, or
  **about 3.6–3.9 held device-hours** from the `21:03:29Z` lease. The signed
  **8 held-device-hour threshold is not expected to be crossed**; if it is, it
  will be reported as a report and not a stop.
- **No `DONE` yet; no output has been sealed.** At the snapshot the run root
  has no `DONE`, `predict.json` is still the zero-byte pre-run file, and
  `attempt-01/` contains `calls.jsonl`, `raw_replies.jsonl`, `preflight.json`,
  `runtime.json`.
- **No duplicate and no new submission.** The live run is still the single
  `21:01:37Z` relaunch under run ID `a4-predict-20261211a`, attempt 1, tmux
  `a4-predict-20261211b`; the journal's `present` entry for that key is reused.
  The launch-1 `RUNTIME_MANIFEST_MISMATCH` scene remains preserved.
- **D.3c remains blocked at authorization; nothing was launched.** Writer
  advanced the engineering-authorization draft to
  `892b0cb6bbb8d1777c050bc21b6f48013ace32f6cd85022d3e7782036c562bab`
  (`origin/writer-20261211-03-d3c-smoke-authorization` @ `5e48facf`, 01:01 CET)
  with `baseline_policy: counted_in_w` and `verify_seed_policy: per_call`, but
  it is still `approved: false` and all five pins remain `<pin>`. Local's
  per-call runner is at `53f38821` (00:12 CET), not merged and with no
  independent review branch. The pre-declaration on `main` is still
  `fb663aa9…`, `approved: false`, both policy slots placeholders. No D.3c
  launch card exists. No smoke job, no GPU lease, no resource use.
- **No other Compute card is runnable.** HPO-REF, the theory diagnostics and
  the inherited kit-c1 and expansion G.1b takeover cards are closed. The
  deepthought schedd has no Paper B batch job. No label, evaluation or test
  value was read, and no release row appeared after the A4 authority commit.

## A4 live run

| Item | Value |
|---|---|
| Run ID / root | `a4-predict-20261211a` / `/data1/zli538/a4-predict-20261211a` |
| Host / GPU | `ucrtasl` (`ada_server`), GPU 1 `GPU-aa340032-6f94-9783-8f3d-50a15da47a6f`, RTX 6000 Ada, driver 545.23.08 |
| tmux / driver PID | `a4-predict-20261211b` / `467366` (driver script `467370`) |
| Prediction PID / server PID | `485017` / `483496` |
| Prediction start | `21:01:37Z` driver; first calls after `21:05:23Z` |
| Progress at snapshot | 6,162 calls, `valid=6162`, `finish_reason=stop=6162`, 0 fallbacks, 0 duplicates |
| Expected calls | 6,655 (6,658 IDs − 3 inert); replay 470 non-inert primary-dev IDs |
| Recent rate | about 40 calls/min (1,373 calls since 23:33:25Z); whole pass about 33.7/min |
| Held device-hours to snapshot | 3.07 h (lease selected `21:03:29Z`) |
| Projected finish | prediction `~00:20Z`; replay + score `~00:32Z`–`~00:40Z`; about 3.6–3.9 h total |
| Signed reporting threshold | 8 held device-hours (R1-A4-DECISIONS (2)); not expected |
| Stop condition | fallbacks > 1 % of prediction calls (replay excluded): 0 so far |

The detached driver still runs the full signed order: `admit → predict → stop
server → refresh authority → admit (fresh) → replay (470 calls) → score → host
evidence → SHA256SUMS.run → DONE`. A failed step writes `DONE rc≠0`; no step
may be retried or resumed manually.

**Card co-tenancy.** The A4 server was the only compute process on GPU 1 at the
snapshot (21,684 MiB; 26,730 MiB free). New foreign processes appeared on cards
0, 2, 5, 6 and 7 during this round (about 12 GiB each; different cards, not
touched). Cards 3–4 carry other users' processes. The lease rule was satisfied
at admission: 39,261 MiB free against the signed 34,816 MiB floor.

## D.3c card state

| Item | State |
|---|---|
| `compute/20261210-02` — engineering smoke | **no run**; C5/C6/C8 merged and worker-accepted (`compute 227`) |
| B1 (G.5 refuses `diff_application`) / B2 (fixture hashes) | **merged to `main` `c0dc5297b`**; independent review `a3dd35dc` accepted |
| Per-call verify-seed wiring | Local branch `local-20261212-d3c-per-call-runner` @ `53f38821` (00:12 CET); not merged, no review branch |
| Pinned pre-declaration | `docs/r1/authorizations/D3C_PREDECLARATION_DRAFT_20261211.md` SHA-256 `fb663aa9…`; `approved: false`, `frozen: false`, both policies still placeholders, `launch_paper_commit: <pending>`, `paper_code_candidate: 717f5450` |
| Engineering-scope authorization | Writer draft `892b0cb6…` on `origin/writer-20261211-03-d3c-smoke-authorization` @ `5e48facf`; `approved: false`; `paper_commit`, `harness_commit`, `launch_spec_sha256`, `independent_review_commit`, `launch_id_and_fresh_attempt_root` all `<pin>` |
| Launch card / signed authorization | none on any origin ref |
| Compute jobs / leases | none; 0 GPU-hours |

Required next owners: Local (per-call runner review/merge), Coordinator
(re-bind the pre-declaration to the merged `main` commit and publish it),
Writer (final smoke-note pins), Author (signature), then Coordinator
(publication and launch card). Compute then runs the host/artifact checks, the
smoke preflight and the eight-campaign Fashion-MNIST engineering smoke.

## Pool watch (`cluster/20261126-03`)

- `condor_q -submitter dwong` at `00:07:44Z`: **one running job, `760358.0`**
  (`dwong`, submitted 00:53). It is a **Paper A route smoke**
  (`/home/dwong/paper-a-route-smokes/pa-19-ft-20261207-r48/run.sh`,
  `train-fasttext-3c77da96.sif`), not Paper B and not launched by this agent.
  No Paper B batch job was submitted, resubmitted or edited.
- `condor_q -allusers`: two running jobs, `760341.0` (`friemer`) and
  `760358.0`; nothing idle.
- `condor_status -gpus` at `00:07:44Z`: **286 GPU slots** — 249 Claimed, 31
  Unclaimed, 5 Drained, 1 Owner. `CUDADeviceName` remains undefined on the
  slots, so the pool still advertises no H200/H100/A100/L40S device name.
- TASL-2: GPU 353 MiB used / 24,564 MiB, 0 % utilisation, 0 compute apps, no
  tmux server, no Paper B process or lease.
- TASL-7: GPU 12,512 MiB used / 24,564 MiB, 90 % utilisation; one foreign
  compute process (`2842491`, user `tianyu`, 12,454 MiB); no tmux server, no
  Paper B process or lease.
- Ada: GPU 1 is the A4 lease (26,730 MiB free); cards 0, 2–7 carry other users'
  processes (3,201–12,205 MiB used). Disk `/data1` has 2.1 TiB free. No other
  Paper B process and no D.3c root.
- deepthought: load average 1.10 / 1.17 / 1.37 at `00:07:44Z`; the query was
  answered normally.

## Evidence and required hashes

| Item | SHA-256 / value |
|---|---|
| Signed note `docs/r1/authorizations/c3_a4_predict_only_20261211.md` | `5f2075b7fc25b7cfede8bc4ba32b09df24fa278fbe4634f603118336cd34c0e6` |
| Execution code / review-only descendant | `265d16162c1e1738d5677dcf0b1894fb7d18cb64` / `0ea2bc48317156956ac015093f90efaac908065d` |
| Inputs manifest | `5977d2cecb81554ec885e08a5d82d7e4f321b105626fcbc8a2152b87e7ed6cf6` |
| R2-M2 dry-run receipt (from compute 231) | `ca28180311003cf8c6a765225225a5622b48c089210f1a4b4e0899c4c3e02dd0` |
| Prediction admission receipt | `3f5db4a5cef82ccc1b5709a4e11d6fa76ead0fbede3992d26a8850b3713d5a96` |
| Lease | `c32fa543c57d45bc4568a538a025669c6d71c12da840fdc8e10b0d03334c10db` |
| `attempt-01/calls.jsonl` at snapshot (6,162 rows) | `e18e07150919e4d2a633f3dea8186ab702ee99a618ec918526931191babee48e` |
| `run.log` (unchanged since launch) | `c027a076152defa15524761b5434f47be596dad5a4c8400e1d07739515ba9716` |
| `predict.json` at snapshot | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` (0 bytes) |
| D.3c pre-declaration draft | `fb663aa94a698e13ecb9b05e4dfa9a2ce55444f5ab74df9ac9128b8d9de31c01` |
| D.3c engineering authorization draft | `892b0cb6bbb8d1777c050bc21b6f48013ace32f6cd85022d3e7782036c562bab` |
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
2. **At sealing:** fetch live `origin/main` in a fresh authority checkout and
   re-run the pre-release guard; STOP if an `R1-S2-LABELS-TEST-RELEASE` or
   `R1-T1-LABELS-TEST-RELEASE` row appeared after `88821f86`. At this cutoff,
   `88821f86..origin/main` contains only the D.3c B1/B2 merge and its review;
   no release row appeared (PLAN.md unchanged since `88821f86`).
3. **Record assembly (for the next round):** commit the sealed
   `attempt-01/preselect.json` under `docs/r1/arms_frozen/` on a record branch,
   then run `r1.c3.a4_freeze render` with the sealed `inputs_manifest.json`,
   `completion_receipt.json`, `runtime.json` (checkpoint), `calibration.json`,
   `predictions.json` and that PRE-SELECT file, all against a host artifact
   root containing the run's sealed files. Then run `a4_freeze check
   --host-check-out ...` to produce the `r1_c3_a4_host_check/v1` object. The
   record, host check and proposed review package go to the coordinator; the
   independent review must bind record SHA-256, implementation commit, checker
   SHA-256 and host-check SHA-256. Predictions and raw answers stay private.
4. **At 8 held device-hours:** report the crossing (not expected on this
   projection). This is not a stop.
5. **D.3c:** wait for the per-call runner review/merge (now at `53f38821`),
   the re-bound pre-declaration, the Writer's final pins (draft now
   `892b0cb6`), the exact-note Tier E review, the author's signature and the
   coordinator's published launch card before any smoke launch. No Compute GPU
   is held.
6. **Do not start a second A4 prediction run.** Attempt 2 exists only after a
   preserved infrastructure STOP and coordinator/author agreement.
7. **Inherited takeover cards:** kit c1 and the expansion G.1b launch are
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

`a4.txt`, `hosts.txt`, `d3c.txt`, `queue.txt`, `journal-tail.txt`, `cutoff.txt`.
Checksums are in `reports/SHA256SUMS-236`.
