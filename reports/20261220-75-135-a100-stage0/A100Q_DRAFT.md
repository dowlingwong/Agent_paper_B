# compute/20261219-75 add. 136/137 · Stage A100-Q · qualification record DRAFT (not submitted, nothing authorized)

Status: **DRAFT for Science** (`B4F_A100_MULTICARD_SCIENCE_RULING.md` items 3–4, 10), routed by the Coordinator.
This file is the proposed exact record. **It authorizes nothing.** No GPU submission, including a one-card probe,
until Science accepts A100-Q and every precondition in §6 holds. No Ada proof, receipt or plan carries over: 1b, 2b,
01c/02c, 3b–6b and the 8h rows. Basis: Stage 0 plan 03b5c9ad9, r4 correction c97b284da, G5 847790dee, code tip
4e0aa53a7.

## 1 · Scope

A100-Q is a **non-study engineering qualification**. It uses no study model, no task data and no protected input.
The only inputs are the pinned image and a small probe script. It answers four questions on the TOpAS A100 class:
1. assignment and runtime identity, from inside a job;
2. effective device denial, where an authorized test can show it;
3. eviction and hold semantics, and hand-back (G4);
4. billing reconciliation, from the job record to the independent ledger.

It does **not** establish containment/timing (Science item 5), equivalence (item 6) or any §4F evidence.

## 2 · Fresh identities (proposed; unique, single-use, zero retries)

| ID | Job | Purpose |
|---|---|---|
| `a100q-01-entry` | 1 job, `request_gpus = 1`, 3 CPUs, 16 GB RAM, container universe, image by digest only | §3 checks E1–E9 |
| `a100q-02-vacate` | 1 job, same shape, submitted only after `a100q-01-entry` PASS | §3 checks V1–V5 (own-job vacate) |

The submitted ad carries the key (`+PbcKey`) for journal lookup. Both jobs use these settings: `max_retries = 0`,
`Requirements … && NumJobStarts == 0`, hold on `NumJobStarts > 1`, and no requeue. The 19 Dec r4 pattern applies:
`+RemoteJob = True`, sandbox transfer, nothing staged through `/work`.

## 3 · Checks inside the job (read-only towards other users; no context on any non-assigned device)

**`a100q-01-entry`** (wall-time bound 600 s):
- **E1 binding.** Record `AssignedGPUs`, `CUDA_VISIBLE_DEVICES`, the full UUID and the PCI bus id (NVML on the visible device), the `/dev/nvidiaN` major/minor, the slot name, `GlobalJobId` and the host. Fail closed if the visible UUID ≠ the assigned UUID.
- **E2 driver and runtime.** Record the driver version and build (`nvidia-smi -q`, `/proc/driver/nvidia/version`), CUDA compatibility against image CUDA 12.4.1, and the sha256 of the image digest, `libggml-cuda.so` (`56bdbdc3…`), torch and the sidecar packages.
- **E3 sm_80 binaries.** Run `cuobjdump --list-elf` on the pinned `libggml-cuda.so` if the image provides it. Otherwise use a pinned CPU fatbin-section parser (script digest bound in the record). **Pass = at least one `sm_80` ELF.** This closes the G6 binary listing.
- **E4 device-node denial (G2, own process only).** List `/dev/nvidia*` and the cgroup v2 `devices` (or eBPF device) policy visible to the job. For every non-assigned `/dev/nvidiaN`, make one `open(O_RDONLY)` attempt. No ioctl and no context are created, so other users are not disturbed. **Pass = EPERM/EACCES or the node absent on every non-assigned card.** If any open succeeds, enforcement is **absent**: E5 does not run, and A100-Q ends HOLD (§5).
  **Science to rule on the open attempt.** With persistence mode off, a successful open of an idle card can trigger
  driver initialisation on that card. The safe default is therefore `stat` plus a read of the job's cgroup
  device policy, with no open. The open attempt runs only if Science judges it non-disturbing.
- **E5 enumeration.** NVML device count with `CUDA_VISIBLE_DEVICES` unset in a child. **Pass = 1.**
- **E6 whole-card visibility and positive ownership.** NVML compute processes and memory on the assigned card: at entry they must be empty (≤ the 4 MiB baseline, as in r4). Then start one small CUDA context (torch, 64 MiB). Pass if the only process listed is ours: match it by PID, start time, descendants and cgroup path. Release the context and read the card idle again.
- **E7 existing handles.** Check `/proc/*/fd` for handles to the assigned device node, among processes the job can see. Record what the job's PID namespace can and cannot see. This is **limited evidence only**: a job cannot see other namespaces.
- **E8 billing.** Wall clock is taken from the in-job stamps. After completion, the job record gives `RemoteWallClockTime`, `RequestGPUs`, `CumulativeSlotTime`, `NumJobStarts`, `JobCurrentStartDate` and `CompletionDate`. Charge = `RemoteWallClockTime × RequestGPUs`, debited once. Never use `CumulativeSlotTime`, which is CPU-weighted.
- **E9 exit.** Clean exit, output transfer, then the post-exit slot state (`condor_status` of the slot: Unclaimed or reassigned, with times).

**`a100q-02-vacate`** (wall-time bound 600 s): the job runs a sleep loop with an in-job dead-man at 480 s. We
vacate **our own job** once with `condor_vacate_job` (no other job is touched):
- **V1** which signal arrives, and the grace time before the kill;
- **V2** whether output files return;
- **V3** the result is held, not requeued: `NumJobStarts` stays 1 and the hold fires;
- **V4** the card is drained and the slot released, with times;
- **V5** the billing record of an evicted job.

## 4 · What A100-Q **cannot** show from inside a job (stated, not assumed)

Science item 4 requires denial against other jobs, local sessions, containers, privileged paths, existing handles
and device recreation. It also requires an **independent outer exclusion** that lasts from entry to post-release
idle. From inside our own job:
- E4/E5 test only **our** process's access. They say nothing about a local login session or a privileged
  container on the node reaching **our** card.
- E7 sees only the job's PID namespace.
- No job can observe the card after it is released.
- The startd configuration was unreadable from outside (owner, 18:46), and administrator contact is not authorized.

**So no A100-Q result can establish the outer exclusion (G3).** At best, A100-Q gives assignment, runtime, own-job
denial, ownership-at-entry, eviction and billing receipts. Per item 4 the affected later stages **hold** unless
the site provides dated policy evidence of node-level exclusion. Obtaining that evidence is the owner's decision.
I am raising this now so that A100-Q's GPU-seconds are not spent on the expectation that it can clear item 5.

## 5 · Failure rules

- Any failed check, missing record, timeout, unexpected restart, or ambiguous submission → **STOP**, charged, no retry. A new ID needs new authority.
- E4 or E5 shows device access beyond the assigned card → **HOLD** of every A100 GPU stage, and no `a100q-02`.
- A failed or ambiguous scheduler query never proves absence. Reconcile live records first, and never resubmit over a dropped connection.
- Protection:
  - eligible capacity only, with no displacement;
  - §4A jobs, services, storage, the relay and transfer headroom untouched;
  - never a context on a non-assigned card;
  - never act on another job.

## 6 · Preconditions before the first submission (all must hold)

1. Science ACCEPT of this exact record, its PLAN row, and the Coordinator's technical and resource clearance.
2. **G1:** a supervisor-provisioned DeepThought route for this worker (owner decision; there is none today).
3. A live slot read at submission: an eligible unclaimed A100-PCIE-40GB, `Start` evaluated against this exact job ad, and the image digest pullable. The 18:46 reading was zero allocatable.
4. **G9 allowance** (§7) granted and reserved atomically before dispatch.
5. Local's independent checks are ready: identity reconciliation, the observation record, and the accounting and failure-rule check. These are described under item 3 of the ruling.

## 7 · G9 allowance: stated, **not available** inside the unchanged cap without a reallocation

Each job reserves its worst case before dispatch, using the G5 rule:
(hard bound 600 + hold interval 60 + vacate bound 60) × 1 card = **720 GPU-s**.
**Request: 2 × 720 = 1,440 GPU-s reserved**, with actual charges debited once at settlement. The expected actual
cost is about 300–700 GPU-s in total, because no model transfer is needed; r4 spent 613 s, of which 274 s was the
model transfer.

**Where it would come from** (ledger `b4f-engineering-ledger.json`, cap 230,746 GPU-s = 64.096111 GPU-h):

| Pool | Size | Spent / debited | Reserved for | Free |
|---|---|---|---|---|
| pre-increment quote (add. 66) | 167,218.002 s | 3,024 s | Ada 8h rows, phase one, calibration ceiling (8h r3 §7; Ada only, no A100 line) | **0.002 s** |
| proof increment (add. 101/120/131) | 63,528 s | 209.254 s | 1c 120, 2c 120, 3b–6b 1,780, long pair 61,208 | **90.746 s** |

**Neither pool has 1,440 GPU-s free.** A100-Q can be funded inside the unchanged cap only by reallocating a
reserved line. Two candidates:
- **(a)** from the Ada long-pair reserve (61,208 s). That pair is held behind exclusive capacity on Ada.
- **(b)** from the unspent Ada 8h-row quote.

Either reallocation reduces the Ada programme by the same amount. That is an owner/Science decision. I assume neither.
**B4F-A100-20 holds the caps unchanged, so A100-Q is unfunded until that decision.**

## 8 · Gap status after this draft

| Gap | Status |
|---|---|
| G1 | owner (supervisor route) |
| G2 | partial in A100-Q (E4/E5, own process) |
| G3 | **not establishable in-job** (§4): needs site evidence; owner |
| G4 | A100-Q `a100q-02` (needs G1) |
| G5 | design closed, inactive (847790dee) |
| G6 | driver closed for 19 Dec; binary listing in E3 |
| G7 | open (Science; FLA fallback observed, not fixed) |
| G8 | closed as an engineering fact (30,709 MiB) |
| G9 | stated here: 1,440 GPU-s, unfunded without a reallocation |
| G10 | closed (r4) |
