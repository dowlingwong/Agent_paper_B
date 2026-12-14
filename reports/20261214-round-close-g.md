# Compute round close (14 Dec, round g) — no new submission; RT harness-tip suite still running; launch-06 prepared, G6-1 pending

**Round bases at start.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `c3a56bd05a333592c4d314b8f628eeabac9b2e23` (heartbeat 16:37;
Gate B ACCEPT on the launch-06 draft at `e581e82f2`); `origin/coord/compute`
`3ddbf83e295a7bb342266320a9ac65226758baeb` at start. No `main` change during the round.
Read the current canon (`canon/README.md`, `PAPER_B_PLAN.md`, `PAPER_C_PLAN.md`, `COMPUTE.md`,
`canon/agents/compute/SOUL.md`), the planning revision named by the coordinator card
(`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`, plans/runbooks on
`main` identical; only README/coordinator SOUL differ and REMOTE_STORAGE_PROTOCOL is absent there),
`docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md`, `BATCH_EXECUTION.md`, current PLAN §10
through 14 Dec (e), `STATE.md` and the relevant task cards.

## Task taken

`compute/20261213-10` (D.3c engineering smoke), continuation only — verify the running
`d3c-route1-rt-20261214a` job (G6-1), verify launch-06 preparation state and the TASL-7/TASL-2
preconditions for the coordinator's G6-1..G6-3 sequence. No new remote job, intent, lease, GPU
worker, proposer, sidecar, campaign or protected read was started this round. No deliverable branch
is created beyond this round-close report branch; existing work is preserved.

## Verified state (read-only, 2026-12-14T15:49–15:50Z)

- **G6-1 dependency still running.** `d3c-route1-rt-20261214a` on TASL-2 (tmux pane pid
  `2539938`, root `/home/dowling/r1_tracks/d3c_route1_rt_20261214a`, journal intent key
  `d3c-route1-rt-20261214a` still `submitted`, no duplicate): paper base `8d7b1a3e` / tip
  `d50ef40e` PASS with 0 new / 0 missing FAILED/ERROR ids (receipt `361eb8c4…` already reported).
  `harness-base` (base `100dd560`) finished: `69 failed, 1027 passed, 10 skipped, 1 error,
  42 subtests passed in 4565.93s (1:16:05)`. `harness-tip` (tip `51c4a169`) started
  `2026-12-14T15:32:47Z`, active pytest PID `2694058`, at `41 %` (`harness-tip.log` last
  progress `[ 41 %]`, 15:50Z) with active `test_synthetic_smoke0` worker children. `DONE`,
  `d3c_route1_rt_20261214a.exit` and `suite/compare.json` are absent. **Do not resubmit.**
- **TASL-7 idle.** At `15:50:00Z`: no tmux server, no llama-server/adapter/sidecar process,
  GPU `48 MiB / 24,564 MiB`, no compute apps, `gpu0.lock` held by no process (`fuser` empty).
  Observation only — no lease or proposer was started (G6-2 requires the PLAN row on `main` first).
- **TASL-2 launch-06 preconditions.** GPU idle (`394 MiB`, no compute apps). Launch-06 driver
  scope (`d3c-smoke-launch06-driver-20261214a`) and worker scope
  (`d3c-smoke-worker-launch06-20261214a`) alive, tmux `-L d3c-l06` main session alive
  (pane pid `2663295`); launch-06 attempt root is **absent**. The launch-05 driver/worker scopes
  and worker scope `d3c-smoke-worker-d3c-smoke-20261213b` are also still alive (unchanged from the
  prior round). Launch-06 prep root `/home/dowling/r1_tracks/d3c_launch06_prep_20261214a` is
  DONE (`2026-12-14T14:41:04Z`, Gate A rerun2 `2026-12-14T14:42:25Z`): focused lanes passed with
  0 skips, final-fixture `e5397adb…`, launch-fixture `b5e55cae…`, matched suite `361eb8c4…`,
  prior-attempts-v6 `425a555e…`, runtime-06 `7444eebb…`, launch-06 `c061c881…`, addendum G draft
  `5a388239…`, Gate A PASS (static, dry walk, fork+join probe, 8/8 full 4-arm stub rehearsal,
  tamper + extra-symlink refusal, rehearsal seal verified, retry validator `[1,2,3,4,5]`). The
  draft-only limitation remains flagged: runtime-06 binds the launch-05 proposer attestation
  `f2a4558f…` for static checks only; a fresh TASL-7 proposer and re-bind are required after the
  PLAN row is on `main`.
- **Pool and Ada (read-only).** `deepthought` `condor_q -allusers` at `15:49:42Z`: 1 running
  foreign job `760341.0` (`friemer`), 0 ours, 0 idle/held. Ada at `15:49:43Z`: cards 3, 4, 5, 6
  empty (`8 MiB` used each, no compute apps); cards 0, 1, 2, 7 carry foreign processes (one of
  them `nvidia-cuda-mps-server`). This is one occupancy observation only — no reservation and no
  service start.

## Idle, running elsewhere and blocked

- **Running elsewhere (ours):** only `d3c-route1-rt-20261214a` (TASL-2, harness-tip suite). Its
  journal intent remains `submitted` with key `d3c-route1-rt-20261214a`; no duplicate exists.
- **Idle:** TASL-7, TASL-2 GPU, Ada, deepthought/ETP for Paper B; no local test job.
- **Blocked — G6-1:** waits for `d3c-route1-rt-20261214a` terminal (`DONE`, `.exit`,
  `suite/compare.json`, `SHA256SUMS`) and the harness compare (base `100dd560` vs tip
  `51c4a169`; 0 new FAILED/ERROR ids required). Any new id is a STOP.
- **Blocked — G6-2:** waits on G6-1, the coordinator's merge of `d50ef40e` to `main`, and the
  published `R1-D3C-ROUTE1-SUPERSESSION` row. Only after the row is on `main`: start a fresh
  TASL-7 proposer, re-bind attestation/identity/adapter argv and derived hashes, regenerate
  `run-launch-06.sh`, rerun Gate A on the final bytes (static, dry walk incl. live proposer,
  probe, rehearsal-free parts), report hashes for diff-only Gate B, then launch-06 only on the
  explicit go.
- **Blocked — `compute/20261213-13`:** budget-pilot declaration still unsigned with all pin
  fields; Local's production runner is at a reviewed STOP; the Ada service half (deployment,
  two cleared lanes, isolation/A-A trials, four-charge verify at W=5, measured cost model, device
  replay) waits on the accepted seed block and declaration pins. No Ada service runs started.
- **Done on the queue:** `-14/-15/-16/-17/-18/-19/-20/-90` and the earlier `-13` metadata,
  frozen-map and seed-table recheck reports. No other runnable Compute card exists on
  `origin/coord/coordinator` at `c3a56bd05`; the coordinator's 16:37 heartbeat records all
  workers idle between rounds and the harness suite still running.

## Tests and review verdicts this round

No code or new evidence deliverable this round; therefore no new tests or review verdicts.
Previously reported results remain: launch-06 prep focused lanes 0 skips and Gate A PASS; paper
matched suite PASS (0 new/0 missing); RT-1/RT-2 tier-E ACCEPT `e9323516`; launch-06 Gate B
ACCEPT `b662c3d4` (awaiting G6-1). No independent review of addendum G final bytes exists yet.

## What the next round should check

1. `d3c-route1-rt-20261214a` terminal: `DONE`, `.exit`, `suite/harness-tip.log` final counts,
   `suite/compare.json`, root `SHA256SUMS`; copy logs and report both paper and **harness**
   `compare.json` (0 new FAILED/ERROR ids required at `51c4a169` vs `100dd560`). If any new id →
   STOP and report; do not start launch-06.
2. `origin/coord/coordinator` and `origin/main` for the coordinator's G6-1-driven merge of
   `d50ef40e` and the published `R1-D3C-ROUTE1-SUPERSESSION` row (with all supersession hashes).
   Do not start the TASL-7 proposer or rebind launch-06 before that row is on `main`.
3. On the row: start the fresh TASL-7 proposer under `gpu0.lock` + adapter, record intent before
   submission with a stable remote name, re-bind attestation/identity/adapter argv and derived
   hashes, regenerate `run-launch-06.sh`, rerun Gate A on the final bytes, report hashes. Keep the
   `launch-06` root absent and recheck TASL-7 card emptiness and both TASL-2 scopes/scopes before
   the proposer start.

Branch: `compute-report-20261214-round-close-g` (pushed; fast-forward to `origin/coord/compute`
carries this report).
