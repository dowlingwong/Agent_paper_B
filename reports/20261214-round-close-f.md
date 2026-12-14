# Compute round close (14 Dec, round f) — no new submission; RT matched suite still running; launch-06 prep ready for G6-2

**Round bases at start.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `e581e82f2964ad09e56332aa44b049373c928611` (Gate B ACCEPT on the
launch-06 draft; remaining sequence G6-1..G6-3); `origin/coord/compute`
`0e83ccbd7eaba27acbb82078f100065e4e6c1e92` at start. No `main` change.

## Task taken

`compute/20261213-10` (D.3c engineering smoke), continuation only — verify the running
`d3c-route1-rt-20261214a` job and the preconditions for the coordinator's G6-1..G6-3 sequence.
No new remote job, intent, lease, GPU worker, proposer, sidecar, campaign or protected read was
started this round.

## Verified state (read-only)

- **G6-1 dependency still running.** `d3c-route1-rt-20261214a` on TASL-2 (tmux pane pid
  `2539938`; root `/home/dowling/r1_tracks/d3c_route1_rt_20261214a`): paper base/tip suites
  finished `14:04:50Z` / `14:15:03Z` (PASS, 0 new / 0 missing FAILED/ERROR ids; receipt
  `361eb8c4…` already reported). `harness-base` started `14:15:03Z`, still running at
  `15:17:25Z` with active pytest PID `2643273` and `test_synthetic_smoke0` worker children
  (`2684532`/`2684533`); `harness-base.log` at 41 % (`570` bytes, periodic flush).
  `harness-tip` not started; `DONE`, `d3c_route1_rt_20261214a.exit` and
  `suite/compare.json` are absent. The earlier superseded/duplicate suite jobs remain stopped
  with their partial state preserved. **Do not resubmit the rt job.**
- **TASL-7 idle.** At `15:14:53Z`: no tmux server, no llama-server/adapter/sidecar process, GPU
  `48 MiB / 24,564 MiB`, no compute apps. This is an observation only — no lease or proposer
  was started (G6-2 requires the PLAN row on main first).
- **TASL-2 launch-06 preconditions.** GPU idle (`394 MiB`, no compute apps); launch-06 driver
  scope (`d3c-smoke-launch06-driver-20261214a`) and worker scope
  (`d3c-smoke-worker-launch06-20261214a`) alive, tmux `-L d3c-l06` main session alive; the
  `launch-06` attempt root is absent. Draft launch binding from the prior round remains at
  `runtime-06.json` `7444eebb…`, `launch-06.json` `c061c881…`, addendum G draft `5a388239…`
  (`/home/dowling/r1_tracks/d3c_smoke_20261213a/launch-binding/launch06/`), with the known
  draft limitation that it binds the launch-05 proposer attestation `f2a4558f…` for static
  checks only.
- **Pool and Ada (read-only).** `deepthought` `condor_q -allusers` at `15:17:05Z`: 1 running
  foreign job `760341.0` (`friemer`), 0 ours, 0 idle/held; `condor_status`: 9 Owner / 25
  Unclaimed, `CUDADeviceName` still `undefined` (no usable batch GPU). Ada at `15:17:22Z`:
  cards 3, 4, 5, 6 empty (`5 MiB` used each); cards 0, 1, 2, 7 carry foreign processes. No
  reservation.

## Idle, running elsewhere and blocked

- **Running elsewhere (ours):** only `d3c-route1-rt-20261214a` (TASL-2). Its journal intent
  remains `submitted` with key `d3c-route1-rt-20261214a`; no duplicate exists.
- **Idle:** TASL-7, TASL-2 GPU, Ada, deepthought/ETP for Paper B; no local test job.
- **Blocked — G6-1:** waits for `d3c-route1-rt-20261214a` terminal (`DONE`, `.exit`,
  `suite/compare.json`, `SHA256SUMS`) and the harness compare (base `100dd560` vs tip
  `51c4a169`; 0 new FAILED/ERROR ids required). Any new id is a STOP.
- **Blocked — G6-2:** waits on G6-1, the coordinator's merge of `d50ef40e` to `main`, and the
  published `R1-D3C-ROUTE1-SUPERSESSION` row. Only after the row is on `main`: start a fresh
  TASL-7 proposer, re-bind attestation/identity/adapter argv and derived hashes, regenerate
  `run-launch-06.sh`, rerun Gate A on the final bytes, report hashes for diff-only Gate B,
  then launch-06 only on the explicit go.
- **Blocked — `compute/20261213-13`:** budget-pilot declaration still unsigned with all pin
  fields; Local's production runner is at a reviewed STOP. No Ada service runs started.
- **Done on the queue:** `-14/-15/-16/-17/-18/-19/-20/-90` and the earlier `-13` metadata and
  seed-table recheck. No other runnable Compute card exists on `origin/coord/coordinator` at
  `e581e82f2`.

## What the next round should check

1. `d3c-route1-rt-20261214a` terminal: `DONE`, `.exit`, `suite/harness-base.log`,
   `suite/harness-tip.log`, `suite/compare.json`, root `SHA256SUMS`; copy logs and report both
   paper and harness compare.json. Expected harness duration from the prior `100dd560` run is
   about 1 h 12 min per side.
2. `origin/coord/coordinator` and `origin/main` for the coordinator's G6-1-driven merge of
   `d50ef40e` and the published `R1-D3C-ROUTE1-SUPERSESSION` row. Do not start the TASL-7
   proposer or rebind launch-06 before that row is on `main`.
3. Keep the `launch-06` root absent; check TASL-7 card emptiness and both TASL-2 scopes again
   immediately before the fresh proposer start, and record the intent before that submission.

Branch: `compute-report-20261214-round-close-f` (pushed; fast-forward to `origin/coord/compute`
carries this report).
