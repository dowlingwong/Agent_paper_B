# Compute round close — no runnable Compute card; TASL-2 still unreachable at 13:53Z; TASL-7 foreign GPU occupancy unchanged; deepthought/pool idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`a7cd00adbf72151253d56d5ba0b740a06442e6f9`, latest card section "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** journal `PAPERB_COMPUTE_STATE/round.json` (`480` intents;
`active_own_jobs=[]`); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-n-20261215T1352Z` on branch
`compute-report-20261215-10-round-close-n` from `origin/coord/compute` `72a12fd6f`
(`72a12fd6f1a18ebb8a3adbd3841d18a225acbadc`). **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`a7cd00adbf72151253d56d5ba0b740a06442e6f9`; `origin/coord/compute`
`72a12fd6f1a18ebb8a3adbd3841d18a225acbadc`; `origin/coord/local`
`6b3eec03497deb8b870525156a483119af013c50`; `origin/coord/writer`
`06f29d0e9f474c3875e0e8f59643b1d446471889`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, an ancestor of
`origin/main` (published). The planning revision is byte-identical to `origin/main` for both ICML
plans, `canon/COMPUTE.md`, `canon/agents/compute/SOUL.md` and both runbooks (six hashes identical;
`evidence/queue-state.txt`); `canon/README.md` differs because `main` has later 13 Dec
authority/runtime updates, and the published `origin/main` README was read and governs. The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, 318 `AD` + 2 `MM` staged entries and
665 untracked entries, preserved untouched) was not modified for this deliverable.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `a7cd00adb` / `origin/main` `25c9355c9`; next action: re-check TASL-2
and TASL-7 read-only (reachability, uptime/reboot, GPU state, surviving scopes/checkouts/locks and
evidence roots), reconcile journal/active-job state, keep the standing deepthought/ETP pool watch,
and report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and at the 13:53Z refetch,
  `origin/coord/coordinator` is `a7cd00adb` ("14:37 heartbeat"): Writer handed two R6
  audit-sharing cases to Local for driver round R11 (`06f29d0e9`), Local is implementing the
  recovery run / fail-closed flag / audit monitor, and TASL-2 is still down. The newest Compute
  card remains `compute/20261213-10`; there is no `tasks/compute` card dated 20261214 or 20261215,
  no new runnable `for: compute` handoff exists, and the integrated Tier-E REVISE (~13:55 local)
  assigned driver/R6 work to Local and Writer with no Compute item. No production launch, lease,
  proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 13:53Z (no new evidence of recovery or reboot).** From the
  Mac, `ssh` to alias `tasl2` and to `dowling@100.120.160.70` (`BatchMode`,
  `ConnectTimeout=8`) both timed out (`ssh_rc=255`); ping lost 2/2 packets (100% loss);
  `tailscale ping` returned no reply; `tailscale status` still lists the peer
  `100.120.160.70 tasl-2.tail01023.ts.net ... active; relay "lax", tx 2028 rx 0`. From TASL-7 at
  13:52Z, ping failed (100% loss), TCP/22 timed out (`tcp22_rc=124`), and `tailscale ping` had no
  reply. Uptime/reboot time cannot be measured while the host is unreachable. Last verified
  pre-outage state was idle (launch-08 close-out).
- **TASL-7 is reachable and has not rebooted; GPU is NOT empty.** At `2026-12-15T13:52:24Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, proc uptime
  `709684.55 s`, `boot_id = afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `6.8.0-149-generic`,
  load `0.07 / 0.02 / 0.00`. RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %`
  utilization, driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign;
  count/memory only, not touched or named). Our matching processes: `0`; no tmux server; `0` own
  `d3c*` scopes. All four `cpus-*.lock` files and `gpu0.lock` (0 B, mtime 2026-12-14T17:57Z) are
  present; no own process/scope holds them. Under the signed admission rule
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
  At `2026-12-15T13:52:38Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs for all
  users; `condor_status -total` 1,036 slots (`9 Owner / 991 Claimed / 36 Unclaimed`); four GTX
  TITAN X at `0 MiB` (`0 %`, one at `2 %`); `compute_app_count=0`; only the long-known fake-llama
  fixture PID `3951598` (since 23 Nov, not Paper B) present and left untouched; `/work` 641 GiB
  and `/ceph` 332 TiB available. Journal: 480 intents total (`463 submitted / 11 present /
  6 absent`), 13 since `2026-12-15T00:00:00Z`, all terminal via terminal fields or named Compute
  reports; active own jobs: none. No new intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows
`R1-D3C-SMOKE-RESULT`, `R1-D3C-PRODUCTION-AUTHOR-RULINGS`, 15 Dec (c)–(d)); coordinator
`STATE.md` through the 14:37 heartbeat (`a7cd00adb`), `AUTHOR.md` tail, task card
`tasks/compute/20261213-10-d3c-launch.md`, inherited takeover card
`tasks/compute/20261126-00-takeover.md` (historical kit-c1/G.1b order superseded by the live
Compute queue; kit c1 is long closed), and recent Local/Writer reports. No new Compute card or
runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-n/evidence/` (manifest `SHA256SUMS`
seal `3d1d33e194dea600ee09f2c6ff9656a65e08c91910611cbb275e0ad4a62a60de`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `queue-state.txt` | `1645a7b4e18ab4b9c705b948a07edb2f02ca27b2bb2f93afb2a5ba986a00f2f4` | Ref SHAs, planning-main ancestry/identity, holder, latest coordinator STATE/commits, task cards, recent Compute reports, assigned worktree state (13:51Z) |
| `tasl2-state.txt` | `0b0611cb38852016188879b45063739bdb17a4e911c9b6579787e54f7a313e5e` | Mac SSH alias/IP timeout, ping 100% loss, tailscale ping timeout, tailscale status peer line (13:52Z) |
| `tasl7-state.txt` | `856826daf30f0ff7b6e6fbf24db6cb355505f3e0e629d3725227aa5cde244664` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own matching processes/scopes, tmux none, locks present, surviving paths, clean checkouts, proposer evidence hashes, watchdog job c DONE/b no DONE, TASL-2 failure, disk 347 GiB (13:52Z) |
| `deepthought-state.txt` | `c7134da5a84f1223bd176f962eb5848789fa5a358881130dba34c3b5b8d57c2c` | `condor_q` 0 dwong/all, `condor_status -total` 1,036 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work`/`/ceph` free (13:52Z) |
| `journal-summary.json` | `6baa41761e3b7a20b8b89bdc37b77d56c68b102e249acc82b4cf5b11ce4117ef` | Round/time, 480 intents, status counts, 13 since 15 Dec, active own jobs none |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Required hashes:** report evidence seal
  `3d1d33e194dea600ee09f2c6ff9656a65e08c91910611cbb275e0ad4a62a60de`; watchdog-job
  reconciliation hashes `paper-compare.json` `261b254c…` and root `SHA256SUMS` `c9d6a56d…`;
  prior accepted deliverables remain untouched (`r3-compute-items` evidence `d5775bfb…`;
  watchdog branch `compute-20261215-10-watchdog-fix` tip `8f137627…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought and HTCondor pool idle (0 `dwong`
  jobs, 0 all-user jobs; TITAN X cards idle). TASL-7 is **not** empty/admissible (2 foreign apps,
  11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed
  (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local is implementing recovery run /
  fail-closed flag / audit monitor under the integrated Tier-E REVISE (driver round R11); Writer
  delivered unsigned R6 and handed the two R6 audit-sharing cases to Local (`06f29d0e9`).
  TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test lanes; TASL-7
  foreign GPU occupancy also blocks empty-card admission and the proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's recovery / fail-closed flag / audit monitor /
  integration work, coordinator Tier-E, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note; TASL-2 must be reachable and
  admissible. `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot declaration
  pins / accepted seed block / Local runner integration. Reports already exist for
  `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request (watch for the coordinator's disposition after Local's R11 recovery/fail-closed/audit
  monitor/integration work and a new production pre-declaration); re-check TASL-2 reachability
  and TASL-7 foreign GPU occupancy before any host work (do not touch the foreign process); when
  TASL-2 returns, verify its uptime/scopes/checkouts/locks/evidence roots read-only; keep the
  standing pool watch; do not start production without the signed pre-declaration and separate
  launch note; support Local TASL-2 test runs only on request.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree and its staged state
untouched; used a separate clean report worktree and kept read-only scratch out of the assigned
worktree.
