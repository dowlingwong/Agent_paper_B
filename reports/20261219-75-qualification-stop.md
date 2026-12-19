# compute/20261219-75 addendum 20 — corrected qualification attempt 760392.0 FAIL: STOP (fixture context overflow; joint root-cause check with Codex next)

- **Task ID / base.** `compute/20261219-75` addendum 20 (tier 2 engineering qualification).
  Fetched `origin/coord/coordinator` `b7b538d587b9237c641b2037dbcac61bad7d6c08`;
  `origin/main` `4c4c03ac37209b804304a6bdb7faae1c9d03d3bb`; base `origin/coord/compute`
  `ef6f8d2807cfdfd8031fce181de41f46adea6f30`. Pause/holder checked: `PAUSED` absent; holder
  `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING. **`-63` untouched**
  (read-only 03:05Z: tmux continuation/watch/anchor alive; watcher iteration 63 at 02:56:07Z:
  `complete_attempts=179`, `attempt_dirs=180`, `pair_checks_pass=59`, `pair_checks_nonpass=0`,
  `retried_arms=0`, `stopped_terminals=0`, `pair_hours_used=10.637535561654303` of 243.313125,
  `services_alive=2`, `return_code=null`; relay last `SHARED_VERIFIED` 03:00:09Z files=84 for
  `openml_breast_w__s11100060`; no audit/outcome read).

## Result (STOP)

- **Job 760392.0** (cluster 760392, key `pbc-20261219-75-a100-qual-r2`, submitted once
  02:55:23/30Z after the 20-minute review window with no review) terminated at
  `2026-12-19T03:03:35Z` with `JobStatus=4`, **ExitCode 2 (FAIL)**, `RemoteWallClockTime=435.0 s`
  (`TimeSlotBusy=424 s`, `TimeExecute=132 s`). **Charge 435 s = 0.1208333 GPU-h.** §4F
  engineering book: 524+214+369+447+435 = **1,989 s = 0.5525 GPU-h of 2.0**; **remaining
  5,211 s = 1.4475 GPU-h**. No retry under addendum 20: same reason class as 760391.0; **stop
  for the joint root-cause check with Codex (R1-BC-EXPERIMENT-TIME rule 5)**.
- **Fixed instrumentation worked; the cause is the fixture, not profiling.** `sidecar_iso.log`
  has **no Kineto thread error**; `placement_isolated.json` shows the placement check ran in the
  main thread (`140143690991424`, native id 1624, same as model load), took 1.577 s, closed
  `torch.profiler` before `start()`, recorded all 4,239,535,169 parameter/buffer elements on
  `cuda:0` (1,903 leaf modules, 11 leaf types), 112 CUDA/188 total events, finite 12-bin
  placement output summing to 1.0. Serving requests ran in a different thread
  (`140109430122048`), with `serving.profiler_used=false`, recording only
  `torch.cuda.memory_*`/thread identity. Proposer: 8/8 HTTP 200; sidecar: 5 HTTP 200 then
  **request 6 HTTP 500**. The fixed client captured every exchange and the failure:
  ```
  body: {"error": "ContextOverflow('state exceeds 1024 tokens: 1104')"}
  trial_id: openml_ionosphere__s103-trial-010   step_index: 5   prompt_chars: 3255
  ```
  `result.json` `request_failures` has status 500, body, `response_exception_chain` and
  `validation_exception_chain`; no retry. GPU baseline returned (`initial`/`after` both
  4 MiB used, 40,461 MiB free on `GPU-adfd71c5…`); sidecar exited cleanly (`exit 0`,
  `forced_kill=false`); `condor_q -submitter dwong` = 0 jobs; slot released.
- **Root cause (concrete, deterministic).** The Kev/Qwen sidecar pointer model has
  `max_state=1024` (`docs/r1/reports/qwen4_kev_exp2_20261206/REPORT.md:128`; same
  `ContextOverflow: state exceeds 1024 tokens` in earlier cleared reports). The pre-specified
  cleared timing fixture (`replay_fixture.json`, sha256 `4c6a0eb4…`) chose 8 T0 manager prompts
  by character length 2,301–3,765 without tokenizing for the sidecar `state`; prompt index 5
  (`3255` chars) is **1,104 sidecar tokens**, and indices 5–7 (3255/3483/3765 chars) exceed
  1,024. The same request-6 failure in 760391.0 was this ContextOverflow, not the profiler;
  the old client had discarded the HTTP 500 body. This is a pre-specification/fixture validity
  defect, not infrastructure and not fixable by instrumentation or retry; it fails
  deterministically before any replay comparison or `c` measurement.
- **Blocker / clearing check.** Affected operation: the `-75` addendum 18–20 cleared timing
  fixture and qualification. Owner: Coordinator + Codex joint root-cause check
  (R1-BC-EXPERIMENT-TIME rule 5), with Science if the cleared timing workload/pre-spec changes.
  Clearing check: one revised, reviewed pre-specification/fixture (new hashes) whose cleared
  prompts all fit the pinned sidecar's 1,024-token `state` limit for every arm/order, verified
  by actual token counts before submission and a CPU/stub check; no silent fixture edit, no
  third qualification attempt without a new decision/card. Existing 8-prompt fixture and
  pre-spec `c7a2fdab…` preserved as used attempts.

## Evidence and hashes

- `reports/20261219-75-qualification-stop/receipt/` (`result.json`, `placement_isolated.json`,
  `sidecar_iso.log`, `proposer_iso.log`, `probe.log`, `monitor.jsonl`, `exit`, `STOP`),
  HTCondor user log `pbc-20261219-75-a100-qual-r2.log`, `submit.out`, `submitted.log`,
  `receipt_summary_r2.json`; `SHA256SUMS` sha256
  `ebe8b99cc95e07acc09dce642b6e4b2954019aeea2f251da1897e9f01ee7aaf2` (all entries verify).
- Job inputs unchanged from the reviewed fixed set: `replay75.py`
  `15abc1c988662959b7a019e5fa18c83d7089a6b3a6897cff857b6a0e2596a479`; `sidecar_qual.py`
  `14bda6b47ab2e75ddcc500c667828a10211dd3b51e7d9cadca0e323b38934557`; `replay75.jdl`
  `d07e4c642628c6550702782a0891a92a71d97474e69a1cd6984f0bf928fde723`; fixture
  `4c6a0eb4dd24fa5cc23c8e7ae844dd1c69a8a89f548b45688f51e23643bdb3a0`; bundle v3
  `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`.
- Previous attempts/STOPs preserved: 760388.0, 760389.0, 760390.0, 760391.0, and this 760392.0;
  old local work dirs/`attempt-760391`/`attempt-760392` retained; no cleanup of remote dirs.

## Other pending / slots

- `-76` addendum 9 r2 delivered (`c6acc638b`); Local `-79` review pending; TASL-2 still
  unreachable at last check; no D.3c GPU work/launch. `-77` bounds delivered; pilot waits for
  Local `-78`, Science ACCEPT, PLAN. `-69` reference v3 delivered; `-68` parked. All closed
  reads/STOPs preserved.
- Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean detached at `ef6f8d280`; zero new worktrees (321/32 inherited) or local branches
  (24/20 inherited). Inherited `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP state
  preserved; dependencies: live `-63` and that state). No protected read.
