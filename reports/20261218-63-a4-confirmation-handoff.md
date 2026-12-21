## 21 Dec 2026 · Superseding technical closeout for compute/20261218-63

The original continuation returned 0. All 987 arms completed on their first attempt. All 329 pair checks passed. The four original service processes stopped at 12:38:26 UTC without forced kills. The scope was inactive with an empty control group. The watcher had exited early on relay lag. Recovery drained and closed the relay. The unique finalization completed at 12:50:23 UTC with matching verification on 75,172 files on both roots. Anchor 2633041 exited after the dual checks. The independent host observer found no original PID remaining. No experiment was restarted.

The attached technical.json and forecast-digests.json in reports/20261218-63-a4-confirmation-complete give the inventory and the frozen forecast receipt. The first pair is included in the continuation accounting (first bucket carried forward 0.279476663602723 pair-hours). Summing terminal spending exactly matches batch totals. The fallback stop did not fire. The batch reserves 10 times (329 starts plus 987 complete arms) fits per a4_pilot_batch.py recompute_audit_fits. This is the entire 13,160-fit allowance. No second allowance. The audit directory was absent on both canonical roots and the frozen _audit_fits_used returns zero in its absence. No audit start or consumption evidence found. No audit or analysis is released by this report.

Root A boot unchanged. Root B boot changed from bdf7c14b-d26f-4fbb-ac7c-70d9154826cd. Keep B storage only. Both installed trees clean with matching deployment lists, full and first pins and FINAL. Three unrelated GPU processes observed on A at 12:53 UTC, none ours. No change to them. Recheck resource eligibility under the independent card before any admission. No outcome access.

## Historical record

# compute/20261218-63 §4A confirmation — live handoff

**As of 2026-12-19T15:37:48Z (16:37:48 CET), read 15:39Z.** Task `compute/20261218-63`, card
`tasks/compute/20261218-63-a4-confirmation-run.md` addendum 3 from fetched
`origin/coord/coordinator` `2d8b9dd1fffb7711127ce366636b5a63242a8848` (card text for -63 unchanged;
other cards advanced while `-63` keeps running); authority `R1-B-4A-CONFIRMATION` on
`origin/main` `179fbbbdc74118f7d790c5df146dc472debce4d9`. The continuation is running; **do not start anything twice**.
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

- Latest watcher line `2026-12-19T15:37:48Z`, iteration 139 (read `15:39Z`):
  `return_code`: null (running); `complete_attempts`: 365; `attempt_dirs`: 366;
  `stopped_terminals`: 0; `retried_arms`: 0; `pair_checks_pass`: 121;
  `pair_checks_nonpass`: 0; `verified_pairs`: 121; `last_verified_campaign`:
  `openml_climate__s11100121`; `pair_hours_used`: `23.332415844731862` of `243.313125`;
  `services_alive`: 2 (1 proposer, 1 sidecar); `service_scopes_active`: 1;
  `proposer_free_mib`: `9876`; `sidecar_free_mib`: `21922`; no wake.
- Live sessions rechecked `15:37–15:39Z`: deepthought2 has exactly the three -63
  sessions `pbc-20261218-63c-continuation` (pane PID `2646823`; `lease_runner`
  `2646826`, guardian `2646954`, `launch_wrapper` `2646966`),
  `pbc-20261218-63c-watch-2` (pane PID `2664232`, `watch_loop.py` `2664234`) and
  `pbc-a4c-anchor-2` (pane PID `2633041`); service PID `2634649` (sidecar) and
  `2634661` (proposer) are running; continuation rc file absent; no STOP marker in
  either root. Mac relay `pbc-20261218-63c-relay` pane PID `77734` alive.
- Latest relay lines: `2026-12-19T15:27:20Z POLL finished=121 pending_copy=1`;
  `2026-12-19T15:27:24Z PREPARED` and `15:27:59Z VERIFIED
  campaign=openml_climate__s11100121 files=230
  list_sha256=72f15c212204f603f134d064d16e786cb958697035439c440f7cec5679684f32`;
  last `SHARED_VERIFIED` `15:28:27Z files=145
  list_sha256=1d14437bddffad64bada67cac8ac6dcb9e83be19332038dd0b953c7a6d0fb347 attempt=1`.
- **Storage protection acknowledged (19 Dec 2026, owner notice in
  `.work-edits/paperbc-flow/compute.alerts` and
  `.work-edits/storage-20261219/STORAGE_RUNBOOK.md`).** The §4A relay, pinned
  paths, inputs, runtime and recovery jobs stay intact; no pause, migration or
  restart. No new staging in `/home/dwong`; `/work/dwong` stays reserved for the
  existing §4A relay and commitments; discretionary staging, bulk archives and
  caches are deferred until §4A is reconciled. Preserve at least 27,525,120 KiB
  plus the remaining §4A copy and reservations. Any new optional write requires a
  fresh `python3 -B .work-edits/storage-20261219/section4a_space.py --admit
  EXTRA_BYTES` check on the Mac before dispatch, including concurrent writes; a
  nonzero exit holds only that write. No host setting, deletion, move, re-link,
  spending or restart is authorized. Mac status at `15:35:08Z`, rechecked with
  `--admit 0` at `15:39Z` (exit 0): `state=protected`, verified 121, work_free
  31,187,795,968 B, work_floor 28,185,722,880 B, section4a_reserve 2,469,606,196 B,
  margin 532,466,892 B, closed false. No discretionary DeepThought write was made
  by this round.
- Independent other work since the 12:12Z refresh (`origin/coord/coordinator`
  `2d8b9dd1`): `-75` addenda 32–37 delivered (`4603078f8`; executor fixes B1–B10
  and M1 at code `5a68f3cf8`, stage record rev 8, `verify_packet` 179/179,
  100 affected tests; Local `-80` addendum 9 re-check requested at 16:35).
  `-76` addenda 15–17 delivered; addendum 18 holds R8-1 for the owner Linger
  decision (no code work, no host change, D.3c P2). `-77` addenda 15–16 archives
  delivered and accepted at `35ef95a99`. `-81` addendum 1 delivered at
  `7a8746b14`; Local `-80` addendum 3 accepted the bounds. Owner questions on
  the §4F cost qualification (5,675 s job bound / 1.576389 GPU-h; engineering cap
  7.146 GPU-h) and Linger remain open; no new compute card is ready. No submission,
  lease, intent, retry, pin change, host change or read was made this round.
  This refresh changes only this handoff file; none of this touches these roots,
  services, pair-hours or charges.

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
