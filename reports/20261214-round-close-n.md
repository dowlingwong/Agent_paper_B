# Compute round close (14 Dec, round n) — G7-1 delivered: fresh TASL-7 proposer + launch-07 rebind; final Gate A PASS

**Round bases at start.** `origin/main` `739534f4d3a29ed5a30557fb7fd16620d7106bbe`;
`origin/coord/coordinator` `c10bf82840acc85586584c9b85e6229dd3d22b0e`;
`origin/coord/compute` `4502321d8e6582575412444cee6158056ac51c8d`; planning revision
`origin/codex/paper-bc-restart-dec13` `d24a0159efe51d4ca382e2299a9fb592050d93fa`.
Assigned worktree HEAD `b787b04b9` with its pre-existing staged changes preserved untouched;
a separate clean worktree was used for the report:
`$PAPERB_COMPUTE_STATE/wt-report-g71-20261214T2142Z`.

## Tasks taken and delivered

`compute/20261213-10` — **G7-1** (fresh TASL-7 proposer + launch-07 rebind, after Gate B
ACCEPT on the launch-07 draft `736096ff`). Report `reports/20261214-10-g7-1.md` plus the
binding/Gate A/proposer evidence on branch `compute-report-20261214-10-g7-1`, fast-forwarded
to `origin/coord/compute` (`4502321d8..HEAD`). No repository source file changed.

- **Fresh TASL-7 proposer:** stable key `d3c-proposer-attest-20261214e`, tmux session
  `d3c-proposer-attest-20261214e`, pane pid `3562216`, root
  `/home/dowling/r1_tracks/d3c_proposer_20261214e`; llama-server pid `3562378`, adapter pid
  `3562480`, `gpu0.lock` held, adapter health `ok`, GPU 21,570 MiB on TASL-7. Intent recorded
  before submission (`21:36:59Z`), submitted immediately after start. Attestation
  `4890f2b26838e2c9031075c78b6740a0c3632894166570fd834e0c396fadcbae`, observed
  `2026-12-14T21:38:13Z`. The proposer is **live and must not be restarted**; keep up until
  launch.
- **Launch-07 rebound:** fresh attestation/identity/adapter argv copied to TASL-2 `runtime/`;
  only proposer fields/hashes changed (`runtime-07` `1c81e1fd…`, `launch-07` `10f635c0…`,
  addendum H final draft `7d67e94d…`, `run-launch-07.sh` `d48ada23…`, final Gate A scripts
  `e62df44b…` / `98f7a2ee…` / `bfc0bdc2…`). Accepted draft `bb7a4b62…` and pre-rebind copies
  preserved under `launch-binding/launch07/draft-v1/`. Receipts, pins, prior-attempts-v7,
  snapshot policy and launcher unchanged.
- **Final Gate A PASS on final bytes (exit `0`):** static walk `STATIC_RC=0`; driver dry walk
  incl. live proposer `DRYWALK_RC=0` (`LIVE_PROPOSER_CHECKED True`, `OUT_ROOT_ABSENT True`,
  prior attempts `[1,2,3,4,5,6]`); fork+join probe `PROBE_RC=0` (`PROBE PASS`); sealed 4-arm
  rehearsal from draft reverified (`REHEARSAL_SEAL_RC=0`, not repeated per card). Logs:
  `gate-a-final-07.txt` `03abb37d…`, exit `9a271f2a…`, dry JSON `7da6dc9c…`; evidence seal
  `58438881…`.
- **Review verdict:** no new code; Gate B `736096ff` ACCEPTED the launch-07 draft with G7-1/
  G7-2 mandatory; diff-only Gate B on addendum H final draft is requested and pending.
- **No STOP, no worker lease, sidecar, campaign or protected read.** TASL-2 `launch-07` root
  remains absent; TASL-2 GPU idle (402 MiB, no compute apps); launch-07 driver and worker
  scopes active.

## Journal and remote state

- New journal records this round: `compute/20261213-10` / `TASL-7` / `tmux` /
  `d3c-proposer-attest-20261214e`, status `submitted` (live); `compute/20261213-10` / `TASL-2` /
  `tmux` / `d3c-launch07-gate-a-g71-20261214a`, status `submitted`, terminal `DONE` exit 0.
  No duplicate attempt.
- **Running elsewhere (ours):** TASL-7 proposer `d3c-proposer-attest-20261214e` (pids `3562378`
  / `3562480`), attestation valid to `2026-12-15T21:38:13Z`.
- **Idle:** TASL-2 GPU, Ada, deepthought/ETP for Paper B; no other remote job.
- **Blocked — launch-07:** waits for coordinator diff-only Gate B on addendum H final draft
  `7d67e94d…`, publication of addendum H on `main`, and explicit "D.3c launch-07 go"; then
  G7-2 launch from `tmux -L d3c-l07` inside the driver scope with worker scope alive and
  attestation < 24 h without restarting the proposer; release the proposer immediately on any
  STOP and at the end.
- **Blocked — `compute/20261213-13`:** Ada half waits on the unsigned pilot declaration pins
  and Local's accepted runner/seed map; no Ada service started.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and the G.1b
  launch wait are long superseded; nothing to apply.

## What the next round should check

1. `origin/main` and `origin/coord/coordinator` for Gate B acceptance, published addendum H
   (expected sha256 `7d67e94da9539fa9ae62d33a1330d6fde482dada09f82f9b768cc28c1919bff5` if
   published byte-for-byte) and "D.3c launch-07 go". Do not launch before the go.
2. Live TASL-7 proposer key `d3c-proposer-attest-20261214e`: tmux session, pids `3562378` /
   `3562480`, `/health` identity, attestation age < 24 h (`2026-12-15T21:38:13Z`); never
   restart it. Recheck TASL-2 scopes and `tmux -L d3c-l07` anchor pane `2935598` and keep the
   `launch-07` root absent.
3. On go: copy the published addendum H bytes from `origin/main` to the host path, verify
   `ADD_SHA`, rerun Gate A on the published bytes (per card G7-2), launch once inside
   `tmux -L d3c-l07`, release the proposer on any STOP and at the end, and report
   per-campaign worker successes/durations, GPU-h per card cumulative and charges.
4. `compute/20261213-13` only if its declaration pins / Local accepted runner become
   available. No other runnable Compute card exists at this round close.
