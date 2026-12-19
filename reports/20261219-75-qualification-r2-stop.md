# compute/20261219-75 addendum 20 — corrected qualification attempt 760392.0 FAILED on sidecar ContextOverflow; STOP for joint root-cause check with Codex; no retry submitted

- **Task ID / base.** `compute/20261219-75` addendum 20 (tier 2 engineering qualification).
  Fetched `origin/coord/coordinator` `1b5a9a99e9159af95f2fead4017d9ca4fc07552c`; `origin/main`
  `d0316a5dd1cbead975cd552d2329b797bb1bf91a` (research main; R1-B-4A-CONFIRMATION unchanged);
  base `origin/coord/compute` `2eced59d749eb46e69f2e1a2a6e55d3531ce9c18`. **Pause/holder checked
  first:** local `PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `COORDINATOR` names the same holder; tmux pane `%40` live; queue RUNNING. **-63 first and
  untouched**; no §4A/§4F/D.3c file, pair, root, service or charge touched.
- **Result: FAIL** of the single corrected qualification attempt `760392.0` (key
  `pbc-20261219-75-a100-qual-r2`), terminal `JobStatus 4`, `ExitCode 2`, `NumJobStarts 1`,
  `RemoteWallClockTime 435.0 s`, `RemoteHost` undefined on `slot1_6@c03-001-175.gridka.de`
  (A100-PCIE-40GB, 1 GPU, 2 CPUs). Journal `intent` `2026-12-19T02:55:23Z` and `submitted`
  `2026-12-19T02:55:30Z`; receipt `STOP` is `FAIL rc=2`. One attempt only; **no retry or
  resubmission was made**. Failure is the same reason class as attempt `760391.0` (isolated
  sidecar HTTP failure at fixture request 6), so per addendum 20 the qualification line STOPs
  and a joint root-cause check with Codex comes next (R1-BC-EXPERIMENT-TIME rule 5).
- **Root cause now recorded by the fixed client (not the profiler).** Phase 1
  (`isolated_proposer`) passed 8/8 cleared responses (startup 10.8997 s, peak 21,583 MiB GPU).
  Phase 2 (`isolated_sidecar`) started with health digest `a27ed3f1…`, version
  `A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d…` (startup 46.1984 s, peak 9,383 MiB GPU),
  and served requests 0–4; request 5 (`openml_ionosphere__s103-trial-010`, 3,255-char prompt)
  returned **HTTP 500**, body `{"error": "ContextOverflow('state exceeds 1024 tokens: 1104')"}`,
  raised at `r1/c3/train/model.py:348` → `pydeps/kev/model.py:103` (`max_state = 1024`).
  The `sidecar_iso.log` has the Triton/FLA fallback warnings but **no Kineto profiler
  thread-affinity error**; profiling was closed before serving and is not the cause. The
  client recorded HTTP status, body (≤4 KB) and the exception chain as addendum 20 required.
  Co-resident orders, proposer/forecast matching, decision/ledger comparisons and `c` were
  not reached. GPU returned to baseline (4 MiB used, 40,461 MiB free after); service cleanup
  exit 0, no forced kill. HTCondor queue is empty for `dwong`; `slot1_6` is no longer claimed.
- **Charge and budget.** `RemoteWallClockTime 435.0 s` (`TimeSlotBusy 424 s`,
  `TimeExecute 132 s`) = **0.1208333333 GPU-h** actually held including staging/transfer.
  §4F engineering ledger: attempts a 524 s + b 214 s + c 369 s + qualification 447 s = 1,554 s
  (0.4316667 GPU-h), plus this 435 s = **1,989 s = 0.5525 GPU-h of the 2.0 GPU-h cap**;
  remaining **5,211 s = 1.4475 GPU-h**. The FAIL is charged in full and is not a PASS or a
  configuration qualification.
- **Evidence.** Collected under `reports/20261219-75-qualification-r2-stop/evidence/` with
  `SHA256SUMS` (`57dce204…`, 21 entries verify): `receipt/result.json` sha256 `4ea6fb64…`,
  `receipt/placement_isolated.json` `cace69c6…`, `receipt/sidecar_iso.log` `3a6b40de…`,
  `receipt/probe.log` `9928eedb…`, `receipt/monitor.jsonl` `f5c72f38…`,
  `condor_history_760392.txt` `41aac689…`, HTCondor user log `e08d8e1f…`; pinned script
  hashes `replay75.py` `15abc1c9…`, `sidecar_qual.py` `14bda6b4…`, fixture `4c6a0eb4…`.
  Pre-use checks in `receipt/probe.log` show all pinned inputs OK.
- **What decided alone.** Recorded the FAIL, booked its charge in full, preserved all evidence,
  stopped the qualification line without retry, and touched nothing else.
- **Blocker / clearing check.** Affected operation: the §4F A100 configuration qualification
  (`reports/20261219-sci-packets/B4F_DESIGN_V2_SCIENCE_RULING.md` addendum 2 checks) on the
  fixed TOpAS `c03-001-175` A100 + multiarch build `620d2225c` + bundle v3 configuration.
  Concrete binding condition: the cleared fixture contains a 1,104-token sidecar state while
  the pinned sidecar model enforces `max_state = 1024`; any rerun of the same fixture on the
  same pinned sidecar fails at request 6. Owner: Coordinator + Codex joint root-cause check
  (R1-BC-EXPERIMENT-TIME rule 5) to decide whether the fixture, sidecar context pin or
  qualification protocol needs correction within the remaining 1.4475 GPU-h; no
  resubmission from Compute until that decision.
- **Tests / review.** No code change in this report; tier 2 technical acceptance by the
  Coordinator. No Science verdict applies to a failed engineering attempt.
- **Other ready work / active jobs.** `-63` continuation untouched and healthy: latest
  watcher iteration 64 at `2026-12-19T03:06:08Z`: 182 complete attempts, 183 attempt dirs,
  60 pair checks pass, 0 nonpass, 0 retried arms, 0 stopped terminals,
  `pair_hours_used=10.804440178672472` of 243.313125, `services_alive=2`, `return_code=null`;
  relay last `SHARED_VERIFIED` 03:00:09Z files=84; host tmux sessions
  `pbc-20261218-63c-continuation` (pane 2646823), `pbc-20261218-63c-watch-2` (pane 2664232),
  `pbc-a4c-anchor-2` (pane `2633041`); Mac relay
  `pbc-20261218-63c-relay` pane `77734`; handoff file updated with this state. **TASL-2**
  remains unreachable (SSH alias unresolved; `dowling@100.120.160.70` TCP timeout at 03:07Z);
  recorded clearing check unchanged. **TASL-7** reachable (GPU 48 MiB used / 24,025 MiB free;
  no D.3c or C job of ours), locks `gpu0.lock` and `cpus-4-7.lock` present and untouched.
  **Local -79** review of the D.3c budget guard/isolation returned NOT ACCEPT with five
  blocking findings; Compute will fix findings 1–5 on the `-76` branch and rerun affected
  tests in this round. `-77` pilot bounds delivered; pilot waits for Local `-78` delivery,
  Science ACCEPT and PLAN. `-68` parked. Old STOPs preserved.
- **Slot / branches / inherited name.** Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused clean/detached at `2eced59d7` after `worktree_budget.py --check-reuse`; zero new
  worktrees and zero local branches created; report pushed `HEAD:refs/heads/coord/compute`
  without force. Inherited worker-home local name `compute-20261209-round155` =
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP state
  preserved; dependencies: live `-63` and that state; Coordinator collection after acceptance).
