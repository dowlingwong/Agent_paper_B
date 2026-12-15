# Compute round close — no runnable Compute card; TASL-2 still unreachable at 12:08Z; TASL-7 foreign GPU occupancy unchanged; deepthought/pool idle; watchdog jobs b/c reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`8d567e6d6a1ceab7d3413c5bdc9adef08f8c63b5`, latest card section "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** journal `0bdef5cdb6c7439ab21a57a459721d1a`
(`2026-12-15T12:05:58Z`); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-k-20261215T1208Z` on branch
`compute-report-20261215-10-round-close-k` from `origin/coord/compute` `e81d4d69c`
(`e81d4d69ca3dfa98bcb2721881203c1ead37bcd0`). **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`8d567e6d6a1ceab7d3413c5bdc9adef08f8c63b5`; `origin/coord/compute`
`e81d4d69ca3dfa98bcb2721881203c1ead37bcd0`; `origin/coord/local`
`8b8c9694209521693c6f88461e1c0621b7717f6f`; `origin/coord/writer`
`ed04dc2566d4368315bbefbdcd9b84e23cbb1914`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. The planning
revision is byte-identical to `origin/main` for both ICML plans, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md` and both runbooks (all six hashes identical; see
`evidence/queue-state.txt`). The assigned worktree (`compute-20261209-round155` @ `b787b04b9`,
318 `AD` + 2 `MM` staged entries, 665 untracked) was preserved untouched.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `8d567e6d6` / `origin/main` `25c9355c9`; next action: answer the
15 Dec ~10:45 re-check instruction read-only (TASL-2 and TASL-7 reachability, uptime/reboot,
GPU state, surviving scopes/checkouts/locks/evidence roots), reconcile Writer's flag on watchdog
jobs b/c, keep the standing deepthought/ETP pool watch, reconcile journal/active-job state, and
report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** Coordinator tip `8d567e6d6` ("13:07 heartbeat":
  "Compute re-probing TASL-2") was current at the final fetch; the newest Compute card remains
  `compute/20261213-10`; there is no `tasks/compute` card dated 20261214/20261215 and no new
  runnable `for: compute` handoff. The only `for: compute` reports on `origin/coord/local` are the
  14 Dec budget-pilot handoffs: the frozen-map cross-check was delivered (`62847c2de`), and the
  pilot/Ada half remains production-stopped behind the unsigned declaration, accepted seed block
  and Local runner pins. No production launch, lease, proposer, model call, protected read or
  signed file changed.
- **TASL-2 is still unreachable at 12:07–12:08Z (no new evidence of recovery or reboot).** From
  the Mac, `ssh dowling@100.120.160.70` and alias `tasl2` (BatchMode, ConnectTimeout=8) both timed
  out (`ssh_rc=255`); ping to `100.120.160.70` lost 2/2 packets (`ping_rc=2` / 100% loss);
  `tailscale ping` timed out (`no reply`, `ts_ping_rc=1`); `tailscale status` still lists the peer
  as `active; relay "lax", tx 2184 rx 0`. From TASL-7 at `12:08:26Z`, ping failed (`tasl7_ping_rc=1`)
  and TCP/22 timed out (`tasl7_tcp22_rc=124`). Uptime/reboot time cannot be measured while the host
  is unreachable; the ambiguous timeout proves nothing new. Last verified pre-outage state was
  idle (no driver/sidecar/worker process; `gpu0.lock` free; scopes and evidence roots present at
  launch-08 close-out). TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable and has not rebooted; GPU is NOT empty.** At `2026-12-15T12:07:45Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, proc uptime
  `703405.98 s`, `boot_id = afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `6.8.0-149-generic`,
  load `0.00 / 0.00 / 0.00`. RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %`
  utilization, driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign;
  count/memory only, not touched or named). Our matching processes: `0`; no tmux server; `0` own
  `d3c*` user scopes. Under the signed admission rule (`max_foreign_processes = 0`), TASL-7 is
  not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived; Writer's watchdog-job flag
  is reconciled.** Present under `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`
  (`gpu0.lock` mtime `2026-12-14T17:57:57Z`, all four `cpus-*.lock` files, `gpu0.lock=LOCK_FREE`),
  `r1_tracks/d3c_smoke_20261213a` (paper checkout `8d7b1a3e` clean, harness checkout `100dd560`
  clean), `r1_tracks/d3c_proposer_20261215a`, and `r1_tracks/d3c_watchdog_fix_suites_20261215b`/`c`.
  Proposer evidence hashes still match launch-08: `proposer-attestation.json` `4c36d3f5…`,
  `proposer-identity.json` `3ef1bbfd…`, `adapter-argv.json` `011056d9…`, `gpu-lease.json`
  `3367a433…`, `release-record.json` `1d225e48…`; `release-token.txt` present mode `0600`, 65 bytes
  (content never read/printed). **Watchdog jobs:** job `d3c-watchdog-fix-suites-20261215c` has
  `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE 2026-12-15T07:29:25Z`), root `SHA256SUMS` `c9d6a56d…`, and
  `suite/paper-compare.json` `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865`
  matching the accepted receipt; job `d3c-watchdog-fix-suites-20261215b` is the preserved failed
  attempt at old tip `65e4f7b38` (no `DONE`/`paper-compare`; `run.log` ends in `STOP: new
  FAILED/ERROR ids at the task commit` after focused `6 passed`; evidence is archived in
  `reports/20261215-10-r3-compute-items/evidence/job-b-failed/`). No duplicate submission.
- **deepthought / ETP pool idle; journal has no active own job; no new submission or ID.**
  At `2026-12-15T12:08:40Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs for all
  users; `condor_status -total` 375 slots (`9 Owner / 334 Claimed / 31 Unclaimed / 1 Drain`);
  four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`); `compute_app_count=0`; only the long-known
  fake-llama fixture PID `3951598` (since 23 Nov, not Paper B) was present and left untouched;
  `/work` 643 GiB and `/ceph` 331 TiB available. Journal: 480 intents total (`463 submitted /
  11 present / 6 absent`), 24 since `2026-12-14T20:00:00Z` (13 on 15 Dec), all terminal — 16
  carry a terminal overlay and 8 are terminal via the named Compute reports (FS-1 DONE, launch-08
  prep a/c DONE, prep b STOP preserved, G8-1/Gate A DONE, monitor-retry d terminal, launch-07 prep
  b STOP preserved); active own jobs: none. No new intent, job name or remote ID was created this
  round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md` and `docs/r1/PLAN.md` §10 at `origin/main` (latest §10 row
`R1-D3C-PRODUCTION-AUTHOR-RULINGS`, 15 Dec (d)); coordinator `STATE.md` through the 13:07
heartbeat, `AUTHOR.md` tail, task card `tasks/compute/20261213-10-d3c-launch.md`, inherited
takeover card `tasks/compute/20261126-00-takeover.md` (historical kit-c1 order superseded by the
live Compute queue; kit c1 is long closed), and the latest Local/Writer reports. No new Compute
card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-k/evidence/` (manifest `SHA256SUMS`
seal `a7211e2d1c6a843d77eac47d2445c3ae3c5d2c53178eae6463f181f2c33b5767`;
`shasum -a 256 -c SHA256SUMS` passes 8/8):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `75bae089794744e3f60b8e0c44d701fa47a35c47a22913f16cf56c94b58d6161` | Mac SSH IP/alias timeout, ping 100% loss, tailscale ping timeout, tailscale status peer line (12:07–12:08Z) |
| `tasl2-from-tasl7.txt` | `8cdd8bf55e7519e984d0614fc0a101367b601b9d477b39bbdee5368300dfe34a` | From TASL-7: ping rc=1, TCP/22 timeout `rc=124` (12:08:26Z) |
| `tasl7-state.txt` | `dc7fc3da074b8dbf3a91f0166b580f90c446805a0fb5225178ddb29a4e0f5d3d` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes, tmux none, locks (`LOCK_FREE`), surviving paths, clean checkouts, watchdog roots, disk 347 GiB |
| `tasl7-proposer-state.txt` | `38412c5b96072f7f0d8e06653a58a96df8fe8ee3d62ddb7a600c4cbec4c98356` | TASL-7 proposer evidence hashes (match launch-08), token mode/size only, watchdog job b/c markers and `paper-compare.json` hash |
| `deepthought-state.txt` | `37774895ca25bb21d7b4c2c39fc87260262694107687414b0d0d57acd7281e69` | `condor_q` 0 dwong/all, `condor_status -total` 375 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work`/`/ceph` free (12:08:40Z) |
| `journal-summary.json` | `900fa02760ae5e4e91caa8173a1c0bf126ff9f0a3bfadd68b4f086102b88b4cd` | Round/time, 480 intents, 24 recent, status counts, 8 without terminal-field reconciliations, active own jobs none |
| `queue-state.txt` | `0233cdfbc02ea691aecd474bb92b5e0d4e724594a529a803cb277ff6dd9cd5d0` | Ref SHAs, planning-vs-main identity (six files identical), holder, newest cards, recent coordinator log/commits, recent reports, handoff scan (12:08:48Z) |
| `assigned-worktree-state.txt` | `1d3efa1813f24b7524a1abaffdb629ff68e6435c0f42659348f2d399d0227721` | Assigned worktree branch/HEAD, 985 status lines = 318 `AD` + 2 `MM` + 665 untracked (`preserved`) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Required hashes:** report evidence seal
  `a7211e2d1c6a843d77eac47d2445c3ae3c5d2c53178eae6463f181f2c33b5767`; watchdog-job reconciliation
  hashes `paper-compare.json` `261b254c…` and root `SHA256SUMS` `c9d6a56d…`; prior accepted
  deliverables remain untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog
  commit `8f137627…`, sha256 `9f76088f…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought and HTCondor pool idle (0 `dwong`
  jobs, 0 all-user jobs; TITAN X cards idle). TASL-7 is **not** empty/admissible (2 foreign apps,
  11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed
  (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local `local/20261215-02` final tip
  `ee61745c3` is delivered (R5 accepted with minors; coordinator notes driver tip `7b1a069e`
  while Local works fail-open edges); Writer `writer/20261215-01` delivered R5 verification
  (`ed04dc25`); Coordinator to record R4/driver, issue fresh Tier-E → signature → separate launch
  note.
- **Blocked:** TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test
  lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission there. Production D.3c
  still needs coordinator Tier-E/integration, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note. `compute/20261213-13` Ada
  half remains blocked on unsigned budget-pilot declaration pins / accepted seed block / Local
  runner integration. `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`,
  `-20`, `-90` have reports.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request; re-check TASL-2 reachability and TASL-7 foreign GPU occupancy before any host work (do
  not touch the foreign process); when TASL-2 returns, verify its uptime/scopes/checkouts/locks/
  evidence roots read-only; keep the standing pool watch; do not start production without the
  signed pre-declaration and separate launch note; support Local TASL-2 test runs only on request.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree and its staged state
untouched; used a separate clean report worktree.
