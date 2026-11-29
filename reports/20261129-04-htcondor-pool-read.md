# Compute — `compute/20261128-03` HTCondor pool read: L40S/H200/A100 advertised, none startable

**Result: no startable GPU slot, so no D.3 preflight job was submitted. The ETP L40S `g3611`,
the NEMO2 H200 `g4401`/`g4402` and the TOpAS A100 `c03-001-175` reappeared in the pool, but the
L40S and A100 carry a literal `Start = false` and the H200 slots are `Drained`. The stale jobs
`759624`, `759625` and `760065` are no longer in the queue.**

- Task: `compute/20261128-03` (D.3 single-GPU HTCondor preflight) under the `compute/20261128-21`
  cadence (read at most every 3 h; record a state change).
- Base: `origin/main` `2afd8b21621ab2f4537526fc8529b732bbea574e`.
- Record branch: `compute-htcondor-read-20261129` @ `729a12dc5e0e54af9627fb5e1e33bd54165da26b`;
  record `docs/r1/reports/d3_htcondor_pool_20261129/POOL_READ_20261129.md`.
- Read host/time: `deepthought`, `2026-11-29T00:33:45Z`; exact `condor_status`/`condor_q` output in
  `captures/pool_read_20261129.txt`.

## State

| Pool / machine | Class | Slots | State | `Start` |
|---|---|---|---|---|
| ETP `g3611.nemo.privat` | NVIDIA L40S, 45,509 MiB | 1 | Unclaimed | **false** |
| ETP `g4401.nemo.privat` | NVIDIA H200, 143,169 MiB | 1 | Drained | undefined |
| ETP `g4402.nemo.privat` | NVIDIA H200, 143,169 MiB | 4 × 1 + 4 | Drained (one child Claimed/Retiring) | undefined |
| TOpAS `c03-001-175.gridka.de` | NVIDIA A100-PCIE-40GB | 8 | Unclaimed | **false** |
| ETP `deepthought` / `deepthought2` | TITAN X / L40S | 4 / 2 | Unclaimed | **false** |

This is the cadence's state change: the L40S, H200 and A100 classes are advertised again. None is
startable. The D.3 preflight therefore remains blocked; the D.3a route stays the TASL-2 RTX 4090
direct route, and the evidence launch still waits for the P9 binding and the signed note.

**Decided alone:** to record the new class appearance, not to submit against a `Start = false`
slot, and not to edit or requeue any existing request. **Rows (g):** no request edited for a slot;
no sealed/test/label value read; no other user's process touched.
