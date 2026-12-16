# compute/20261216-01 — P0 · actual resource inventory, including dual-v100 (tier 2, read-only)

for: coordinator / science

## Stated before the work

- **Task ID.** `compute/20261216-01` (first ready card in Compute's 16 Dec queue).
- **Pause and holder.** Checked first: no `.work-edits/paperbc-flow/PAUSED`; `ENABLED` present; fetched `origin/coord/coordinator:COORDINATOR` names holder Claude Code session `76a2b79d-65d0-4c04-a0d3-d6927049c233` (since 2026-12-16T02:45Z); queue `STATE.md` says RUNNING under the explicit owner restart. No pause blocker.
- **Base SHAs at start.** `origin/main` `bb4ab18d339ca3e55c9e17a4b44694d5683dc5f6`; `origin/coord/coordinator` `b37143cdcfe3ea6586c6f908e11cf02cec3d74d5`; `origin/coord/compute` `616a5c15ead240b74671f5830f2483d683057f5f`.
- **Next action stated before the work.** Run read-only inventories on all hosts (once for TASL-2/Ada), finish the dual-v100 CPU/GPU qualification on one explicitly selected card (GPU1) in a project venv under the account's home, and report the combined table plus schedulable-slot list. No formal work, no launch, no new worktree or local branch.

## Result (five lines)

- **All-host table delivered:** see `reports/20261216-01-resource-inventory-dual-v100/HOST_RESOURCE_TABLE_20261216.md` (sha256 `dc36af97e925ffd5ed354caa81fdad8e96f46a9e896563f1e7a11cbd1822f2e5`). Covers dual-v100, deepthought, deepthought2, TASL-7, TASL-2, Ada and the ETP HTCondor pool; evidence snapshots under `evidence/`.
- **dual-v100 CPU qualified.** SSH `dual-v100`, user `dowling`, Ubuntu x86_64: 40 logical CPUs (2× Xeon E5-2670 v2, 2 NUMA nodes), 121 GiB RAM (117 available), `/data` 476.9G ext4 with 351G free, `/` 222.5G ext4 with 152G free (owner-reported 512 GB is the 476.9G `/data` disk plus root SSD; no other 512G device found). Project venv `/home/dowling/paperb/venv-qual` (Python 3.14.4, NumPy 2.5.5, threadpoolctl 3.8.0, OpenBLAS 0.3.34.237.2) passed the pinned CPU check (sum `3249995.0`).
- **dual-v100 GPU qualified for sm_70 within 16 GB per card.** 2× Tesla V100-PCIE-16GB, driver 580.196.07, UUIDs `GPU-b91ec668-…` (GPU0: desktop ptyxis/gnome-control-center, 373 MiB used), `GPU-e5183da6-…` (GPU1: 7 MiB used, 16138 MiB free). `torch 2.10.0+cu128` ships `sm_70`; GPU1 small tensor + small-model checks passed in float32; fp16 works; bf16 only emulated numerically (Volta has no native bf16 — use fp32/fp16). **GPU1 only** is offered, 16 GB budget, never 32 GB; GPU0 stays with the desktop.
- **Schedulable slots now:** dual-v100 36 logical CPUs (4-CPU lease sets, 0-3 reserved for desktop) + GPU1 (16 GB); deepthought CPU audit lane (≤16 workers, ≥10 cores free) but no large-model GPU (4× TITAN X 12 GB sm_52); deepthought2 CPU lane and two shared L40S (≈31.9–32.4 GiB free each, 3 foreign apps — 0 guaranteed lanes until a measured fit check); TASL-7 one free RTX 4090 24 GB (`gpu0.lock`) and 24 CPUs; TASL-2 and Ada **unreachable** (each retried once this round, timeout; state unknown, not empty); HTCondor own queue 0 and no qualified batch GPU advertised.
- **Isolation proposal:** lock dir `/home/dowling/paperb/locks/` with `gpu0.lock`, `gpu1.lock` and `cpus-4-7` … `cpus-36-39` 4-CPU sets, reserving CPUs 0-3 and GPU0 for the desktop; `CUDA_VISIBLE_DEVICES=1` for project GPU work; per-card 16 GB budget; record other card processes (count/MiB) at start/end. **Dependency:** measured per-workload peak memory on GPU1 is still required before scheduling any model there (card 02 desk page); no work was launched.

## Files and hashes

| File | SHA-256 |
|---|---|
| `reports/20261216-01-resource-inventory-dual-v100/HOST_RESOURCE_TABLE_20261216.md` | `dc36af97e925ffd5ed354caa81fdad8e96f46a9e896563f1e7a11cbd1822f2e5` |
| `…/evidence/dual-v100-inventory.txt` | `a8031c3bf92c514b7e571bbd8b30f6ec9531b3b83be43d84dd415eaadb7346aa` |
| `…/evidence/dual-v100-qual-outputs.txt` | `36f56428d26dc693c61c5c7b8051a80f8af136bfd81aa34d593a78f0875d7e8f` |
| `…/evidence/dual-v100-qual-precision-and-system.txt` | `79155225b657cbe29f1e8771647e695624e9e88c106da6c7509f58f7a067f58e` |
| `…/evidence/dual-v100-qual-scripts.txt` | `3c6ba79e67bb876313619a1f58e477614bbc0f72d946317ee4b0b28cc466a1fd` |
| `…/evidence/deepthought-inventory.txt` | `f3fed4c6c05bb4d2ebb641009f2302f074ad91d2a6f8307f840013d27a6548d3` |
| `…/evidence/deepthought2-inventory.txt` | `3df9d1676f5f77bb3d5caa4664fd2bcaf0ac21b9ee805b41f258d664ffa357fd` |
| `…/evidence/tasl7-inventory.txt` | `cb48007742a85939433614c6f29a1afabca53be6b6b3043f1e70d807375d053` |
| `…/evidence/tasl2-inventory.txt` | `7f976434719426b1a74b6c26541e6081c3739c2cb0baec069955ac62d091952f` |
| `…/evidence/ada-inventory.txt` | `5cb0c1231d33323ce235f9f008691e9d3289a9f68bba908efbb9e27d3d565890` |
| `…/evidence/dual-v100-net-python.txt` | `59839c020f9dd0da06c0b4d3979da296f4fe6bf125647f152d98cae4eda7220f` |

## Job IDs, attempts and state

- Dual-v100 qualification job: key `pbc-20261216-01-dual-v100-qual`, host `dual-v100`, kind `tmux` (recorded in the journal as `screen:83478.pbc-20261216-01-dual-v100-qual`, root `/home/dowling/paperb/jobs/pbc-20261216-01-dual-v100-qual`); terminal status `STATUS.txt` = `DONE`, `END 2026-12-16T03:10:40Z`; screen session gone; outputs retained on host and copied to evidence.
- TASL-2 / Ada: SSH retried once in this round (02:48Z and 03:46–03:48Z); both timeouts; no further polling.
- No campaign, smoke, service, model call, protected read, download or reservation was started by this card. `/home/dowling/paperb` was created for the project venv and job directory; `/data` and existing models untouched.

## What happens next / state

- **Coordinator:** review the table and accept CPU/GPU qualification; update `canon/COMPUTE.md` (§1/§5 and dual-V100 qualification) when convenient; route cleared CPU work and single-card development checks to dual-v100 GPU1 under the proposed leases.
- **Compute next (same round):** deliver `compute/20261216-04` (already prepared in the same task slot), then pick up `compute/20261216-03` (job `pbc-20261216-03-dacbench-b-env` running on deepthought2; environment READY, slow NFS checkout in progress — preserve job, no duplicate) and `compute/20261216-02` desk page + first adapter.
- **Slot state:** task slot `/private/tmp/pb-compute-02-suite-r8` detached at `bb4ab18d3` with the preserved untracked `reports/` directory (still in use for this round's work); no local branch created (20/20 maintained); no inherited temporary local name.
