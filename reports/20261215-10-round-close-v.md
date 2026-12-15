# Compute round close — no runnable Compute card; TASL-2 unreachable at 18:31Z; TASL-7 foreign GPU occupancy unchanged; deepthought idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`52ae135d200ec12d86c25168afe3ae24fe4f5964`; latest card section "15 Dec ~10:45 — author says 'tasl7好了':
re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU state and whether our
scopes, checkouts, locks and evidence roots survived (read-only). Do not start anything.", already answered by
`reports/20261215-10-round-close-r.md`, `-s.md`, `-t.md` and `-u.md`; this round repeats the read-only check and
queue look). **Round.** journal `PAPERB_COMPUTE_STATE/round.json`
(`0b2f41c18e314cf38d1af09d3f05371a`, `2026-12-15T18:29:02+00:00`, `480` intents, no active own job); report
worktree `$PAPERB_COMPUTE_STATE/wt-report-round-close-v-20261215T183057Z` on branch
`compute-report-20261215-10-round-close-v` from `origin/coord/compute` `5b27102d0`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `52ae135d2` / `origin/main` `25c9355c9`; next action: re-check TASL-2 and TASL-7
read-only, verify deepthought/ETP pool idle, reconcile the journal and active jobs, and report; start
nothing. **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`52ae135d200ec12d86c25168afe3ae24fe4f5964` ("coord: 19:07 heartbeat"); `origin/coord/compute`
`5b27102d022d61657e287c4c057bc1d6b8aff572`; `origin/coord/local`
`179af798f0743b918989c83f43e456978040c284`; `origin/coord/writer`
`03180ddc51d1e34653484de6a3094f335bf1cb4a`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical between that revision and `origin/main`; `canon/README.md` differs because `main` has later
13 Dec authority/runtime updates, and the published `origin/main` README was read and governs). The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, pre-existing 318 `AD` + 2 `MM` staged entries
and 666 untracked entries) was inspected read-only and its existing work preserved untouched; this round
created only the read-only extraction directory `.rd-compute-20261215T182940Z/` and pointer file
`.rd-compute-current-read-dir` inside it (untracked; no tracked or staged change). The inherited takeover
card `tasks/compute/20261126-00-takeover.md` is historical: kit c1 and G.1b are long closed, and the live
Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and fetch (`2026-12-15T18:31Z`),
  `origin/coord/coordinator` is `52ae135d2`; `STATE.md` records the 15 Dec 19:07 heartbeat (Local still in
  its narrow-REVISE round; Writer handed two C6 freeze timings; TASL-2 down) after the 17:25 integrated
  Tier-E narrow REVISE for Local (driver F1–F4 / recovery / heartbeat / two-host binding) and Writer R7.
  Peer tips after that heartbeat are Local `179af798f` (19:11, `reports/20261215-local-round-close-4d9c7a8a1.md`:
  R7 delivered at `4d9c7a8a1`, R16 ACCEPTED WITH MINORS, no runnable Local card) and Writer `03180ddc5`
  (19:16, `reports/20261215-01-r7-receipts.md`: R7 receipts and worker dispatch reproduction); neither
  creates a Compute item. There are 0 `tasks/compute` cards dated 20261214 or 20261215 and no active
  `for: compute` handoff in any 20261215 report on `coord/coordinator`, `coord/local` or `coord/writer`; the
  newest active Compute card remains `compute/20261213-10` (latest section 15 Dec ~10:45). No production
  launch, lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 18:31–18:32Z.** From the Mac, `ssh tasl2` and
  `ssh dowling@100.120.160.70` both timed out (`rc=255`); ping lost 2/2 packets (100% loss);
  `tailscale ping` timed out; `tailscale status` reports the peer offline (`last seen 19h ago`, tx 2964
  rx 0). From TASL-7 at 18:31:38Z, ping lost 2/2 packets, TCP/22 timed out (`rc=124`), and `tailscale ping`
  returned no reply. Uptime/reboot time cannot be measured while unreachable; last verified pre-outage
  state was idle (launch-08 close-out); TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At
  `2026-12-15T18:32:04Z`: hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  `proc_uptime=726464.64`, `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `6.8.0-149-generic`,
  load `0.00 0.00 0.00`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %` utilization,
  driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign; count/memory only, not touched
  or named). Our matching processes: `0`; no default or `d3c-l08` tmux server; `0` own `d3c*` user scopes.
  All four `cpus-*.lock` files and `gpu0.lock` are present and have `0` `lsof` holders. Under the signed
  admission rule (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch now.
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
  At `2026-12-15T18:32:16Z`: `condor_q -submitter dwong` 0 jobs; `condor_q` 0 for dwong and 0 for all
  users; `condor_status -total` default/ETP collector 914 slots (`1 Owner / 850 Claimed / 58 Unclaimed /
  5 Drain`), TOpAS (`-pool c03-001-140.gridka.de`) 129 slots (`3 Owner / 109 Claimed / 14 Unclaimed /
  3 Preempting`); four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`); `compute_app_count=0`; only the
  long-known fake-llama fixture PID `3951598` (dwong, since 23 Nov, not Paper B) present and left
  untouched, no other own paper process; `/work` 636 GiB and `/ceph` 331 TiB available. Journal: 480
  intents total (`463 submitted / 11 present / 6 absent`), 13 since `2026-12-15T00:00:00Z`, last intent
  at `2026-12-15T07:05:12Z`, all terminal via terminal fields or the named Compute reports closing
  launch-08/prep/FS-1/gate keys; active own jobs: none. No intent, job name or remote ID was created this
  round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the 19:07 heartbeat
(`52ae135d2`); task card `tasks/compute/20261213-10-d3c-launch.md`; inherited takeover card
`tasks/compute/20261126-00-takeover.md`; Local report
`reports/20261215-local-round-close-4d9c7a8a1.md`; Writer report `reports/20261215-01-r7-receipts.md`;
and `reports/20261215-d3c-production-r3-review.md` (Compute items already delivered; further TASL-7
watchdog attestation and host checks remain blocked as below). No new Compute card or runnable handoff
exists.

Sealed round evidence in `reports/20261215-10-round-close-v/evidence/` (manifest `SHA256SUMS` seal
`1e7d02d14da798d3f9d2951de31bfc4f17ba143d780d59dec8c84ed1f03e5928`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `104f3d8ae9121a5d8c460126360e47b8f233108ef96148b207c9f75f6af40df2` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping timeout, offline peer status; TASL-7 ping/TCP22/tailscale failures (18:31–18:32Z) |
| `tasl7-state.txt` | `ce4edaee1bc2643a1d797c81a7f2ae04e9bdb6f63b461b7ed732f98897c1ec3b` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes/tmux, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE, disk 347 GiB (18:32Z) |
| `deepthought-state.txt` | `7481ec36e6ea306d806a6643b8ecc5030b6b9b3529d9014f233b8b05d552820e` | `condor_q` 0 dwong / 0 all users, `condor_status -total` default/ETP 914 slots and TOpAS `-pool` 129 slots, TITAN X `0 MiB` idle, zero compute apps, known fixture PID 3951598, `/work` 636 GiB / `/ceph` 331 TiB free, no other own paper process (18:32Z) |
| `journal-summary.json` | `da92b7146515de4e90af99b8a86e584e3d86b09ad1211941a71b8a22013a4976` | Round/time, 480 intents, status counts, 13 on 15 Dec, last intent 07:05:12Z, terminal reconciliation, active own jobs none, no new IDs |
| `queue-state.txt` | `1294ffd5015cfe98d66982c6843382bc0a01d4e62a7aa379999575d9268483c3` | Ref SHAs, planning-vs-main identity/ancestry, holder, recent coordinator commits and 17:07–19:07 state lines, compute cards, handoff scan, peer tips, assigned worktree state (18:31Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `1e7d02d14da798d3f9d2951de31bfc4f17ba143d780d59dec8c84ed1f03e5928`; TASL-7 notional unchanged watchdog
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
- **Running elsewhere (ours/peers):** none of ours. Local delivered R7 at `4d9c7a8a1` (report
  `179af798f`; R16 ACCEPTED WITH MINORS; no runnable Local card; coordinator 19:07 heartbeat still
  described a Local narrow-REVISE round); Writer delivered R7 receipts and worker dispatch reproduction
  (`03180ddc5`, report `reports/20261215-01-r7-receipts.md`; R7 and the exact implementation still need
  fresh joint Tier E acceptance); Coordinator 19:07 heartbeat has no new Compute item. TASL-2 outage
  blocks D.3c production host work and Local's remote TASL-2 test lanes; TASL-7 foreign GPU occupancy
  also blocks empty-card admission and the proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's R7 driver fixes + full matched suite + independent
  review, integrated Tier-E acceptance of R7 + driver/watchdog/wrapper, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note (no production launch without
  them). Gate A host checks and the Compute-written hash-bound TASL-7 proposer/watchdog attestation
  required by the integrated re-review (R3 review F4) are blocked by TASL-2 unreachability and TASL-7
  foreign occupancy. `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot declaration
  pins / accepted seed block / Local runner integration. Reports already exist for `compute/20261213-11`,
  `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute` request
  (watch for Local's R7 driver tip and its matched-suite/review result, the integrated Tier-E decision on
  R7, and any production launch-note request or TASL-7 attestation instruction); re-check TASL-2
  reachability and TASL-7 foreign GPU occupancy before any host work (do not touch the foreign process);
  when TASL-2 returns, verify its uptime/scopes/checkouts/locks/evidence roots read-only; keep the
  standing pool watch; support Local TASL-2 test runs only on request (none requested this round).

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent, job
name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not attempt to
work around the TASL-2 timeout; preserved the assigned worktree's existing 318 `AD` + 2 `MM` staged
entries and 666 untracked entries untouched (only its read-only extraction scratch was added); used a
separate clean report worktree; read no credential/token content.
