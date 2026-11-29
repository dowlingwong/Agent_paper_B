# compute/20261130-02 — GridKa GPUs are usable: correct the pool reading, probe the V100S via flocking, then the D.3 single-card preflight

Correction (coordinator, 30 Nov 01:00, checked on deepthought): the GridKa GPU slots' `Start` is a job-dependent expression (memory per core etc.), shown
as `undefined` by `-af`; it is **not** false on `c03-001-159` (V100S-32GB, 7 free), `-167` (A100-40GB, 1 free) or `-179` (A100, busy). Only `c03-001-175`
(A100 ×8) has `Start = false`. Our own jobs 760142/760143/760145/760147 completed on TOpAS A100 slots (`c03-001-179`, `-167`), submitted from the deepthought
schedd and flocked (`FLOCK_TO` includes `c03-001-140.gridka.de`; their requirements: `GPUs_DeviceName`, `HasDocker`, `HasFileTransfer`, memory/disk/CPU).
The V100S probe `760161` failed because it contacted the TOpAS schedd directly. From now on, evaluate a slot's `Start` against a concrete job ad
(`condor_q -better-analyze` or `condor_status -pool … -analyze`), never read `undefined` as false.
1. **V100S probe again** from the deepthought schedd (flocking), a docker-universe 2-minute `nvidia-smi` job with `request_gpus = 1`, a memory request
   that satisfies the slot's memory-per-core rule, `requirements` on `GPUs_DeviceName == "Tesla V100S-PCIE-32GB"`; record match, slot, runtime; then
   the same for one A100 on `c03-001-167`.
2. **D.3 HTCondor single-card preflight** (R1-P4-D3-GPU-PREFLIGHT; the long-pending `compute/20261127-12`/`20261128-03`): on a GridKa A100 or V100S slot,
   ENGINEERING_ONLY, the candidate pinned container, inputs by file transfer (no `/work`, `/ceph`), hashes checked inside the job. Record + review.
   This is capacity information for later work (D.3b, P.4 phase 2); D.3a stays on Ada under rev 7.
3. Rewrite the 3-hourly pool read (`compute/20261129-21` cadence) to report per machine: free GPUs, `Start` evaluated against our job ad.
