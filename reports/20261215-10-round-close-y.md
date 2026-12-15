# Compute round close — no runnable Compute card; TASL-2 unreachable (tailscale offline); TASL-7 foreign GPU occupancy unchanged; deepthought idle; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`a83dece8e` (latest card section still 15 Dec ~10:45; the new 21:12 coordinator commit adds a Local card
section and an R3-review update, no Compute card); the standing 10:45 section asks a read-only re-check of
TASL-2 and TASL-7: reachability, uptime/reboot time, GPU state and whether scopes, checkouts, locks and
evidence roots survived; do not start anything).
**Round.** journal `PAPERB_COMPUTE_STATE/round.json` (`c03b94900dd54d68a6d0a03c693e2cb1`,
`2026-12-15T20:10:14+00:00`, `480` intents, no active own job); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-y-20261215T201305Z` on branch
`compute-report-20261215-10-round-close-y` from `origin/coord/compute` `67c768ef6`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`; base
`origin/coord/coordinator` `b3595f7b8` / `origin/main` `25c9355c9` / `origin/coord/compute` `67c768ef6`;
next action: re-check the queue and peer reports, then re-check TASL-2 and TASL-7 read-only, verify
deepthought/ETP pool idle, reconcile the journal and active jobs, and report; start nothing.

**Base SHAs at round start (and latest fetch).** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`a83dece8e6433fe5871ba71c4c55f318dfb704d2` ("coord: integrated Tier-E ACCEPT WITH CHANGES; last code
fixes + R8", 21:12 CEST; fetched during the round after the 21:08 commit `b3595f7b8`); `origin/coord/compute`
`67c768ef6ea337f98547786b05e5db7556edcd9d`; `origin/coord/local`
`9d74c101d1accad3a0e31f3dee42e2322619717c`; `origin/coord/writer`
`21814491919691b65897f026a53a303acf82bee9`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical between that revision and `origin/main`; the published `origin/main` README governs). The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, pre-existing 318 `AD` + 2 `MM` staged entries
and 669 untracked entries) was inspected read-only and its existing work preserved untouched; the temporary
read extraction was placed under `$PAPERB_COMPUTE_STATE`, not in the assigned worktree. The inherited
takeover card `tasks/compute/20261126-00-takeover.md` is historical: kit c1 and G.1b are long closed, and
the live Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue updated at 21:12 CEST with only Local/Writer items.** At round start and
  after the 21:12 fetch, `origin/coord/coordinator` is `a83dece8e`; the new commit adds `STATE.md` lines
  (§~21:30): integrated Tier-E **ACCEPT WITH CHANGES** on driver `a280d6dc` (recoverable structured STOPs
  for `/health` loss and monitor loss + coordinator-signed reclassification; symlinked freeze marker →
  STOP; Linux matched suite at final commits → Local; Writer R8; then rehash/re-review, joint Tier-E,
  author report (150 GPU-h), signature; launch needs TASL-2 back, TASL-7 free, fresh attestations, Gate A,
  launch note). Its code/state edits touch `tasks/local/20261215-02` and
  `tasks/writer/20261215-01` only; there are **0 `tasks/compute` cards dated 20261214 or 20261215** (184
  total cards) and the newest active Compute card remains `compute/20261213-10` (latest section 15 Dec
  ~10:45). The Local card asks that the final Linux matched suite be run via Compute on TASL-7 if TASL-2
  stays down — but only **at the final commits** (Local is still producing the G1 code fixes; no request or
  final tip exists yet), so nothing is submitted now. No `for: compute` handoff appears in any 15 Dec peer
  report. No production launch, lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 20:11–20:12Z.** From the Mac, `ssh tasl2` and `ssh dowling@100.120.160.70`
  both timed out (`rc=255`); ping lost 2/2 packets (100% loss); `tailscale ping --c 1 --timeout 5s`
  timed out (`rc=1`); `tailscale status` reports `tasl-2.tail01023.ts.net` **offline, last seen 21h ago**
  (tx 2496 rx 0). Uptime/reboot time cannot be measured while unreachable; last verified pre-outage state
  was idle (launch-08 close-out); TASL-2 roots were not re-verified this round.
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At `2026-12-15T20:12:35Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, `proc_uptime=732482.11`,
  `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647` (unchanged), kernel `6.8.0-149-generic`, load
  `0.12 0.04 0.01`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %` utilization, driver
  `580.196.07`; **2 compute applications total 11,960 MiB** (foreign; count/memory only, not touched or
  named). Our matching processes: `0`; `0` own `d3c` user scopes; no tmux server (`no server running on
  /tmp/tmux-1011/default`, stale socket only). All five `cpus-*.lock` and `gpu0.lock` files are present with
  `0` `lsof` holders. Under the signed admission rule (`max_foreign_processes = 0`), TASL-7 is not
  admissible for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes, evidence roots and watchdog record survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_tracks/d3c_smoke_20261213a` (paper checkout `8d7b1a3e`
  clean, harness checkout `100dd560` clean), `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215c`. Proposer evidence hashes still match:
  `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`, `adapter-argv.json`
  `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json` `1d225e48…`; `release-token.txt` present
  mode `600`, 65 bytes (content never read or printed). Watchdog job
  `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE 2026-12-15T07:29:25Z`,
  matched paper suite PASS) and its hashes still match (`SHA256SUMS` `c9d6a56d…`,
  `suite/paper-compare.json` `261b254c…`, `focused/compare.json` `9dd4d388…`); disk `/` 347 GiB available.
  No duplicate submission.
- **deepthought / ETP pool: 0 own jobs, idle cards; journal has no active own job; no new submission or ID.**
  At `2026-12-15T20:12:25Z`: `condor_q -submitter dwong` 0 jobs; `condor_q -all-users` 0 for all users;
  `condor_status -total` default/ETP collector 1,021 slots (`1 Owner / 953 Claimed / 67 Unclaimed`), TOpAS
  (`-pool c03-001-140.gridka.de`) 166 slots (`3 Owner / 129 Claimed / 14 Unclaimed / 20 Preempting`);
  four GTX TITAN X at `0 MiB` (`0 %, 0 %, 0 %, 2 %`); `compute_app_count=0`; the long-known fake-llama
  fixture PID `3951598` (dwong, since 23 Nov, comm `python3`, not Paper B) is present and left untouched;
  `/work` 635 GiB and `/ceph` 331 TiB available. Journal: 480 intents total
  (`463 submitted / 11 present / 6 absent`), 13 since `2026-12-15T00:00:00Z`, last intent at
  `2026-12-15T07:05:12Z`, all terminal via terminal fields or the named Compute reports closing
  launch-08/prep/FS-1/watchdog/preflight keys; active own jobs: none. No intent, job name or remote ID was
  created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the ~21:30 update
(`a83dece8e`); task card `tasks/compute/20261213-10-d3c-launch.md` (through 15 Dec ~10:45) and the new
21:30 section of `tasks/local/20261215-02-d3c-production-driver.md`; inherited takeover card
`tasks/compute/20261126-00-takeover.md`; coordinator report
`reports/20261215-d3c-production-r3-review.md` (`a0887cbd…`, integrated re-review); Local report
`reports/20261215-02-d3c-production-driver.md` (`9d74c101d`) and Writer report
`reports/20261215-01-r7-suite-receipt.md` (`218144919`); and older peer reports scanned for handoffs. No
new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-y/evidence/` (manifest `SHA256SUMS` seal
`fb20c00b789c250247cd8b614a6e28ed5e76f9afb6aa78cfcc5398fe27cf5019`; `shasum -a 256 -c SHA256SUMS` passes
6/6):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `07ab7aba61eb1bb1dcf5cb81b8db6af2cfebef9591c975243d1cb264784707df` | Mac SSH alias/IP timeouts, ping 100% loss, tailscale ping timeout, `tailscale status` peer offline last seen 21h ago (20:11–20:12Z) |
| `tasl7-state.txt` | `ec071ba7d09eb96bd89a10b2efefc55f1d5abbd771c42c6823362e31ca298a7f` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes/tmux, locks present + all lsof holders 0, surviving paths, clean smoke checkouts, proposer evidence hashes, release-token mode/size only, watchdog job c DONE, disk 347 GiB (20:12Z) |
| `deepthought-state.txt` | `2bb02b576068761e84fbc48fa23d588ff137e50bf0a2ca70df0aaf26789763ef` | `condor_q` 0 dwong / 0 all users, `condor_status -total` default/ETP 1,021 slots and TOpAS `-pool` 166 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work` 635 GiB / `/ceph` 331 TiB free, no compute/Paper B job (20:12Z) |
| `journal-summary.json` | `edf3a52c0f82a84e93cfb1ea81be93fcb44a6b7e8773f4254acc730171b8138c` | Round/time, 480 intents, status counts, 13 on 15 Dec, last intent 07:05:12Z, terminal reconciliation, active own jobs none, no new IDs |
| `queue-state.txt` | `2e67c9492531e4f551ab1ee981aed9113a365a10c70803bf5007dc46c67a0092` | Ref SHAs, planning-vs-main identity/ancestry, holder, recent coordinator commits and 21:07–21:30 state lines, compute cards, handoff scan, peer tips, assigned worktree state (20:13Z) |
| `worktree-state.txt` | `0e17e6a73fa8dcee956f12c285c4215bcad545f0a0bd5f77cdeec8c0b5f7076c` | Assigned worktree HEAD `b787b04b9`, preserved 318 `AD` + 2 `MM` + 669 `??` (989 entries, unchanged) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `fb20c00b789c250247cd8b614a6e28ed5e76f9afb6aa78cfcc5398fe27cf5019`; coordinator integrated re-review
  `reports/20261215-d3c-production-r3-review.md` `a0887cbdf1e13c92f90865260ff4ac30725c41b142ed723a72cfa30c69a7c6f7`;
  TASL-7 unchanged watchdog hashes `SHA256SUMS`
  `c9d6a56d250eca5df8082dcaa46a53c9034ff1638ec5ffc22e4af1ef58b37c9a`,
  `suite/paper-compare.json` `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865`,
  `focused/compare.json` `9dd4d388486554214aec4d77a29f2b244f979b3fb97bb981f2e374018da9b38b`;
  unchanged proposer evidence hashes
  `4c36d3f55db6f9a43b23866fa8f96b126fff10350b8dfb32d268c46193be4719`,
  `3ef1bbfd2319f12dcd829f08fdead5b964b428aa7545d604ca6997d35d25922d`,
  `011056d93338688d6a52bbced4289178a7a510b7958e0349aab1302347d6fadb`,
  `3367a433f34573052221dac4b90ea7ae7af6044b3032df603938a4f17de69796`,
  `1d225e48191e1b526f2e34612185d57d68d2453990d9b46a9284b0ec36a37b6c`.
  Publication to `main` belongs to the coordinator; this report is on `coord/compute` and its own branch
  `compute-report-20261215-10-round-close-y` only.

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought has 0 HTCondor jobs for dwong and idle TITAN X
  cards; `/work`/`/ceph` available. TASL-7 is **not** empty/admissible (2 foreign apps, 11,960 MiB; no own
  job/lease) though its CPU is available for an authorized engineering suite; TASL-2 is unreachable (last
  verified idle). Ada was not probed (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Coordinator's 21:12 update: integrated Tier-E **ACCEPT
  WITH CHANGES** on driver `a280d6dc`; Local is to deliver the last G1 fixes (structured recoverable
  `/health`/monitor STOPs + signed reclassification, symlinked-marker STOP, sleep/backoff), rehash/focused
  tests, and the Linux matched suite at the final commits (Compute to run on TASL-7 only when the final
  tip/request exists); Writer is to bind R8; then independent review, joint Tier-E, author report on the
  150 GPU-h line, signature, and a separate launch note. TASL-2 outage blocks D.3c production host work and
  Local's TASL-2 lanes; TASL-7 foreign GPU occupancy blocks empty-card admission and the proposer
  restart/attestation.
- **Blocked:** Production D.3c still needs Local's G1 fixes + final commits + Linux matched suite, Writer
  R8, independent review, joint Tier-E acceptance, author report, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note (no production launch without them).
  Gate A host checks on TASL-2/TASL-7 need TASL-2 reachable and TASL-7 GPU free, and wait for the reviewed
  final commits and separate engineering authority; fresh post-signature proposer/watchdog attestations
  likewise. `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot declaration pins /
  accepted seed block / Local runner integration. Reports already exist for `compute/20261213-11`,
  `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute` request
  (watch for Local's final production-driver tip and the explicit Linux-matched-suite request, or a
  production launch-note/Gate A card); re-check TASL-2 reachability and TASL-7 foreign GPU occupancy before
  any host work (do not touch the foreign process); when TASL-2 returns, verify its
  uptime/scopes/checkouts/locks/evidence roots read-only; keep the standing pool watch; do not duplicate
  the watchdog suite, launch-08 or proposer evidence.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent, job
name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not attempt to
work around the TASL-2 timeout; preserved the assigned worktree's existing 318 `AD` + 2 `MM` staged entries
(320 tracked entries) and 669 prior untracked entries untouched (moved the round's own read extraction to
`$PAPERB_COMPUTE_STATE`); used a separate clean report worktree; read no credential/token content.
