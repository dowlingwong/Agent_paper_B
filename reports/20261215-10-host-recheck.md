# `compute/20261213-10` — read-only host re-check: TASL-2 still unreachable; TASL-7 reachable but GPU occupied by a foreign process (2 apps / 11,946 MiB); our TASL-7 artifacts survived

**Task.** `compute/20261213-10` continuation, coordinator card
`tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`1671894b1377aca2b5e38803aebfaf1230f5baf9`, section
"15 Dec ~10:45 — author says 'tasl7好了': re-check TASL-2 (unreachable since ≈08:41Z)
and TASL-7 at once; report reachability, uptime/reboot time, GPU state and whether
our scopes, checkouts, locks and evidence roots survived (read-only). Do not start
anything." **Engineering/state check only; no launch, lease, proposer, model call,
protected read or remote submission occurred.**

**Base SHAs at round start.** `origin/main`
`25c9355c9397dbaee27ee41f5073632fd9524faf`; `origin/coord/coordinator`
`1671894b1377aca2b5e38803aebfaf1230f5baf9`; `origin/coord/compute`
`502bbe983118e7c649befbe5b22a33655b57505c`; `origin/coord/local`
`8b8c9694209521693c6f88461e1c0621b7717f6f`; `origin/coord/writer`
`897e49b6869984457d9113a694321ac5d2abac6d`; planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`
(byte-identical to `origin/main` for both ICML plans, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md` and both runbooks). The assigned worktree
(`compute-20261209-round155` @ `b787b04b9`, 320 staged entries) was preserved
untouched; this report used the separate clean worktree
`$PAPERB_COMPUTE_STATE/wt-report-hostrecheck-20261215T1026Z` on branch
`compute-report-20261215-10-host-recheck` from `origin/coord/compute`
`502bbe983`.

**Task ID, base SHA, next action stated before work.** `compute/20261213-10`,
base `origin/coord/coordinator` `1671894b1` / `origin/main` `25c9355c9`; next
action: answer the 15 Dec ~10:45 re-check card read-only (reachability,
uptime/reboot, GPU, scopes/checkouts/locks/evidence roots), keep the standing
deepthought/ETP pool watch, and report; start nothing.

## Result (five lines)

- **TASL-2 is still unreachable at 10:22–10:23Z (no new evidence of reboot or recovery).**
  From the Mac, `ssh dowling@100.120.160.70` (BatchMode, ConnectTimeout=8) timed out
  (`ssh_rc=255`) at `2026-12-15T10:22:59Z` (and at `10:22:10Z`); from TASL-7 at
  `10:23:09Z`, ping `100.120.160.70` lost 2/2 packets (`ping_rc=1`), TCP/22 timed out
  (`tcp22_rc=124`), and `tailscale ping` timed out with no reply; no TASL-2 peer line
  appeared in `tailscale status`. **Uptime/reboot time cannot be measured while the host
  is unreachable**; the ambiguous timeout proves nothing new. Last verified pre-outage
  state (launch-08 terminal check at `04:37Z`, node preflight jobs terminal at
  `05:16Z`/`05:19Z`; first observed SSH timeout `~05:28–05:30Z` per the production-binding-table
  report; Coordinator STATE records ≈08:41Z): no driver/sidecar/worker process, GPU
  `394 MiB / no apps`, `gpu0.lock` `LOCK_FREE`, scopes
  `d3c-smoke-launch08-driver-20261215a.scope` and `d3c-smoke-worker-launch08-20261215a.scope`
  unchanged, and outer tmux pane `3405730` (`sleep 86400`) preserved for observability.
  TASL-2 evidence roots (smoke attempt root, suite roots, node-preflight roots) are
  therefore **not re-verified this round**.
- **TASL-7 is reachable and has not rebooted.** At `2026-12-15T10:22:51Z`:
  hostname `TASL-7`, user `dowling`, `uptime -s = 2026-12-07 00:44:20`,
  `/proc/uptime = 697111.58 s` (≈8.07 days), `boot_id =
  afe8302b-94e4-4026-a8d1-3d4360c5c647`, kernel `Linux 6.8.0-149-generic x86_64`,
  load `0.45 / 0.26 / 0.20`. No reboot since 7 Dec; TASL-7 stayed reachable.
- **TASL-7 GPU is NOT empty this round (foreign occupancy, not ours).** At `10:22:51Z`
  the RTX 4090 reports `24,564 MiB` total, `12,005 MiB` used, `0 %` utilization
  (driver `580.196.07`); `nvidia-smi` shows **2 compute applications, total
  `11,946 MiB`**, aggregate owner `foreign_apps=2 foreign_memory_MiB=11946` (PIDs and
  foreign process names deliberately not recorded). **Our matching processes: 0**; no
  tmux server (`no server running on /tmp/tmux-1011/default`; stale socket file only);
  no `systemctl --user` or system `d3c`/`smoke`/`launch` scopes; no proposer, adapter,
  watchdog, lease holder or suite process. `gpu0.lock` exists (mtime `14 Dec 17:57`)
  and was acquirable (`LOCK_FREE`); all `cpus-*.lock` files present. Per the signed
  admission rules (`max_foreign_processes = 0`), **TASL-7 is not admissible for a
  worker/proposer launch right now**; the foreign processes were not touched.
- **Our TASL-7 locks, checkouts, scopes and evidence roots survived.** Present:
  `/home/dowling/r1_tracks`, `/home/dowling/r1_trackp`, `/home/dowling/r1_locks`
  (`gpu0.lock`, `cpus-0-3.lock`, `cpus-4-7.lock`, `cpus-12-15.lock`,
  `cpus-16-31.lock`), `/home/dowling/r1_tracks/d3c_smoke_20261213a` with `paper`
  (git HEAD `8d7b1a3e`) and `harness` (git HEAD `100dd560`; both clean, no status
  entries in the first 5 lines), `d3c_proposer_20261215a`, and
  `d3c_watchdog_fix_suites_20261215c`. The proposer evidence root
  `/home/dowling/r1_tracks/d3c_proposer_20261215a/proposer/` survived with all bound
  hashes matching the published launch-08 final evidence: `proposer-attestation.json`
  `4c36d3f5…`, `proposer-identity.json` `3ef1bbfd…`, `adapter-argv.json`
  `011056d9…`, `gpu-lease.json` `3367a433f34573052221dac4b90ea7ae7af6044b3032df603938a4f17de69796`,
  `release-record.json` `1d225e48191e1b526f2e34612185d57d68d2453990d9b46a9284b0ec36a37b6c`;
  `release-token.txt` present mode `0600`, 65 bytes (content never read/printed).
  The host's internal `proposer/SHA256SUMS` has one stale entry for `gpu-lease.json`
  (`e26f856d…`); the same stale entry is already in the published launch-08 evidence
  copy `proposer/SHA256SUMS.root`, while the current `gpu-lease.json` matches the
  published final evidence hash `3367a433…` above — **pre-existing, no change since
  launch-08 and not a new defect**. Expected TASL-2-only roots
  (`d3c_smoke_20261213b`, foreign-share/dummy/fs1 roots) are not on TASL-7, as before.
- **deepthought / ETP pool idle; journal has no active job; no new submission or ID.**
  At `10:23:55Z` deepthought: `condor_q -submitter dwong` 0 jobs and `condor_q` 0 jobs
  for all users; `condor_status -total` 731 slots (`9 Owner / 679 Claimed / 39
  Unclaimed / 4 Drain`); four GTX TITAN X at `0 MiB`; `compute_apps=0`; only the
  long-known fake-llama fixture PID `3951598` (since 23 Nov, not Paper B), untouched.
  Journal: 480 intents total, 24 since `2026-12-14T20:00:00Z`, 13 on 15 Dec, all
  terminal by recorded overlays or the named Compute reports (FS-1 DONE, launch-08
  prep a/c DONE, b preserved STOP, G8-1/Gate A DONE, launch-08 COMPLETE PASS, node
  preflights COMPLETE, watchdog suite a/b preserved failures and c COMPLETE PASS,
  monitor-retry d terminal, launch-07 prep b STOP/terminal); no new intent, job name
  or remote ID created this round. No Compute production launch, lease, model call or
  protected read occurred.

## Checks and evidence

Canonical documents read at the planning revision: `canon/README.md`,
`canon/PAPER_B_PLAN.md`, `canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`,
`canon/agents/compute/SOUL.md`, both runbooks and PLAN §10 at `origin/main` (through
15 Dec (d) `R1-D3C-PRODUCTION-AUTHOR-RULINGS`); task card
`tasks/compute/20261213-10-d3c-launch.md` (latest 15 Dec ~10:45 section) and takeover
card `tasks/compute/20261126-00-takeover.md`; latest peer reports including
`local/20261215-02` (final tip `ee61745c3`, R5 accepted with minors) and
`writer/20261215-01`; no new Compute card or runnable `for: compute` handoff exists.

Sealed round evidence in `reports/20261215-10-host-recheck/evidence/`
(manifest `SHA256SUMS` seal
`ef0fe98b7d482ac0e27054109936941faf04201069f1a083acfeb7df7ac2fffc`;
`shasum -a 256 -c SHA256SUMS` passes 6/6):

| File | sha256 | Content |
|---|---|---|
| `tasl2-state.txt` | `99df38dea1ab27e86c4c27933ddeeba0ba268a7ef87a52d018010099960d682c` | Mac SSH timeout to `100.120.160.70:22` (and unresolved `portal_zhixu` alias from Mac), TASL-7 ping/TCP/`tailscale ping` timeout, no TASL-2 peer line |
| `tasl7-state.txt` | `e5edddb42539533f7b026822a8f0a47c4136777abcdf292420e1018dbd429c8d` | TASL-7 read-only state: uptime/boot_id, GPU totals, foreign apps count/memory only, our process/tmux/scope counts, locks, paths, checkout HEADs, proposer evidence hashes and internal-seal note |
| `deepthought-state.txt` | `fffe076c8a1664cfd0de70df219f998b596cef9668c7dc068625c56e29063fa9` | `condor_q`, `condor_status -total`, TITAN X GPU/apps, known fixture process |
| `journal-summary.json` | `be00742a4a4b913968fe8baa20fbe44d141a64a3ae7febfdb61260abce78799f` | Journal round/time and per-intent terminal/report evidence; active list none |
| `queue-state.txt` | `779e9fbba62d557ccf00b13c735c4e442ce8c7d2cc623b1d14befedaeafe93a3` | Ref SHAs, planning-vs-main identity, card tail, recent Local/Writer reports, handoff scan |
| `assigned-worktree-state.txt` | `cb37cb1f5c8a5bed98128881f007915bfbe4becea3d20e168c86e32ff4ba1eeb` | Assigned worktree branch/HEAD and preserved staged state |

- No repository code, test or pinned file changed this round, so no repository test
  suite was run (`tests: none`). No independent review is required for this read-only
  state report (`review verdict: not applicable — no code/deliverable`).
- **Required hashes:** evidence seal
  `ef0fe98b7d482ac0e27054109936941faf04201069f1a083acfeb7df7ac2fffc`; TASL-7
  proposer evidence hashes as listed above; prior accepted deliverables remain
  untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog commit
  `8f137627…`, sha256 `9f76088f…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** deepthought and HTCondor pool idle (no Paper B job); no active Compute job.
  TASL-7 is **not** idle/admissible (2 foreign compute applications, 11,946 MiB; no own
  job/lease); TASL-2 unreachable (last verified idle).
- **Running elsewhere (ours/peers):** none of ours. Local `local/20261215-02` is
  delivered (`ee61745c3`; R5 accepted with minors; no active Local job; coordinator
  Tier-E review/merge of R4 + driver pending); Writer `writer/20261215-01` delivered R5;
  Coordinator to record R4/driver and issue fresh Tier-E → signature → separate launch
  note.
- **Blocked:** TASL-2 outage blocks D.3c production host work and Local's remote TASL-2
  test lanes; TASL-7 foreign GPU occupancy also blocks empty-card admission there.
  Production D.3c waits on coordinator Tier-E/integration, signature and a separate
  launch note (no production launch without them). `compute/20261213-13` Ada half
  remains blocked on the unsigned budget-pilot declaration pins / accepted seed block /
  Local runner. `compute/20261213-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`,
  `-11`, `-12` have reports.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or
  `for: compute` request; re-check TASL-2 reachability and TASL-7 foreign GPU occupancy
  before any host work (TASL-7 may clear if the foreign process exits; do not touch it);
  keep the standing pool watch; do not start production without the signed
  pre-declaration and separate launch note.

## Decided alone

Performed read-only checks only; started nothing on any host; made no remote submission,
intent, job name or remote ID; did not touch or name foreign GPU processes beyond the
count/memory aggregate; did not attempt to work around the TASL-2 timeout; preserved
the assigned worktree's 320 staged entries untouched; used a separate clean report
worktree.
