# compute/20261218-63 §4A confirmation — live handoff

**As of 2026-12-19T04:39:00Z (05:39:00 CET).** Task `compute/20261218-63`, card
`tasks/compute/20261218-63-a4-confirmation-run.md` addendum 2 from
`origin/coord/coordinator` `ea1f814168cd1941aa0039dd2500f7c2088efa93` (card text for -63 unchanged;
other cards advanced while `-63` keeps running); authority `R1-B-4A-CONFIRMATION` on
`origin/main` `d0316a5dd1cbead975cd552d2329b797bb1bf91a`. The continuation is running; **do not start anything twice**.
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

- Latest watcher line `2026-12-19T04:36:16Z`, iteration 73 (read `04:36:18Z`):
  `return_code`: null (running); `complete_attempts`: 205; `attempt_dirs`: 206;
  `stopped_terminals`: 0; `retried_arms`: 0; `pair_checks_pass`: 68;
  `pair_checks_nonpass`: 0; `verified_pairs`: 68; `last_verified_campaign`:
  `openml_breast_w__s11100068`; `pair_hours_used`: `12.306882528662682` of `243.313125`;
  `services_alive`: 2 (1 proposer, 1 sidecar); `service_scopes_active`: 1;
  `proposer_free_mib`: `9876`; `sidecar_free_mib`: `21922`; no wake.
- Live sessions rechecked `04:38Z`: deepthought2 `pbc-20261218-63c-continuation`
  pane PID `2646823`, `pbc-20261218-63c-watch-2` pane PID `2664232`,
  `pbc-a4c-anchor-2` pane PID `2633041`; Mac relay `pbc-20261218-63c-relay`
  pane PID `77734`; continuation rc file absent.
- Latest relay line: `2026-12-19T04:31:38Z SHARED_VERIFIED files=92
  list_sha256=bd4458369fa427ee4958c542d67a6fb91b387d24c3af60cb6a28c63b51378b71 attempt=1`
  (campaign s11100068).
- Independent other work: `-75` addendum 23 r4 qualification job `760398.0` **PASSED**
  (exit 0, 613 s, charge 0.1702778 GPU-h; report
  `reports/20261219-75-addendum-23-r4-pass.md`, commit `df592addc`; §4F engineering
  remaining 1.16 GPU-h; c=0.056427638 GPU-h/campaign, N=364 starts). `-76` addenda 11-12
  revision 4 delivered at branch `compute-20261219-76-d3c-budget` @ `85169a97a` and packet
  commit `d07dd849f` (`reports/20261219-76-addendum-12-revision4.md`): skew tolerance ≤2 s,
  per-unit limit/deadman/uncapped ledger/storage, search/cache/history isolation integration,
  tests 43/43 + 94 passed; waits Local -79 addendum 3 and Coordinator Science resubmission.
  `-77` waits on Local -78/Science ACCEPT/PLAN; `-68` parked. None of this touches these
  roots, services, pair-hours or charges.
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
