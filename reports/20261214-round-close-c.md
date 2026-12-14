# Compute round close (14 Dec, third round) — launch-04b final change set STOPped on the prior-attempt sidecar pin; no other runnable card

**Round base.** `origin/main` `dceffdd786a99481bb62b21486ad6ad9a2a82adc`;
`origin/coord/coordinator` `55c83254a5a3228ee4b9c4d6b10492f528513263`;
`origin/coord/compute` `4b6d8fb302a7a279f3b2d6c55d04c840f7ab0830` at start. At close the report
branch is this commit; no `main` change.

## Task taken

`compute/20261213-10`, the coordinator's 14 Dec ~06:25 final change set (L4-1 addendum prose, L4-2
`run-launch-04b.sh`, L4-3 fresh TASL-7 proposer + attestation, rehash and Gate A). **STOP before
launch:** Gate A passes on the final bytes and the driver's live preflight passes, but the driver's
own dry binding walk stops at `_validate_prior_attempts` because revision B changes
`launch-04b.pins.sidecar` `ac192057…` → `42086633…` while all three sealed prior STOPs carry the old
pin and the driver compares the whole `pins` mapping exactly. No driver run, no campaign, no worker
lease. Full evidence and the two-case proof: `reports/20261214-10-launch04-final-stop.md`;
deliverable branch `compute-20261214-10-launch04-final` @
`d88507c1cef2be7f09cec75c34d9a6e98aa86d31`.

The fresh proposer `d3c-proposer-attest-20261214a` (TASL-7, pane `%0`, attestation
`bcaa5abc…`, observed `2026-12-14T05:27:38Z`) was **released** at `2026-12-14T05:34:07Z` after
430.824588 s = **0.1197 GPU-h**; `gpu0.lock` is free, no tmux, GPU 48 MiB. A fresh attestation is
required after the fix. The TASL-2 worker scope `d3c-smoke-worker-d3c-smoke-20261213b` is active, own
PID `1184172` is the live tmux shell, the `launch-04` checkouts are clean at `2bd42a46` /
`100dd560`, and the attempt root is absent.

## No other runnable Compute card

| Card | State |
|---|---|
| `compute/20261213-13` budget-pilot readiness | Ada half blocked: Local's production seed path is at a reviewed STOP (`local-20261214-01-private-stop`, `7e4eb6b66`) and the pilot declaration/pins are not accepted; the interval recheck PASS is delivered (`26054db5f`) |
| `compute/20261213-14/-15/-16/-17/-18/-19/-20/-90` | delivered in earlier rounds; no new card |
| `compute/20261212-01` test releases | nothing to run; waits on the author ruling |
| `compute/20261210-02` D.3c engineering smoke | superseded by the launch-04 line; blocked |
| D.3c launch-04b | blocked on the prior-attempt sidecar-pin disposition (above) |

## Pool watch (read-only, 2026-12-14T05:35Z)

`condor_q -allusers`: 1 running / 0 idle / 0 held, the foreign Paper A job `760341.0` (`friemer`);
not touched. `condor_status -compact`: 5 Drained / 1 Owner / 17 Unclaimed, and **no GPU model is
advertised** (`CUDADeviceName` still `undefined`), so there is no usable batch GPU.

## Idle, running elsewhere and blocked

- **Idle:** TASL-2 (no worker lease), TASL-7 (GPU idle, no proposer/tmux), deepthought/ETP (no Paper B
  job), Ada (no Paper B job started this round).
- **Running elsewhere:** only the foreign HTCondor job `760341.0`; no job of ours.
- **Blocked:** launch-04b on the coordinator/reviewer disposition of the prior-pins STOP. The
  recommended fix is a minimal driver change allowing a prior row's `pins` to differ only in
  `sidecar` (the current sidecar file is separately hash-checked), plus a regression test, a new
  launch commit, M-2-style supersession, fresh receipts and Gate A/B. Do not drop the prior attempts
  or start a new `launch_id`.

## What the next round should check

1. `origin/coord/coordinator` for the disposition of `reports/20261214-10-launch04-final-stop.md`
   (a fix card, or a different ruling).
2. If a fix is authorized, start from a new launch commit: focused + matched suite (zero SKIP),
   final-fixture, launch-fixture, new runtime/launch/addendum, Gate A, Gate B, then a fresh proposer
   attestation immediately before the go. Do not launch `8229824f…` / `261c25b4…` / `e89d2f61…`.
3. No remote job of ours is running; there is no job ID to wait on.
4. The standing pool watch and Ada occupancy; no resource is reserved.
