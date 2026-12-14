# Compute round close (14 Dec, round h) — no new submission; RT harness-tip suite still running; launch-06 prepared, G6-1 pending

**Round bases at start.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `f5879ec91d4e25b85e2dfb610a8db82758911196` (17:13 CET; proof-check commit, no new
Compute card); `origin/coord/compute` `91548e8699ae383c8c472548bb8bbaacb4655fa6` at start. Planning revision
`codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa` (ICML plans, runbook, batch protocol
read). Worktree HEAD `b787b04b9bc52df53fcedafec55c928a1e639bcf` with pre-existing staged changes and untracked
local state preserved untouched. No `main` change during the round.

## Task taken

`compute/20261213-10` (D.3c engineering smoke), continuation only — verify the running
`d3c-route1-rt-20261214a` job (G6-1), verify launch-06 preparation state and the TASL-7/TASL-2
preconditions for the coordinator's G6-1..G6-3 sequence. No new remote job, intent, lease, GPU
worker, proposer, sidecar, campaign or protected read was started this round. No code deliverable
branch is created beyond this round-close report branch; existing work is preserved.

## Verified state (read-only, 2026-12-14T16:22Z)

- **G6-1 dependency still running.** `d3c-route1-rt-20261214a` on TASL-2 (tmux pane pid `2539938`,
  root `/home/dowling/r1_tracks/d3c_route1_rt_20261214a`, journal intent key
  `d3c-route1-rt-20261214a` still `submitted`, one intent, no duplicate): paper base `8d7b1a3e` / tip
  `d50ef40e` finished `14:04:50Z` / `14:15:03Z` with PASS and 0 new / 0 missing FAILED/ERROR ids
  (receipt `361eb8c4…` already reported). `harness-base` (base `100dd560`) finished `15:31:10Z`
  (`69 failed, 1027 passed, 10 skipped, 1 error, 42 subtests passed in 4565.93s`). `harness-tip`
  (tip `51c4a169`) is active: pytest PID `2694058`, elapsed `51:44` at `16:22:54Z`, `harness-tip.log`
  at `[ 41%]` plus 54 result chars (`563` chars total; active `test_synthetic_smoke0` worker
  children), GPU `394 MiB`. `DONE`, `d3c_route1_rt_20261214a.exit` and `suite/compare.json` are
  absent. **Do not resubmit.** Estimated terminal from the base duration is well after this round.
- **TASL-7 idle.** At `16:22:16Z`: no `llama-server`/adapter/sidecar process, no tmux server, GPU
  `48 MiB / 24,564 MiB` (`0 %`), no `gpu0.lock` file (`fuser` empty). Observation only — no lease or
  proposer was started (G6-2 requires the PLAN row on `main` first).
- **TASL-2 launch-06 preconditions.** GPU idle (`394 MiB`, no compute apps). Scopes
  `d3c-smoke-launch05-driver-20261214a`, `d3c-smoke-launch06-driver-20261214a` and
  `d3c-smoke-worker-d3c-smoke-20261213b` active; tmux `-L d3c-l06` main session alive; launch-06
  attempt root absent. Previous round's launch-06 preparation remains `/home/dowling/r1_tracks/d3c_launch06_prep_20261214a`
  DONE (Gate A PASS; final-fixture `e5397adb…`, launch-fixture `b5e55cae…`, matched suite
  `361eb8c4…`, prior-attempts-v6 `425a555e…`, runtime-06 `7444eebb…`, launch-06 `c061c881…`,
  addendum G draft `5a388239…`). Draft-only limitation unchanged: runtime-06 binds the launch-05
  proposer attestation `f2a4558f…` for static checks only; a fresh TASL-7 proposer and re-bind are
  required after the PLAN row is on `main`.
- **Pool and Ada (read-only).** `deepthought` `condor_q -allusers` at `16:22:49Z`: **0 jobs total**
  (the foreign Paper A job `760341.0` is no longer present; 0 ours, 0 idle/held). `condor_status`
  advertises `CUDADeviceName undefined` on the listed slots (sample shown: `slot*_@mdm*`), so no
  usable batch GPU. Ada at `16:22:32Z`: cards 3, 4, 5, 6 empty (`5 MiB` each, no compute apps);
  cards 0, 1, 2, 7 carry foreign processes (one `nvidia-cuda-mps-server`). One occupancy observation
  only — no reservation and no service start.

## Idle, running elsewhere and blocked

- **Running elsewhere (ours):** only `d3c-route1-rt-20261214a` (TASL-2, harness-tip suite). Its
  journal intent remains `submitted` with key `d3c-route1-rt-20261214a`; no duplicate exists.
  All other recent intents are terminal/delivered jobs from earlier rounds; no lost acknowledgement.
- **Idle:** TASL-7, TASL-2 GPU, Ada, deepthought/ETP for Paper B; no local test job.
- **Blocked — G6-1:** waits for `d3c-route1-rt-20261214a` terminal (`DONE`, `.exit`,
  `suite/compare.json`, `SHA256SUMS`) and the harness compare (base `100dd560` vs tip `51c4a169`; 0
  new FAILED/ERROR ids required). Any new id is a STOP.
- **Blocked — G6-2:** waits on G6-1, the coordinator's merge of `d50ef40e` to `main`, and the
  published `R1-D3C-ROUTE1-SUPERSESSION` row. Only after the row is on `main`: start a fresh
  TASL-7 proposer (record intent before submission, stable key), re-bind attestation/identity/adapter
  argv and derived hashes, regenerate `run-launch-06.sh`, rerun Gate A on final bytes, report hashes
  for diff-only Gate B, then launch-06 only on the explicit go.
- **Blocked — `compute/20261213-13`:** budget-pilot declaration still unsigned with all pin
  fields; Local's production runner is at a reviewed STOP; the Ada service half waits on the
  accepted seed block and declaration pins. No Ada service runs started.
- **Done on the queue:** `-14/-15/-16/-17/-18/-19/-20/-90` and the earlier `-13` metadata,
  frozen-map and seed-table recheck reports. No other runnable Compute card exists on
  `origin/coord/coordinator` at `f5879ec91`.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and the G.1b launch
  wait are long superseded by the published PLAN/STATE; nothing to apply.

## Tests and review verdicts this round

No code changed, no tests run, no new hash-bound artifact produced; previous round's receipts are
unchanged. This is a read-only continuation/monitoring round-close report; no independent review is
required for it. No protected read, no lease, no charge.

## What the next round should check

1. `d3c-route1-rt-20261214a` terminal: `DONE`, `.exit`, `suite/harness-base.log`,
   `suite/harness-tip.log`, `suite/compare.json`, root `SHA256SUMS`; copy logs and report both paper
   and harness compare.json (0 new FAILED/ERROR ids at `51c4a169` vs `100dd560`).
2. `origin/coord/coordinator` and `origin/main` for the coordinator's G6-1-driven merge of
   `d50ef40e` and the published `R1-D3C-ROUTE1-SUPERSESSION` row. Do not start the TASL-7 proposer or
   rebind launch-06 before that row is on `main`.
3. Keep the `launch-06` root absent; check TASL-7 card emptiness and both TASL-2 scopes again
   immediately before the fresh proposer start, and record the intent before that submission.
4. No remote job of ours is running besides `d3c-route1-rt-20261214a`; there is no other job ID to
   wait on. The foreign HTCondor job `760341.0` has ended; pool has 0 jobs.

Branch: `compute-report-20261214-round-close-h` (fast-forward to `origin/coord/compute` carries this
report).
