# Compute round close — no runnable Compute card; TASL-2 unreachable; TASL-7 foreign GPU occupancy unchanged; deepthought idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`5c3e2d91f` (latest card section 15 Dec ~10:45: author says "tasl7好了": re-check TASL-2 and TASL-7
read-only; report reachability, uptime/reboot time, GPU state and whether scopes, checkouts, locks and
evidence roots survived; do not start anything; already answered by `reports/20261215-10-round-close-r.md`,
`-s.md`, `-t.md`, `-u.md`, `-v.md` and `-w.md`; this round repeats the read-only standing check and queue look).
**Round.** journal `PAPERB_COMPUTE_STATE/round.json` (`e77df36731b645129382a3e2936036ee`,
`2026-12-15T19:36:05+00:00`, `480` intents, no active own job); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-x-20261215T1940Z` on branch
`compute-report-20261215-10-round-close-x` from `origin/coord/compute` `d656838369`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`; base
`origin/coord/coordinator` `891c9628e` / `origin/main` `25c9355c9` / `origin/coord/compute` `d65683836`;
next action: re-check the queue and peer reports, then re-check TASL-2 and TASL-7 read-only, verify
deepthought/ETP pool idle, reconcile the journal and active jobs, and report; start nothing.

**Base SHAs at round start (and latest fetch).** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`891c9628e635d13ffb00c6efc3ec016c43dd024d` ("coord: 20:37 heartbeat", fetched during the round; the only
new coordinator commit after round start `5c1d09a71` is that heartbeat); `origin/coord/compute`
`d65683836949772cbe7ca9f27d6d9ff6bf46b709`; `origin/coord/local`
`179af798f0743b918989c83f43e456978040c284`; `origin/coord/writer`
`5c65966a5021ac1f8b2913614b31a28424ddc759`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical between that revision and `origin/main`; `canon/README.md` differs because `main` has later
13 Dec authority/runtime updates, and the published `origin/main` README was read and governs). The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, pre-existing 318 `AD` + 2 `MM` staged entries
and 669 untracked entries, i.e. the prior 668 plus the previous round's `.rd-a462-boot/`) was inspected
read-only and its existing work preserved untouched; this round wrote only under
`$PAPERB_COMPUTE_STATE` (read extraction and the separate report worktree). The inherited takeover card
`tasks/compute/20261126-00-takeover.md` is historical: kit c1 and G.1b are long closed, and the live
Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue unchanged through the 20:37 heartbeat.** At round start and after the
  19:38Z fetch, `origin/coord/coordinator` is `891c9628e`; `STATE.md` records the 19:37 inspection (Local
  delivered the narrow REVISE at `4d9c7a8a`; Writer bound R7 at `05435b98` and reproduced worker dispatch
  during a freeze; Local asked to add a single dispatch choke point; TASL-2 still down), the 20:07
  heartbeat (Local on the dispatch choke point; Writer added a manager-call freeze reproduction at
  `c6895c33`; TASL-2 down ≈14.5 h), and the 20:37 heartbeat (Local running suites; Writer checked R17
  dispatch + harness ancestry at `5c65966a`; "Compute probing hosts"). There are 0 `tasks/compute` cards
  dated 20261214 or 20261215 (184 total cards); the newest active Compute card remains
  `compute/20261213-10` (latest section 15 Dec ~10:45). Writer `5c65966a5`
  (`reports/20261215-01-r7-dispatch-check.md`) is addressed `for: coordinator` / `for: local` and records
  that Compute owns host readmission and attestation after Local's fix and fresh joint Tier E acceptance,
  coordinator signature and a separate launch note; no card or launch authority exists yet. Local
  `179af798f` reports R7 narrow REVISE delivered; newer branch
  `local-20261215-02-d3c-production-driver` at `a280d6dc2` (freeze gates worker, audit and manager
  launches at one choke point) and review branch `review-20261215-02-d3c-production-driver-r17` at
  `42fa85e92` (ACCEPTED WITH MINORS) are visible on origin but not on `coord/local` or `coord/coordinator`.
  A scan of today's peer reports for `for: compute` found only the 05:18–08:19 reports already answered in
  `reports/20261215-10-host-recheck.md`; no new handoff. No production launch, lease, proposer, model call,
  protected read or signed file changed.
- **TASL-2 is still unreachable at 19:38–19:39Z.** From the Mac, `ssh tasl2` and `ssh dowling@100.120.160.70`
  both timed out (`rc=255`); ping lost 2/2 packets (100% loss); `tailscale ping --c 1 --timeout 5s` timed
  out; `tailscale status` reports the peer offline (`last seen 20h ago`, tx 3432 rx 0). Uptime/reboot time
  cannot be measured while unreachable; last verified pre-outage state was idle (launch-08 close-out);
  TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At `2026-12-15T19:39:09Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, `proc_uptime=730503.55`,
  `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647` (unchanged), kernel `6.8.0-149-generic`, load
  `0.01 0.01 0.00`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %` utilization, driver
  `580.196.07`; **2 compute applications total 11,960 MiB** (foreign; count/memory only, not touched or
  named). Our matching processes: `0`; no default or `d3c-l08` tmux server; `0` own `d3c*` user scopes.
  All five `cpus-*.lock` and `gpu0.lock` files are present with `0` `lsof` holders. Under the signed
  admission rule (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes, evidence roots and watchdog record survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`, `r1_tracks/d3c_smoke_20261213a` (paper checkout
  `8d7b1a3e` clean, harness checkout `100dd560` clean), `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215c`. Proposer evidence hashes still match:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`, `adapter-argv.json`
  `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json` `1d225e48…`;
  `release-token.txt` present mode `600`, 65 bytes (content never read or printed). Watchdog job
  `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE 2026-12-15T07:29:25Z`,
  matched paper suite PASS) and its hashes still match (`SHA256SUMS` `c9d6a56d…`, `suite/paper-compare.json`
  `261b254c…`, `focused/compare.json` `9dd4d388…`); disk `/` 347 GiB available. No duplicate submission.
- **deepthought / ETP pool: 0 own jobs, idle cards; journal has no active own job; no new submission or ID.**
  At `2026-12-15T19:39:12Z`: `condor_q -submitter dwong` 0 jobs; `condor_q -all-users` 0 for all users;
  `condor_status -total` default/ETP collector 1,115 slots (`1 Owner / 1,046 Claimed / 64 Unclaimed /
  4 Drain`), TOpAS (`-pool c03-001-140.gridka.de`) 135 slots (`3 Owner / 115 Claimed / 14 Unclaimed /
  3 Drain`); four GTX TITAN X at `0 MiB` (`0 %, 0 %, 0 %, 2 %`); `compute_app_count=0`; the long-known
  fake-llama fixture PID `3951598` (dwong, since 23 Nov, comm `python3`, not Paper B) is present and left
  untouched; `/work` 635 GiB and `/ceph` 331 TiB available. Journal: 480 intents total
  (`463 submitted / 11 present / 6 absent`), 13 since `2026-12-15T00:00:00Z`, last intent at
  `2026-12-15T07:05:12Z`, all terminal via terminal fields or the named Compute reports closing
  launch-08/prep/FS-1/watchdog/preflight keys; active own jobs: none. No intent, job name or remote ID was
  created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the 20:37 heartbeat
(`891c9628e`); task card `tasks/compute/20261213-10-d3c-launch.md` (through 15 Dec ~10:45); inherited
takeover card `tasks/compute/20261126-00-takeover.md`; Writer report
`reports/20261215-01-r7-dispatch-check.md` (`5c65966a5`); and Local/coordinator peer reports scanned for
`for: compute` handoffs. No new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-x/evidence/` (manifest `SHA256SUMS` seal
`b82165cefa0e2d281e0efc4449c27f2865be7eaf759d10a122146b863bc0779b`; `shasum -a 256 -c SHA256SUMS` passes
5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `afd95fcd189ceb155707526fcb38c1f38106b94b38f45a9a42e6d48cec90d95c` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping timeout, offline peer status (19:38–19:39Z) |
| `tasl7-state.txt` | `b6ef7ede72078b277c2eba25b79d978cd7b5936a8176b2b8a2598a8e40bdf436` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes/tmux, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE, disk 347 GiB (19:39Z) |
| `deepthought-state.txt` | `89a5e089f289ee97c48aab4045e1b1f06b40fd893cdfafffb6644722b76f49e8` | `condor_q` 0 dwong / 0 all users, `condor_status -total` default/ETP 1,115 slots and TOpAS `-pool` 135 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work` 635 GiB / `/ceph` 331 TiB free, no compute/Paper B job (19:39Z) |
| `journal-summary.json` | `06902d9de06d74e90244148f4ce0a584a7c2d00c322d44eb5b7d69f2f889c2c3` | Round/time, 480 intents, status counts, 13 on 15 Dec, last intent 07:05:12Z, terminal reconciliation, active own jobs none, no new IDs |
| `queue-state.txt` | `cba2140503734a37d4926c868f88fdd2c135ff66efb74e4f517f648d7eb985ee` | Ref SHAs, planning-vs-main identity/ancestry, holder, recent coordinator commits and 19:37–20:37 state lines, compute cards, handoff scan, peer tips, assigned worktree state (19:39Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `b82165cefa0e2d281e0efc4449c27f2865be7eaf759d10a122146b863bc0779b`; TASL-7 notional unchanged watchdog
  hashes `SHA256SUMS`
  `c9d6a56d250eca5df8082dcaa46a53c9034ff1638ec5ffc22e4af1ef58b37c9a`,
  `suite/paper-compare.json` `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865`,
  `focused/compare.json` `9dd4d388486554214aec4d77a29f2b244f979b3fb97bb981f2e374018da9b38b`;
  unchanged proposer evidence hashes `4c36d3f55db6f9a43b23866fa8f96b126fff10350b8dfb32d268c46193be4719`,
  `3ef1bbfd2319f12dcd829f08fdead5b964b428aa7545d604ca6997d35d25922d`,
  `011056d93338688d6a52bbced4289178a7a510b7958e0349aab1302347d6fadb`,
  `3367a433f34573052221dac4b90ea7ae7af6044b3032df603938a4f17de69796`,
  `1d225e48191e1b526f2e34612185d57d68d2453990d9b46a9284b0ec36a37b6c`.
  Publication to `main` belongs to the coordinator; this report is on `coord/compute` and its own branch
  `compute-report-20261215-10-round-close-x` only.

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought has 0 HTCondor jobs for dwong and idle TITAN X
  cards; `/work`/`/ceph` available. TASL-7 is **not** empty/admissible (2 foreign apps, 11,960 MiB; no own
  job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local delivered the narrow REVISE at `4d9c7a8a1`
  (`179af798f`; R16 ACCEPTED WITH MINORS) and has newer branch `a280d6dc2` (freeze gates worker, audit
  and manager launches at one choke point) with review `42fa85e92` ACCEPTED WITH MINORS (19:59 CEST),
  not yet reported on `coord/local`. Writer delivered R7 receipts and worker-dispatch reproduction
  (`c6895c339`, 19:50 CEST) and R17 dispatch/harness ancestry checks (`5c65966a5`, 20:26 CEST,
  `reports/20261215-01-r7-dispatch-check.md`); shared with coordinator/local. Coordinator 20:37 heartbeat
  has no new Compute item; the integrated Tier-E decision on R7 + driver/watchdog/wrapper is pending.
  TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test lanes; TASL-7 foreign GPU
  occupancy also blocks empty-card admission and the proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's R7 driver fixes + the named-base matched suite +
  independent review, integrated Tier-E acceptance of R7 + driver/watchdog/wrapper, coordinator signature
  under `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note (no production launch without
  them). Gate A host checks and the Compute-written hash-bound TASL-7 proposer/watchdog attestation
  required by the integrated re-review (R3 review F4) are blocked by TASL-2 unreachability and TASL-7
  foreign occupancy. `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot declaration
  pins / accepted seed block / Local runner integration. Reports already exist for `compute/20261213-11`,
  `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute` request
  (watch for the integrated Tier-E decision on the Local `a280d6dc2` / R7 pair, any production launch-note
  request or TASL-7 attestation instruction); re-check TASL-2 reachability and TASL-7 foreign GPU
  occupancy before any host work (do not touch the foreign process); when TASL-2 returns, verify its
  uptime/scopes/checkouts/locks/evidence roots read-only; keep the standing pool watch; support Local
  TASL-2 test runs only on request (none requested this round).

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent, job
name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not attempt to
work around the TASL-2 timeout; preserved the assigned worktree's existing 318 `AD` + 2 `MM` staged
entries (320 tracked entries) and 669 prior untracked entries untouched (no file added or changed in the
assigned worktree this round); used a separate clean report worktree; read no credential/token content.
