# Compute round close — no runnable Compute card; TASL-2 still unreachable at 16:15Z; TASL-7 foreign GPU occupancy unchanged; deepthought/ETP pool idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`ce76733115d17ea9deb5db0026f47377a1619a13`; latest card section "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** journal `PAPERB_COMPUTE_STATE/round.json`
(`2364674d350d42689c85e43cf22da726`, `2026-12-15T16:09:49+00:00`, `480` intents, no active own
job); report worktree `$PAPERB_COMPUTE_STATE/wt-report-round-close-r-20261215T1615Z` on branch
`compute-report-20261215-10-round-close-r` from `origin/coord/compute` `9db902325`. **Base SHAs
at round start.** `origin/main` `25c9355c9397dbaee27ee41f5073632fd9524faf`;
`origin/coord/coordinator` `fe964cb72436de46eb862463854e7cb53efb09d7` (refetched to
`ce76733115d17ea9deb5db0026f47377a1619a13`, "coord: integrated Tier-E narrow REVISE → Local +
Writer R7", at 17:11:56 +0100); `origin/coord/compute`
`9db90232589919dfa1b52e1b9e2a1ba7b881b766`; `origin/coord/local`
`e46c85c9e1b06a096d95d4dd534141bd2b8ed79c`; `origin/coord/writer`
`889f586082abc1090a4297225a62e864cb245078`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; six document hashes identical to `main`; `canon/README.md` differs because `main`
has later 13 Dec authority/runtime updates, and the published `origin/main` README was read and
governs). The assigned worktree (`compute-20261209-round155` @ `b787b04b9`, 318 `AD` + 2 `MM`
staged entries and 666 untracked entries) was inspected read-only and preserved untouched.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `fe964cb7` / `origin/main` `25c9355c9`; next action: re-check TASL-2
and TASL-7 read-only (reachability, reboot time, GPU state, surviving scopes/checkouts/locks and
evidence roots), reconcile the journal and active jobs, keep the standing deepthought/ETP pool
watch, and report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and at the final fetch
  (`2026-12-15T16:16Z`), `origin/coord/coordinator` is `ce7673311` ("coord: integrated Tier-E
  narrow REVISE → Local + Writer R7"); the preceding inspection (`fe964cb72`, 17:07) reports
  Local's argument-validation fix `c65d43e0` (R13 accepted with minors) and Writer's R6 binding
  `90bee5d4` routed to integrated Tier-E; the new report
  `reports/20261215-d3c-production-r3-review.md` gives a narrow REVISE to Local (driver
  F1–F4 + minors) and Writer (R6 → R7), and says production Gate A hosts must have TASL-2
  reachable and TASL-7 clean at admission before Gate A, with a Compute-written hash-bound
  TASL-7 proposer/watchdog attestation later at staging (not runnable now). There are 0
  `tasks/compute` cards dated 20261214 or 20261215 and no runnable `for: compute` handoff in any
  20261215 report; the newest Compute card remains `compute/20261213-10`. No production launch,
  lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 16:15Z (no new evidence of recovery or reboot).** From the
  Mac, `ssh tasl2` and `ssh dowling@100.120.160.70` both timed out (`ssh_rc=255`); ping lost 2/2
  packets (100% loss); `tailscale ping` got no reply (`rc=1`); `tailscale status` still lists
  `100.120.160.70 tasl-2.tail01023.ts.net active; relay "lax", tx 8736 rx 0`. From TASL-7 at
  16:15:37Z, ping lost 2/2 packets, TCP/22 timed out (`rc=124`), and `tailscale ping` got no
  reply (`rc=1`). Uptime/reboot time cannot be measured while the host is unreachable; last
  verified pre-outage state was idle (launch-08 close-out); TASL-2 roots were not re-verified
  this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At
  `2026-12-15T16:15:52Z`: hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  proc uptime `718295 s`, `boot_id = afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel
  `6.8.0-149-generic`, load `0.01 / 0.03 / 0.00`. RTX 4090 reports `24,564 MiB` total,
  `12,019 MiB` used, `0 %` utilization, driver `580.196.07`; **2 compute applications total
  11,960 MiB** (foreign; count/memory only, not touched or named). Our matching processes: `0`;
  no default or `d3c-l08` tmux server; `0` own `d3c*` user scopes. All four `cpus-*.lock` files
  and `gpu0.lock` (0 B, mtime `2026-12-14T17:57Z`) are present and have 0 `lsof` holders, with no
  own process holding them. Under the signed admission rule (`max_foreign_processes = 0`),
  TASL-7 is not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`, `r1_tracks/d3c_smoke_20261213a`
  (smoke paper checkout `8d7b1a3e` clean, harness checkout `100dd560` clean),
  `r1_tracks/d3c_proposer_20261215a/proposer`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215b`/`c`. Proposer evidence hashes still match:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`,
  `adapter-argv.json` `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json`
  `1d225e48…`; `release-token.txt` present mode `600`, 65 bytes (content never read or printed).
  Watchdog job `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE
  2026-12-15T07:29:25Z`), root `SHA256SUMS` `c9d6a56d…`, suite `paper-compare.json` `261b254c…`
  (PASS, zero new/missing failure/error IDs), focused `compare.json` `9dd4d388…`; job `b` remains
  the preserved failed attempt at old tip `65e4f7b38` (no `DONE`, `STOP-new-ids.json`). Disk
  `/home/dowling` 347 GiB available. No duplicate submission.
- **deepthought / ETP pool idle; journal has no active own job; no new submission or ID.** At
  `2026-12-15T16:16:40Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs for all users;
  `condor_status -total` default/ETP collector 1,397 slots (`9 Owner / 1,336 Claimed / 50
  Unclaimed / 2 Drain`), TOpAS collector 270 slots (`3 Owner / 248 Claimed / 14 Unclaimed / 5
  Drain`); four GTX TITAN X at `0 MiB` (`0 %`, one at `1 %`); `compute_app_count=0`; only the
  long-known fake-llama fixture PID `3951598` (dwong, since 23 Nov, not Paper B) present and left
  untouched, no other matching own paper process; `/work` 637 GiB and `/ceph` 331 TiB available.
  Journal: 480 intents total (`463 submitted / 11 present / 6 absent`), 13 since
  `2026-12-15T00:00:00Z`, none new since `2026-12-15T15:39:12Z`, all terminal via terminal records
  or named Compute reports (the six 15 Dec intents without a `terminal` field are launch-08
  close-out / FS-1 related and are closed); active own jobs: none. No intent, job name or remote
  ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows
through 15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the
17:25 integrated Tier-E REVISE entry (`ce7673311`), task card
`tasks/compute/20261213-10-d3c-launch.md`, inherited takeover card
`tasks/compute/20261126-00-takeover.md` (historical kit-c1/G.1b order superseded by the live
Compute queue; kit c1 is long closed), and latest Local/Writer reports. No new Compute card or
runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-r/evidence/` (manifest `SHA256SUMS`
seal `6d5549128d1ae4bb6105e855fa67bfdc0cea868eeae856cf56e2e534b6599938`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `6fc11520d04b9eaa5677788047857f30c14eaf2f5b4a9a8931ce4715ccd2d849` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping no reply, tailscale status peer line; TASL-7 ping/TCP22/tailscale ping failures (16:15Z) |
| `tasl7-state.txt` | `c83e705bc856e688295e22bc91b2e8ffaca082e223684d71c1f7dd43d86b5aee` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes, tmux none, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE / b failed preserved, disk 347 GiB (16:15Z) |
| `deepthought-state.txt` | `1dd37d2b4e0523746bb863c22e8ebe0c25873586f1dff3d9654423b85ea42f54` | `condor_q` 0 dwong / 0 all users, `condor_status -total` default/ETP 1,397 slots and TOpAS 270 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work` 637 GiB / `/ceph` 331 TiB free, no other own paper process (16:16Z) |
| `journal-summary.json` | `476b82380fd579cdfdbfc8725b9349e2701e92df3f2ace13d3652f07a6f5b27c` | Round/time, 480 intents, status counts, 13 on 15 Dec, terminal reconciliation, active own jobs none, no new IDs since 15:39:12Z |
| `queue-state.txt` | `95323dfc7cc38d5806335eaf34d28f13e561c1c21198f1babaa4c75a684831f6` | Ref SHAs, planning-vs-main identity/ancestry, holder, coordinator recent commits and 17:07/17:25 inspections, compute cards, handoff scan, peer tips, assigned worktree state (16:16Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Required hashes:** report evidence seal
  `6d5549128d1ae4bb6105e855fa67bfdc0cea868eeae856cf56e2e534b6599938`; TASL-7 watchdog-job
  reconciliation hashes `SHA256SUMS`
  `c9d6a56d250eca5df8082dcaa46a53c9034ff1638ec5ffc22e4af1ef58b37c9a`,
  `suite/paper-compare.json` `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865`,
  `focused/compare.json` `9dd4d388486554214aec4d77a29f2b244f979b3fb97bb981f2e374018da9b38b`;
  prior accepted deliverables untouched (`r3-compute-items` evidence `d5775bfb…`; hardened
  watchdog commit `8f137627efdddde2d6cda92ee493057310930830`, sha256 `9f76088f…`;
  audit-inclusive projection `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).
  Publication to `main` belongs to the coordinator; this report is on `coord/compute` and its own
  branch only.

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought has 0 HTCondor jobs for all users and
  idle TITAN X cards; `/work`/`/ceph` available. TASL-7 is **not** empty/admissible (2 foreign
  apps, 11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not
  probed (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local is on the integrated Tier-E narrow
  REVISE for the production driver (`local-20261215-02` extended: F1–F3 signal handling /
  reconciliation tool, freeze-not-kill heartbeat, signed escalation record, F4 two-host binding,
  max_tokens/ledger minors; tip `c65d43e0`, `e46c85c9e`); Writer updating R6 → R7
  (`writer-20261215-01`, tip `889f5860`). TASL-2 outage blocks D.3c production host work and
  Local's remote TASL-2 test lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission
  and the proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's R7 driver fixes + full matched suite +
  independent review, integrated Tier-E acceptance of R7 + driver/watchdog/wrapper, coordinator
  signature under `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note (no
  production launch without them). Gate A host checks and the Compute-written hash-bound TASL-7
  proposer/watchdog attestation required by the integrated re-review are blocked by TASL-2
  unreachability and TASL-7 foreign occupancy. `compute/20261213-13` Ada half remains blocked on
  unsigned budget-pilot declaration pins / accepted seed block / Local runner integration. Reports
  already exist for `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`,
  `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request (watch for Local's R7 driver tip and its matched-suite/review result, the integrated
  Tier-E decision, and any production launch-note request or TASL-7 attestation instruction);
  re-check TASL-2 reachability and TASL-7 foreign GPU occupancy before any host work (do not touch
  the foreign process); when TASL-2 returns, verify its uptime/scopes/checkouts/locks/evidence
  roots read-only; keep the standing pool watch; support Local TASL-2 test runs only on request.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree's 318 `AD` + 2 `MM`
staged entries and untracked entries untouched; used a separate clean report worktree; read no
credential/token content.
