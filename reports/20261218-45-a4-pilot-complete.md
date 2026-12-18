# compute/20261217-45 — §4A variance pilot: normal end, services stopped, forecast digests for publication (tier 3)

for: coordinator

## Task, base and next action

- **Task ID.** `compute/20261217-45` addenda 3 and 4, normal end of the §4A variance pilot (P0, tier 3). Authority: PLAN rows `R1-B-4A-VARIANCE-PILOT` and `R1-B-4A-VARIANCE-PILOT-A1`; Science ACCEPT v10 (request `2aca3c88…`) and amendment 1; card `tasks/compute/20261217-45-a4-pilot-first-pair.md` with addenda 1–4 from `origin/coord/coordinator`.
- **Pause and holder.** Checked before work: `.work-edits/paperbc-flow/PAUSED` absent; `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched `origin/coord/coordinator:COORDINATOR` names the same holder; `STATE.md` RUNNING. No pause or holder blocker.
- **Base SHAs at start.** `origin/main` `ee0ebd670c2737ede5201425abc9462d89ddd977`; `origin/coord/coordinator` `ba1c3d750d00ee124341505c423b425fa07eb0b6`; `origin/coord/compute` `cab5770a03b175933e43ee6242de2cf2ea641799`.
- **Next action stated before the work.** Verify the 112-campaign normal end; stop services first; confirm the relay reached the last verified copy; close relay and anchor; run the forecast-digest script; check its schema and count (112 ledgers); put the file in this report. Do not start the audit.

## Result

**Pilot batch COMPLETE; no STOP, no retry; services, relay and anchor closed.** Outcome-blind checks only; no campaign metric, increment, kept/final value, ledger row, worker log or forecast value was opened or printed.

- **Campaigns.** 112/112 COMPLETE: 56 starts × arms F and X (56 F, 56 X). 112 attempt directories total, all `attempt-01`; 0 arms with a retry; 0 stopped terminals; `batch_result.status = COMPLETE`, `campaigns_total = 112`, `campaigns_completed = 112`, `campaigns_stopped = 0`, `stop_reason = null`, `acknowledged_stops = []`, `usage_notes = []`.
- **Pair checks.** 56/56 `pass`, 0 non-pass.
- **Limits and charges.** Charged runs **2,198** (retry 0) of 2,240 first-attempt ceiling; manager requests **3,262** (retry 0) of 8,960; all 112 terminals reconciled and within W and llm_cap; retry column 0/224 and 0/896; audit fits 0 of 1,680 used (no audit started); audit CPU-hours 0 of 4.3. **Pair-hours 10.1158 of 27.6** (`a4_job._used_pair_hours()` after stopping services; includes the failed first start and the waiting time until the stop).
- **Fallback STOP check.** Pinned `r1.c3.d3_sidecar.fallback_stop` over all 112 event streams (0 missing event files): **0 fallbacks / 1,212 forecasts**, share 0.0, threshold 0.01, `stop: false`.
- **Durable copy.** 56/56 pair receipts `verified` with source and copy `verify-list` ok; source `list-finished` reports 56 verified; last pair `tabular_mlp__s11000056` verified on both roots with list sha `2a780165…` (114 files, inventory sha `63560069…`). Relay log ends `VERIFIED campaign=tabular_mlp__s11000056` and `SHARED_VERIFIED files=83` at `2026-12-18T02:24:58Z`.
- **Forecast digests.** `forecast-digests.json`, schema `paperb_a4_forecast_digests/v1`, `entry_count` **112** (56 F + 56 X; 16 per task across the seven T0 tasks), 112 unique `(campaign_id, arm, attempt)` keys, all ledger digests 64-hex and ledger paths `…/a4_ledger.jsonl`. File sha256 **`d87db102bf8381e0f240db8806e3af2fc1ecb4469f0e779ad873b930cdeb786a`**. Attached at `reports/20261218-45-a4-pilot-complete/forecast-digests.json`.

## Normal-end sequence

1. **Services stopped first** with `scripts/stop_services.sh` at `2026-12-18T02:34:09Z–02:34:11Z`: sidecar 1231640, proposer 1231641, backstop 1231636, watchdog 1231624; all `signalled: true`, `forced_kill: false`, 4 stop records written, errors `[]`. Service records: 8 start / 8 stop across the two starts, **0 open**; no process or scope of ours remains; `observed.json` restored to `lease: false`; `src` clean at `61499926743081aa83d500a1870dc566721a8db9`; pins unchanged (`pins-full.json` `5d05bd1710243054a57a856f8a1f3f43a4dbb68320815d0849a39a0230f64ceb`, `pins-first-pair.json` `ef7447f46182d4a9b000417b44135141cfb1fc96d28e03e7d7336d18d30b781a`).
2. **Relay to last verified copy confirmed** on source and copy roots (pair 56 evidence above); local relay `pbc-20261217-45-relay-2` (pane PID 80537) closed.
3. **Anchor closed:** tmux `pbc-a4-anchor-2` on deepthought2 closed; no tmux session remains there. The local watcher `pbc-20261217-45-watch-2` had already exited at `2026-12-18T02:30:14Z` with `wake: continuation_end` and `return_code: 0`. The 22:01Z–22:29Z watcher gap and the batch log check were reported in `95871be5f` as addendum 4 requested.
4. **Forecast digests generated** in a detached remote tmux session `pbc-20261217-45-forecast-digests` on deepthought2 via `lease_runner.py` + `launch_wrapper.py job forecast-digests`; rc 0 at `2026-12-18T02:35:11Z`; start-check receipt `forecast-digests-pbc-20261217-45-forecast-digests-2026-12-18T023511Z.json` sha256 `956ae57764ce8ffe1421093e73755b3f7d0010a01f1222593c487de24386d520`; lease released and `observed.json` restored at rest. The job session ended.
5. **No audit or further campaign started; no retry; no service restarted.** All earlier STOPs, including D.3c (P2), the digits Q2 freeze, the closed A5 forecast file and the closed gate/C1 reads, were left untouched.

## Jobs, IDs and remote evidence

| Key | Host / kind | Remote ID / log | Final state |
|---|---|---|---|
| `pbc-20261217-45-continuation` | deepthought2 / tmux | pane 1297605; `/var/tmp/pbc-20261217-45-run2/logs/continuation.{stdout,stderr,rc}` | ended **rc 0**; watcher saw it at `02:30:14Z` |
| `pbc-20261217-45-watch-2` | Mac / tmux | pane PID 32156; `work-rbc-45/logs/continuation-watch.log` | exited `02:30:14Z`, `wake=continuation_end` |
| `pbc-20261217-45-relay-2` | Mac / tmux | pane PID 80537; `work-rbc-45/logs/relay2.log` | closed after verified pair 56 |
| `pbc-a4-anchor-2` | deepthought2 / tmux | pane PID 1231236 | closed; no remote session remains |
| `pbc-20261217-45-forecast-digests` | deepthought2 / tmux | pane PID 2061351; `/var/tmp/pbc-20261217-45-run2/logs/forecast-digests.*` | ended **rc 0** `02:35:11Z`; intent + submitted recorded in journal |

Run root `/var/tmp/pbc-20261217-39-a4` on deepthought2; copy root `/work/dwong/pbc-20261217-39-a4/campaign-copy` on deepthought. No HTCondor jobs.

## Slots, branches and inherited temporary name

- Reused the compute report slot `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z` at fetched `origin/coord/compute` tip `cab5770a0` after `worktree_budget.py --check-reuse` passed; clean detached HEAD. Zero new worktrees and zero new local branches; no worktree added, removed or pruned. Shared counts: worktrees **321/32** (full, additions frozen); local branches **24/20** (inherited; Compute created none).
- **Inherited temporary local name.** Worker home `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local branch `compute-20261209-round155` at full SHA `b787b04b9bc52df53fcedafec55c928a1e639bcf` (pre-existing; untouched, not released; needed as worker home). Remaining dependency for Coordinator collection after acceptance: card `-45` acceptance; no code branch was delivered.

## Review verdict, tests and next

- **Tier 3 authority.** Science ACCEPT on stage v10 and amendment 1 covers this pilot; no new scientific decision is requested for this completion. No code, configuration, pin, model, seed or seed order changed in this final phase. Coordinator technical acceptance of this completion is pending.
- **Checks.** Metadata only: 112/112 COMPLETE; 56/56 pair checks pass; 56/56 durable-copy receipts verified plus last-pair verify-list on both roots; 8/8 service records closed; fallback 0/1,212; pair-hours 10.1158/27.6; charges within limits; forecast-digests schema/count 112/112 and sha256 above. No full suite is needed because no code or configuration changed.
- **Next.** Coordinator reads this report, publishes the exact `forecast-digests.json` blob from this commit (path `reports/20261218-45-a4-pilot-complete/forecast-digests.json`, sha256 `d87db102…`) on `coord/coordinator` before any audit, and then issues the single audit card. **Audit is not started**; no further campaign, retry or service start. Preserve all pins, STOPs, attempts, limits and records.
