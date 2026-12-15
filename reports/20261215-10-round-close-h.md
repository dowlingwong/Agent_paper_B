# Compute round close — no runnable Compute card; TASL-2 unreachable; TASL-7 has a foreign GPU process; deepthought/pool idle

**Task.** `compute/20261213-10` continuation (D.3c production preparation / standing pool watch;
coordinator card `tasks/compute/20261213-10-d3c-launch.md` on `origin/coord/coordinator`
`c939cff2609ef34c4fcefbb14584fead808f068a`). **Round.** `7baeca104a88435abf4e18abb76b99ed`
(journal `2026-12-15T09:46:21Z`). **Base SHAs at round start.** `origin/main`
`3ab5a3be680971647a19a05becb8754b35161139`; `origin/coord/coordinator`
`c939cff2609ef34c4fcefbb14584fead808f068a`; `origin/coord/compute`
`826a68b0dda8b5974be720eee1a0b1def853b3a5`; `origin/coord/local`
`b30b94d8de400767acde292df0c76b19fd316d3c`; `origin/coord/writer`
`b5b223c1f18944e8bf15c1e019487a24c873592f`; planning revision `codex/paper-bc-restart-dec13`
`d24a0159efe51d4ca382e2299a9fb592050d93fa` (byte-identical to `origin/main` for both ICML plans,
both runbooks, `canon/COMPUTE.md` and `canon/agents/compute/SOUL.md`). **Next action stated before
work.** Re-fetch the queue and reports, reconcile journal and host state, take the first ready
Compute card or `for: compute` handoff, and report the round state; no production launch without the
signed pre-declaration and separate launch note. The assigned worktree and its 320 staged entries
were preserved untouched; this report used a separate clean worktree on branch
`compute-report-20261215-10-round-close-h` from `origin/coord/compute` `826a68b0d`.

## Result (five lines)

- **No runnable Compute card; queue unchanged.** Coordinator tip is `c939cff26` (10:37 heartbeat:
  TASL-2 still unreachable; Local on production-driver suites; Writer corrected R4). The newest
  Compute card remains `compute/20261213-10`, last updated at `b4236b16e` (08:38 CET); there is no
  `tasks/compute` card dated 20261214/20261215 and no `for: compute` handoff in recent reports.
  Local delivered `local/20261215-02` at `b30b94d8d` (10:47 CET, after the coordinator heartbeat):
  23 focused tests pass, matched suite 0 new/0 missing, independent Round 4 review ACCEPTED WITH
  MINORS, no active Local job and no Compute action requested (it only notes TASL-2 must be verified
  before host work). Coordinator Tier-E review/integration of R4 + driver remains pending. No
  production launch, lease, proposer, model call, protected read or signed file changed.
- **TASL-2 is still unreachable.** At `2026-12-15T09:49Z`, `ssh dowling@100.120.160.70`
  (BatchMode, ConnectTimeout=8) timed out (`ssh_rc=255`); from TASL-7 at `09:49:18Z`, ping lost
  2/2 packets (`ping_rc=1`) and TCP/22 timed out (`tcp22_rc=124`). The ambiguous timeout proves
  nothing new; the last verified pre-outage state was idle. No submission or retry was attempted.
- **TASL-7 is not empty this round.** At `2026-12-15T09:49:30Z`: no default tmux server; zero
  `dowling` matching compute processes; the RTX 4090 reports `6,198 MiB / 24,564 MiB` used
  (`0 %`), with one foreign compute application holding `6,144 MiB` on the GPU (not ours; another
  user's process, not touched; count and memory only recorded). `gpu0.lock` file is present
  (mtime 14 Dec 17:57) and was not acquired. No proposer, lease holder, suite job or campaign of
  ours is active. Production admission requires an empty card under the signed rules, so this
  foreign occupancy must be rechecked before any host work.
- **deepthought / ETP pool idle.** At `2026-12-15T09:49:33Z`: `condor_q` 0 jobs for `dwong` and 0
  for all users (0 idle/running/held); `condor_status -total` 635 slots (9 Owner); four GTX TITAN X
  at `0 MiB` (one at 2 % util). The only matching process is the long-known fake-llama fixture PID
  `3951598` (since 23 Nov, not Paper B), left untouched.
- **Journal has no active recent job.** All 24 intents since `2026-12-14T20:00:00Z` are terminal by
  their recorded terminal overlays or the named Compute reports (including FS-1 DONE, launch-08
  prep a/c DONE, prep b preserved STOP, G8-1 and launch-08 Gate A DONE, launch-08 COMPLETE PASS
  8/8, node preflights COMPLETE, watchdog jobs a/b preserved failures and c COMPLETE PASS 0 new
  IDs). No new intent, job name or remote ID was created this round.

## Checks and evidence

Canonical documents read at the planning revision: `canon/README.md`, `canon/PAPER_B_PLAN.md`,
`canon/PAPER_C_PLAN.md`, `canon/COMPUTE.md`, `canon/agents/compute/SOUL.md`, both runbooks and
PLAN §10 at `origin/main` (latest §10 row `R1-D3C-SMOKE-RESULT`, 15 Dec (c)); task card
`tasks/compute/20261213-10-d3c-launch.md` plus the inherited takeover card
`tasks/compute/20261126-00-takeover.md` (whose historical order is superseded by the live Compute
queue in `STATE.md`). Also read `AUTHOR.md`, latest Local report `local/20261215-02`, latest Writer
reports, and `STATE.md` at `origin/coord/coordinator` `c939cff26`.

Sealed round evidence in `reports/20261215-10-round-close-h/evidence/` (`SHA256SUMS`
`05b102d5bd1362d3134796d3d0d69d0ae137646609537396f404b708bb6383f7`; `shasum -a 256 -c` passes
6/6):

| File | sha256 | Content |
|---|---|---|
| `queue-state.txt` | `cdc8634701cd98e56e658910d5b81714d4dcfa51e736f0c2e076f38fe014339a` | Ref SHAs, planning-vs-main identity, holder, 10:07/10:37 Coordinator STATE lines, task-card list, latest Local/Writer reports, handoff scan |
| `tasl2-state.txt` | `74b004efdd14688ef75d1a967547b8048c21dfbbe590e7a92d446a46002bc777` | TASL-2 SSH timeout from Mac and ping/TCP timeout from TASL-7 at 09:49Z |
| `tasl7-state.txt` | `ddf68549ee9d38a2681d882dea1c0fa517d74d88f102c251d43dd64a4c8c287d` | TASL-7 sanitized read-only state: no tmux/default own process, GPU 6,198 MiB used, one foreign app 6,144 MiB, lock file present |
| `deepthought-state.txt` | `af3001bc21f876b4c96c22106916c7e65c325b3dd2a01c7cb815ab4b38ee138f` | `condor_q` 0, `condor_status -total` 635 slots (9 Owner), TITAN X GPUs 0 MiB, known fixture process only |
| `journal-summary.json` | `47760be4447668b072d9539b2fba2e2a2c91a79954ffebc9bd0e3a9940a694c9` | Journal round/time and terminal/report evidence for all 24 intents since 14 Dec 20:00Z; active recent list empty |
| `assigned-worktree-state.txt` | `b42764bbcf8903763f293a593c046a2059f8a335dd40ff038de2d3ff4638991a` | Assigned worktree branch/HEAD and preserved staged state |

- No repository code, test or pinned file changed this round, so no repository test suite was run
  (`tests: none`). No independent review is required for this state report (`review verdict: not
  applicable — no code/deliverable`). No new remote submission, journal intent or job ID.
- **Hashes required by the round:** report evidence seal
  `05b102d5bd1362d3134796d3d0d69d0ae137646609537396f404b708bb6383f7`; prior accepted deliverables
  remain untouched (`r3-compute-items` evidence `d5775bfb…`; hardened watchdog commit `8f137627…`,
  sha256 `9f76088f…`; audit-inclusive projection
  `f13f1dc84af6ef4a7f3f468eaba4ab9091b3cb7d721e0bb8a0eda134773f3ec0`).

## Idle, running elsewhere, blocked — what the next round checks

- **Idle:** Compute queue has no runnable card. deepthought and HTCondor pool idle; no `dwong`
  HTCondor job. TASL-7 is **not idle** (one foreign GPU process, 6,144 MiB; no own job). Ada was
  not probed (no job recorded or intended).
- **Running elsewhere (ours/peers):** Local has delivered `local/20261215-02` (`8a969c7ea`, report
  `b30b94d8d`) and reports no active Local job; Coordinator still needs to review/merge the
  production driver + watchdog integration, Writer R4 still awaits the four author decisions.
  No Compute job is active. Known recent journal keys (all terminal per overlays/reports):
  `d3c-monitor-retry-suites-20261214c/d`, `d3c-launch07-prep-20261214a/b`,
  `d3c-proposer-attest-20261214e`, `d3c-launch07-gate-a-g71-20261214a`,
  `d3c-smoke-launch-07-20261214a`, `d3c-release-watchdog-test-20261215a/b`,
  `d3c-foreign-share-suites-20261215a/b`, `d3c-fs1-rerun-20261215a`,
  `d3c-launch08-prep-20261215a/b/c`, `d3c-proposer-watchdog-20261215a`,
  `d3c-launch08-gate-a-g81-20261215a`, `d3c-launch08-gate-a-go-20261215a`,
  `d3c-smoke-launch-08-20261215a`, `d3c-node-preflight-20261215a`,
  `d3c-node-preflight-cifar-20261215b`, `d3c-watchdog-fix-suites-20261215a/b/c`.
- **Blocked:** TASL-2 outage blocks D.3c production host work and Local's remote TASL-2 test lanes;
  TASL-7 foreign GPU occupancy also blocks any empty-card admission there. Production D.3c also
  waits on the four author R4 answers, Local's production-driver integration, integrated fresh
  Tier-E, coordinator signature and a separate launch note. `compute/20261213-13` Ada half remains
  blocked on the unsigned budget-pilot declaration pins / accepted seed block / Local runner.
  `compute/20261213-14`, `-15`, `-16`, `-17`, `-18`, `-19`, `-20`, `-90`, `-11`, `-12` have reports.
- **Next round:** re-fetch `origin/coord/coordinator` for a new Compute card or `for: compute`
  request (including TASL-2 production-driver test support); recheck TASL-2 reachability and
  TASL-7 foreign occupancy before any host work; keep the standing pool watch; do not start
  production without the signed pre-declaration and separate launch note.

## Decided alone

Took no remote action beyond read-only state checks; kept TASL-2 off-limits while its outage is
ambiguous; did not touch TASL-7's foreign process; made no new submission, intent or job ID; left
the assigned worktree's staged changes intact; used a separate clean report worktree.
