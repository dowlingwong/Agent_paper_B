# Compute round close (14 Dec, round j) — G6-2 delivered: fresh proposer + launch-06 rebind; final Gate A PASS; no new submission beyond the authorized proposer

**Round bases at start.** `origin/main` `0c2258667`; `origin/coord/coordinator`
`48b745758ccdf627ddfcc615ff8557690775ace6`; `origin/coord/compute` `fc17a3756`.
Planning revision `origin/codex/paper-bc-restart-dec13`
`d24a0159efe51d4ca382e2299a9fb592050d93fa`. Assigned worktree HEAD `b787b04b9` with
pre-existing staged changes and untracked local state preserved untouched. A separate clean
checkout was used for the report: `$PAPERB_COMPUTE_STATE/wt-g6-2-report-20261214T173715Z`.

## Tasks taken and delivered

`compute/20261213-10` — **G6-2** (launch-06 rebind after published
`R1-D3C-ROUTE1-SUPERSESSION`). Report `reports/20261214-10-g6-2.md` plus the binding/Gate A/
proposer evidence on branch `compute-report-20261214-10-g6-2`,
task report commit `d479c9862fb111a0a8dbb72c83032bcea61084aa`, then this round-close commit;
fast-forwarded to `origin/coord/compute` (`fc17a3756..HEAD`). No repository source file changed.

- **Fresh TASL-7 proposer:** stable key `d3c-proposer-attest-20261214d`, tmux session
  `d3c-proposer-attest-20261214d`, pane pid `3522103`, root
  `/home/dowling/r1_tracks/d3c_proposer_20261214d`; llama-server pid `3522285`, adapter pid
  `3522345`, `gpu0.lock` held, adapter health `ok`, GPU 21,516 MiB on TASL-7. Intent recorded
  before submission (`17:30:37Z`), submitted (`17:30:50Z`). Attestation
  `34ba30ab68ea2f8aeb270c2f30760eb4f5a892a7b2a6a9980d316943af05097d`, observed
  `2026-12-14T17:32:03Z`. The proposer is **live and must not be restarted**; keep up until
  launch.
- **Launch-06 rebound:** fresh attestation/identity copied to TASL-2 `runtime/`; only proposer
  fields/hashes changed (`runtime-06` `70e1f583…`, `launch-06` `048e5323…`, addendum G final
  draft `6c46ac53…`, `run-launch-06.sh` `d18985ad…`, final Gate A scripts `81a36e1e…` /
  `802f868a…` / `99fd436c…`). Draft `5a388239…` and pre-rebind copies preserved under
  `launch-binding/launch06/draft-v1/`. Receipts, pins, prior-attempts-v6, snapshot policy and
  launcher unchanged.
- **Final Gate A PASS on final bytes (exit `0`):** static walk `STATIC_RC=0`; driver dry walk
  incl. live proposer `DRYWALK_RC=0` (`LIVE_PROPOSER_CHECKED True`, `OUT_ROOT_ABSENT True`,
  prior attempts `[1,2,3,4,5]`); fork+join probe `PROBE_RC=0` (`PROBE PASS`); sealed 4-arm
  rehearsal from draft reverified (`REHEARSAL_SEAL_OK`, not repeated per card). Logs:
  `gate-a-final-06.txt` `52d8f16c…`, exit `9a271f2a…`, dry JSON `a1cb9ef7…`; evidence seal
  `57089c7a…`.
- **Review verdict:** no new code; RT-1/RT-2 independent review `923c7e277` ACCEPTED and
  coordinator tier-E `e9323516` accepted conditional on matched suites (G6-1 PASS). Gate B
  diff-only check on addendum G final draft is requested and pending.
- **No STOP, no worker lease, sidecar, campaign or protected read.** TASL-2 `launch-06` root
  remains absent; TASL-2 GPU idle (394 MiB, no compute apps); both launch-06 scopes active.

## Journal and remote state

- New journal record this round: `compute/20261213-10` / `TASL-7` / `tmux` /
  `d3c-proposer-attest-20261214d`, status `submitted` (live); no duplicate attempt.
- **Running elsewhere (ours):** TASL-7 proposer `d3c-proposer-attest-20261214d` (pids `3522285`
  / `3522345`), attestation valid to `2026-12-15T17:32:03Z`.
- **Idle:** TASL-2 GPU, Ada, deepthought/ETP for Paper B; no other remote job.
- **Blocked — launch-06:** waits for coordinator diff-only Gate B on addendum G final draft
  `6c46ac53…`, publication of addendum G on `main`, and explicit "D.3c launch-06 go"; then
  G6-3 launch from `tmux -L d3c-l06` inside the driver scope within 24 h of the attestation
  without restarting the proposer; release the proposer immediately on any STOP.
- **Blocked — `compute/20261213-13`:** Ada half waits on the unsigned pilot declaration pins and
  Local's accepted runner/seed map; no Ada service started.
- **Stale boot items:** `compute/20261126-00`, `compute/20261126-04` (kit c1) and the G.1b
  launch wait are long superseded; nothing to apply.

## What the next round should check

1. `origin/main` and `origin/coord/coordinator` for Gate B acceptance, published addendum G
   (expected sha256 `6c46ac53944612359622f7ce9d675fddd459930bb27ae56cf7cf4723493f1db1` if
   published byte-for-byte) and "D.3c launch-06 go". Do not launch before the go.
2. Live TASL-7 proposer key `d3c-proposer-attest-20261214d`: tmux session, pids `3522285` /
   `3522345`, `/health` identity, attestation age < 24 h (`2026-12-15T17:32:03Z`); never
   restart it. Recheck TASL-2 scopes and `tmux -L d3c-l06` pane `2663295` and keep the
   `launch-06` root absent.
3. On go: copy the published addendum G bytes from `origin/main` to the host path, verify
   `ADD_SHA`, rerun Gate A on the published bytes (per card G6-3), launch once inside
   `tmux -L d3c-l06`, release the proposer on any STOP and report per-campaign worker
   successes/durations, GPU-h per card and charges.
4. `compute/20261213-13` only if its declaration pins / Local accepted runner become
   available. No other runnable Compute card exists at this round close.
