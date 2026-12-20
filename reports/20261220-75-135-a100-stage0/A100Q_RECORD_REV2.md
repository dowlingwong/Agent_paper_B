# compute/20261219-75 add. 139 · Stage A100-Q · qualification record **rev 2** (funding deferred; nothing submitted)

Status: **rev 2 for Science**. It answers ruling `B4F_A100Q_DRAFT_SCIENCE_RULING.md` items 1 and 3–5 and replaces the
draft `A100Q_DRAFT.md` (55a83f5ba). **It authorizes nothing.** Funding is deferred. Without dated site evidence of
outer exclusion (item 2), A100-Q clears **none** of items 5–7: containment and timing, equivalence and comparability,
recovery qualification, pooling or production. That route decision is with the owner. No contact was made.

This turn made no GPU submission, no HTCondor query, no Ada contact and no spending. No Ada CPU attempt 3 was made;
both STOPs are kept. A 606 s, S 10 s and δ 6 s stay provisional (item 6).

**Code:** `ccfb8f42e27ca9387cec94df74d3fa06bb0ac06b` on `compute-20261219-75-b4f-launch-binding`. It fast-forwards
4e0aa53a7 and adds `r1/c3/b4f_a100q_probe.py`, `r1/c3/b4f_a100q_jobs.py` and `r1/tests/test_b4f_a100q.py`.
Nothing imports or submits them. Tests: `test_b4f_a100q.py` + `test_b4f_htcondor_limits.py` give **20 passed, 0
skipped**. Pins are in `A100Q_PINS.json`. The exact submit texts are `a100q-01-entry.sub` and `a100q-02-vacate.sub`.

## 1 · Scope (item 1)

The record keeps two sequential, single-use, non-study jobs with zero retries: `a100q-01-entry`, then
`a100q-02-vacate` only after a PASS of the first. Neither uses a study model, task data or a protected input.

On the tested deployment, A100-Q can establish:
- binding;
- runtime and binary inventory;
- limited device enforcement;
- eviction behaviour;
- accounting.

It cannot establish outer exclusion (§6). Stage 0 continues separately, CPU only.

## 2 · Device observation: no non-assigned opens, gate before any GPU library (item 3)

The rules below are enforced in `b4f_a100q_probe.py` and tested on CPU.

| Step | What it reads | How | Never |
|---|---|---|---|
| **E1 binding** | `AssignedGPUs`, slot `Name`, `Machine`, `GlobalJobId`, `PbcKey`, `NumJobStarts`, `JobCurrentStartDate`; the assigned GPU's nested machine-ad entry `GPUs_<id>` (`DevicePciBusId`, `DeviceUuid`) | `$_CONDOR_JOB_AD`, `$_CONDOR_MACHINE_AD` (files) | — |
| | `GPU UUID`, `Device Minor`, `Model` of the **assigned** card | `/proc/driver/nvidia/gpus/<assigned PCI>/information` only | no listing or read of other cards' procfs entries (tested) |
| | process identity | `/proc/self/stat` start time, `NSpid`, `/proc/self/cgroup`, uid | — |
| **E4 policy** | every `/dev/nvidiaN` | `os.stat` only: char, major, minor, mode | no `open`/`os.open` on any device node (tested with both patched to fail) |
| | effective device policy | cgroup v1 `devices.list` if readable (= verified); cgroup v2 eBPF is unreadable unprivileged, so the policy is **unknown** | — |
| **G0 gate** | PASS only if all hold: UUID in the machine ad = UUID in procfs; the assigned node is char 195:minor; **no non-assigned `/dev/nvidiaN` is present in the job** | — | if G0 fails: no `nvidia-smi`, no `torch`, no NVML/CUDA load (tested); records E1/E4/G0, exit 3 = **HOLD** |

Present nodes and unknown enforcement:
- A non-assigned node that is present fails G0 **even under a verified deny policy**. A GPU library could otherwise
  attempt to open it, and a denied attempt is still an attempt.
- Unknown enforcement stays unresolved, as the ruling requires.

After G0 passes, only the assigned node exists in the job's `/dev`. All later steps run under that condition:
- **E2.** `/proc/driver/nvidia/version` and `nvidia-smi -i <assigned UUID> -q`. Every `nvidia-smi` call carries
  `-i <UUID>`. There are no unrestricted queries.
- **E3.** sha256 of `/opt/r1/llama/bin/libggml-cuda.so` = `56bdbdc3…859a`. Then `cuobjdump --list-elf` if the image
  has it, otherwise the pinned fatbin parser (`fatbin_sm_versions`, tested on synthetic fatbins only). This
  establishes **binary presence only**. G7 (FLA/Triton fallback) stays open.
- **E5.** Masked `torch.cuda.device_count()` = 1. The unmasked enumeration of the draft is **removed**.
- **E6.** At entry the card must show zero compute apps and memory ≤ the **A100 idle baseline 4 MiB** (A100-PCIE-40GB,
  TOpAS r4 760398.0 baseline/after). Then one 64 MiB torch context. Ownership: every compute app on the card must be
  one of our `NSpid` values. After `empty_cache` the card is read again.
- **E7.** `readlink` of `/proc/*/fd` for the **assigned** node, in the job's PID namespace only. This is limited
  evidence.

**Open item for Local/Science (E6).** Inside a container, `nvidia-smi` may report host-namespace PIDs that are absent
from `NSpid`. The parser then **fails closed (STOP)**. It does not fall back to matching by memory delta. Whether a
weaker match is acceptable is Science's call; until then it is a STOP.

## 3 · Pins and procedures (item 4)

Recomputed from the committed files by `pins.py` (`A100Q_PINS.json`):

| Item | Pin |
|---|---|
| image | `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949` (by digest only) |
| interpreter | `/opt/r1/envs/trackp/bin/python` (torch 2.6.0+cu124 in r4) |
| library | `libggml-cuda.so` sha256 `56bdbdc3bcfa109e57406af682c991ea4b1250d946a0ab95e6fc8135ac79859a`, checked in job (E3) |
| probe (with the fatbin parser) | `b4f_a100q_probe.py` sha256 `c1c6ff63635aa330b5b94dda6a693608f9c9f7e72e0c67fdad67ffdcfc11cbf3` |
| job ads + bound + parser | `b4f_a100q_jobs.py` sha256 `3600e38974591e4bddc032908ac2547fcbde8733d0fefd6c513b5083be7bae9b` |
| submit `a100q-01-entry` | sha256 `a26f23c1bf29f56f681276dcc64d19749015b95c469bba08ec0193fbb7fbae8f` |
| submit `a100q-02-vacate` | sha256 `6669902155a62abc4aacf4f8b45ffa70ea4a104b54f4c7aec6c8d803028dc05f` |
| code commit | `ccfb8f42e27ca9387cec94df74d3fa06bb0ac06b` |

The library is pinned in the job (E3), not here: this worker has no image layer and cannot hash it.

**Not yet pinned (needs G1, read live at submission):**
- the image-digest pull on the execute node;
- the driver build;
- the TOpAS `PERIODIC_EXPR_INTERVAL`;
- the vacate latency.

**One start, and a hold on the first eviction.** The job ad sets:
- `requirements = (MY.NumJobStarts == 0)` and `max_retries = 0`;
- `periodic_hold = (JobStatus == 1 && NumJobStarts >= 1) || (NumJobStarts > 1) || (JobStatus == 2 && time() - JobCurrentStartDate > 540)`.

The first clause holds the job the first time it is idle after one start, which is what an eviction produces. The
`requirements` clause stops a second match meanwhile. This replaces the draft's `NumJobStarts > 1`, which cannot
hold at one start.

**Durable signal and transfer records:**
- every probe record is one JSON line, flushed and fsynced;
- `when_to_transfer_output = ON_EXIT_OR_EVICT` returns `a100q_out/` on eviction;
- the HTCondor user log `<key>.userlog` on the submit side records the evict, hold and terminate events with times.

**Vacate job: an active context.** `a100q-02-vacate` keeps one 64 MiB CUDA allocation and runs one kernel per second
until SIGTERM. The handler records the signal and the time (V1), releases the context and reads the card. A sleep
is no longer used. `job_max_vacate_time = 30`.

Observation procedure, submit side (to be run only after Science ACCEPT, G1 and funding):
1. live slot read against this exact ad;
2. journal intent;
3. submit `a100q-01-entry`;
4. journal submitted;
5. `condor_history` of the job plus the user log;
6. `evaluate()`.

For `-02`, the steps are the same, then:
1. once V0 heartbeats appear, run `condor_vacate_job <own id>` once and record the command time;
2. read the user log for the evict and hold events (**V3** = held with `NumJobStarts == 1`);
3. `condor_rm` the held job;
4. reconcile its history (V5 billing).

**V4 (card drained and slot released) is observable only as the slot's ad. That is not exclusion.**

**Failure handling:**
- `evaluate()` fails closed: a missing or extra record, a missing history ad, a charge above 720 s, more than one
  start, a non-own compute process, or no hold after the vacate all give a STOP.
- G0 gives a HOLD.
- Every attempt is kept.
- Uncertain liability is reconciled before any further dispatch.

Local independently checks identity, observation, failure handling and accounting (item 4).

## 4 · 720 GPU-s bounds every billable phase (item 5)

The charge is `RemoteWallClockTime × RequestGPUs` (1), and it counts from `JobCurrentStartDate`. Image start, input
transfer, run, eviction and output transfer all lie after that point. The layers are ordered:
in-job dead-man **420 s** < `allowed_job_duration` **480 s** (execution-relative) ≤ schedd hold **540 s**.

| Phase | Worst case (s) |
|---|---|
| hold threshold after the claim start | 540 |
| periodic evaluation lateness (HTCondor default; **TOpAS value unread**) | 60 |
| `job_max_vacate_time` (SIGTERM → SIGKILL) | 30 |
| output transfer (a few kB) | 30 |
| **worst billable** | **660 ≤ 720** (margin 60) |

**Conditions on the bound:**
- The bound holds while the live `PERIODIC_EXPR_INTERVAL` is ≤ **120 s** (break-even, tested). Reading it live is a
  precondition (§7).
- Queue time before the claim is not billed, and an unstarted job is removed after 2,700 s.
- Slot drain and hand-back after the shadow exits are **not** in `RemoteWallClockTime`. If the independent site
  record bills them, E8 reconciliation shows the difference, and any excess over 720 s is a STOP to the owner.

Reservation: 720 GPU-s is reserved atomically before each submission, and the actual charge is debited once at
settlement. The total request is unchanged at **1,440 GPU-s** for both jobs.

## 5 · Ledger reconciled against the exact cap (item 5; Science's 0.002 s note)

Ledger `reports/b4f-engineering-ledger/b4f-engineering-ledger.json` (as of 17:38:01Z) is unchanged by this turn.
Seconds govern. The exact cap is **230,746.000 GPU-s**, and 64.096111 GPU-h is only its display.

| Pool | Exact size (s) | Spent | Reserved for | Free |
|---|---|---|---|---|
| pre-increment quote | **167,218.000** (= 230,746 − 63,528) | 3,024 | Ada 8h rows, phase one, calibration ceiling: 164,194.000 | **0.000** |
| proof increment | 63,528.000 | 209.254 | 1c 120, 2c 120, 3b–6b 1,780, long pair 61,208 = 63,228 | **90.746** |
| **total** | **230,746.000** | 3,233.254 | 227,422.000 | **90.746** |

The draft's "0.002 s free" came from displaying the pre-increment quote as 46.449445 GPU-h × 3,600 = 167,218.002 s.
Against the exact cap that pool is 167,218.000 s and has nothing free.

**At most 90.746 GPU-s is available. That is less than one job's 720 s reserve.** Taking from the 61,208 s long-pair
reserve would underfund its two fixed paths (ruling rationale). **A100-Q remains unfunded.** I assume no
reallocation.

Limit: I did not re-add the individual Ada line items inside the 164,194 s. The ledger carries them as one reserved
quote.

## 6 · What A100-Q still cannot show (item 2; unchanged, restated)

From inside our own job, A100-Q cannot establish:
- reciprocal exclusion against other jobs, local sessions, containers or privileged paths;
- protection of existing handles in other namespaces;
- device recreation;
- an independent fence from clean entry through post-release idle.

`AssignedGPUs`, masks, idle snapshots and slot ads are not exclusion. That needs dated, attributable site evidence,
matching denial tests and independent host-level observation, which is the owner's route decision.

## 7 · Preconditions before any submission (all must hold; none holds today)

1. Science ACCEPT of this exact record, its PLAN row, and Coordinator technical and resource clearance.
2. **Owner-authorized funding.** Only 90.746 s is free (§5).
3. **G1:** a supervisor-provisioned DeepThought route. There is none for this worker.
4. A live read at submission:
   - an eligible unclaimed A100-PCIE-40GB, with `Start` evaluated against this exact ad;
   - the image digest pullable;
   - the driver build;
   - `PERIODIC_EXPR_INTERVAL` ≤ 120 s.
5. Local's independent checks are ready.
6. Release of the governing pause.
7. Item 2 site evidence. Without it, the stages after A100-Q stay held.

## 8 · Gap status after rev 2

| Gap | Status |
|---|---|
| G1 | owner (supervisor route) |
| G2 | in-job enforcement is now the **G0 gate**: absence of non-assigned nodes, observed by stat only. A present or unknown-policy node = HOLD |
| G3 | **not establishable in-job**; needs owner site evidence |
| G4 | V1–V5 designed (active context, hold on first eviction, user log); needs G1 and funding |
| G5 | design closed, inactive (847790dee); A100-Q limits in `b4f_a100q_jobs` |
| G6 | driver: live read at submission. Library: E3 presence |
| G7 | open (Science) |
| G8 | closed as an engineering fact (30,709 MiB) |
| G9 | 1,440 GPU-s requested; **0 + 90.746 s free** against the exact cap; unfunded |
| G10 | closed (r4) |
| A/S/δ | provisional (606 / 10 / 6). Revalidate on the intended A100 deployment before timing acceptance (item 7). No Ada attempt 3 |
