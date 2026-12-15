# Compute round close — no runnable Compute card; TASL-2 unreachable at 17:23Z; TASL-7 foreign GPU occupancy unchanged; deepthought idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`14ffe22c79155c8bdd083b4f7efe4b26678f5613`; latest card section "15 Dec ~10:45 — author says 'tasl7好了':
re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU state and whether our
scopes, checkouts, locks and evidence roots survived (read-only). Do not start anything.", already answered by
`reports/20261215-10-round-close-r.md` and `-s.md`; this round repeats the read-only check and queue look).
**Round.** journal `PAPERB_COMPUTE_STATE/round.json`
(`38bee8dc1c9543efb70dd75857e960b0`, `2026-12-15T17:21:56+00:00`, `480` intents, no active own job); report
worktree `$PAPERB_COMPUTE_STATE/wt-report-round-close-t-20261215T1722Z` on branch
`compute-report-20261215-10-round-close-t` from `origin/coord/compute` `e4aedde18`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `14ffe22c7` / `origin/main` `25c9355c9`; next action: re-check TASL-2 and TASL-7
read-only, verify deepthought/ETP pool idle, reconcile the journal and active jobs, and report; start
nothing. **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`14ffe22c79155c8bdd083b4f7efe4b26678f5613` ("coord: 18:07 heartbeat"); `origin/coord/compute`
`e4aedde1856602e27da4b182776aa79c1ebd7a16`; `origin/coord/local`
`e46c85c9e1b06a096d95d4dd534141bd2b8ed79c`; `origin/coord/writer`
`9676367384436d33f526a7f86de3572c00cc2da1`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical between that revision and `origin/main`; `canon/README.md` differs because `main` has later
13 Dec authority/runtime updates, and the published `origin/main` README was read and governs). The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, 318 `AD` + 2 `MM` staged entries and 666
untracked entries) was inspected read-only and preserved untouched. The inherited takeover card
`tasks/compute/20261126-00-takeover.md` is historical: kit c1 and G.1b are long closed, and the live
Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and fetch (`2026-12-15T17:22Z`),
  `origin/coord/coordinator` is `14ffe22c7`; `STATE.md` now records the 15 Dec 18:07 heartbeat (Writer
  delivered R7 `96763673` with reproductions of C6 dispatch and freeze-marker failures for Local; Local
  still on the narrow REVISE; TASL-2 still down; TASL-7 foreign occupancy), the 17:25 integrated Tier-E
  REVISE for Local (driver F1–F4 / recovery / heartbeat / two-host binding) and Writer R7, and no new
  Compute item. There are 0 `tasks/compute` cards dated 20261214 or 20261215 and no active `for: compute`
  handoff in any 20261215 report (the matches in Local reports are prose stating no handoff arises /
  a prior rerun handoff is closed); the newest active Compute card remains `compute/20261213-10`
  (latest section 15 Dec ~10:45). No production launch, lease, proposer, model call, protected read or
  signed file changed.
- **TASL-2 is still unreachable at 17:23–17:24Z.** From the Mac, `ssh tasl2` and
  `ssh dowling@100.120.160.70` both timed out (`rc=255`); ping lost 2/2 packets; `tailscale ping` timed
  out; `tailscale status` reports the peer offline (`last seen 18h ago`, tx 936 rx 0). From TASL-7 at
  17:23:38Z, ping lost 2/2 packets, TCP/22 timed out (`rc=124`), and `tailscale ping` timed out.
  Uptime/reboot time cannot be measured while unreachable; last verified pre-outage state was idle
  (launch-08 close-out); TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At
  `2026-12-15T17:24:16Z`: hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  `proc_uptime=722399.21`, `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel
  `6.8.0-149-generic`, load `0.01 0.02 0.00`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB`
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
  At `2026-12-15T17:24:25Z`: `condor_q -submitter dwong` 0 jobs; `condor_q` 0 for dwong and 0 for all
  users; `condor_status -total` default/ETP collector 912 slots (`9 Owner / 848 Claimed / 50 Unclaimed /
  5 Drain`), TOpAS (`-pool c03-001-140.gridka.de`) 136 slots (`3 Owner / 117 Claimed / 14 Unclaimed /
  2 Preempting`); four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`); `compute_app_count=0`; only the
  long-known fake-llama fixture PID `3951598` (dwong, since 23 Nov, not Paper B) present and left
  untouched, no other own paper process; `/work` 637 GiB and `/ceph` 331 TiB available. Journal: 480
  intents total (`463 submitted / 11 present / 6 absent`), 13 since `2026-12-15T00:00:00Z`, none new since
  `2026-12-15T07:05:12Z`; all terminal via terminal records or named Compute reports (the six 15 Dec
  intents without a `terminal` field are launch-08 close-out / prep / FS-1 / gate keys closed by
  reports); active own jobs: none. No intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the 18:07 heartbeat and
the 17:25 integrated Tier-E REVISE entry (`14ffe22c7`); task card
`tasks/compute/20261213-10-d3c-launch.md`; inherited takeover card
`tasks/compute/20261126-00-takeover.md`; Writer R7 report `reports/20261215-01-r7-recovery.md`; and
latest Local/Writer reports. No new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-t/evidence/` (manifest `SHA256SUMS` seal
`aca5e2496bf6cb2ee0e36cfea0521b3f9117f3c9f9d84034739800e7270f359f`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `9514c8839c2ccf71c8f6508c370d2f664e89871318c0c3bbc2418318ede055ed` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping timeout, offline peer status; TASL-7 ping/TCP22/tailscale failures (17:23–17:24Z) |
| `tasl7-state.txt` | `56295835ae3914f7941625c4dc3988d48ab968ae4131347c72f70615d4f13fb8` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes/tmux, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE, disk 347 GiB (17:24Z) |
| `deepthought-state.txt` | `b23e517ee9517bfc208d4c4bbc545829013845650fba4c99eeea33a09c85a8be` | `condor_q` 0 dwong / 0 all users, `condor_status -total` default/ETP 912 slots and TOpAS `-pool` 136 slots, TITAN X `0 MiB` idle, zero compute apps, known fixture PID 3951598, `/work` 637 GiB / `/ceph` 331 TiB free, no other own paper process (17:24Z) |
| `journal-summary.json` | `2c25f6062a54133240400d76ca0f26f5bf61f7d6d183b88e7899acfa47adc459` | Round/time, 480 intents, status counts, 13 on 15 Dec, terminal reconciliation, active own jobs none, no new IDs since 07:05:12Z |
| `queue-state.txt` | `251ea599d5460e30283f93238f49daebe818e53062b1a613fa0c0127fbb7677f` | Ref SHAs, planning-vs-main identity/ancestry, holder, recent coordinator commits and 17:07/17:25/17:37/18:07 state lines, compute cards, handoff scan, peer tips, assigned worktree state (17:24Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `aca5e2496bf6cb2ee0e36cfea0521b3f9117f3c9f9d84034739800e7270f359f`; TASL-7 notional unchanged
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
  binding; latest report tip `e46c85c9e`); Writer delivered R7 (`writer-20261215-01` at `967636738`)
  and is waiting for Local's corrected tip; Coordinator 18:07 heartbeat has no new Compute item.
  TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test lanes; TASL-7 foreign
  GPU occupancy also blocks empty-card admission and the proposer restart/Gate A.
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
