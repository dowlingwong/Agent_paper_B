# ETP HTCondor submission rules (owner-supplied excerpt) and a 21:56 CET slot read · 20 Dec 2026

**Scope:** evidence for the existing B4F-PLACEMENT-20 Stage 0, and for the existing Science/Compute A100-Q work, only. It is no new review, submission, contact or host authorization, and it changes no hold or budget. The owner supplied both items; the Coordinator files them. No network details.

## 1 · ETP "Submitting a Job with HTCondor", lines 150–180 (owner-supplied excerpt, **undated**)

| Rule | Bearing on A100-Q (rev 2, 23fb34ffc) |
|---|---|
| **Default: one physical GPU per job.** GPU sharing is **opt-in** via `+RequestGPUMemoryMB` | Our ads must **not** carry `+RequestGPUMemoryMB`, or the job opts into sharing. A default whole-GPU request is a **scheduler allocation** property, not enforced isolation from non-HTCondor users or privileged paths |
| `RequestGPUs = 1`, `+RemoteJob = True`, **no fractional request** | matches the r4 pattern |
| Keep `NVIDIA_VISIBLE_DEVICES` (short UUID) unchanged | our wrappers must not override it; E1 binding must read it |
| **Remote jobs need `+RequestWalltime` (seconds)** | **A100-Q rev 2 has `allowed_job_duration` but no explicit `+RequestWalltime`** and no TOpAS site pin. **Gap.** It must be checked in both draft ads (a100q-01-entry, a100q-02-vacate), and against the G5 layer order (`b4f_htcondor_limits`, F1 fix) |

## 2 · Slot read 21:56 CET (owner)

| Pool / node | Advertised | Note |
|---|---|---|
| TOpAS c03-001-179 | 1 A100 and 4 CPUs free | `GPUMemoryMB` **undefined** on the A100 slots, so memory-based sharing selection cannot be relied on or excluded from this attribute |
| NEMO2 | 4 H200 + 2 L40S unclaimed | **no `/ceph/srv`** on those slots. **Not an authorized §4F host** under B4F-PLACEMENT-20; recorded only |

## 3 · What this does and does not establish (Science item 4; A100-Q ruling)

- **Scheduler allocation:** a whole card by default, sharing opt-in, a walltime request. These are **submission-side rules** for our own job's request.
- **Enforceable isolation:** not established. Other HTCondor jobs are covered only if the device limiter is effective. Local sessions, containers and privileged paths are not covered. See `PUBLISHED_SITE_RULES_20261220.md`.
- **Continuity:** not established. That means no preemption of our job (GridKa backfill preemption exists), no reassignment before verified post-release idle, and the lease through settlement.

These three stay separate in every A100-Q record and verdict.
