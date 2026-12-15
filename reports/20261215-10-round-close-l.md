# Compute round close — no runnable Compute card; TASL-2 still unreachable at 12:45Z; TASL-7 foreign GPU occupancy unchanged; deepthought/pool idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`b200c7c532215cb9e92cb4478835ae6e9643e55d`, latest card section "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** journal `fa97d668778f4d3b852ccdfb73f9143a`
(`2026-12-15T12:39:58Z`); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-l-20261215T1245Z` on branch
`compute-report-20261215-10-round-close-l` from `origin/coord/compute` `69ba20d3e`
(`69ba20d3e4f49a593336f5c320aa421f189b2fcb`). **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`b200c7c532215cb9e92cb4478835ae6e9643e55d`; `origin/coord/compute`
`69ba20d3e4f49a593336f5c320aa421f189b2fcb`; `origin/coord/local`
`6b3eec03497deb8b870525156a483119af013c50`; `origin/coord/writer`
`bb6033598415cc235e3450464b33393f685c0df7`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`. The planning
revision is byte-identical to `origin/main` for both ICML plans, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md` and both runbooks (all six hashes identical;
`evidence/queue-state.txt`). The assigned worktree (`compute-20261209-round155` @ `b787b04b9`,
318 `AD` + 2 `MM` staged entries, 665 untracked entries) was preserved untouched.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `b200c7c53` / `origin/main` `25c9355c9`; next action: answer the
15 Dec ~10:45 read-only re-check (TASL-2/TASL-7 reachability, uptime/reboot, GPU state,
surviving scopes/checkouts/locks/evidence roots), reconcile journal/active-job state, keep the
standing deepthought/ETP pool watch, and report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start `origin/coord/coordinator`
  `b200c7c53` ("13:37 — integrated Tier-E on R5 + production driver") added only a `STATE.md`
  inspection; the final fetch at 12:45:49Z saw `e30ed6fd9` ("integrated Tier-E REVISE; recovery
  unit ruling; Local + Writer items"), which added the review `reports/20261215-d3c-production-r3-review.md`
  and cards/notes for Local (`local/20261215-02`: recovery run, fail-closed sharing flag, audit
  co-tenancy monitor, integration) and Writer (`writer/20261215-01`: R6) with **no new Compute
  card or Compute item**. The newest Compute card remains `compute/20261213-10`, there is no
  `tasks/compute` card dated 20261214 or 20261215, and no new runnable `for: compute` handoff
  appeared. The review's host condition says TASL-2 and TASL-7 must be reachable and clean at
  admission before Gate A (both remain blocked as reported below). No production launch, lease,
  proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 12:43Z (no new evidence of recovery or reboot).** From the
  Mac, `ssh dowling@100.120.160.70` and alias `tasl2` (`BatchMode`, `ConnectTimeout=8`) both
  timed out (`ssh_rc=255`); ping lost 2/2 packets (100% loss); `tailscale ping` timed out (`no
  reply`); `tailscale status` still lists the peer `active; relay "lax", tx 4836 rx 0`. From
  TASL-7 at 12:45Z, ping failed (`ping_rc=1`) and TCP/22 timed out (`tcp22_rc=124`). Uptime/reboot
  time cannot be measured while the host is unreachable. Last verified pre-outage state was idle
  (launch-08 close-out); TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable and has not rebooted; GPU is NOT empty.** At `2026-12-15T12:45:10Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, `boot_id
  afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `6.8.0-149-generic`, load `0.00 / 0.00 / 0.00`.
  RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %` utilization, driver `580.196.07`;
  **2 compute applications total 11,960 MiB** (foreign; count/memory only, not touched or named).
  Our matching processes: `0`; no tmux server; `0` own `d3c*` scopes. Under the signed admission
  rule (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks` (`gpu0.lock=LOCK_FREE`),
  `r1_tracks/d3c_smoke_20261213a` (paper checkout `8d7b1a3e` clean, harness checkout `100dd560`
  clean), `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215b`/`c`. Proposer/launch-08 evidence hashes still match:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`,
  `adapter-argv.json` `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json`
  `1d225e48…`; `release-token.txt` present mode `0600`, 65 bytes (content never read or printed).
  Watchdog job `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE
  2026-12-15T07:29:25Z`), root `SHA256SUMS` `c9d6a56d…`, and `suite/paper-compare.json`
  `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865` matching the accepted
  receipt; job `b` remains the preserved failed attempt at old tip `65e4f7b38` (no `DONE`). No
  duplicate submission.
- **deepthought / ETP pool idle; journal has no active own job; no new submission or ID.**
  At `2026-12-15T12:44:03Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs for all
  users; `condor_status -total` 1,102 slots (`9 Owner / 1,052 Claimed / 39 Unclaimed / 2 Drain`);
  four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`); `compute_app_count=0`; only the long-known
  fake-llama fixture PID `3951598` (since 23 Nov, not Paper B) present and left untouched; `/work`
  642 GiB and `/ceph` 331 TiB available. Journal: 480 intents total (`463 submitted / 11 present /
  6 absent`), 24 since `2026-12-14T20:00:00Z`, all terminal — 16 carry a terminal field and 8 are
  terminal via the named Compute reports (list in `evidence/journal-summary.json`); active own
  jobs: none. No new intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest §10 row
`R1-D3C-PRODUCTION-AUTHOR-RULINGS`, 15 Dec (d)); coordinator `STATE.md` through the ~13:55
integrated Tier-E REVISE entry (`e30ed6fd9`), `AUTHOR.md` tail, task card `tasks/compute/20261213-10-d3c-launch.md`, inherited
takeover card `tasks/compute/20261126-00-takeover.md` (historical kit-c1/G.1b order superseded by
the live Compute queue; kit c1 is long closed), and recent Local/Writer reports. No new Compute
card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-l/evidence/` (manifest `SHA256SUMS`
seal `3677f8739318c9dc3818cd7a82b644eb903efab701a3500c1075f947d76944dd`;
`shasum -a 256 -c SHA256SUMS` passes 6/6):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `f245d2d0b4e276a4069cac4b922f7213b7c5c0e75c10d893684d5da8066b8bc9` | Mac SSH IP/alias timeout, ping 100% loss, tailscale ping timeout, tailscale status peer line (12:43Z) |
| `tasl7-state.txt` | `144d02f8725982c2a84be747e8c6ae666a68d22ad23739630c8b5bbe1e8b512d` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes, tmux none, `gpu0.lock=LOCK_FREE`, surviving paths, clean checkouts, proposer evidence hashes, watchdog job c DONE/b ABSENT, reach TASL-2 failure, disk 347 GiB |
| `deepthought-state.txt` | `eadc3c3b5565a16a611b58e10363de71afc19ee56bc6ae326a016e334a06f7e7` | `condor_q` 0 dwong/all, `condor_status -total` 1,102 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work`/`/ceph` free (12:44:03Z) |
| `journal-summary.json` | `f762b185807bd64926e438d7286a850efca5ee1d15b3a30a2e03e95c12793c6a` | Round/time, 480 intents, 24 recent, status counts, 8 terminal-field reconciliations, active own jobs none |
| `queue-state.txt` | `e272ed84fd57190331d18051b0d6124dd783e4ed7d744a4139fe9eacd35b6f33` | Ref SHAs, planning-vs-main identity (six files identical), holder, latest cards/commits (through `e30ed6fd9`), handoff scan (12:45:49Z) |
| `assigned-worktree-state.txt` | `3e2666ea21b18b8cc0a356ce5203cfbce9ba6d953d91acea10d6575583c223a7` | Assigned worktree branch/HEAD, 985 status lines = 318 `AD` + 2 `MM` + 665 untracked (`preserved`) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Required hashes:** report evidence seal
  `3677f8739318c9dc3818cd7a82b644eb903efab701a3500c1075f947d76944dd`; watchdog-job reconciliation
  hashes `paper-compare.json` `261b254c…` and root `SHA256SUMS` `c9d6a56d…`; prior accepted
  deliverables remain untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog
  commit `8f137627…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought and HTCondor pool idle (0 `dwong`
  jobs, 0 all-user jobs; TITAN X cards idle). TASL-7 is **not** empty/admissible (2 foreign apps,
  11,960 MiB; no own job/lease); TASL-2 is unreachable (last verified idle). Ada was not probed
  (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local `local/20261215-02` final tip
  `ee61745c3` is delivered; Coordinator's integrated Tier-E at 13:45 (`e30ed6fd9`) is REVISE and
  dispatches Local recovery/fail-closed/audit-monitor/integration work and Writer R6 (no Compute
  item yet). TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test lanes;
  TASL-7 foreign GPU occupancy also blocks empty-card admission and the proposer restart/Gate A.
- **Blocked:** Production D.3c still needs coordinator Tier-E/integration, coordinator signature
  under `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note. `compute/20261213-13`
  Ada half remains blocked on unsigned budget-pilot declaration pins / accepted seed block / Local
  runner integration. `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`,
  `-20`, `-90` have reports.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request (watch for coordinator follow-up after `e30ed6fd9` / integrated Tier-E REVISE and Local/Writer corrections); re-check TASL-2
  reachability and TASL-7 foreign GPU occupancy before any host work (do not touch the foreign
  process); when TASL-2 returns, verify its uptime/scopes/checkouts/locks/evidence roots
  read-only; keep the standing pool watch; do not start production without the signed
  pre-declaration and separate launch note; support Local TASL-2 test runs only on request.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree and its staged state
untouched; used a separate clean report worktree and moved my own read-only scratch copy out of
the assigned worktree.
