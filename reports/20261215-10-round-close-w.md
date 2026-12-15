# Compute round close — no runnable Compute card; TASL-2 unreachable at 19:04Z; TASL-7 foreign GPU occupancy unchanged; deepthought idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`9d6cdce7eb6517c18a0bf9ea27768b8799112bb6`; latest card section "15 Dec ~10:45 — author says 'tasl7好了':
re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU state and whether our
scopes, checkouts, locks and evidence roots survived (read-only). Do not start anything.", already answered by
`reports/20261215-10-round-close-r.md`, `-s.md`, `-t.md`, `-u.md` and `-v.md`; this round repeats the read-only
check and queue look). **Round.** journal `PAPERB_COMPUTE_STATE/round.json`
(`a462b01bfce745a498a3f683e142c59f`, `2026-12-15T19:03:10+00:00`, `480` intents, no active own job); report
worktree `$PAPERB_COMPUTE_STATE/wt-report-round-close-w-20261215T190424Z` on branch
`compute-report-20261215-10-round-close-w` from `origin/coord/compute` `00eb47095`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `9d6cdce7e` / `origin/main` `25c9355c9`; next action: re-check the queue and peer
reports, then re-check TASL-2 and TASL-7 read-only, verify deepthought/ETP pool idle, reconcile the journal and
active jobs, and report; start nothing. **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`9d6cdce7eb6517c18a0bf9ea27768b8799112bb6` ("coord: 19:37 — freeze must gate worker dispatch too");
`origin/coord/compute` `00eb47095ff3994da715fb77160e3de174299b47`; `origin/coord/local`
`179af798f0743b918989c83f43e456978040c284`; `origin/coord/writer`
`c6895c339c9f76d48674aeafac1a3e0bd1e01e88`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical between that revision and `origin/main`; `canon/README.md` differs because `main` has later
13 Dec authority/runtime updates, and the published `origin/main` README was read and governs). The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, pre-existing 318 `AD` + 2 `MM` staged entries
and 668 untracked entries) was inspected read-only and its existing work preserved untouched; this round
created only its own read-only extraction directory `.rd-a462-boot/` inside it (untracked; no tracked or
staged change). The inherited takeover card `tasks/compute/20261126-00-takeover.md` is historical: kit c1 and
G.1b are long closed, and the live Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and fetch (`2026-12-15T19:04Z`),
  `origin/coord/coordinator` is `9d6cdce7e`; `STATE.md` records the 19:37 inspection (Local delivered the
  narrow REVISE at `4d9c7a8a`; Writer bound R7 at `05435b98` and reproduced worker dispatch during a freeze;
  Local asked to add a single dispatch choke point; TASL-2 still down). The newer coordinator commit only
  adds that Local card fix and state line; there are 0 `tasks/compute` cards dated 20261214 or 20261215 and no
  active `for: compute` handoff in any 20261215 report on `coord/coordinator`, `coord/local` or `coord/writer`.
  The newest active Compute card remains `compute/20261213-10` (latest section 15 Dec ~10:45). Writer
  `c6895c339` (19:50, `reports/20261215-01-r7-receipts.md`) is addressed `for: coordinator` / `for: local`
  and records that Compute owns readmission, refreshed runtime and attestation after Local's fix, fresh joint
  Tier E acceptance, coordinator signature and a separate launch note; no card or launch authority exists yet.
  A peer Local branch `local-20261215-02-d3c-production-driver` at `a280d6dc2` (19:52, freeze gates worker,
  audit and manager launches at one choke point; R16 minors) and review branch
  `review-20261215-02-d3c-production-driver-r17` at `42fa85e92` (19:59, ACCEPTED WITH MINORS) were visible on
  origin but are not yet on `coord/local` or `coord/coordinator`. No production launch, lease, proposer,
  model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 19:04–19:05Z.** From the Mac, `ssh tasl2` and
  `ssh dowling@100.120.160.70` both timed out (`rc=255`); ping lost 2/2 packets (100% loss);
  `tailscale ping` timed out; `tailscale status` reports the peer offline (`last seen 20h ago`, tx 1092 rx 0).
  Uptime/reboot time cannot be measured while unreachable; last verified pre-outage state was idle
  (launch-08 close-out); TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At
  `2026-12-15T19:05:09Z`: hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  `proc_uptime=728449.96`, `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647` (unchanged), kernel
  `6.8.0-149-generic`, load `0.00 0.00 0.00`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used,
  `0 %` utilization, driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign; count/memory
  only, not touched or named). Our matching processes: `0`; no default or `d3c-l08` tmux server; `0` own
  `d3c*` user scopes. All four `cpus-*.lock` files and `gpu0.lock` are present and have `0` `lsof` holders.
  Under the signed admission rule (`max_foreign_processes = 0`), TASL-7 is not admissible for a
  worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes, evidence roots and watchdog record survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`, `r1_tracks/d3c_smoke_20261213a` (paper checkout
  `8d7b1a3e` clean, harness checkout `100dd560` clean), `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215c`. Proposer evidence hashes still match:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`, `adapter-argv.json`
  `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json` `1d225e48…`;
  `release-token.txt` present mode `600`, 65 bytes (content never read or printed). Watchdog job
  `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE 2026-12-15T07:29:25Z`) and
  its hashes still match (`SHA256SUMS` `c9d6a56d…`, `suite/paper-compare.json` `261b254c…`,
  `focused/compare.json` `9dd4d388…`); disk `/` 347 GiB available. No duplicate submission.
- **deepthought / ETP pool: 0 own jobs, idle cards; journal has no active own job; no new submission or ID.**
  At `2026-12-15T19:05:12Z`: `condor_q -submitter dwong` 0 jobs; `condor_q` 0 for dwong and 0 for all
  users; `condor_status -total` default/ETP collector 900 slots (`1 Owner / 836 Claimed / 58 Unclaimed /
  5 Drain`), TOpAS (`-pool c03-001-140.gridka.de`) 145 slots (`3 Owner / 123 Claimed / 14 Unclaimed /
  5 Preempting`); four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`); `compute_app_count=0`; the long-known
  fake-llama fixture PID `3951598` (dwong, since 23 Nov, not Paper B) is present and left untouched; two
  pre-existing `codex` processes under dwong (one 49 days, one ~21 min) were observed and left untouched, no
  compute/Paper B job; `/work` 635 GiB and `/ceph` 331 TiB available. Journal: 480 intents total
  (`463 submitted / 11 present / 6 absent`), 13 since `2026-12-15T00:00:00Z`, last intent at
  `2026-12-15T07:05:12Z`, all terminal via terminal fields or the named Compute reports closing
  launch-08/prep/FS-1/gate keys; active own jobs: none. No intent, job name or remote ID was created this
  round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the 19:37 inspection
(`9d6cdce7e`); task card `tasks/compute/20261213-10-d3c-launch.md`; inherited takeover card
`tasks/compute/20261126-00-takeover.md`; Local report `reports/20261215-local-round-close-4d9c7a8a1.md`;
Writer reports `reports/20261215-01-r7-receipts.md` (19:50) and the 19:16 delivery; and
`reports/20261215-d3c-production-r3-review.md` (Compute items already delivered; further TASL-7 watchdog
attestation and host checks remain blocked as below). No new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-w/evidence/` (manifest `SHA256SUMS` seal
`904a334297657f287d5a64b1e5913c8df8004a2b85c03e28916f05075137b1c8`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `fe719db41eed3ccbab7749389d155970aed1c5ffe320d64e619633ae6e9a8c99` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping timeout, offline peer status (19:04Z) |
| `tasl7-state.txt` | `d67b70baf59fc0055aef40498f3f43b498191101946172b4a632cc182b358b59` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes/tmux, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE, disk 347 GiB (19:05Z) |
| `deepthought-state.txt` | `2abc82990ae6f3fe05ac4d8a9771f7e9cded4bec193da382d600db982861644e` | `condor_q` 0 dwong / 0 all users, `condor_status -total` default/ETP 900 slots and TOpAS `-pool` 145 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work` 635 GiB / `/ceph` 331 TiB free, no compute/Paper B job (19:05Z) |
| `journal-summary.json` | `d9ba0131f16322dcb4d95f6d755f70ff36184e77cb43bda4e8533ade635092da` | Round/time, 480 intents, status counts, 13 on 15 Dec, last intent 07:05:12Z, terminal reconciliation, active own jobs none, no new IDs |
| `queue-state.txt` | `494908781f33ad39ded5f667c752089c26ab96282b6918faec389ca51a9d3c86` | Ref SHAs, planning-vs-main identity/ancestry, holder, recent coordinator commits and 19:37 state lines, compute cards, handoff scan, peer tips, assigned worktree state (19:05Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `904a334297657f287d5a64b1e5913c8df8004a2b85c03e28916f05075137b1c8`; TASL-7 notional unchanged watchdog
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
  only.

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought has 0 HTCondor jobs for dwong and idle
  TITAN X cards; `/work`/`/ceph` available. TASL-7 is **not** empty/admissible (2 foreign apps,
  11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed (no job
  intended).
- **Running elsewhere (ours/peers):** none of ours. Local delivered the narrow REVISE at `4d9c7a8a1`
  (`179af798f`; R16 ACCEPTED WITH MINORS) and has a newer branch `a280d6dc2` (freeze gates worker, audit
  and manager launches at one choke point; R16 minors) with review `42fa85e92` ACCEPTED WITH MINORS
  (19:59), not yet reported on `coord/local`. Writer delivered R7 receipts and worker dispatch
  reproduction (`c6895c339`, 19:50, `reports/20261215-01-r7-receipts.md`, address `for: coordinator` /
  `for: local`; R7 and the exact implementation still need fresh joint Tier E acceptance). Coordinator
  19:37 inspection has no new Compute item; the integrated Tier-E decision on R7 + driver/watchdog/wrapper
  is pending. TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test lanes;
  TASL-7 foreign GPU occupancy also blocks empty-card admission and the proposer restart/Gate A.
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
entries (320 tracked entries) and 668 prior untracked entries untouched (only its own read-only extraction
directory `.rd-a462-boot/` was added); used a separate clean report worktree; read no credential/token
content.
