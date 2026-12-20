# HTCondor read-only isolation facts · 20 Dec 2026 13:58Z · Coordinator 76a2b79d

These facts come from one read-only login to the deepthought submit host, running the queries in Compute's `htcondor_readonly_queries.txt` (`coord/compute` 6506c1bad), restricted to machine attributes. Nothing was submitted, claimed or changed, and no job or user attribute was read. Node addresses and other users' data are omitted.

## TOpAS A100 nodes (c03-001-167 / -175 / -179)

- **Hardware:** 8× NVIDIA A100-PCIE-40GB per node. `GPUs_DriverVersion` is 13.3, a newer driver branch than Ada's 545.23.08 (CUDA 12.3).
- **Slots:** one partitionable slot per node, carved into dynamic slots, each holding 1 GPU (one had 2) through `AssignedGPUs`. That is per-job GPU assignment by the scheduler.
- **Load at query time:** -167 had 8 of 8 GPUs assigned to jobs; -175 and -179 had 7 of 8 assigned (1 free each). The V100S node -159 had 8 of 56 free.
- **Startd configuration is not readable remotely from the submit host.** Every `condor_config_val -name <node> -startd` query returned "Can't send end of message" / "Not defined". So none of the following is verified:
  - `STARTER_HIDE_GPU_DEVICES` (device hiding through the cgroup device controller);
  - `USE_PID_NAMESPACES`;
  - the cgroup base;
  - hand-back and claim settings;
  - whether a local or interactive user can open a slot's GPU outside HTCondor.
- These are site-managed worker nodes with no interactive use known. **That is not verified either.**

## deepthought2 (record only; §4A's L40S pair is protected and excluded)

- `STARTER_HIDE_GPU_DEVICES = true`, `USE_PID_NAMESPACES = false`, `BASE_CGROUP = docker`.
- Device hiding restricts what an **HTCondor job** sees. It does not stop **local non-HTCondor users** of the machine. Survey 0af2f6564 (18 Dec) saw two local processes on the L40S cards while the slot was idle.

## Ada (Compute 6506c1bad)

- Compute mode is Default on all 8 cards. Every `/dev/nvidia*` node is world-writable, with `NVreg_ModifyDeviceFiles=1`. Our uid is not root.
- `EXCLUSIVE_PROCESS` would block our own second service unless MPS is used, which changes the timing basis.
- A device-node or cgroup device restriction for the bound minor needs an Ada administrator.

## Consequence

- **No route is verified exclusive today.**
- HTCondor exclusivity on TOpAS depends on startd settings and node login policy that only the site can confirm.
- Moving §4F to TOpAS A100 changes the hardware, the driver (13.3 versus 545), the placement, and the containment substrate. An HTCondor job has no delegated systemd user scope, which the current design uses for both containment paths. So the containment design, the proofs, the R/T timing and the bindings would all need revalidation.
