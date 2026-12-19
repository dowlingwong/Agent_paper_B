# compute/20261218-63 §4A confirmation — live handoff

**As of 2026-12-19T10:16:58Z (11:16:58 CET), read 10:24Z.** Task `compute/20261218-63`, card
`tasks/compute/20261218-63-a4-confirmation-run.md` addendum 2 from fetched
`origin/coord/coordinator` `b14d504590837fac69f7e7d6bac5e8540300d037` (card text for -63 unchanged;
other cards advanced while `-63` keeps running); authority `R1-B-4A-CONFIRMATION` on
`origin/main` `b04561362fdcb0dee46c6f3716f7acf8e86645e1`. The continuation is running; **do not start anything twice**.
Read this file and the latest watcher line before acting. A new session takes over the
watch from the existing remote sessions; it does not need to start services, relay or
continuation again.

## Roots and authority

- Root A (services, campaigns): `/var/tmp/pbc-20261218-59-a4c` on deepthought2.
- Root B (durable copy): `/work/dwong/pbc-20261218-59-a4c/campaign-copy` on deepthought
  (alias `/var/tmp/pbc-20261218-59-a4c`).
- Code `e968cc0e555d6523a2ddc6740758e28b41d6cbe7`; pins full
  `199b9e76077426ed766962d5e3007d2cc55efe4d2ce32eb12a552fec2defb4e6`, first pair
  `28c0a90ba59289f02ece14638e3d5b08575ec3ee65646a8f201126b80015e582`; patched
  `a4_job.py` `5aaeaeaf63919de57893d3bd35061b1e6478fead992f2048f3f07bc321977f32`.
- Hard ceilings: 243.313125 pair-hours, 21,714 charged runs, 86,856 requests, 13,160
  audit fits, 33.68 audit CPU-hours. No audit started; forecast digests not yet run.

## Live sessions and IDs (deepthought2 tmux unless stated)

| Session | Host | Pane PID / process | Notes |
|---|---|---|---|
| `pbc-a4c-anchor-2` | deepthought2 | pane `2633041` (`sleep infinity`) | keep until services stopped for good |
| `pbc-20261218-63c-continuation` | deepthought2 | pane `2646823`; `lease_runner` `2646826`; `launch_wrapper` `2646966` | job ID `pbc-20261218-63-continuation`; logs `/var/tmp/pbc-20261218-63-work-a/logs/continuation.{stdout,stderr,rc}` |
| `pbc-20261218-63c-watch-2` | deepthought2 | pane `2664232` | logs `/var/tmp/pbc-20261218-63-work-a/logs/watch-cont-2.{log,err,rc}`; every 600 s |
| `pbc-20261218-63c-relay` | Mac | pane `77734` | log `$PAPERB_COMPUTE_STATE/work-rbc-63/logs/relay-cont.log`; interval 120 s, no finalise |

- Active service scope: `pbc-a4-start_services-20261218T163341Z-2634541.scope`;
  sidecar PID `2634649`, proposer PID `2634661`, watchdog PID `2634620`, backstop PID
  `2634634`; sidecar digest `a27ed3f1…`; started `16:33:41Z`.
- Journal keys to look up: `pbc-a4c-anchor-2`, `pbc-20261218-63c-services`,
  `pbc-20261218-63c-relay`, `pbc-20261218-63c-continuation`,
  `pbc-20261218-63c-watch` (ended on its own helper bug; log `watch-cont.log`),
  `pbc-20261218-63c-watch-2`. All recorded `submitted`.

## Latest known state (outcome-blind metadata only)

- Latest watcher line `2026-12-19T10:16:58Z`, iteration 107 (read `10:24Z`):
  `return_code`: null (running); `complete_attempts`: 289; `attempt_dirs`: 290;
  `stopped_terminals`: 0; `retried_arms`: 0; `pair_checks_pass`: 96;
  `pair_checks_nonpass`: 0; `verified_pairs`: 96; `last_verified_campaign`:
  `openml_climate__s11100096`; `pair_hours_used`: `17.98512563387553` of `243.313125`;
  `services_alive`: 2 (1 proposer, 1 sidecar); `service_scopes_active`: 1;
  `proposer_free_mib`: `9876`; `sidecar_free_mib`: `21922`; no wake.
- Live sessions rechecked `10:23Z`: deepthought2 `pbc-20261218-63c-continuation`
  pane PID `2646823` (`lease_runner` `2646826`, `launch_wrapper` `2646966`),
  `pbc-20261218-63c-watch-2` pane PID `2664232`, `pbc-a4c-anchor-2` pane PID `2633041`;
  service PIDs `2634649` (sidecar), `2634661` (proposer), `2634620` (watchdog), `2634634`
  (backstop) all alive; both scopes active; Mac relay `pbc-20261218-63c-relay` pane PID
  `77734` alive; continuation rc file absent.
- Latest relay line: `2026-12-19T10:15:07Z SHARED_VERIFIED files=120
  list_sha256=63610fd44015a2926ab4314498904a20141fd1d700c92bf5db8de909b995e7b1 attempt=1`
  (campaign s11100096).
- Independent other work (handoff-refresh round 10:24Z; no new compute card ready):
  `-75` addendum 28 and `-76` addendum 14 delivered at `coord/compute` `e36edfb07`
  (`reports/20261219-75-addendum-28-launch-binding-fixes.md`,
  `reports/20261219-76-addendum-14-release-bounds.md`). §4F launch binding branch
  `compute-20261219-75-b4f-launch-binding` @ `e2055be4b492614126e50793632cc440647ab339`
  (56 tests; merges Local -74 add. 5 `3083cd6b9`); D.3c branch
  `compute-20261219-76-d3c-budget` @ `35a1975bca134521002de43019114fa131cae798`
  (60 tests); canonical `d3c_audit_isolation.py` remains `f7468b4f`. Local -80 add. 1
  (§4F re-check + joint root-cause cross-port) and Local -79 add. 6 (D.3c re-check)
  are pending on `coord/coordinator` `b14d50459`; Coordinator rebinds the stage records
  to those two tips and resumes Science review. `-75` r4 qualification job `760398.0`
  **PASSED** (exit 0, 613 s; A100 c=0.056427638 GPU-h/campaign, N=364 starts);
  §4F engineering ledger 0.84/2.0 GPU-h; `-75` records revision 2/2a verify 112/112 checks.
  `-77` 64-root pilot `pbc-20261219-77-pilot-01` **PASS** (64/64 complete, one invocation;
  whole-lease charge 0.241779555 GPU-h), Science result verdict ACCEPT and evidence
  published; verified raw-trace copy staged (1,667 files, 0 mismatches); no open job.
  `-76` D.3c remains P2: TASL-2 offline, STOPs/pins/attempts preserved; no launch.
  `-69` reference v3 delivered (`cd0a61fca`); `-68` parked. No new compute card is
  ready; this refresh changes only this handoff file. None of this touches these roots,
  services, pair-hours or charges.
- First watcher (`pbc-20261218-63c-watch`, script sha `585a05a2…`) woke at
  `16:34:49Z` with `lost_service` because its own `services_alive()` returned null; it
  touched nothing. Fixed watcher sha `b5ea8051…`; first watch-2 line `16:35:33Z` has no
  wake. Old log preserved at `logs/watch-cont.log`.

## What the next session does

1. Read this file, the fetched `origin/coord/coordinator` card, and
   `tail -n 20 /var/tmp/pbc-20261218-63-work-a/logs/watch-cont-2.log` on deepthought2;
   check tmux sessions and processes instead of starting or restarting them.
2. While running: keep this handoff file updated (session names/PIDs, roots, last
   verified campaign, pair-hours used) in a short report on `coord/compute` every ~100
   campaigns or 12 h, and on any wake. Do not open outcome values.
3. On a watcher wake: act on the wake class. `continuation_end` (rc 0) -> card step 4:
   `stop_services.sh` first, relay to the last verified copy, relay `--finalize` once
   on both roots, close relay and anchor, forecast-digest script, check schema/count
   (987 ledgers plus any retry attempts), report. **Do not start the audit.**
   Any STOP -> stop services, leave everything, report code and class. Any host
   restart -> nothing starts again without a new decision.
4. If the watcher session ends without a new session and the continuation is still
   running, start only a replacement read-only watcher in host tmux with a new journal
   key; never restart services, continuation or relay blindly.
