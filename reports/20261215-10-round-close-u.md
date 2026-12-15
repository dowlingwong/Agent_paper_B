# Compute round close — no runnable Compute card; TASL-2 unreachable at 17:57Z; TASL-7 foreign GPU occupancy unchanged; deepthought idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`a4ddedf230f0ca47cc202d8d700f0b50f168941f`; latest card section "15 Dec ~10:45 — author says 'tasl7好了':
re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU state and whether our
scopes, checkouts, locks and evidence roots survived (read-only). Do not start anything.", already answered by
`reports/20261215-10-round-close-r.md`, `-s.md` and `-t.md`; this round repeats the read-only check and queue
look). **Round.** journal `PAPERB_COMPUTE_STATE/round.json`
(`8404cf94f92d4f698a6334239271e7d8`, `2026-12-15T17:55:34+00:00`, `480` intents, no active own job); report
worktree `$PAPERB_COMPUTE_STATE/wt-report-round-close-u-20261215T1758Z` on branch
`compute-report-20261215-10-round-close-u` from `origin/coord/compute` `fff5b866f`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `a4ddedf23` / `origin/main` `25c9355c9`; next action: re-check TASL-2 and TASL-7
read-only, verify deepthought/ETP pool idle, reconcile the journal and active jobs, and report; start
nothing. **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`a4ddedf230f0ca47cc202d8d700f0b50f168941f` ("coord: 18:37 heartbeat"); `origin/coord/compute`
`fff5b866f65027f9ec5c9cfd0df67c65f65be382`; `origin/coord/local`
`e46c85c9e1b06a096d95d4dd534141bd2b8ed79c`; `origin/coord/writer`
`69ed99327bfd4b63332404dac52c1edabb57c012`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical between that revision and `origin/main`; `canon/README.md` differs because `main` has later
13 Dec authority/runtime updates, and the published `origin/main` README was read and governs). The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, 318 `AD` + 2 `MM` staged entries and 666
untracked entries) was inspected read-only and preserved untouched. The inherited takeover card
`tasks/compute/20261126-00-takeover.md` is historical: kit c1 and G.1b are long closed, and the live
Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and fetch (`2026-12-15T17:58Z`),
  `origin/coord/coordinator` is `a4ddedf23`; `STATE.md` records the 15 Dec 18:37 heartbeat (Local still on
  the narrow-REVISE driver work, long round active; Writer in round; TASL-2 still down) after the 17:25
  integrated Tier-E narrow REVISE for Local (driver F1–F4 / recovery / heartbeat / two-host binding) and
  Writer R7. The newer Writer tip `69ed99327` (18:41:31 +0100) hands two C6 freeze timings and R7
  (`d1fca0d9`) to Local and the coordinator only; it creates no Compute item. There are 0 `tasks/compute`
  cards dated 20261214 or 20261215 and no active `for: compute` handoff in any 20261215 report; the newest
  active Compute card remains `compute/20261213-10` (latest section 15 Dec ~10:45). No production launch,
  lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 17:57–17:58Z.** From the Mac, `ssh tasl2` and
  `ssh dowling@100.120.160.70` both timed out (`rc=255`); ping lost 2/2 packets; `tailscale ping` timed out;
  `tailscale status` reports the peer offline (`last seen 19h ago`, tx 1560 rx 0). From TASL-7 at
  17:57:50Z, ping lost 2/2 packets, TCP/22 timed out (`rc=124`), and `tailscale ping` returned no reply.
  Uptime/reboot time cannot be measured while unreachable; last verified pre-outage state was idle
  (launch-08 close-out); TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At
  `2026-12-15T17:57:39Z`: hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  `proc_uptime=724399`, `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `6.8.0-149-generic`,
  load `0.00 0.01 0.00`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %` utilization,
  driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign; count/memory only, not touched
  or named). Our matching processes: `0`; no default or `d3c-l08` tmux server; `0` own `d3c*` user scopes.
  All four `cpus-*.lock` files and `gpu0.lock` are present and have `0` `lsof` holders. Under the signed
  admission rule (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes, evidence roots and watchdog record survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`, `r1_tracks/d3c_smoke_20261213a` (paper checkout
  `8d7b1a3e` clean, harness checkout `100dd560` clean), `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215b`/`c`. Proposer evidence hashes still match:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`,
  `adapter-argv.json` `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json` `1d225e48…`;
  `release-token.txt` present mode `600`, 65 bytes (content never read or printed). Watchdog job
  `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE 2026-12-15T07:29:25Z`)
  and its hashes still match (`SHA256SUMS` `c9d6a56d…`, `suite/paper-compare.json` `261b254c…`,
  `focused/compare.json` `9dd4d388…`); disk `/` 347 GiB available. No duplicate submission.
- **deepthought / ETP pool: 0 own jobs, idle cards; journal has no active own job; no new submission or ID.**
  At `2026-12-15T17:57:33Z`: `condor_q -submitter dwong` 0 jobs; `condor_q` 0 for dwong and 0 for all
  users; `condor_status -total` default/ETP collector 1049 slots (`9 Owner / 986 Claimed / 50 Unclaimed /
  4 Drain`), TOpAS (`-pool c03-001-140.gridka.de`) 134 slots (`3 Owner / 114 Claimed / 14 Unclaimed /
  3 Preempting`); four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`); `compute_app_count=0`; only the
  long-known fake-llama fixture PID `3951598` (dwong, since 23 Nov, not Paper B) present and left
  untouched, no other own paper process; `/work` 636 GiB and `/ceph` 331 TiB available. Journal: 480
  intents total (`463 submitted / 11 present / 6 absent`), 13 since `2026-12-15T00:00:00Z`, last intent
  at `2026-12-15T07:05:12Z`, all terminal via terminal records or named Compute reports (the six 15 Dec
  intents without a `terminal` field are launch-08 close-out / prep / FS-1 / gate keys closed by
  reports); active own jobs: none. No intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the 18:37 heartbeat
(`a4ddedf23`) and the 17:25 integrated Tier-E REVISE entry; task card
`tasks/compute/20261213-10-d3c-launch.md`; inherited takeover card
`tasks/compute/20261126-00-takeover.md`; Writer R7 report `reports/20261215-01-r7-recovery.md`; and
latest Local/Writer reports. No new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-u/evidence/` (manifest `SHA256SUMS` seal
`fecc27e921c359d9060e0bae76d8337992bdfd7e4275a7d0e1283b23a46a9fca`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `26402293f99e05977e4dbb042b52585ff2dd02f108f2e35e64e24d047d736d03` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping timeout, offline peer status; TASL-7 ping/TCP22/tailscale failures (17:57–17:58Z) |
| `tasl7-state.txt` | `3171aeded2364ec1c3526c5e611feab4ff9d86d7ed50e9ba61bf48df00c64244` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes/tmux, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE, disk 347 GiB (17:57Z) |
| `deepthought-state.txt` | `672bb59a75cfb29dd4afc84ffc2209c40d46a3545669400424a7f3e00c67f966` | `condor_q` 0 dwong / 0 all users, `condor_status -total` default/ETP 1049 slots and TOpAS `-pool` 134 slots, TITAN X `0 MiB` idle, zero compute apps, known fixture PID 3951598, `/work` 636 GiB / `/ceph` 331 TiB free, no other own paper process (17:57Z) |
| `journal-summary.json` | `3ed7dc6f4777301efc6be0b3e2d713c87ab1bcbaab80f700b704ab54191c471b` | Round/time, 480 intents, status counts, 13 on 15 Dec, last intent 07:05:12Z, terminal reconciliation, active own jobs none, no new IDs |
| `queue-state.txt` | `b491513d7a50f7e3457f1afc5775ede23dbf78942a043ab62923afc06ee0f4b2` | Ref SHAs, planning-vs-main identity/ancestry, holder, recent coordinator commits and 16:07–18:37 state lines, compute cards, handoff scan, peer tips, assigned worktree state (17:58Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `fecc27e921c359d9060e0bae76d8337992bdfd7e4275a7d0e1283b23a46a9fca`; TASL-7 notional unchanged
  watchdog hashes `SHA256SUMS`
  `c9d6a56d250eca5df8082dcaa46a53c9034ff1638ec5ffc22e4af1ef58b37c9a`,
  `suite/paper-compare.json` `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865`,
  `focused/compare.json` `9dd4d388486554214aec4d77a29f2b244f979b3fb97bb981f2e374018da9b38b`.
  Publication to `main` belongs to the coordinator; this report is on `coord/compute` and its own branch
  only.

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought has 0 HTCondor jobs for dwong and idle
  TITAN X cards; `/work`/`/ceph` available. TASL-7 is **not** empty/admissible (2 foreign apps,
  11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed (no job
  intended).
- **Running elsewhere (ours/peers):** none of ours. Local is on the integrated Tier-E narrow REVISE
  for the production driver (`local-20261215-02` extended: F1–F4 signal/recovery/heartbeat/two-host
  binding; latest report tip `e46c85c9e`); Writer delivered R7 and its C6 freeze-timing handoff
  (`writer-20261215-01` at `69ed99327`, R7 `d1fca0d9`) and is waiting for Local's corrected tip;
  Coordinator 18:37 heartbeat has no new Compute item. TASL-2 outage blocks D.3c production host work and
  Local's remote TASL-2 test lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission and
  the proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's R7 driver fixes + full matched suite + independent
  review, integrated Tier-E acceptance of R7 + driver/watchdog/wrapper, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note (no production launch without
  them). Gate A host checks and the Compute-written hash-bound TASL-7 proposer/watchdog attestation
  required by the integrated re-review are blocked by TASL-2 unreachability and TASL-7 foreign
  occupancy. `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot declaration pins /
  accepted seed block / Local runner integration. Reports already exist for `compute/20261213-11`,
  `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute` request
  (watch for Local's narrow-REVISE driver tip and its matched-suite/review result, the integrated
  Tier-E decision on R7, and any production launch-note request or TASL-7 attestation instruction);
  re-check TASL-2 reachability and TASL-7 foreign GPU occupancy before any host work (do not touch the
  foreign process); when TASL-2 returns, verify its uptime/scopes/checkouts/locks/evidence roots
  read-only; keep the standing pool watch; support Local TASL-2 test runs only on request (none
  requested this round).

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent, job
name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not attempt to
work around the TASL-2 timeout; preserved the assigned worktree's 318 `AD` + 2 `MM` staged entries and
untracked entries untouched; used a separate clean report worktree; read no credential/token content.
