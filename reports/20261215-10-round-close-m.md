# Compute round close — no runnable Compute card; TASL-2 still unreachable at 13:19Z; TASL-7 foreign GPU occupancy unchanged; deepthought/pool idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`791d79b5df51062d1743b2387d55ec7a767179de`, latest card section "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** journal `906577ccf4e144bcb0efb843b6a12505`
(`2026-12-15T13:16:14+00:00`); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-m-20261215T1320Z` on branch
`compute-report-20261215-10-round-close-m` from `origin/coord/compute` `aead5f5a9`
(`aead5f5a93c0750f3ae1c90047daa4a637c6a463`). **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`791d79b5df51062d1743b2387d55ec7a767179de`; `origin/coord/compute`
`aead5f5a93c0750f3ae1c90047daa4a637c6a463`; `origin/coord/local`
`6b3eec03497deb8b870525156a483119af013c50`; `origin/coord/writer`
`84d1b9eaa4c164e96a28a256859c7874d4504e90`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, which is an
ancestor of `origin/main` (published). The planning revision is byte-identical to `origin/main`
for both ICML plans, `canon/COMPUTE.md`, `canon/agents/compute/SOUL.md` and both runbooks (all
six hashes identical; `evidence/queue-state.txt`). `canon/README.md` differs because `main` has
later 13 Dec authority/runtime updates; the published `origin/main` README was read and governs.
The assigned worktree (`compute-20261209-round155` @ `b787b04b9`, 318 `AD` + 2 `MM` staged
entries, 665 untracked entries) was preserved untouched.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `791d79b5d` / `origin/main` `25c9355c9`; next action: answer the
15 Dec ~10:45 read-only re-check (TASL-2/TASL-7 reachability, uptime/reboot, GPU state,
surviving scopes/checkouts/locks/evidence roots), reconcile journal/active-job state, keep the
standing deepthought/ETP pool watch, and report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start `origin/coord/coordinator`
  `791d79b5d` ("14:07 heartbeat") records that Writer delivered unsigned R6 (84d1b9ea), Local is
  implementing the recovery run / fail-closed flag / audit monitor, and TASL-2 is still
  unreachable. The newest Compute card remains `compute/20261213-10`, there is no `tasks/compute`
  card dated 20261214 or 20261215, and no new
  runnable `for: compute` handoff appeared in the coordinator/local/writer reports. The
  integrated Tier-E at ~13:55 (REVISE) assigned the recovery run, fail-closed flag, audit monitor
  and integration to Local and R6 to Writer, with **no Compute item**. No production launch,
  lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 13:18–13:19Z (no new evidence of recovery or reboot).** From
  the Mac, `ssh` to alias `tasl2` and to `dowling@100.120.160.70` (`BatchMode`,
  `ConnectTimeout=8`) both timed out (`ssh_rc=255`); ping lost 2/2 packets (100% loss);
  `tailscale ping` timed out (`no reply`); `tailscale status` still lists the peer
  `100.120.160.70 tasl-2.tail01023.ts.net active; relay "lax", tx 3588 rx 0`. From TASL-7 at
  13:19Z, ping failed (`ping_rc=1`), TCP/22 timed out (`tcp22_rc=124`), and `tailscale ping`
  timed out (`no reply`). Uptime/reboot time cannot be measured while the host is unreachable.
  Last verified pre-outage state was idle (launch-08 close-out); TASL-2 roots were not re-verified
  this round.
- **TASL-7 is reachable and has not rebooted; GPU is NOT empty.** At `2026-12-15T13:19:12Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, proc uptime
  `707692.76 s`, `boot_id = afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `6.8.0-149-generic`,
  load `0.03 / 0.01 / 0.00`. RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %`
  utilization, driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign;
  count/memory only, not touched or named). Our matching processes: `0`; no tmux server; `0`
  own `d3c*` scopes. All four `cpus-*.lock` files and `gpu0.lock` (0 B, mtime
  2026-12-14T17:57Z) are present; no own process holds them. Under the signed admission rule
  (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`, `r1_tracks/d3c_smoke_20261213a`
  (paper checkout `8d7b1a3e` clean, harness checkout `100dd560` clean),
  `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215b`/`c`. Proposer/launch-08 evidence hashes still
  match: `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`,
  `adapter-argv.json` `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json`
  `1d225e48…`; `release-token.txt` present mode `0600`, 65 bytes (content never read or printed).
  Watchdog job `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE
  2026-12-15T07:29:25Z`), root `SHA256SUMS` `c9d6a56d…`, and `suite/paper-compare.json`
  `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865` matching the accepted
  receipt; job `b` remains the preserved failed attempt at old tip `65e4f7b38` (no `DONE`). Disk
  `/home/dowling` 347 GiB available. No duplicate submission.
- **deepthought / ETP pool idle; journal has no active own job; no new submission or ID.**
  At `2026-12-15T13:18:14Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs for all
  users; `condor_status -total` 1,026 slots (`9 Owner / 979 Claimed / 36 Unclaimed / 2 Drain`);
  four GTX TITAN X at `0 MiB` (`0 %`, one at `1 %`); `compute_app_count=0`; only the long-known
  fake-llama fixture PID `3951598` (since 23 Nov, not Paper B) present and left untouched; `/work`
  641 GiB and `/ceph` 332 TiB available. Journal: 480 intents total (`463 submitted / 11 present /
  6 absent`), 24 since `2026-12-14T20:00:00Z`, all terminal — 16 carry a terminal field and 8 are
  terminal via the named Compute reports (list in `evidence/journal-summary.json`); active own
  jobs: none. No new intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest §10 row
`R1-D3C-PRODUCTION-AUTHOR-RULINGS`, 15 Dec (d)); coordinator `STATE.md` through the 14:07
heartbeat (`791d79b5d`), `AUTHOR.md` tail, task card `tasks/compute/20261213-10-d3c-launch.md`,
inherited takeover card `tasks/compute/20261126-00-takeover.md` (historical kit-c1/G.1b order
superseded by the live Compute queue; kit c1 is long closed), and recent Local/Writer reports. No
new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-m/evidence/` (manifest `SHA256SUMS`
seal `8493ca72597563d97a531a97540967c0d950d17aa93cb5393b8e245d1b444ee4`;
`shasum -a 256 -c SHA256SUMS` passes 6/6):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `2417766b4e3e24dd6aabfebc99e9a03c605d30676d21cf1aa48b4aee82c69c44` | Mac SSH alias/IP timeout, ping 100% loss, tailscale ping timeout, tailscale status peer line (13:18Z) |
| `tasl7-state.txt` | `d8a966e782ae23c751d51c0b36114fba7f7024de8cf265a8d10c642d6edaab66` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes, tmux none, lock files, surviving paths, clean checkouts, proposer evidence hashes, watchdog job c DONE/b no DONE, reach TASL-2 failure, disk 347 GiB (13:19Z) |
| `deepthought-state.txt` | `d1aa152da3709214b54145e00f64b2667f82e8324ca5d80ebb7788686dec8429` | `condor_q` 0 dwong/all, `condor_status -total` 1,026 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work`/`/ceph` free (13:18Z) |
| `journal-summary.json` | `caec58b1d29b0d6b7450dcd7a5123dc01535cb8456a34da536aa4be52d79fdee` | Round/time, 480 intents, 24 recent, status counts, 8 terminal-field reconciliations, active own jobs none |
| `queue-state.txt` | `bec4750fb2b41df4e694dea02cff399395f7f9024961c17c04500275a2ea2126` | Ref SHAs, planning-main ancestry/identity, holder, latest coordinator STATE/commits, handoffs, recent Compute reports (13:19Z) |
| `assigned-worktree-state.txt` | `76e506b11eb9731f70e1322798175e6b656fd280e8861534b9f46a9782865b75` | Assigned worktree branch/HEAD, 985 status lines = 318 `AD` + 2 `MM` + 665 untracked (`preserved`) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Required hashes:** report evidence seal
  `8493ca72597563d97a531a97540967c0d950d17aa93cb5393b8e245d1b444ee4`; watchdog-job reconciliation
  hashes `paper-compare.json` `261b254c…` and root `SHA256SUMS` `c9d6a56d…`; prior accepted
  deliverables remain untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog
  commit `8f137627…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought and HTCondor pool idle (0 `dwong`
  jobs, 0 all-user jobs; TITAN X cards idle). TASL-7 is **not** empty/admissible (2 foreign apps,
  11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed
  (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local is implementing recovery run /
  fail-closed flag / audit monitor and integration under the integrated Tier-E REVISE; Writer
  delivered unsigned R6 (`84d1b9ea`). TASL-2 outage blocks D.3c production host work and Local's
  remote TASL-2 test lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission and the
  proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's recovery/fail-closed/audit-monitor/integration
  work, coordinator Tier-E, coordinator signature under `R1-COORDINATOR-EXPERIMENT-AUTHORITY`,
  and a separate launch note. `compute/20261213-13` Ada half remains blocked on unsigned
  budget-pilot declaration pins / accepted seed block / Local runner integration. Reports already
  exist for `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request (watch for coordinator follow-up after the integrated Tier-E REVISE and Local's
  recovery/fail-closed/audit-monitor/integration work); re-check TASL-2 reachability and TASL-7
  foreign GPU occupancy before any host work (do not touch the foreign process); when TASL-2
  returns, verify its uptime/scopes/checkouts/locks/evidence roots read-only; keep the standing
  pool watch; do not start production without the signed pre-declaration and separate launch
  note; support Local TASL-2 test runs only on request.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree and its staged state
untouched; used a separate clean report worktree and kept my own read-only scratch copy out of
the assigned worktree.
