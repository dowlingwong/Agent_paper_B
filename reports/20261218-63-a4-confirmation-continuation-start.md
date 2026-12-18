# compute/20261218-63 — §4A confirmation continuation started; live handoff (tier 3)

for: coordinator

## Task, base and stated next action

- **Task ID.** `compute/20261218-63` (P0, tier 3), card
  `tasks/compute/20261218-63-a4-confirmation-run.md` from fetched
  `origin/coord/coordinator` **`f9b4cbc779957a7a930d0b85e042692d6e2eb3bd`**
  (addendum 2, 17:30 CET: first start accepted, continuation released). Authority:
  PLAN row `R1-B-4A-CONFIRMATION` on `origin/main`
  **`36bf9ed9e7091449a436b42dcdff83ed3a423636`** (Science ACCEPT v3 case
  `20261218-b-4a-confirmation-v3`, request `1efcefb8…`; records and rulings at
  `f8a4762cb49566fc84534a60a4c3e6efdc379771`; author budget decision of 18 Dec).
  Code `e968cc0e555d6523a2ddc6740758e28b41d6cbe7`; roots A
  `/var/tmp/pbc-20261218-59-a4c` (deepthought2) and B
  `/work/dwong/pbc-20261218-59-a4c/campaign-copy` (deepthought). Base report branch
  `origin/coord/compute` **`0af2f6564ba3bd06d455e001d911fdac5a28260e`**.
- **Pause and holder.** Checked first and again before delivery:
  `/Users/wongdowling/Documents/agent_paper_B/.work-edits/paperbc-flow/PAUSED` absent;
  `ENABLED` = `76a2b79d-65d0-4c04-a0d3-d6927049c233`; fetched
  `origin/coord/coordinator:COORDINATOR` names the same Claude Code session; `STATE.md`
  RUNNING under the 16 Dec owner restart. No pause or holder blocker. D.3c stays P2 and
  untouched; all STOPs, pins, attempts, limits and remote jobs preserved.
- **Next action stated before the work.** Under addendum 2 do card step 3 on root A:
  open the anchor, start services, start the relay, start
  `start_continuation.sh pbc-20261218-63-continuation`, and start the watcher as in the
  pilot (10 min, wake on end, STOP, lost service, relay >2 pairs behind, no new terminal
  in 45 min); keep the watcher and relay in host tmux independent of the agent session
  and keep the handoff file current. Do not start the audit (step 4) or finalize.
- **Active jobs checked before each submission.** No tmux session on deepthought2 or
  deepthought; 0 `condor_q -submitter dwong` jobs; no own `llama-server`,
  `d3c_sidecar`, `lease_runner`, `launch_wrapper` or `a4_job` process; `observed.json`
  lease `false`; no pending journal intent; existing `-63` keys were read from the
  journal. Every submission recorded as `intent` before launch and `submitted`
  immediately after, one at a time.

## Result (five lines)

- **Continuation RUNNING; no STOP, no retry.** Step 0 state rechecked unchanged: both
  roots at code `e968cc0e5` clean, `pins-full.json` `199b9e76…`, `pins-first-pair.json`
  `28c0a90b…`, patched `a4_job.py` `5aaeaeaf…`, `launch_wrapper.py` `0b671b52…`; lease
  `false`; 3 attempt dirs, 1 pair check pass, 1 verified pair, pair-hours used
  `0.26361111111111113` of `243.313125` before any new start.
- **Anchor, services and relay up; services healthy.** Anchor tmux
  `pbc-a4c-anchor-2` on deepthought2 (pane PID `2633041`). `start_services.sh` returned
  rc 0 (session ended): 4 start records (sidecar `2634649`, proposer `2634661`, watchdog
  `2634620`, backstop `2634634`), proposer health ok, sidecar health ok with digest
  `a27ed3f1…` matching pin, active scope
  `pbc-a4-start_services-20261218T163341Z-2634541.scope`, `used_before_hours =
  0.26361111111111113`, allowed pair-hours `243.313125`. Mac relay tmux
  `pbc-20261218-63c-relay` (pane PID `77734`, interval 120 s, no finalise) started
  `16:34:17Z`.
- **Continuation started `16:34:28Z`.** Remote tmux `pbc-20261218-63c-continuation`
  (pane PID `2646823`, host deepthought2) runs
  `scripts/start_continuation.sh pbc-20261218-63-continuation` with `pins-full.json`;
  `lease_runner` PID `2646826`, `launch_wrapper` PID `2646966`, lease record
  `lease-running-pbc-20261218-63-continuation-2026-12-18T163428Z.json`; wrapper check
  `ok: true`, no STOP, `continuation.rc` absent.
- **Watcher in host tmux; first defect fixed read-only.** First watcher session
  `pbc-20261218-63c-watch` (pane `2652430`, script sha `585a05a2…`) woke immediately on
  its first record (`16:34:49Z`) with `wake: lost_service` because its own
  `services_alive()` helper returned `null` (subprocess string invocation); it touched
  no service, lease or campaign and exited. Fixed helper (sha `b5ea8051…`), preserved
  the first log, and restarted as `pbc-20261218-63c-watch-2` (pane PID `2664232`,
  `16:35:33Z`, script sha `ea6e85c8…`). First record:
  `return_code: null`, `complete_attempts: 3`, `attempt_dirs: 4`, `stopped_terminals:
  0`, `retried_arms: 0`, `pair_checks_pass: 1`, `pair_checks_nonpass: 0`,
  `verified_pairs: 1`, `last_verified_campaign: digits_mlp__s11100001`,
  `pair_hours_used: 0.29475968413882786`, `service_scopes_active: 1`,
  `services_alive: 2`, `proposer_free_mib: 10638`, `sidecar_free_mib: 22618`, no wake.
- **Handoff kept current, no outcome opened.** Handoff file
  `reports/20261218-63-a4-confirmation-handoff.md` records session names/PIDs, roots,
  logs, last verified campaign and pair-hours. Only metadata, counts, statuses, schema
  keys and hashes were read; no campaign metric, increment, kept/final value, ledger
  row, worker log, forecast value or audit result was opened or printed.

## Running work and IDs (journal `submitted`)

| Key / session | Host / kind | Remote ID | State |
|---|---|---|---|
| `pbc-a4c-anchor-2` | deepthought2 / tmux | tmux `pbc-a4c-anchor-2`, pane PID `2633041` (`sleep infinity`) | up; keep until services stopped for good |
| `pbc-20261218-63c-services` | deepthought2 / tmux | tmux `pbc-20261218-63c-services`, pane PID `2634538`; logs `logs/continuation-services.{stdout,stderr,rc}`; script sha `5303e105…` | rc 0 `16:33:41Z`; session ended; scope active |
| `pbc-20261218-63c-relay` | Mac / tmux | tmux `pbc-20261218-63c-relay`, pane PID `77734`; log `$PAPERB_COMPUTE_STATE/work-rbc-63/logs/relay-cont.log`; interval 120, no finalise | up |
| `pbc-20261218-63c-continuation` | deepthought2 / tmux | tmux `pbc-20261218-63c-continuation`, pane PID `2646823`; `lease_runner` PID `2646826`; launcher job ID `pbc-20261218-63-continuation`; logs `/var/tmp/pbc-20261218-63-work-a/logs/continuation.{stdout,stderr,rc}`; script sha `c7b760a3…` | running; no rc |
| `pbc-20261218-63c-watch` | deepthought2 / tmux | tmux `pbc-20261218-63c-watch`, pane PID `2652430`; log `logs/watch-cont.log`; script sha `585a05a2…` | ended after first record `wake: lost_service` (helper bug, read-only) |
| `pbc-20261218-63c-watch-2` | deepthought2 / tmux | tmux `pbc-20261218-63c-watch-2`, pane PID `2664232`; logs `logs/watch-cont-2.{log,err,rc}`; watcher sha `b5ea8051…`, wrapper sha `ea6e85c8…` | up; first record `16:35:33Z`, no wake |

- **Root paths:** A `/var/tmp/pbc-20261218-59-a4c` (deepthought2); B
  `/work/dwong/pbc-20261218-59-a4c/campaign-copy` (deepthought; alias
  `/var/tmp/pbc-20261218-59-a4c`). Shared work dir for continuation logs/scripts:
  `/var/tmp/pbc-20261218-63-work-a/`.
- **Watcher cadence/wakes:** every 600 s, up to 2000 iterations; wakes on continuation
  rc (end/stop), a STOP/INFRASTRUCTURE_STOP/BUDGET_STOP terminal, lost service scope or
  fewer than two live services, relay more than 2 pairs behind verified copies, or no
  new terminal for 2700 s. Writes only metadata to `logs/watch-cont-2.log`.
- **Journal:** intents/submitted recorded for all six keys above; prior `-63` keys
  (`-install-a`, `-install-b`, `pbc-a4c-anchor`, `-services`, `-relay`, `-first-pair`)
  were reused only as read records, not as new submissions.

## Handoff and next

- The continuation does not depend on this agent session: anchor, continuation and
  watcher run in deepthought2 tmux; relay runs in Mac tmux. A new session should read
  `reports/20261218-63-a4-confirmation-handoff.md` and the latest watcher line first,
  verify those sessions/processes and journal keys, and **not** start anything twice.
- Card step 3 continues: short report every ~100 campaigns or 12 h, and on any wake.
  At normal end (987 COMPLETE or terminal) step 4: `stop_services.sh` first, relay to
  the last verified copy, run relay `--finalize` once, close relay and anchor, run the
  forecast-digest script, check schema and count (987 ledgers plus any retry attempts),
  report the file. **Do not start the audit.** Any STOP: stop services, leave
  everything, report code and class. No automatic restart after a host restart.
- No STOP and no new blocker. No repository code changed, so no new full suite was
  run; exact receipts for code `e968cc0e5` remain in force. Step-0 checks, pin hashes,
  service/health records, watcher records and script hashes are in
  `reports/20261218-63-a4-confirmation-continuation-start/` (`SHA256SUMS` covers 7
  evidence files).

## Slots, branches and inherited temporary name

- **Report slot reused:**
  `/Users/wongdowling/Documents/agent_paper_B-workers/.compute-supervisor/wt-report-round-close-z-20261215T204536Z`,
  clean detached at fetched `origin/coord/compute` tip
  `0af2f6564ba3bd06d455e001d911fdac5a28260e`; `tools/worktree_budget.py --check-reuse`
  passed before reuse (no switch needed). Reports pushed from detached HEAD to
  `HEAD:refs/heads/coord/compute` without force.
- **Zero new worktrees, zero new local branches.** No worktree added, removed, pruned or
  detached; shared counts unchanged **321/32** worktrees (inherited excess, additions
  frozen, reserve from 24) and **24/20** local branches (inherited over-limit; Compute
  created none).
- **Inherited temporary local name (not released):** worker home
  `/Users/wongdowling/Documents/agent_paper_B-workers/compute` remains on inherited local
  branch `compute-20261209-round155` at full SHA
  `b787b04b9bc52df53fcedafec55c928a1e639bcf` (pre-existing staged/WIP changes preserved
  untouched). Remaining dependencies for Coordinator collection after acceptance: card
  `-63` acceptance/continuation/end and the pre-existing worker-home staged/WIP state; no
  code branch was delivered by this task.
