# Compute round close — no runnable Compute card; watchdog job b reconciled terminal; TASL-2 unreachable; TASL-7 foreign GPU occupancy; deepthought idle; journal unchanged

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing watch; coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator` `76b8fc00e` (latest card section
15 Dec ~10:45: read-only re-check of TASL-2 and TASL-7) and the Writer report `10860e65a` request to reconcile
the existing TASL-7 CPU watchdog job `d3c-watchdog-fix-suites-20261215b` against `DONE` and
`paper-compare.json`; no duplicate submission).

**Task ID, base SHA and next action stated before work.** Task ID `compute/20261213-10`; base
`origin/main` `25c9355c9397dbaee27ee41f5073632fd9524faf` (PLAN §10 15 Dec (d)
`R1-D3C-PRODUCTION-AUTHOR-RULINGS`), `origin/coord/coordinator`
`76b8fc00e35e5ed774f45a47a2853b899cecf30d` (21:37 heartbeat), `origin/coord/compute`
`d7a668acc19e4110ae99dc169380f1fda031b9c2`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ancestor of
`origin/main`; both ICML plans, `COMPUTE.md`, compute `SOUL.md`, both runbooks and `BATCH_EXECUTION.md` are
byte-identical to `origin/main`; `canon/README.md` differs and the published `origin/main` copy governs).
Next action: reconcile watchdog job b read-only on TASL-7, re-check TASL-2/TASL-7/deepthought and the ETP
pool read-only, reconcile the journal and active job IDs, re-check the queue and peer reports for a new
Compute card or handoff, and report; start nothing.

**Round.** Journal `PAPERB_COMPUTE_STATE/round.json` (`c1efdbf50dc0476badeaf9feffe14119`, journal time
`2026-12-15T20:43:51+00:00`, `480` intents, no new intent or active own job); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-z-20261215T204536Z` on branch
`compute-report-20261215-10-round-close-z` from `origin/coord/compute` `d7a668acc`.

**Base SHAs at round start (and latest fetch at 20:44–20:46Z).** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`76b8fc00e35e5ed774f45a47a2853b899cecf30d` ("coord: 21:37 heartbeat"); `origin/coord/compute`
`d7a668acc19e4110ae99dc169380f1fda031b9c2`; `origin/coord/local`
`9d74c101d1accad3a0e31f3dee42e2322619717c`; `origin/coord/writer`
`10860e65a33ffc3a4e88f3abb92b581fa46667c4`; planning revision
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. The assigned worktree (`compute-20261209-round155` @
`b787b04b9bc52df53fcedafec55c928a1e639bcf`, 989 entries: 318 `AD` + 2 `MM` + 669 untracked) was inspected
read-only and preserved untouched; the round's read extraction and report worktree are under
`$PAPERB_COMPUTE_STATE`, not in the assigned worktree. The inherited takeover card
`tasks/compute/20261126-00-takeover.md` is historical: kit c1 and G.1b are long closed, and the live
Compute queue is the current `STATE.md` / card continuation.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** `origin/coord/coordinator` is `76b8fc00e` (21:37
  heartbeat, `STATE.md` only; the previous content commit `a83dece8e` at 21:12 CEST is the integrated
  Tier-E ACCEPT WITH CHANGES on driver `a280d6dc`). There are **0 `tasks/compute` cards dated 20261214 or
  20261215** (184 total; newest active Compute card remains `compute/20261213-10`, latest section 15 Dec
  ~10:45). No `for: compute` handoff exists in any 15 Dec peer report. The newest Local card section
  (15 Dec ~21:30) asks Local for the last G1 fixes and a full matched suite on the Linux launch
  interpreter at the final commits ("run via Compute on TASL-7 if TASL-2 stays down — engineering, no
  lease of a busy card"); Local is still working and no final tip or explicit matched-suite request to
  Compute exists yet. Writer tip `10860e65a` (21:34 CEST) awaits that Linux suite and asks only for the
  job-b reconciliation done here. No production launch, lease, model call, protected read or signed file
  changed.
- **Watchdog job b is terminal and reconciled; no duplicate submitted.** On TASL-7 at 20:46Z the preserved
  root `/home/dowling/r1_tracks/d3c_watchdog_fix_suites_20261215b` contains `run.log`, `focused/`,
  `suite/paper-base.log`, `suite/paper-tip.log`, `suite/progress.log` and `suite/STOP-new-ids.json`, and no
  `STATUS.txt`, no `suite/paper-compare.json` and no root `SHA256SUMS`. `run.log` records checkouts
  `paper_tip 65e4f7b38`, `paper_base 97417f5e`, `harness_tip 51c4a169`, focused watchdog `6 passed in
  15.50s` / 0 skips, then `STOP: new FAILED/ERROR ids at the task commit` (13 `test_trackp_cli` /
  `test_trackp_e0_v2` ids). `progress.log` records base suite finished 06:21:56Z and tip suite finished
  06:33:48Z. This matches the journal terminal entry (`FAILED`, exit 2, ended 2026-12-15T06:33:00Z,
  evidence `reports/20261215-10-r3-compute-items/evidence/job-b-failed/` on branch
  `compute-report-20261215-10-r3-compute-items`). There is no tmux server, no own `d3c`/`llama-server`
  process, and job c's `DONE` marker (`D3C_WATCHDOG_FIX_SUITES_DONE 2026-12-15T07:29:25Z`) and
  `SHA256SUMS` (`c9d6a56d…`) are unchanged. The Writer's "38% on the base at 06:16:33" line was a stale
  intermediate snapshot; the job is not running and was never terminal-ambiguous on the host.
- **TASL-2 is still unreachable at 20:45Z.** From the Mac, `ssh tasl2` timed out on `100.120.160.70:22`
  (`rc=255`); ping 2/2 lost; `tailscale status` reports `tasl-2.tail01023.ts.net` **offline, last seen 22h
  ago** (`tx 2028 rx 0`). Uptime/reboot time and locks/checkouts/evidence roots cannot be measured while
  unreachable; last verified state was idle (launch-08 close-out).
- **TASL-7 is reachable, has not rebooted, and its GPU is still NOT empty.** At
  `2026-12-15T20:46:11Z`: hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  `proc_uptime=734511.65`, `boot_id=afe8302b-94e4-4026-a8d1-3d4360c5c647` (unchanged), kernel
  `6.8.0-149-generic`, load `0.00 0.02 0.00`. The RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used,
  `0 %` utilization, driver `580.196.07`; **2 foreign compute applications total 11,960 MiB**
  (count/memory only, not touched or named). Our own `d3c`/`llama-server` process count is `0`; no tmux
  server; all five `cpus-*.lock` and `gpu0.lock` files are present with `0` `lsof` holders; disk `/`
  has 347 GiB available; job b's failed root and job c's DONE root are preserved. Under the signed
  admission rule (`max_foreign_processes = 0`), TASL-7 is not admissible for a worker/proposer launch or
  lease now.
- **deepthought / ETP pool idle for us; journal unchanged.** At `2026-12-15T20:45:57Z`: `condor_q
  -submitter dwong` 0 jobs; `condor_q -all-users` shows only 2 running jobs of another user (`tmohr`, job
  ID 760375, not touched); `condor_status -total` default/ETP collector 830 slots (`1 Owner / 762 Claimed /
  67 Unclaimed`), TOpAS (`-pool c03-001-140.gridka.de`) 155 slots (`3 Owner / 135 Claimed / 14 Unclaimed /
  3 Preempting`); four GTX TITAN X at `0 MiB` (`0 %, 0 %, 0 %, 2 %`) with `0` compute applications; the
  long-known dwong fake-llama fixture PID `3951598` (since 23 Nov, `/ceph/dwong/r1_prepare_20261025/...`,
  not Paper B) is left untouched; `/work` 634 GiB and `/ceph` 331 TiB available. Journal: 480 intents
  (`463 submitted / 11 present / 6 absent`), unchanged from the prior round; 13 since
  `2026-12-15T00:00:00Z`, last intent `d3c-watchdog-fix-suites-20261215c` at `2026-12-15T07:05:12Z`, all
  closed via terminal fields or named Compute reports; active own jobs: none. No intent, job name or
  remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md` (published
`origin/main` copy), `canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `COORDINATOR` and `STATE.md` (through the
21:37 heartbeat `76b8fc00e`); task card `tasks/compute/20261213-10-d3c-launch.md` (latest section 15 Dec
~10:45) and the latest Local card section (`tasks/local/20261215-02-d3c-production-driver.md`, 15 Dec
~21:30); inherited takeover card `tasks/compute/20261126-00-takeover.md`; Writer report
`reports/20261215-01-d3c-production-predeclaration.md` @ `10860e65a`, Local report
`reports/20261215-02-d3c-production-driver.md` @ `9d74c101d`, and the earlier Compute report
`reports/20261215-10-r3-compute-items.md` plus its `job-b-failed` evidence.

Sealed round evidence in `reports/20261215-10-round-close-z/evidence/` (manifest `SHA256SUMS` seal
`cb7b924d7ab307e48d78ba73826eb447ed87955720fcc01c76cecbe4df17188b`; `shasum -a 256 -c SHA256SUMS` passes
6/6):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `478066764798a126d5bcd3440e8bad48efd6a7dad65f597c7ce27df9924d5493` | Mac SSH timeout rc 255, ping 2/2 loss, tailscale status peer offline last seen 22h ago (20:45Z) |
| `tasl7-state.txt` | `5718cf9ef364f23fcab94518caaed20f0fd52bdc4352f6f21b3beb0d53f7dafe` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate without PIDs, zero own processes, no tmux, locks present with 0 holders, 347 GiB free; job b root contents, run.log tail, progress.log, focused compare, hashes, absence of STATUS.txt/paper-compare.json/SHA256SUMS; job c DONE and SHA256SUMS hash (20:46Z) |
| `deepthought-state.txt` | `069fc7df2b05be2e8238adbb0063800f7f0132c4bacb7c03796c0f3778b9026d` | `condor_q` 0 dwong / 2 foreign running, `condor_status -total` 830 default and 155 TOpAS, TITAN X 0 MiB, 0 compute apps, `/work` 634 GiB / `/ceph` 331 TiB, known fixture PID 3951598 (20:45Z) |
| `journal-summary.json` | `14c1c89f547525f147d090e0fbe65bae6bfc4eb80ebe891bdb3b12495e80842e` | Round/time, 480 intents, status counts, 13 on 15 Dec, last intent 07:05:12Z, no active own jobs, watchdog job-b/c terminal overlays |
| `queue-state.txt` | `d4bff43e1d0113a8821256e5df325b955eae3cf408652f70bafe08fe6d35bb59` | Ref SHAs, planning-vs-main identities/ancestry, holder, recent coordinator commits, 21:07–21:37 state lines, zero 14/15 Dec Compute cards, newest Compute cards, peer report/tip scan (20:46Z) |
| `worktree-state.txt` | `cadab9d5684655e6c262deb3c54dd9d7b4abadad6fd2594e22cf4ce924e62c49` | Assigned worktree HEAD `b787b04b9`, preserved 318 `AD` + 2 `MM` + 669 `??` (989 entries, unchanged); report worktree HEAD `d7a668acc` (20:46Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal intent or
  job ID.
- **Required hashes:** report evidence seal
  `cb7b924d7ab307e48d78ba73826eb447ed87955720fcc01c76cecbe4df17188b`; watchdog job b preserved remote
  evidence `run.log` `dbbb92a7999d8e373790dec3e47e8db4f76143a4bf0f4faaaf3dac6e9cd2fea2`,
  `suite/paper-base.log` `bb2bc61e68f412799c209ea30eeeb254de238c119ca4a19affad34fe128d4be0`,
  `suite/paper-tip.log` `88a79bf5a1035717b2dd185c383389ebc8729f113fbbe933210facbb49473f44`,
  `suite/progress.log` `dca227a2518a56550a2fa36d32c2f3e00555e944b958c8ee21b9bfbf66e19e55`,
  `suite/STOP-new-ids.json` `3d7e87cf945128ae4c9ea8e19d90ab6a98286412d3184a7b4e5ace4b0ab2b2c0`,
  `focused/compare.json` `169a32dab020194e9db291feca95513787cca0aaf60391616059e90ed9da52c0`,
  `focused/watchdog.log` `a61fd546e910ab36b466435a1109ddaf971b22e8731cd2f40e2c126a865ad0bb`;
  job c `SHA256SUMS` `c9d6a56d250eca5df8082dcaa46a53c9034ff1638ec5ffc22e4af1ef58b37c9a`;
  refs `origin/main` `25c9355c9397dbaee27ee41f5073632fd9524faf`, `origin/coord/coordinator`
  `76b8fc00e35e5ed774f45a47a2853b899cecf30d`, planning revision
  `d24a0159efe51d4ca382e2299a9fb592050d93fa`. Publication to `main` belongs to the coordinator; this
  report is on `coord/compute` and its own branch `compute-report-20261215-10-round-close-z` only.

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought has 0 HTCondor jobs for dwong and idle TITAN X
  cards; `/work`/`/ceph` available. TASL-7 is **not** empty/admissible (2 foreign apps, 11,960 MiB; no own
  job/lease) though its CPU is available for an authorized engineering suite; TASL-2 is unreachable (last
  verified idle). Ada was not probed (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Coordinator 21:37 heartbeat: Local is on the last G1
  code fixes (recoverable structured STOPs for `/health` loss and monitor loss + coordinator-signed
  reclassification, symlinked freeze marker → STOP, sleep/backoff); Writer `10860e65a` awaits the Linux
  matched suite and R8; after Local's final tip the Linux matched suite is requested (Compute on TASL-7
  if TASL-2 stays down — engineering, no lease while the card is busy), then rehash/re-review, joint
  Tier-E, author report on the 150 GPU-h line, signature, and a separate launch note. TASL-2 outage
  blocks D.3c production host work and Local's TASL-2 lanes; TASL-7 foreign GPU occupancy blocks
  empty-card admission and the proposer restart/attestation.
- **Blocked:** Production D.3c still needs Local's final G1 fixes + final commits + Linux matched suite,
  Writer R8, independent review, joint Tier-E acceptance, author report, coordinator signature under
  `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note (no production launch without them).
  Gate A host checks on TASL-2/TASL-7 need TASL-2 reachable and TASL-7 GPU free, and wait for the
  reviewed final commits and separate engineering authority; fresh post-signature proposer/watchdog
  attestations likewise. `compute/20261213-13` Ada half remains blocked on unsigned budget-pilot
  declaration pins / accepted seed block / Local runner integration. Reports already exist for
  `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute` request
  (watch for Local's final production-driver tip and the explicit Linux-matched-suite request, or a
  production launch-note/Gate A card); re-check TASL-2 reachability and TASL-7 foreign GPU occupancy
  before any host work (do not touch the foreign process); when TASL-2 returns, verify its
  uptime/scopes/checkouts/locks/evidence roots read-only; keep the standing pool watch; do not duplicate
  watchdog job b/c, launch-08 or proposer evidence (job b is terminal FAILED at 06:33Z and job c is
  DONE at 07:29Z).

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent, job
name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not attempt to
work around the TASL-2 timeout; preserved the assigned worktree's existing 318 `AD` + 2 `MM` staged
entries (320 tracked entries) and 669 prior untracked entries untouched (moved the round's own read
extraction to `$PAPERB_COMPUTE_STATE`); used a separate clean report worktree; read no credential/token
content.
