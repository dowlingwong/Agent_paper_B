# Compute round close (14 Dec, fifth round) — launch-06 prepared + Gate A PASS; RT matched suites still running

**Round bases.** `origin/main` `13d12cfcdd9f6821b33e51e923a5f603bbebda8c`;
`origin/coord/coordinator` `cd0ddeb67c29514cfe49582e47313e3d1559447c` (heartbeat `d00d05d02`
during the round); `origin/coord/compute` at start `6e2e57a186531df36157cf8185c13c079e32623e`.

## Tasks taken

`compute/20261213-10` — D.3c route 1: launch-06 preparation per coordinator card 14 Dec ~15:25
(plus housekeeping of the obsolete/duplicate suite jobs). No other runnable card: `-20`, `-19`,
`-18`, `-16`, `-90` are already delivered on `origin/coord/compute`; `-13` remains blocked on the
unsigned declaration pins and Local's accepted runner.

## Result

- Full delivery, hashes, tests, Gate A and limitations: `reports/20261214-10-launch06-prep.md`
  (branch `compute-report-20261214-10-launch06prep`, fast-forwarded to `origin/coord/compute`).
- Launch-06 binding ready at `d50ef40e` / `51c4a169`; addendum G draft `5a388239…`; Gate A all
  PASS (static, dry walk, fork/join probe, 8/8 full 4-arm stub rehearsal, tamper + extra-symlink
  refusal, sealed, retry validator `[1,2,3,4,5]`); attempt root `launch-06` absent.
- Paper matched suite at launch commits: **PASS, 0 new / 0 missing ids** (base `8d7b1a3e` 59F/6E/
  5,958P/145S; tip `d50ef40e` 59F/6E/6,409P/138S; matched receipt `361eb8c4…`).
- Obsolete `d3c-route1-suites-20261214a` and duplicate `d3c-route1-b2-suites-20261214b` stopped
  with partial state preserved; authoritative `d3c-route1-rt-20261214a` untouched.
- Harness remote ref confirmed: `refs/heads/compute-20261214-d3c-data-link` = `51c4a169…`.
- No lease, no proposer, no sidecar, no campaign, no protected read. Draft runtime-06 binds the
  launch-05 proposer attestation only for static checks; fresh proposer + rebind required after
  Gate B.

## Running elsewhere / idle / blocked

- **Running elsewhere (ours):** `d3c-route1-rt-20261214a` on TASL-2 (tmux, pane pid `2539938`,
  root `/home/dowling/r1_tracks/d3c_route1_rt_20261214a`). Paper base/tip finished 14:04:50Z /
  14:15:03Z; `harness-base` (started 14:15:03Z) still running at 14:43:49Z; `harness-tip` follows;
  `DONE` absent. Do not resubmit.
- **Idle:** TASL-2 GPU (no compute app), TASL-7 (no proposer/lease), Ada, deepthought/ETP.
- **Blocked:** Gate B on addendum G draft + RT matched suites PASS; after Gate B start the fresh
  TASL-7 proposer, rebind runtime-06/launch-06/addendum G/scripts, Gate A on final/published
  bytes, then launch-06 only on the go card. `compute/20261213-13` waits on declaration pins and
  Local runner integration.

## What the next round should check

1. `d3c-route1-rt-20261214a` terminal: `DONE`, `.exit`, `suite/compare.json`, `SHA256SUMS`;
   report paper and **harness** compare.json (0 new ids at `51c4a169` vs `100dd560`) and copy logs.
2. `origin/coord/coordinator` for Gate B and the combined `R1-D3C-ROUTE1-SUPERSESSION` PLAN row;
   do not launch or start the proposer before Gate B / go.
3. Keep `launch-06` root absent; check TASL-2 tmux `-L d3c-l06` driver scope and worker scope
   are still alive for the eventual Gate A rebind.
