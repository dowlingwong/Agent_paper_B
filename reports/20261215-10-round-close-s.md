# Compute round close — no runnable Compute card; TASL-2 unreachable at 16:50Z; TASL-7 foreign GPU occupancy unchanged; deepthought idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`132db8f486bc4376cff51b4187063484da5de6da`; latest card section "15 Dec ~10:45 — author says 'tasl7好了':
re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU state and whether our
scopes, checkouts, locks and evidence roots survived (read-only). Do not start anything.", already answered by
`reports/20261215-10-round-close-r.md`; this round repeats the read-only check and queue look). **Round.**
journal `PAPERB_COMPUTE_STATE/round.json` (`84403bfdcc634fa89cab17a302e4acc4`, `2026-12-15T16:47:45+00:00`,
`480` intents, no active own job); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-s-20261215T1650Z` on branch
`compute-report-20261215-10-round-close-s` from `origin/coord/compute` `cff2bbe35`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `132db8f48` / `origin/main` `25c9355c9`; next action: re-check TASL-2 and TASL-7
read-only, verify deepthought/ETP pool idle, reconcile the journal and active jobs, and report; start
nothing. **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`132db8f486bc4376cff51b4187063484da5de6da` ("coord: 17:37 heartbeat"); `origin/coord/compute`
`cff2bbe354d5445063d7c6ae0d6a0c2fe8ff0852`; `origin/coord/local`
`e46c85c9e1b06a096d95d4dd534141bd2b8ed79c`; `origin/coord/writer`
`620a17187f91c211c4d9138c8b0c5bf5da81bfd9`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical between that revision and `origin/main`; `canon/README.md` differs because `main` has later
13 Dec authority/runtime updates, and the published `origin/main` README was read and governs). The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, 318 `AD` + 2 `MM` staged entries and 666
untracked entries) was inspected read-only and preserved untouched. The inherited takeover card
`tasks/compute/20261126-00-takeover.md` is historical: kit c1 and G.1b are long closed, and the live
Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and fetch (`2026-12-15T16:48Z`),
  `origin/coord/coordinator` is `132db8f48`; `STATE.md` now records the 15 Dec 17:37 heartbeat
  (Local implementing the narrow-REVISE items; Writer prepared R7; TASL-2 still down; TASL-7 foreign
  occupancy), the 17:25 integrated Tier-E REVISE for Local (driver F1–F4 / recovery / heartbeat /
  two-host binding) and Writer R7, and no new Compute item. There are 0 `tasks/compute` cards dated
  20261214 or 20261215 and no runnable `for: compute` handoff in any 20261215 report; the newest active
  Compute card remains `compute/20261213-10` (latest section 15 Dec ~10:45). No production launch,
  lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 16:49–16:50Z.** From the Mac, `ssh tasl2` and
  `ssh dowling@100.120.160.70` both timed out (`rc=255`); ping lost 2/2 packets; `tailscale ping` got no
  reply; `tailscale status` now reports the peer offline (`last seen 18h ago`, tx 2652 rx 0). From
  TASL-7 at 16:50:21Z, ping lost 2/2 packets, TCP/22 timed out (`rc=124`), and `tailscale ping` got no
  reply. Uptime/reboot time cannot be measured while unreachable; last verified pre-outage state was
  idle (launch-08 close-out); TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At
  `2026-12-15T16:49:29Z`: hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  `proc_uptime=720313.34`, `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel
  `6.8.0-149-generic`, load `0.00 0.02 0.00`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB`
  used, `0 %` utilization, driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign;
  count/memory only, not touched or named). Our matching processes: `0`; no default or `d3c-l08` tmux
  server; `0` own `d3c*` user scopes. All four `cpus-*.lock` files and `gpu0.lock` are present and have
  `0` `lsof` holders. Under the signed admission rule (`max_foreign_processes = 0`), TASL-7 is not
  admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes, evidence roots and watchdog record survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`, `r1_tracks/d3c_smoke_20261213a` (paper
  checkout `8d7b1a3e` clean, harness checkout `100dd560` clean), `r1_tracks/d3c_proposer_20261215a`,
  and `r1_tracks/d3c_watchdog_fix_suites_20261215b`/`c`. Proposer evidence hashes still match:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`,
  `adapter-argv.json` `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json` `1d225e48…`;
  `release-token.txt` present mode `600`, 65 bytes (content never read or printed). Watchdog job
  `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE 2026-12-15T07:29:25Z`)
  and its hashes still match (`SHA256SUMS` `c9d6a56d…`, `suite/paper-compare.json` `261b254c…`,
  `focused/compare.json` `9dd4d388…`); disk `/` 347 GiB available. No duplicate submission.
- **deepthought / ETP pool: 0 own jobs, idle cards; journal has no active own job; no new submission or ID.**
  At `2026-12-15T16:49:24Z`: `condor_q -submitter dwong` 0 jobs; `condor_q` 0 for dwong and 64 for all
  users (53 idle, 11 running; other users, untouched); `condor_status -total` default/ETP collector 712
  slots (`9 Owner / 650 Claimed / 50 Unclaimed / 3 Drain`), TOpAS collector 148 slots (`3 Owner / 123
  Claimed / 14 Unclaimed / 8 Drain`); four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`);
  `compute_app_count=0`; only the long-known fake-llama fixture PID `3951598` (dwong, since 23 Nov, not
  Paper B) present and left untouched, no other own paper process; `/work` 637 GiB and `/ceph` 331 TiB
  available. Journal: 480 intents total (`463 submitted / 11 present / 6 absent`), 13 since
  `2026-12-15T00:00:00Z`, none new since `2026-12-15T07:05:12Z`; all terminal via terminal records or
  named Compute reports (the six 15 Dec intents without a `terminal` field are launch-08 close-out /
  prep / FS-1 / gate keys closed by reports); active own jobs: none. No intent, job name or remote ID
  was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the 17:37 heartbeat and
the 17:25 integrated Tier-E REVISE entry (`132db8f48`); task card
`tasks/compute/20261213-10-d3c-launch.md`; inherited takeover card
`tasks/compute/20261126-00-takeover.md`; and latest Local/Writer reports. No new Compute card or
runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-s/evidence/` (manifest `SHA256SUMS` seal
`f5432f7a0ba35c0e3ae69635c81800667b48caa2a6223eaf69db70cec87683e5`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `b618596081b630de91f4757fd0d3831600bb98ea49814f17ed3706bf6eebf59d` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping timeout, offline peer status; TASL-7 ping/TCP22/tailscale failures (16:49–16:50Z) |
| `tasl7-state.txt` | `9401bc714b393479351fa8798b1927ea6258f394920fed85b84199dcc78ba9df` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes/tmux, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE, disk 347 GiB (16:49Z) |
| `deepthought-state.txt` | `49bfb00a7a9d293392149e5854fa65b95a5f04e1693f945ed865cd2b99942173` | `condor_q` 0 dwong / 64 all users, `condor_status -total` default/ETP 712 slots and TOpAS 148 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work` 637 GiB / `/ceph` 331 TiB free, no other own paper process (16:49Z) |
| `journal-summary.json` | `a5b8773f3b541b76b2d3f9d126be9b0ccc1c2a7df523c00e5a279b90d6407acb` | Round/time, 480 intents, status counts, 13 on 15 Dec, terminal reconciliation, active own jobs none, no new IDs since 07:05:12Z |
| `queue-state.txt` | `e0cbdf60149ea2c1526de7f8fe96452236836ea7591637ef598f15d8b52c34b4` | Ref SHAs, planning-vs-main identity/ancestry, holder, recent coordinator commits and 17:07/17:25/17:37 state lines, compute cards, handoff scan, peer tips, assigned worktree state (16:50Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `f5432f7a0ba35c0e3ae69635c81800667b48caa2a6223eaf69db70cec87683e5`; TASL-7 notional unchanged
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
  binding; tip `e46c85c9e`); Writer is updating R6 → R7 / dependency checks (`writer-20261215-01`, tip
  `620a17187`). TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test lanes;
  TASL-7 foreign GPU occupancy also blocks empty-card admission and the proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's R7 driver fixes + full matched suite + independent
  review, integrated Tier-E acceptance of R7 + driver/watchdog/wrapper, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note (no production launch without
  them). Gate A host checks and the Compute-written hash-bound TASL-7 proposer/watchdog attestation
  required by the integrated re-review are blocked by TASL-2 unreachability and TASL-7 foreign
  occupancy. `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot declaration pins /
  accepted seed block / Local runner integration. Reports already exist for `compute/20261213-11`,
  `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute` request
  (watch for Local's R7 driver tip and its matched-suite/review result, the integrated Tier-E decision,
  and any production launch-note request or TASL-7 attestation instruction); re-check TASL-2
  reachability and TASL-7 foreign GPU occupancy before any host work (do not touch the foreign
  process); when TASL-2 returns, verify its uptime/scopes/checkouts/locks/evidence roots read-only;
  keep the standing pool watch; support Local TASL-2 test runs only on request (none requested this
  round).

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent, job
name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not attempt to
work around the TASL-2 timeout; preserved the assigned worktree's 318 `AD` + 2 `MM` staged entries and
untracked entries untouched; used a separate clean report worktree; read no credential/token content.
