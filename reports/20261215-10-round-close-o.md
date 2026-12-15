# Compute round close — no runnable Compute card; TASL-2 still unreachable at 14:27Z; TASL-7 foreign GPU occupancy unchanged; deepthought has 0 `dwong` jobs and idle TITAN X cards; journal terminal reconciled

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`1771e1ab5e8c70c8ee1db7e64e2f45e7d3449eca`, latest card section "15 Dec ~10:45 — author says
'tasl7好了': re-check TASL-2 … and TASL-7 at once; report reachability, uptime/reboot time, GPU
state and whether our scopes, checkouts, locks and evidence roots survived (read-only). Do not
start anything."). **Round.** journal `PAPERB_COMPUTE_STATE/round.json` (`513b9c9897bc4bf6a2217dda25683aef`,
`2026-12-15T14:24:30+00:00`, `480` intents, `active_own_jobs=[]`); report worktree
`$PAPERB_COMPUTE_STATE/wt-report-round-close-o-20261215T1430Z` on branch
`compute-report-20261215-10-round-close-o` from `origin/coord/compute` `12cf684b6`
(`12cf684b657ba0b97a5bd901781e2e4294aa8167`). **Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`1771e1ab5e8c70c8ee1db7e64e2f45e7d3449eca`; `origin/coord/compute`
`12cf684b657ba0b97a5bd901781e2e4294aa8167`; `origin/coord/local`
`6b3eec03497deb8b870525156a483119af013c50`; `origin/coord/writer`
`5a17e4feacc94231351191dded057ecec8f18f48`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, an ancestor of
`origin/main` (published). The planning revision is byte-identical to `origin/main` for both ICML
plans, `canon/COMPUTE.md`, `canon/agents/compute/SOUL.md` and both runbooks (all six hashes identical;
`evidence/queue-state.txt`). `canon/README.md` differs because `main` has later 13 Dec
authority/runtime updates; the published `origin/main` README was read and governs. The
assigned worktree (`compute-20261209-round155` @ `b787b04b9`, 318 `AD` + 2 `MM` staged entries and
665 untracked entries, preserved untouched) was not modified for this deliverable; read-only
scratch created during reading was moved out to `$PAPERB_COMPUTE_STATE/rd-compute-513b9c-20261215T1430Z`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`, base
`origin/coord/coordinator` `1771e1ab5` / `origin/main` `25c9355c9`; next action: re-check TASL-2
and TASL-7 read-only (reachability, uptime/reboot, GPU state, surviving scopes/checkouts/locks and
evidence roots), reconcile journal/active-job state, keep the standing deepthought/ETP pool watch,
and report; start nothing.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** At round start and at the final fetch
  (`2026-12-15T14:28:47Z`), `origin/coord/coordinator` is `1771e1ab5` ("15:07 heartbeat"): Local
  is on production-driver round R11 (Local branch `local-20261215-02-d3c-production-driver` has
  later commits at `bd38a5cef` 15:15 CET and independent review R12 at `6c47432bb` 15:24 CET, not
  yet reflected in `origin/coord/local` `6b3eec034`); Writer's latest report
  `reports/20261215-01-r11-audit-check.md` on `origin/coord/writer` `5a17e4fea` (`for: local`)
  flags R11 audit-sharing discrepancies against unsigned R6 for Local and integrated review
  (independent R11 `4a9557fe4` ACCEPTED WITH MINORS against R5; integrated Tier-E remains
  REVISE). The newest Compute card remains `compute/20261213-10`; there is no `tasks/compute`
  card dated 20261214 or 20261215, no new runnable `for: compute` handoff exists in any 20261215
  report (the only recent `for: compute` reports are the 14 Dec budget-pilot seed/registry items
  already reported under `compute/20261213-13`), and the integrated Tier-E REVISE has no Compute
  item. No production launch, lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable at 14:27Z (no new evidence of recovery or reboot).** From the
  Mac, `ssh` to alias `tasl2` and to `dowling@100.120.160.70` (`BatchMode`,
  `ConnectTimeout=8`) both timed out (`ssh_rc=255`); ping lost 2/2 packets (100% loss);
  `tailscale ping` timed out (`ts_ping_rc=124`); `tailscale status` still lists the peer
  `100.120.160.70 tasl-2.tail01023.ts.net active; relay "lax", tx 3588 rx 0`. From TASL-7 at
  14:27Z, ping failed (`ping_rc=1`), TCP/22 timed out (`tcp22_rc=124`), and `tailscale ping`
  timed out (`ts_ping_rc=124`). Uptime/reboot time cannot be measured while the host is
  unreachable. Last verified pre-outage state was idle (launch-08 close-out); TASL-2 roots were
  not re-verified this round.
- **TASL-7 is reachable and has not rebooted; GPU is NOT empty.** At `2026-12-15T14:28:04Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`, proc uptime
  `711824.29 s`, `boot_id = afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `6.8.0-149-generic`,
  load `0.11 / 0.03 / 0.01`. RTX 4090 reports `24,564 MiB` total, `12,019 MiB` used, `0 %`
  utilization, driver `580.196.07`; **2 compute applications total 11,960 MiB** (foreign;
  count/memory only, not touched or named). Our matching processes: `0`; no tmux server; `0`
  own `d3c*` user scopes. All four `cpus-*.lock` files and `gpu0.lock` (0 B, mtime
  2026-12-14T17:57Z) are present; `gpu0.lock` was acquirable (`LOCK_FREE`), no own process holds
  it. Under the signed admission rule (`max_foreign_processes = 0`), TASL-7 is not admissible
  for a worker/proposer launch now.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived.** Present under
  `/home/dowling`: `r1_tracks`, `r1_trackp`, `r1_locks`, `r1_tracks/d3c_smoke_20261213a`
  (paper checkout `8d7b1a3e` clean, harness checkout `100dd560` clean),
  `r1_tracks/d3c_proposer_20261215a`, and
  `r1_tracks/d3c_watchdog_fix_suites_20261215b`/`c`. Proposer/launch-08 evidence hashes still
  match: `proposer-attestation.json` `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`,
  `adapter-argv.json` `011056d9…`, `gpu-lease.json` `3367a433…`, `release-record.json`
  `1d225e48…`; `release-token.txt` present mode `0600`, 65 bytes (content never read or printed).
  Watchdog job `d3c-watchdog-fix-suites-20261215c` has `DONE` (`D3C_WATCHDOG_FIX_SUITES_DONE
  2026-12-15T07:29:25Z`), root `SHA256SUMS` `c9d6a56d…`, and `suite/paper-compare.json`
  `261b254c07bf37b212dc3d111a95f958ff7c4be8b583c4934cdced0cd5e06865` matching the accepted
  receipt; job `b` remains the preserved failed attempt (`no DONE`). Disk `/home/dowling` 347 GiB
  available. No duplicate submission.
- **deepthought / ETP pool: 0 `dwong` HTCondor jobs, TITAN X cards idle, 30 other-user jobs
  running (left alone); journal has no active own job; no new submission or ID.** At
  `2026-12-15T14:28:07Z`: `condor_q -submitter dwong` 0 jobs and `condor_q` shows 0 `dwong` jobs
  (30 other-user jobs running, all left untouched); `condor_status -total` 642 slots
  (`9 Owner / 599 Claimed / 34 Unclaimed`); four GTX TITAN X at `0 MiB` (`0 %`, one at `2 %`);
  `compute_app_count=0`; only the long-known fake-llama fixture PID `3951598` (dwong, python3,
  since 23 Nov, not Paper B) present and left untouched; `/work` 640 GiB and `/ceph` 332 TiB
  available. Journal: 480 intents total (`463 submitted / 11 present / 6 absent`), 13 since
  `2026-12-15T00:00:00Z`, all terminal via terminal fields or named Compute reports; active own
  jobs: none. No new intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision and `origin/main`: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, `docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`,
`docs/r1/runbooks/BATCH_EXECUTION.md`, and `docs/r1/PLAN.md` §10 at `origin/main` (latest rows
through 15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); coordinator `STATE.md` through the 15:07
heartbeat (`1771e1ab5`), `AUTHOR.md` tail, task card `tasks/compute/20261213-10-d3c-launch.md`,
inherited takeover card `tasks/compute/20261126-00-takeover.md` (historical kit-c1/G.1b order
superseded by the live Compute queue; kit c1 is long closed), and recent Local/Writer reports. No
new Compute card or runnable handoff exists.

Sealed round evidence in `reports/20261215-10-round-close-o/evidence/` (manifest `SHA256SUMS`
seal `2e3df8cedcd0a1385f785b0c19a4349516c6071e2257bdbb2b4a3b811666a05e`;
`shasum -a 256 -c SHA256SUMS` passes 5/5):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `2ca16bda7ab672663df69a1674dc86fe99879e7bda7e7bf466dd63e82c7e5622` | Mac SSH alias/IP timeout, ping 100% loss, tailscale ping timeout, tailscale status peer line; TASL-7 ping/TCP22/tailscale ping failures (14:27Z) |
| `tasl7-state.txt` | `a120ba93ddfdfc203d523a14faf021c5b566a0e7e89ba52590c4e102d9bb3a5b` | TASL-7 read-only state: uptime/boot_id, GPU totals, 2 foreign apps / 11,960 MiB aggregate, zero own processes/scopes, tmux none, locks present + `LOCK_FREE`, surviving paths, clean checkouts, proposer evidence hashes, watchdog job c DONE/b no DONE, disk 347 GiB (14:28Z) |
| `deepthought-state.txt` | `d44fef48505a755beeb9774db80a10c971432edc584e998e7b60c0d97097fef8` | `condor_q` 0 dwong/30 other-user running, `condor_status -total` 642 slots, TITAN X idle, zero compute apps, known fixture PID 3951598, `/work` 640 GiB / `/ceph` 332 TiB free (14:28Z) |
| `journal-summary.json` | `2f6dd905ad450f85a9e9a1a9d643910a4a19d4c89f8a6b6ca02050c05fd28ef0` | Round/time, 480 intents, status counts, 13 on 15 Dec, terminal reconciliation, active own jobs none |
| `queue-state.txt` | `b58cb550fc2b98eadab46260488b0ee38feb56f6114077b1c282a86a7287d984` | Ref SHAs, planning-vs-main identity/ancestry, holder, coordinator STATE header and latest current section, cards, handoff scan (none for compute on 20261215), peer report state, assigned worktree state (14:28Z) |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this read-only state report
  (`review verdict: not applicable — no code/deliverable`). No new remote submission, journal
  intent or job ID.
- **Required hashes:** report evidence seal
  `2e3df8cedcd0a1385f785b0c19a4349516c6071e2257bdbb2b4a3b811666a05e`; watchdog-job reconciliation
  hashes `paper-compare.json` `261b254c…` and root `SHA256SUMS` `c9d6a56d…`; prior accepted
  deliverables remain untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog
  commit `8f137627…`, sha256 `9f76088f…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought has 0 `dwong` HTCondor jobs and idle
  TITAN X cards (30 other-user jobs running, untouched); `/work`/`/ceph` available. TASL-7 is
  **not** empty/admissible (2 foreign apps, 11,960 MiB; no own job/lease); TASL-2 is unreachable
  (last verified idle). Ada was not probed (no job intended).
- **Running elsewhere (ours/peers):** none of ours. Local is on production-driver round R11
  (Local branch `local-20261215-02-d3c-production-driver` @ `bd38a5cef`, 15:15 CET; independent
  review R12 @ `6c47432bb`, 15:24 CET); `origin/coord/local` latest report `6b3eec034` (13:20
  CET) says `local/20261215-02` delivered at `1e7ea0d32` with no runnable Local card. Writer
  `origin/coord/writer` `5a17e4fea` (15:11 CET) reports R11 audit discrepancies against unsigned
  R6 for Local and integrated review (R11 review `4a9557fe4` ACCEPTED WITH MINORS against R5;
  integrated Tier-E remains REVISE). TASL-2 outage blocks D.3c production host work and Local's
  remote TASL-2 test lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission and the
  proposer restart/Gate A.
- **Blocked:** Production D.3c still needs Local's corrected driver / R6, fresh integrated Tier-E,
  coordinator signature under `R1-COORDINATOR-EXPERIMENT-AUTHORITY`, and a separate launch note
  (no production launch without them). `compute/20261213-13` Ada half remains blocked on unsigned
  budget-pilot declaration pins / accepted seed block / Local runner integration. Reports already
  exist for `compute/20261213-11`, `-12`, `-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request (watch for the coordinator's disposition after Local's corrected production driver,
  Writer's R11 findings, and a new production pre-declaration, plus a separate launch note);
  re-check TASL-2 reachability and TASL-7 foreign GPU occupancy before any host work (do not
  touch the foreign process); when TASL-2 returns, verify its uptime/scopes/checkouts/locks/
  evidence roots read-only; keep the standing pool watch; support Local TASL-2 test runs only on
  request.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission, intent,
job name or remote ID; did not touch or name foreign GPU processes beyond count/memory; did not
attempt to work around the TASL-2 timeout; preserved the assigned worktree's 318 `AD` + 2 `MM`
staged entries and 665 untracked entries untouched; used a separate clean report worktree and
moved my own read-only scratch copy out of the assigned worktree.
