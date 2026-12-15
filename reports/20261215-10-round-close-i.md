# Compute round close — no runnable Compute card; TASL-2 still unreachable; TASL-7 foreign GPU occupancy unchanged; deepthought/pool idle

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`7ea0a889d067d6b30716ac809b5418ac89daca28`, latest instruction "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** `3fdb1d6906a3474da582c637dc910302` (journal
`2026-12-15T10:55:48Z`). **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`7ea0a889d067d6b30716ac809b5418ac89daca28`; `origin/coord/compute`
`bdf8388ad4b8c46d502d5303a2b15db0fb3e4125`; `origin/coord/local`
`8b8c9694209521693c6f88461e1c0621b7717f6f`; `origin/coord/writer`
`51cafe480d24937da2634eabd783b6b217e50fee`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`
(byte-identical to `origin/main` for both ICML plans, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md` and both runbooks). The assigned worktree
(`compute-20261209-round155` @ `b787b04b9`, 320 staged entries) was preserved untouched; this
report used a separate clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-i-20261215T1059Z` on branch
`compute-report-20261215-10-round-close-i` from `origin/coord/compute` `bdf8388ad`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `7ea0a889d` / `origin/main` `25c9355c9`; next action: answer the
15 Dec ~10:45 re-check instruction read-only (TASL-2 and TASL-7 reachability, uptime/reboot,
GPU state, surviving scopes/checkouts/locks/evidence roots), keep the standing
deepthought/ETP pool watch, reconcile journal/active-job state, and report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** Coordinator tip remained `7ea0a889d`
  ("11:37 — TASL-2 still down; author asked") at the final fetch `2026-12-15T11:00:18Z`.
  The newest Compute card remains `compute/20261213-10`; there is no `tasks/compute` card dated
  20261214/20261215 and no runnable `for: compute` handoff (the scan's `for: compute` hits in
  recent Local reports are historical closed houseprice references). Local delivered
  `local/20261215-02` at `ee61745c3` (production driver; R5 accepted with minors; coordinator
  Tier-E/integration pending); Writer delivered R5 and check updates (`51cafe480`). No
  production launch, lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 10:59:36Z (no new evidence of recovery or reboot).** From the
  Mac, `ssh tasl2` and `ssh dowling@100.120.160.70` (BatchMode, ConnectTimeout=8) both timed out
  (`ssh_rc=255`); ping to `100.120.160.70` lost 2/2 packets (`ping_rc=2` / 100% loss),
  `tailscale ping` timed out (`ts_ping_rc=1`), and the `tailscale status` peer line still shows
  `100.120.160.70` `tasl-2.tail01023.ts.net` `linux` `active; relay "lax", tx 5304 rx 0`. From
  TASL-7 at `10:59:36Z`, ping lost 2/2 (`tasl7_ping_rc=1`) and TCP/22 timed out
  (`tasl7_tcp22_rc=124`). Uptime/reboot time cannot be measured while unreachable; the ambiguous
  timeout proves nothing new. Last verified pre-outage state was idle (no driver/sidecar/worker
  process; `gpu0.lock` free; scopes and evidence roots present as of launch-08 close-out). TASL-2
  roots were not re-verified this round.
- **TASL-7 is reachable and has not rebooted; GPU is NOT empty.** At `2026-12-15T10:59:36Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, proc uptime
  `699316.64 s`, `boot_id = afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel
  `6.8.0-149-generic`, load `0.11 / 0.11 / 0.06`. RTX 4090 shows `24,564 MiB` total,
  `12,019 MiB` used, `0 %` utilization, driver `580.196.07`; **2 compute applications total
  11,960 MiB** (foreign; count/memory only, not touched or named). Our matching processes: `0`;
  no tmux server; `0` own `d3c*` user scopes. Under the signed admission rule
  (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks` (`gpu0.lock` mtime `14 Dec 17:57`, all four
  `cpus-*.lock` files), `r1_tracks/d3c_smoke_20261213a` (paper checkout `8d7b1a3e` clean, harness
  checkout `100dd560` clean), `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215c`. Proposer evidence hashes still match launch-08:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`,
  `adapter-argv.json` `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json` `1d225e48…`;
  `release-token.txt` present mode `0600`, 65 bytes (content never read/printed). Disk on TASL-7:
  347 GiB available.
- **deepthought / ETP pool idle; journal has no active recent job; no new submission or ID.**
  At `2026-12-15T10:57:04Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs for all
  users; `condor_status -total` 662 slots (`9 Owner / 612 Claimed / 39 Unclaimed / 2 Drain`); four
  GTX TITAN X at `0 MiB` (`0 %` except one at `1 %`); `compute_apps=0`; only the long-known
  fake-llama fixture PID `3951598` (since 23 Nov, not Paper B) was present and left untouched.
  Journal: 480 intents total, 24 since `2026-12-14T20:00:00Z` (13 on 15 Dec), all terminal by
  recorded overlays or the named Compute reports (launch-08 COMPLETE PASS 8/8; node preflights
  COMPLETE; watchdog suite a/b preserved failures and c COMPLETE PASS; monitor-retry d and launch-07
  prep b STOP/terminal; FS-1 and launch-08 prep a/c DONE). No new intent, job name or remote ID
  was created this round.

## Checks and evidence

Canonical documents read at the planning revision: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md` and PLAN §10 at `origin/main` (latest §10 row
`R1-D3C-PRODUCTION-AUTHOR-RULINGS`, 15 Dec (d)); coordinator `STATE.md` through the 11:37
inspection, `AUTHOR.md` tail, task card `tasks/compute/20261213-10-d3c-launch.md`, inherited
takeover card `tasks/compute/20261126-00-takeover.md` (historical kit-c1 order superseded by the
live Compute queue in `STATE.md`; kit c1 is long closed), latest Local report
`local/20261215-02` and latest Writer reports. No new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-i/evidence/` (manifest `SHA256SUMS`
seal `82c3e1fd48775fc4f1e5a73cadbd0f8a75120443f6ddfe626c465bdae8509e05`;
`shasum -a 256 -c SHA256SUMS` passes 6/6):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `e235175753f3bf471edc31b8b6529919c78389b96b4fda9a00c2f4b714e8a106` | Mac SSH alias/IP timeout, ping 100% loss, tailscale ping timeout, tailscale status peer line, TASL-7 ping/TCP-22 timeout (10:59:36Z) |
| `tasl7-state.txt` | `042917dd4e2b2814b819e2901f8175e0c2e1c082d6d4fbf93a545905ba303b02` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes, tmux none, locks, surviving paths, clean checkout HEADs, proposer evidence hashes, token mode/size only, disk |
| `deepthought-state.txt` | `671530ee354cee71a0ae114e3563b5684a6c293b687b43c52f68b62198526f02` | `condor_q` 0 dwong/all, `condor_status -total` 662 slots, TITAN X GPUs 0 MiB, no apps, known fixture process (10:57:04Z) |
| `journal-summary.json` | `9429e93354f8439d55ff65c09513d6000c6ad35f9de93d6390ef561b7e529543` | Round/time, 480 intents, 24 recent, status counts, recent intent list and terminal evidence note |
| `queue-state.txt` | `32ac6723ddcc3681798f3e28582c159978d1fc2e43e51a66ff60958a4cd98d0f` | Ref SHAs, planning-vs-main identity, holder/commits, newest cards, recent reports, handoff scan (10:58:38Z) |
| `assigned-worktree-state.txt` | `fb07141e9c87c2ae56e0a8b2268e80d392982b4679747d392b8b7736c1d80399` | Assigned worktree branch/HEAD, 320 staged entries (318 AD + 2 MM), 662 untracked dirs, 792,821 untracked files (preserved state untouched) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Hashes required by the round:** report evidence seal
  `82c3e1fd48775fc4f1e5a73cadbd0f8a75120443f6ddfe626c465bdae8509e05`; prior accepted
  deliverables remain untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog
  commit `8f137627…`, sha256 `9f76088f…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought and HTCondor pool idle; no `dwong` job.
  TASL-7 is **not** empty/admissible (2 foreign apps, 11,960 MiB; no own job/lease); TASL-2 is
  unreachable (last verified idle). Ada was not probed (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local `local/20261215-02` delivered
  (`ee61745c3`; R5 accepted with minors; no active Local job) awaits coordinator Tier-E
  review/merge; Writer R5/check updates delivered (`51cafe480`); Coordinator to record the
  production driver/Tier-E and issue signature + separate launch note.
- **Blocked:** TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test
  lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission there. Production D.3c
  still needs coordinator Tier-E/integration, signature and a separate launch note.
  `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot declaration pins /
  accepted seed block / Local runner integration. `compute/20261213-14`, `-15`, `-16`, `-17`,
  `-18`, `-19`, `-20`, `-90`, `-11`, `-12` have reports.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request; re-check TASL-2 reachability and TASL-7 foreign GPU occupancy before any host work
  (do not touch the foreign process); keep the standing pool watch; when TASL-2 returns, verify
  its uptime/scopes/checkouts/locks/evidence roots read-only; do not start production without the
  signed pre-declaration and separate launch note.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree and its 320 staged
entries untouched; used a separate clean report worktree.
