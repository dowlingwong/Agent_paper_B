# compute/20261219-75 addendum 22 r3 — qualification attempt 760395.0 FAILED (harness port-probe EADDRINUSE); STOP for Coordinator decision; no retry submitted

- **Task ID / base.** `compute/20261219-75` addendum 22 (tier 2 engineering qualification, r3).
  Fetched `origin/coord/coordinator` `794f42947aeea3d2d773736b5b4e34266cd282e0`;
  `origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`; base `origin/coord/compute`
  `ccbed4aa0693fd60dabc8be73c257cd649e5c778` (pre-spec `0d68c4891`; submitted report
  `ccbed4aa0`). **Pause/holder checked first:** local `PAUSED` absent; `ENABLED` =
  `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `COORDINATOR` names the same holder; tmux
  pane `%40` live (`claude`); queue RUNNING. **-63 untouched and healthy:** Mac continuation
  relay live; latest `SHARED_VERIFIED` 03:31:59Z files=87 for `openml_breast_w__s11100063`;
  no §4A/§4F/D.3c file, pair, root, service, lease or charge touched.
- **Result: FAIL** of the single authorized qualification attempt **`760395.0`** (key
  `pbc-20261219-75-a100-qual-r3`). Terminal `JobStatus 4`, `ExitCode 2`, `NumJobStarts 1`,
  `RemoteWallClockTime 422.0 s`, `TimeSlotBusy 412 s`, `TimeExecute 134 s`, `RemoteHost`
  undefined on `slot1_3@c03-001-175.gridka.de` (A100-PCIE-40GB, 1 GPU, 2 CPUs). Journal
  `intent` `2026-12-19T03:35:07Z`, `submitted` `2026-12-19T03:35:15Z`; receipt `STOP` is
  `FAIL rc=2`, `exit` is `2`. One attempt only; **no retry or resubmission was made**.
- **Corrective progress before the failure.** All job/input hashes verified in-container
  (`replay75.py`, `sidecar_qual.py`, fixture `0048b884…`, `support.tar` `39369bf0…` 3,871
  members, 7 artefact hashes). GPU assignment matched the lease
  (`GPU-adfd71c5-135a-106c-5c3a-61eb8e713132`, exactly one visible A100). **Isolated
  proposer:** 8/8 cleared prompts returned HTTP 200 (no retry, no failures), startup
  11.1997 s, peak GPU 21,583 MiB, minimum free 18,881 MiB, clean SIGTERM stop exit 0
  (no forced kill). **Isolated sidecar:** 8/8 production-state requests returned HTTP 200
  (no retry, no failure, no fallback), startup 44.1717 s, peak GPU 9,129 MiB, minimum free
  31,335 MiB, clean SIGTERM stop exit 0; sidecar digest `a27ed3f1…`, version
  `A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d826a52d1f399e183466143f4da7b741b`;
  placement check in main thread before serving showed all 4,239,535,169 model
  parameters/buffers on `cuda:0`, 115 CUDA events / 190 operator events, valid 12-bin
  probabilities, profiler closed before serving; Triton 3.2 / FLA CPU-fallback warnings
  recorded as pinned observed behaviour (no tuning or build switch). GPU returned to
  baseline (`used=4 MiB`, `free=40,461 MiB`, identical before/after); `condor_q -submitter
  dwong` empty; slot released; no foreign process touched.
- **Failure.** While transitioning from `isolated_sidecar` to co-resident order `co_ab`,
  `launch("proposer_ab", prop_base, PROPOSER_PORT, cv, mode="co_ab")` failed at
  `replay75.py:285`:
  `with socket.socket() as sock: sock.bind(("127.0.0.1", port))` →
  `OSError: [Errno 98] Address already in use` on proposer port 18097. Cause: our pre-launch
  port-availability probe creates a plain socket **without `SO_REUSEADDR`**; the just-stopped
  isolated proposer's port 18097 was still in TCP TIME_WAIT, so the probe refused before the
  co-resident service was even started. This is a harness/port-probe defect, not a
  model/service or input failure. Local CPU-only micro-reproduction
  (`port_reuse_repro.py` / `port_reuse_repro.txt`): re-binding the just-stopped server port
  without `SO_REUSEADDR` → `bind=FAIL [Errno 48] Address already in use`; with
  `SO_REUSEADDR` → `bind=OK`. Co-resident orders, proposer/forecast matching,
  decision/ledger comparison, fallback evaluation and timing `c` were not reached.
- **Charge / budget.** Actual charge in full: `422.0 s = 0.1172222 GPU-h`. §4F engineering
  ledger: attempts a 524 s + b 214 s + c 369 s + qual r1 447 s + qual r2 435 s = 1,989 s
  (0.5525 GPU-h), plus this 422 s = **2,411 s = 0.6697222 GPU-h of the 2.0 GPU-h cap**;
  remaining **4,789 s = 1.3302778 GPU-h**. The FAIL is charged in full and is not a PASS or
  a configuration qualification.
- **Evidence.** `reports/20261219-75-a100-qualification-r3-stop/` with `SHA256SUMS`:
  `receipt/result.json`, `receipt/placement_isolated.json`, `receipt/probe.log`,
  `receipt/sidecar_iso.log`, `receipt/proposer_iso.log`, `receipt/monitor.jsonl`,
  `receipt/STOP`, `receipt/exit`, HTCondor user log `pbc-20261219-75-a100-qual-r3.log`,
  `condor_history_760395.txt`, `replay.out`, `replay.err`, `port_reuse_repro.py`,
  `port_reuse_repro.txt`, plus frozen job files `replay75.py`, `sidecar_qual.py`,
  `replay_fixture.json`, `checks.sha256`, `files.sha256` (hashes match submission).
- **What decided alone.** Recorded the FAIL, booked its charge in full, preserved all
  evidence, stopped the qualification line without retry, and touched nothing else.
- **Blocker / clearing check.** Affected operation: the §4F A100 configuration
  qualification (addendum 18–19/22 checks: isolated + co-resident dual-service replay,
  matching, decisions/ledger, representative `c`) on the fixed TOpAS `c03-001-175`
  A100-PCIE-40GB + multiarch build `620d2225c` + bundle v3 configuration. Concrete failure
  path: `replay75.py` `launch()` port-availability probe without `SO_REUSEADDR` raises
  `EADDRINUSE` when reusing port 18097 after the isolated proposer stops, blocking the
  co-resident `co_ab` launch. Owner: Coordinator decision (addendum 22: a FAIL is recorded
  and not retried). Smallest correction/check: set `SO_REUSEADDR` on the probe socket (or
  remove the pre-bind probe and let the pinned service bind with its own socket options),
  extend the CPU stub to exercise fixed-port stop/restart across isolated→`co_ab` (no GPU),
  and run that CPU check only before any new authorized attempt. No attempt is repeated
  here; a new attempt would need a Coordinator decision/card within the remaining
  4,789 s (1.3302778 GPU-h).
- **Other ready work / active jobs.** `-63` untouched and healthy: Mac continuation relay
  `pbc-20261218-63c-relay` live; latest `SHARED_VERIFIED` 03:31:59Z files=87
  (`openml_breast_w__s11100063`). Own HTCondor queue empty; other users' jobs
  (760393/760394 Paper A `pa49`) untouched. **-76** waits for Local -79 re-check; **-77**
  pilot waits for Local -78 delivery, Science ACCEPT and PLAN; **-68** parked; **-69**
  add. 7 delivered; old STOPs preserved.
- **Slot / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean/detached at `ccbed4aa0` after `worktree_budget.py --check-reuse`; zero new
  worktrees and zero local branches created; pushed `HEAD:refs/heads/coord/compute` without
  force. Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP preserved;
  dependencies: live `-63` and that state; Coordinator collection after acceptance).
