# compute/20261217-45 — §4A pilot continuation checkpoint (36 pairs) and watcher restart (tier 3)

**Result:** **RUNNING, no STOP, no retry.** At 2026-12-17T22:30:35Z: 73 of 112 campaigns COMPLETE, 36 pair checks pass, 0 non-pass, 0 stopped terminals, 74 attempt directories all first attempts; fallback share **0 of 784 forecasts (0.0%, stop false, threshold 1%)**; pair-hours **6.0406 of 27.6** at 22:30:00Z. Under addendum 4 the local watcher was restarted read-only at 22:29:56Z; services, anchor, continuation and relay were not touched.

- **Task ID.** `compute/20261217-45` addenda 3 and 4 (P0, tier 3, running). Authority: PLAN rows `R1-B-4A-VARIANCE-PILOT` and `R1-B-4A-VARIANCE-PILOT-A1`; card from `origin/coord/coordinator`.
- **Pause and holder.** Checked first: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; `STATE.md` RUNNING. No pause blocker.
- **Base SHAs at start.** `origin/main` `ee0ebd670c2737ede5201425abc9462d89ddd977`; `origin/coord/coordinator` `074e2eedec57df563a8ea448522f745674c3cd46`; `origin/coord/compute` `95871be5f6810cb5bf21d122ea3ddd6b94a7f89d`.
- **Next action stated before the work.** Verify the continuation is still running, check its own log for the 22:01Z network break, restart only the read-only watcher under addendum 4 with a journal intent/submitted record, and send the requested short report (counts, hours, retries, fallback share).

## Watcher gap and restart (addendum 4)

- The previous local watcher ended at **2026-12-17T22:11:14Z** (`ssh_rc=0`; stderr `Read from remote host deepthought2.etp.kit.edu: No route to host`, broken pipe). Its last line was **22:01:52Z**: 67 COMPLETE attempts, 33 pair checks pass, 5.5718 pair-hours, 0 stopped, service scope active.
- **Restarted** the same read-only wrapper and same log at **2026-12-17T22:29:56Z** in detached tmux session `pbc-20261217-45-watch-2` (pane PID 32156), command `bash .../work-rbc-45/watch_wrapper.sh`. Journal intent and submitted recorded under key `pbc-20261217-45-watch-2`, task `compute/20261217-45`, host `Mac`.
- First new watcher line **22:30:00Z**: 73 COMPLETE attempts, 36 pair checks pass, 0 non-pass, 0 stopped, 6.0406 pair-hours, return code null, service scope active, proposer free 10,525 MiB, sidecar free 21,880 MiB.
- **Gap 22:01Z to restart.** The batch did not see the network break in its own log (`/var/tmp/pbc-20261217-45-run2/logs/continuation.stderr`, local CET 18:00:58 to 23:29:38, 1,868 timestamped lines): maximum inter-line gap **23.0 s**, zero non-200 HTTP responses, zero WARN/ERROR/Traceback lines, no gap over 60 s; continuation.rc remains absent.

## Running work and IDs

- **Continuation:** remote tmux `pbc-20261217-45-continuation`, pane PID 1297605, started 18:00:10 CET, `lease_runner.py` child PID 1297607; no return code yet. No retry, no STOP; all 74 attempt directories are attempt-1.
- **Services/anchor/relay untouched:** services scope `pbc-a4-start_services-20261217T163549Z-1231596.scope` active; anchor tmux `pbc-a4-anchor-2` pane PID 1231236; Mac relay tmux `pbc-20261217-45-relay-2` pane PID 80537, last verified copy pair 36 at 22:24:38Z; 0 pending copy at that line.
- **Session return codes and statuses only** were read; no campaign metric, increment, kept/final value, ledger row, worker log or forecast was opened or printed.

## Counts, retries and fallback share (outcome-blind, 22:30:35Z)

- Campaigns seen: 74; terminal statuses: **73 COMPLETE**, 1 in progress (no terminal yet), 0 STOP/INFRASTRUCTURE_STOP/BUDGET_STOP; attempt directories total 74, campaigns with attempt number > 1: **0**.
- Pair checks: **36 pass, 0 non-pass**; verified copies by relay: 36 at the 22:30:00Z watcher line.
- Pair-hours: **6.0406 of 27.6** (`a4_job._used_pair_hours()` via the watcher at 22:30:00Z).
- Fallback check via the pinned `r1.c3.d3_sidecar.fallback_stop` over the 73 COMPLETE campaigns' event streams (counts only; 0 missing event files): **0 fallbacks / 784 forecasts**, share 0.0, threshold 0.01, `stop: false`.
- No additional tests: this checkpoint only restarted the watcher and read metadata; no code or configuration changed.

## Slots, limits and existing work

- Reused the compute report slot `wt-report-round-close-z-20261215T204536Z` at fetched `origin/coord/compute` tip `95871be5f` after `--check-reuse` passed. Zero local branches created; no worktree added, removed or pruned. Shared counts: worktrees **321/32** (full, additions frozen); local branches **24/20** (inherited; Compute created none).
- **Inherited temporary local name.** Worker home `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local branch `compute-20261209-round155` at full SHA `b787b04b9bc52df53fcedafec55c928a1e639bcf` (pre-existing; untouched, not released; needed as worker home).
- Preserved all pins, STOPs, attempts, limits, services, records and remote jobs. Nothing was restarted except the local watcher; no model, reservation, copy, campaign or audit fit was started.

## Next

The watcher continues every 10 minutes over one connection and wakes on end, STOP, lost service, relay >2 pairs behind or no new terminal for 45 minutes. At normal end (112 COMPLETE): stop services first, relay to the last verified copy, close relay and anchor once nothing needs them, run the forecast-digest script and check its output (schema and count, 112 ledgers), then report the file. **Do not start the audit**; it has its own card. Any STOP: stop services, leave everything, report code and class. No automatic restart after a host restart.
