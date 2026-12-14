# Compute round close (14 Dec, round l) — launch-06 STOP recorded; proposer released; no other runnable card

**Task taken.** `compute/20261213-10` terminal inspection of D.3c engineering smoke attempt 6
`launch-06` (one invocation; no resubmit/restart/resume). **Base SHAs at start:**
`origin/main` `deafcc64fed70f1b196ef44591380caea0459d38`; `origin/coord/coordinator`
`d97c558cd802ffe11913179b7ec710489d3c30ef` (refetched at
`1d2cb4e0923af55ee644107a6f807d66ae43ca0c`, no new Compute card); `origin/coord/compute`
`aa4dd15cb120077e71031425ebb6397d96180347`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
**Next action stated:** check launch-06's terminal state, report per-campaign results and any
STOP, release the TASL-7 proposer immediately, preserve the root, check the queue.
Assigned worktree preserved untouched; this round used a separate clean checkout at
`$PAPERB_COMPUTE_STATE/wt-launch06-stop-20261214T184546Z`.

## Tasks taken and delivered

`compute/20261213-10` — **launch-06 STOP** (co-tenancy monitor `nvidia-smi` killed by SIGKILL
during A2 s79002 run s013). Report `reports/20261214-10-launch06-stop.md` plus evidence copies
and `SHA256SUMS.local` (99 files, verified rc 0) on branch
`compute-report-20261214-10-launch06-stop`, fast-forwarded to `origin/coord/compute`. No
repository source changed.

- **STOP at `2026-12-14T18:44:16Z`, driver `rc=1`:** `SmokeStop: co-tenancy monitoring failed
  for s013` — `nvidia-smi --query-compute-apps=…` died with `SIGKILL` (signal 9). Root seal
  verified on TASL-2 (7,260 entries, rc 0): `STOP.json` `dc68f287…`, `CAMPAIGN-STOP.json`
  `f7d94cd0…`, root `SHA256SUMS` `4445c19b…`; failed unit A2 s79002 `STOP.json`
  `e0e879d9…`.
- **3/8 campaigns complete** (`A0/s79001`, `A0/s79002`, `A2/s79001`), A2 s79002 partial (13
  worker runs all `ok`, 13 manager calls, 23,010 tokens; step 13 `stop_controller_contract`),
  A3/A5 not started. Whole attempt: **73** worker run records (`ok`), **90** manager calls,
  **161,106** tokens; campaign worker seconds 803.965 s + partial run-record elapsed 161.707 s
  (sealed `worker_intervals` sum 971.891 s over 73 runs).
- **GPU time:** TASL-2 worker lease `1948.611790766 s = 0.5413 GPU-h`; TASL-7 proposer lease
  `4372.981397 s = 1.2147 GPU-h`; attempt 6 total `1.7560 GPU-h`; cumulative ≈ **8.1293 GPU-h**
  (6.3733 prior; 6.2 threshold already reported).
- **Proposer released immediately** at `18:44:13Z` (GPU 48 MiB, no apps, no tmux, `gpu0.lock`
  free); TASL-2 driver/sidecar/workers exited, GPU 394 MiB / no apps, leases free. Root and all
  failed attempts preserved; no retry/relaunch; no pinned file changed.
- **Root-cause limits (read-only):** no cgroup OOM event in driver (`memory.peak` 12,689 MiB,
  `oom_kill 0`) or worker (1,198 MiB, `oom_kill 0`); kernel logs not readable by uid; no foreign
  GPU process recorded at any admission/sample (`max_foreign_processes = 0`). Cause of the
  `SIGKILL` is not established from accessible records; it is a host/monitor-command failure,
  not a model outcome. Engineering only.
- **Review verdict:** no new code unit; prior Gate B `8efb1a03` ACCEPT, G6-1 matched suites and
  Gate A on published addendum G stand; no new independent code review required.
- **Journal:** `d3c-smoke-launch-06-20261214a` terminal overlay `STOP`;
  `d3c-proposer-attest-20261214d` terminal overlay `RELEASED` (`held_seconds 4372.981397`,
  `held_gpu_hours 1.2147`). No new intent or submission this round.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (GPU 394 MiB, no apps, no driver/sidecar/worker; only standing tmux sessions),
  TASL-7 (GPU 48 MiB, no apps, no tmux), deepthought/ETP and Ada for Paper B.
- **Running elsewhere (ours):** none.
- **Blocked:** `compute/20261213-13` budget-pilot readiness waits on the unsigned budget-pilot
  declaration pins and Local's production runner/seed path (Local at reviewed STOP per
  `coord/local` report `20261214-local-round-1d2cb4e0`); no Ada service started.
- **Blocked on disposition:** `launch-06` STOP needs a coordinator / D.3c ruling on attempt 7
  or closing the line; any retry needs a new launch commit/addendum, fresh TASL-7 attestation and
  Gate A/B. Do not resubmit launch-06 or restart the released proposer.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and the G.1b
  launch wait remain superseded; nothing to apply.

## What the next round should check

1. `origin/coord/coordinator` for the coordinator's D.3c disposition on the launch-06 STOP and
   any new Compute card; check `tasks/compute/` and `STATE.md` at the new tip.
2. `origin/coord/local` for progress on the budget-pilot declaration/runner (`compute/20261213-13`
   stays pending until those pins are accepted and the declaration is signed).
3. Preserve the TASL-2 `launch-06` root and all attempt-01..06 roots; no reuse, resume or
   analysis; verify no new Paper B job appeared on TASL-2/TASL-7/Ada/deepthought.
4. If a retry is authorized, require the new launch commit/addendum, fresh attestation and
   Gate A/B before any lease; otherwise close the engineering line.
