# Compute round close — no runnable Compute card; TASL-2 still unreachable at 11:34Z; TASL-7 foreign GPU occupancy unchanged; deepthought/pool idle

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`d4554ff04718df5b252fa2b1203cdc404dff508a`, latest instruction "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** journal `2026-12-15T11:32Z`; report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-j-20261215T113243Z` on branch
`compute-report-20261215-10-round-close-j` from `origin/coord/compute` `29ccc0fec`
(`29ccc0fecd6040e78517739ce2aa997ac3135782`). **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`d4554ff04718df5b252fa2b1203cdc404dff508a`; `origin/coord/compute`
`29ccc0fecd6040e78517739ce2aa997ac3135782`; `origin/coord/local`
`8b8c9694209521693c6f88461e1c0621b7717f6f`; `origin/coord/writer`
`df58d8e1ef7474f433ee03ed5637db809bc7c236`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`
(byte-identical to `origin/main` for both ICML plans, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md` and both runbooks; `canon/README.md` differs only in the
coordinator/author protected-authority table and Local runtime row already published on `main`,
which was read there). The assigned worktree (`compute-20261209-round155` @ `b787b04b9`,
318 `AD` + 2 `MM` staged entries, 664 untracked) was preserved untouched.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `d4554ff04` / `origin/main` `25c9355c9`; next action: answer the
15 Dec ~10:45 re-check instruction read-only (TASL-2 and TASL-7 reachability, uptime/reboot,
GPU state, surviving scopes/checkouts/locks/evidence roots), keep the standing deepthought/ETP
pool watch, reconcile journal/active-job state, and report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** Coordinator tip remained `d4554ff04`
  ("12:07 — driver fail-open edges to Local") at the final fetch `2026-12-15T11:35:08Z`.
  The newest Compute card remains `compute/20261213-10`; there is no `tasks/compute` card dated
  20261214/20261215 and no new runnable `for: compute` handoff. The `for: compute` hits on
  `origin/coord/local` are historical or closed: the frozen private map cross-check was
  delivered on 14 Dec (`62847c2de`, report `reports/20261214-13-frozen-map-crosscheck.md`);
  the `local/20261214-18-admission` / `-frozen-projection` items remain production-stopped
  desk work (Compute `-13` Ada half still blocked on unsigned declaration pins / accepted seed
  block / Local runner integration). Local delivered `local/20261215-02` final tip
  `ee61745c3`; coordinator State records the driver tip as `512a10b7` with two fail-open edges
  sent back to Local. Writer delivered `writer/20261215-01` C7 scale binding at `7b1a069eb`
  for coordinator Tier-E; no Compute handoff. No production launch, lease, proposer, model
  call, protected read or signed file changed.
- **TASL-2 is still unreachable at 11:34Z (no new evidence of recovery or reboot).** From the
  Mac, `ssh tasl2` and `ssh dowling@100.120.160.70` (BatchMode, ConnectTimeout=8) both timed out
  (`ssh_rc=255`); ping to `100.120.160.70` lost 2/2 packets (`ping_rc=2` / 100% loss),
  `tailscale ping` timed out (`ts_ping_rc=1`), and the `tailscale status` peer line still shows
  `100.120.160.70` `tasl-2.tail01023.ts.net` `linux` `active; relay "lax", tx 2184 rx 0`. From
  TASL-7 at `11:34:03Z`, ping lost 2/2 (`tasl7_ping_rc=1`) and TCP/22 timed out
  (`tasl7_tcp22_rc=124`). Uptime/reboot time cannot be measured while unreachable; the ambiguous
  timeout proves nothing new. Last verified pre-outage state was idle (no driver/sidecar/worker
  process; `gpu0.lock` free; scopes and evidence roots present as of launch-08 close-out). TASL-2
  roots were not re-verified this round. No new TASL-2 intent exists since the terminal node
  preflight at `2026-12-15T05:19Z`.
- **TASL-7 is reachable and has not rebooted; GPU is NOT empty.** At `2026-12-15T11:34:26Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, proc uptime
  `701406.84 s`, `boot_id = afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel
  `6.8.0-149-generic`, load `0.00 / 0.00 / 0.00`. RTX 4090 shows `24,564 MiB` total,
  `12,019 MiB` used, `0 %` utilization, driver `580.196.07`; **2 compute applications total
  11,960 MiB** (foreign; count/memory only, not touched or named). Our matching processes: `0`;
  no tmux server; `0` own `d3c*` user scopes. Under the signed admission rule
  (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks` (`gpu0.lock` mtime `14 Dec 17:57`, all
  four `cpus-*.lock` files), `r1_tracks/d3c_smoke_20261213a` (paper checkout `8d7b1a3e` clean,
  harness checkout `100dd560` clean), `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215c` (`DONE` `2026-12-15T07:29:25Z`, `SHA256SUMS`
  present). Proposer evidence hashes still match launch-08: `proposer-attestation.json`
  `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`, `adapter-argv.json` `011056d9…`,
  `gpu-lease.json` `3367a433…`, `release-record.json` `1d225e48…`; `release-token.txt` present
  mode `0600`, 65 bytes (content never read/printed). Disk on TASL-7: 347 GiB available.
- **deepthought / ETP pool idle; journal has no active recent job; no new submission or ID.**
  At `2026-12-15T11:34:49Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs for all
  users; `condor_status -total` 714 slots (`9 Owner / 664 Claimed / 38 Unclaimed / 3 Drain`),
  state counts 664 Claimed / 3 Drained / 9 Owner / 38 Unclaimed; four GTX TITAN X at `0 MiB`
  (`0 %` except one at `2 %`); `compute_apps=0`; only the long-known fake-llama fixture PID
  `3951598` (since 23 Nov, not Paper B) was present and left untouched. `/work` 644 GiB and
  `/ceph` 331 TiB available. Journal: 480 intents total, 24 since `2026-12-14T20:00:00Z` (13 on
  15 Dec), all terminal by recorded remote DONE/exit markers, sealed STOP receipts or the named
  Compute reports (launch-08 COMPLETE PASS 8/8; node preflights COMPLETE; watchdog suite c DONE
  `2026-12-15T07:29:25Z`; FS-1 and launch-08 prep c DONE; prep b / monitor-retry d STOP/terminal).
  No new intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md` (`main`),
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md` and PLAN §10 at `origin/main` (latest §10 row
`R1-D3C-PRODUCTION-AUTHOR-RULINGS`, 15 Dec (d)); coordinator `STATE.md` through the 12:07
inspection, `AUTHOR.md` tail, task card `tasks/compute/20261213-10-d3c-launch.md`, inherited
takeover card `tasks/compute/20261126-00-takeover.md` (historical kit-c1 order superseded by the
live Compute queue; kit c1 is long closed), latest Local and Writer reports. No new Compute card
or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-j/evidence/` (manifest `SHA256SUMS`
seal `0e58dddb4b1dfc2a22088e45d1bf37f35c07e001b7751a0d29a5688b3a423ebe`;
`shasum -a 256 -c SHA256SUMS` passes 7/7):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `6a7c54d5df92de04ea03b2d8934e2d7f486d15d40c8a5dd6124e23633fe9a974` | Mac SSH alias/IP timeout, ping 100% loss, tailscale ping timeout, tailscale status peer line, TASL-7 ping/TCP-22 timeout (11:32–11:34Z) |
| `tasl7-state.txt` | `0a70c6cf0a72aee6560b38b1d885e0118d61c3d16775a651b04e702366ebd81d` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes, tmux none, locks, surviving paths, clean checkout HEADs, watchdog suite root/disk |
| `tasl7-proposer-state.txt` | `5d7fa550ae24e9601d0f2eccb736bbe54e3c0e5ca1f72659703e46dd12cd11b3` | TASL-7 proposer evidence hashes (match launch-08), release-token mode/size only, runtime files, watchdog suite DONE and SHA256SUMS |
| `deepthought-state.txt` | `1521b86019ad542a7e9bf1a838dad297b237c91f8554edb571adf4a6813f7b10` | `condor_q` 0 dwong/all, `condor_status -total` 714 slots and state counts, TITAN X GPUs idle, no apps, known fixture PID 3951598, `/work`/`/ceph` free (11:34:49Z) |
| `journal-summary.json` | `1894055dc4b4d07b08ad61479c408f765009a3891094fb8534e15a98ca34af29` | Round/time, 480 intents, 24 recent, status counts, latest 15 intents and terminal evidence note |
| `queue-state.txt` | `f241d4a4a50497a62866057b5e90fc3e0fe7dca21fc37c63b6532f8599ca0ac2` | Ref SHAs, planning-vs-main identity, holder/commits, newest cards, latest coordinator/state lines, recent reports, handoff scan (11:35Z) |
| `assigned-worktree-state.txt` | `dd1f176e5f1f17377246da9992d761a1a62caab56f8c1434f91bbad2e21bd977` | Assigned worktree branch/HEAD, 984 status lines = 318 AD + 2 MM + 664 untracked (preserved state untouched) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Hashes required by the round:** report evidence seal
  `0e58dddb4b1dfc2a22088e45d1bf37f35c07e001b7751a0d29a5688b3a423ebe`; prior accepted
  deliverables remain untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog
  commit `8f137627…`, sha256 `9f76088f…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`; watchdog suite c
  `SHA256SUMS` and `DONE 2026-12-15T07:29:25Z` verified present on TASL-7).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought and HTCondor pool idle (0 `dwong`
  jobs, 0 all-user jobs; TITAN X cards idle). TASL-7 is **not** empty/admissible (2 foreign apps,
  11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed
  (no job intended).
- **Running elsewhere (ours/peers):** none. Local `local/20261215-02` delivered
  (`ee61745c3`; coordinator State notes tip `512a10b7` with fail-open edges returned to Local;
  no active Local job); Writer `writer/20261215-01` C7 scale binding delivered
  (`7b1a069eb`; awaiting fresh integrated Tier-E); Coordinator to route Recovery/sharing fixes,
  production driver Tier-E, signature and separate launch note.
- **Blocked:** TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test
  lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission there. Production D.3c
  still needs coordinator Tier-E/integration, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note. `compute/20261213-13` Ada
  half remains blocked on unsigned budget-pilot declaration pins / accepted seed block / Local
  runner integration. `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`,
  `-20`, `-90` have reports.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request; re-check TASL-2 reachability and TASL-7 foreign GPU occupancy before any host work
  (do not touch the foreign process); keep the standing pool watch; when TASL-2 returns, verify
  its uptime/scopes/checkouts/locks/evidence roots read-only; do not start production without
  the signed pre-declaration and separate launch note; support Local TASL-2 test runs only on
  request.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree and its staged state
untouched; used a separate clean report worktree.
