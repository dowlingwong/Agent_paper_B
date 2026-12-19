# compute/20261219-75 addenda 18–19 — §4F A100 qualification job 760391.0 FAILED (one attempt used; no retry submitted)

- **Task ID / base.** `compute/20261219-75` addenda 18–19 (tier 2 engineering qualification).
  Fetched `origin/coord/coordinator` `bab2042d5e0ee77b73986297223d280944613c64`; `origin/main`
  `542ccbe21b87b6e967e4ddb7b1053cbe4ba6aada`; base `origin/coord/compute`
  `394226f72075634e9a769f5bd55ae447382a227a`. Pause/holder checked first: `PAUSED` absent;
  holder `76a2b79d-65d0-4c04-a0d3-d6927049c233` pane `%40` live; queue RUNNING. **-63 untouched**;
  no §4A/§4F/D.3c file, pair, root, service or charge touched.
- **Result: FAIL** of the single pre-specified qualification attempt `760391.0`. It terminated
  at `2026-12-19T02:22:28Z` with `JobStatus 4`, exit code 2, `NumJobStarts 1` on
  `slot1_6@c03-001-175.gridka.de`; receipt `STOP` is `FAIL rc=2`. One attempt only; **no retry
  or resubmission was made** and none is made without a Coordinator decision (the published
  pre-specification bound one attempt, no automatic retries, every FAIL preserved).
- **Job and configuration.** Journal `intent` `2026-12-19T02:14:20Z` and `submitted`
  `2026-12-19T02:14:30Z`, task `compute/20261219-75`, host `c03-001-175.gridka.de`, kind
  `htcondor`, key `pbc-20261219-75-a100-qual`, remote ID `htcondor:760391.0`. Assigned device
  `GPU-adfd71c5` = NVIDIA `A100-PCIE-40GB` (UUID `adfd71c5-135a-106c-5c3a-61eb8e713132`);
  image `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`;
  llama.cpp `620d2225cc436ab0b001e3200e590e3b286ef9ab` (version build 11669); bundle v3
  `39369bf03a4c28254bb5204f7194bdfbdddb73d2a0a9e20b317647b6ef20f159`; `replay75.py` sha256
  `22bd1eb2b188db062b85900478ba074209e4791960555cf17fe2021984a8cc92`; `sidecar_qual.py` sha256
  `edd8216019b00b5f5623c4904fe4133da800f42e1e0a9ecd2875ee6219eb2623`; fixture sha256
  `4c6a0eb4dd24fa5cc23c8e7ae844dd1c69a8a89f548b45688f51e23643bdb3a0`. All 13 model-file
  digests and 7 artefact digests verified OK in `receipt/probe.log` before use.
- **Observed failure class.** Phase 1 (`isolated_proposer`) passed: 8/8 cleared responses,
  startup 10.576 s, peak 21,583 MiB GPU. Phase 2 (`isolated_sidecar`): startup health ok
  (digest `a27ed3f1…`, version `A5/c3_sidecar/v1/Qwen/Qwen3.5-4B-Base@1001bb4d…`), 37.552 s.
  The sidecar served **5 of 8** cleared requests (the first profiled request 8.274 s; then
  0.321, 0.344, 0.362, 0.350 s; all 4,239,535,169 parameters/buffers on `cuda:0`, profiler
  130 CUDA events / 188 total, so CUDA kernels ran despite the Triton/FLA CPU-fallback
  warnings). The **6th request** (fixture step index 5, `openml_ionosphere__s103-trial-010`,
  3,255-char cleared prompt) failed client-side: `replay75.py:448 call_sidecar` →
  `valid_sidecar` (`replay75.py:282`) raised `ValueError("sidecar HTTP request failed")`.
  The pre-specified client did not record the HTTP status or error body, so the inner
  exception is not in the receipt. `receipt/sidecar_iso.log` contains
  `ERROR: External init callback must run in same thread as registerClient (786294336 != 1466140480)`
  plus the Triton 3.2 / `chunk_gated_delta_rule` reference-kernel warnings; the sidecar
  process stayed alive and recorded `signal: 15` on SIGTERM (no traceback in its log).
  Co-resident orders, proposer/forecast matching, decision/ledger comparisons and `c`
  measurement were not reached. GPU returned to baseline: 4 MiB used before and after
  (peak sidecar 9,463 MiB, min free 31,001 MiB; after `free 40,461 MiB`), within the
  `baseline+256 MiB` rule. No job process remains.
- **Charge and budget.** HTCondor history: `RemoteWallClockTime 447.0 s` (Log
  `TimeSlotBusy 437 s`, `TimeExecute 131 s`), i.e. **0.1241666667 GPU-h** actually held
  including staging/transfer. Booked §4F engineering ledger: attempts a 524 s + b 214 s +
  c 369 s = 1,107 s (0.3075 GPU-h), plus this qualification 447 s = **1,554 s =
  0.4316666667 GPU-h of the 2.0 GPU-h cap**; remaining **1.5683333333 GPU-h = 5,646 s**.
  The FAIL is charged in full; it is not a PASS and does not qualify the A100 configuration.
- **Evidence.** Collected under `reports/20261219-75-a100-qualification-fail/evidence/` with
  `SHA256SUMS`; `result.json` sha256 `eb6bfb9a…`, `placement_isolated.json` sha256
  `0dc3d150…`, `sidecar_iso.log` sha256 `00af6d0e…`, HTCondor user log sha256
  `8a3147fd…`, `STOP` sha256 `806935d0…`. `probe.log` shows the pre-use hash checks;
  `result.json` has `status: FAIL`, `started 02:20:11Z`, `finished 02:22:17Z`,
  `script_runtime_s 126.94`.
- **What decided alone.** Recorded the FAIL, booked its charge, preserved evidence, did not
  retry or alter the pinned configuration/inputs.
- **Blocker / clearing check.** Affected operation: the addendum 18–19 qualification attempt
  on the fixed TOpAS A100 configuration. Concrete failure path: any new attempt from the
  same client/job would repeat the unrecorded HTTP failure (status/body missing) and the
  observed sidecar thread/init warning. Owner: Coordinator/Science decision on a corrected
  qualification attempt (capture HTTP status/body; resolve the sidecar thread-affinity /
  Triton warning without changing the pinned A100 build unless authorized) within the
  remaining 1.5683333333 GPU-h. No workaround is attempted here; `-75` stays pending that
  decision.
- **Tests / review.** No code change in this report; tier 2 technical acceptance by the
  Coordinator. No Science verdict applies to this failed engineering attempt.
- **Other ready work / active jobs.** `-63` continuation untouched and healthy: latest
  watcher iteration 59 at `2026-12-19T02:16:03Z` (168 complete attempts, 169 attempt dirs,
  56 pairs pass, 0 nonpass, 0 retried arms, 0 stopped terminals, `pair_hours_used
  9.969908096724087` of 243.313125, services alive 2, `return_code: null`); relay last
  `SHARED_VERIFIED files=81` at `02:24:25Z`; handoff file updated separately. TASL-2 still
  unreachable (TCP timeout at 02:23Z); TASL-7 reachable (GPU idle 48 MiB, 297 GiB free;
  `gpu0.lock`/`cpus-4-7.lock` present and untouched). TASL-2 clearing check (recorded for
  `-76` addendum 7): it clears when SSH to `portal_zhixu` (`100.120.160.70`) succeeds and a
  read-only check shows the host up, the RTX 4090 free of foreign compute, free disk on
  `/home/dowling`, and a free lease, with no other user's process disturbed; it remains
  unreachable at 02:23Z and is not waited on. `-76` addendum 9 revision 2 remains
  delivered at `c6acc638b` (budget branch `1610e2778`); Local `-79` (coordinator
  `de07cd26d`) is the next review before resubmission; `-77` pilot bounds delivered; no
  new submissions for those.
- **Inherited name / slots.** Inherited worker-home local name `compute-20261209-round155`
  = `b787b04b9bc52df53fcedafec55c928a1e639bcf` unchanged (pre-existing staged/WIP state
  preserved; dependencies: live `-63` and that state). Report slot
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`
  reused detached at `394226f72` after `worktree_budget.py --check-reuse` passed; zero new
  local branches, zero new worktrees. No remote code branch created by this report.
- **Next.** Continue `-63` handoff/watch; await Coordinator decision on `-75` next
  attempt/correction (do not resubmit meanwhile); recheck TASL-2 when available; resume
  `-76` on Local/Science review; keep `-63` first.
