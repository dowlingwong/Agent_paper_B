# A100-Q record rev 3 (compute -75 add. 150, add. 151 item 2, add. 152). One record plus code. Draft, inactive, nothing submitted

- **Inputs:**
  - the owner-supplied ETP rules and the 21:56 slot read (`reports/20261220-isolation/ETP_HTCONDOR_RULES_AND_SLOTS_2156_20261220.md`);
  - B4F-TOPAS-1350-20 and its allowance;
  - the Science staged ruling `B4F_TOPAS_WHOLECARD_STAGED_SCIENCE_RULING.md` (add. 152);
  - rev 2 (`23fb34ffc`, code `ccfb8f42e`).
- **Code:** `compute-20261219-75-b4f-launch-binding` fast-forwards `6f3876b59` → `20a69c03a` → **`1723b966e77c54027d4a54cbb686e2105dc4635e`**.
  - Changed: `r1/c3/b4f_a100q_jobs.py`, `r1/c3/b4f_a100q_probe.py` and `r1/tests/test_b4f_a100q.py` only.
  - Tests: **35 passed**, 0 skipped (`t150-a100q.log`). Rev 2 had 20.
  - Imported by no launch path.
- **Pins** (`A100Q_PINS_REV3.json`):
  - ad `a100q-01-entry.sub` `5b1733a5…`;
  - ad `a100q-02-vacate.sub` `63037181…`;
  - probe `58861077…`;
  - jobs module `6896eaf7…`;
  - image `49dd9900…` and `libggml-cuda.so` `56bdbdc3…` (as in rev 2).
- **Funding:** the ledger line `c7306055d` earmarks `a100q-01-entry` 720 and then `a100q-02-vacate` 720, with 0.746 left free.
- **No HTCondor query, contact or submission was made.** Submission happens only after Science accepts the stage, all the gates pass, and the Coordinator submits through its route (G1).
- Local checks this record next (-80 add. 50).

## 1 · The defect found in rev 2, and the layers on their real clock origins (S4, add. 150 item 1)

**The rev 2 defect:** rev 2 timed the 420 s dead-man from the **in-job start**. After the 19 Dec r4 input transfer of 274 s, it would fire at claim + 694 s, which is after the hold at claim + 540 s. **The hold pre-empted the dead-man.**

**Rev 3 fix:**
- The dead-man is anchored at `JobCurrentStartDate`, read from the job ad. A real-time interval timer covers every step.
- On firing, it fsyncs `DEADMAN` and exits 4. The context is released by process exit.
- If there is no claim start, the job exits 3 before any GPU library.
- Science noted that 540 + 120 + 30 + 30 uses all 720, so the layers were retuned for a **120 s worst-case evaluation delay**.

| Layer | Clock origin | Setting | Fires (s after `JobCurrentStartDate`) |
|---|---|---|---|
| 1 in-job dead-man | claim (job ad) | `--deadman-claim-s 420` | 420; stopped by 450. Leaves ≥ 120 s after a 300 s input-transfer bound (r4: 274) |
| 2 `allowed_job_duration` | execution start (≥ claim) | 450 | ≥ 450, at the latest 450 + transfer. Never before layer 1 ends |
| 3 `periodic_hold` | claim (`time() − JobCurrentStartDate`) | > 460 | raised in [460, 580] at a 120 s evaluation delay; vacate ≤ 30 s and output transfer ≤ 30 s, so **removed by 640** |
| 4 `+RequestWalltime` | unread (checked on the claim clock, the earlier reading) | 720 | outermost; ≥ 640 and ≤ the reserve |

**The 720 GPU-s maximum per job.** Every billable phase lies after `JobCurrentStartDate`: image start, input transfer, run, eviction, output transfer.
- **Within our layers the worst case is 640, a margin of 80.** The bound holds for an evaluation delay ≤ 200 s or an output transfer ≤ 110 s (both tested).
- **Hand-back.** Slot hand-back after the shadow exits is not in `RemoteWallClockTime`. A site record that bills it is reconciled at settlement, and any excess is a STOP to the owner.
- **What we cannot enforce.** The live `PERIODIC_EXPR_INTERVAL`, the site's walltime clock and its kill latency are unread, so what is shown is enforceable only given those reads. Each must be read live before dispatch: interval ≤ 120 s, vacate ≤ 30 s.
- **Aggregate liability.** It is reserved atomically against the live ledger: one job at a time, 720 each, in stage order.

## 2 · S1: ads, the effective ads and the card

**Rendered ads.** Both final ads are the rendered text, with no submit-time macros. `check_ad` refuses each of the following (10 tests):
- a fractional request or `request_gpus ≠ 1`;
- any `RequestGPUMemoryMB`;
- a missing or non-integer `+RequestWalltime`;
- an environment or `getenv` touching `NVIDIA_VISIBLE_DEVICES` or `CUDA_VISIBLE_DEVICES`;
- a missing `+RemoteJob = True`;
- a missing restart guard;
- a missing site pin.

**Site pin.** `TARGET.GPUs_DeviceName =?= "NVIDIA A100-PCIE-40GB"` and `regexp("^c03-[0-9]+-[0-9]+\\.gridka\\.de$", TARGET.Machine)`. This is the r3 19 Dec pin form, and it excludes NEMO2 and the other flocked pools. The exact TOpAS pool attribute is unread; the Coordinator confirms it on the live slot read.

**Effective ads.** The submitted ad (`condor_q -l` right after submission) and the matched ad (the job ad in the job's own `_CONDOR_JOB_AD`, plus the history ad) must repeat the same values. Local's check diffs them against the rendered text. Any difference is a STOP.

**Unique card.**
- E1 requires `NVIDIA_VISIBLE_DEVICES` to be a single short UUID equal to `AssignedGPUs` and a prefix of the machine ad's full `DeviceUuid`.
- That full UUID must equal `GPU UUID` in `/proc/driver/nvidia/gpus/<the assigned PCI>/information`. Only that one entry is read.
- So one short UUID resolves to one physical card. Two cards matching the short prefix would be visible only to the site, so a **non-unique prefix cannot be excluded in-job**. That limit is stated.

**Scheduler evidence we can gather read-only from our own job's records:**
- the job ad's `AssignedGPUs` and `RemoteHost`/slot name;
- the machine ad of our own slot (`_CONDOR_MACHINE_AD`): its `GPUs`/`AssignedGPUs` and the nested `GPUs_<id>` ad;
- the user log's execute and evict events;
- the history ad (`NumJobStarts`, `RemoteWallClockTime`, `LastRemoteHost`).

Together these show that **our claim was given the card** as a whole-card, non-fractional allocation.

**What stays unprovable without site records:** that the startd removed the card from competing matches for the whole claim, that no other slot advertises it, and that local, container or privileged users cannot open it. These cover the partitionable-slot accounting of other slots, the device limiter and the local sessions.

## 3 · S2: observations before any GPU library

The order is E1 binding → `DEADMAN-armed` → E4 → G0, and only then NVML or CUDA.
- **E1** reconciles the slot, job, UUID, PCI, device minor and process identity (pid, starttime, NSpid).
- **E4** stats the device nodes only, never opening them, and records the device policy: cgroup v1 `devices.list` if readable; for cgroup v2 the policy is **UNKNOWN**.
- **G0** returns HOLD on any non-assigned `/dev/nvidiaN`, an ambiguous mapping or an unknown policy.

After G0:
- **Entry:** E6-entry checks a clean idle reading against the verified A100 baseline (4 MiB, 0 compute apps).
- **Ownership:** E6-context ownership is positive by our NSpid. Memory deltas are not used as ownership.
- **Cleanup:** E6-release is in-job. **Independent cleanup** is the post-exit idle of the card, which cannot be observed in-job. It needs the next job's E6-entry or a site record. That limit is stated.
- **Cgroup:** cgroup membership is recorded in E4 (`/proc/self/cgroup`).

## 4 · S3: eviction

- **One-start interlock before any rematch:** `requirements` includes `MY.NumJobStarts == 0`, `max_retries = 0`, and `periodic_hold` on `JobStatus == 1 && NumJobStarts >= 1` and on `NumJobStarts > 1`.
- **Durable records:** `records.jsonl` (fsynced per line) and `ON_EXIT_OR_EVICT` transfer.
- **Unexpected eviction:** it consumes the attempt and stops progression. The evaluator returns STOP for `NumJobStarts ≠ 1`.
- **Q-02 deliberate vacate:** **only after verified live CUDA activity.**
  - The vacate mode runs one kernel per second.
  - Every 10 kernels it publishes `PbcHeartbeat` to the **schedd's job ad** with `condor_chirp set_job_attr` (`+WantIOProxy = True`). This is independent of the in-job records.
  - The Coordinator reads two consecutive advancing heartbeats before it issues our own `condor_vacate_job`. A missing chirp is recorded (`condor_chirp not found`) and means **no vacate**.
  - Then the following are recorded, with timestamps: the signal (V1), termination, drain (E6-release), the first-eviction hold at exactly one start (V3), release and settlement.

## 5 · S4: the rest of the record

- **Fresh single-use identities:** `a100q-01-entry` and `a100q-02-vacate`. Q-01 passes and settles before Q-02, with zero retries.
- **Pins:** above. The driver compatibility is the r4 reading, and E2 re-reads it in-job.
- **G0 failure:** exit 3 with no GPU library loaded, which the evaluator reports as HOLD.
- **End-to-end containment tests:** dead-man firing (subprocess test, exit 4), refusal without a claim start, and gate-before-library.

## 6 · CPU rehearsal against the exact payload (`cpu-rehearsal.log`)

- **Frozen copy:** `.compute-supervisor/a100q-rev3-payload/` (0444), with both ads and the probe `58861077…`, equal to the pins.
- **On the Mac:**
  - `entry` and `vacate` with `--deadman-claim-s 420` each write E1, DEADMAN-armed, E4, G0 HOLD and EXIT, and return rc 3 with no GPU library;
  - with no claim start, E1 then EXIT, rc 3.
- **Limit:** the GPU path (E2–E7, V0/V1, chirp) cannot run on CPU. It is covered by unit-test fixtures only.

## 7 · G1: the route, and the intent format

`submit_and_record_a100q01.sh` is the literal script for the Coordinator. It:
1. verifies the ad and probe digests above;
2. journals the intent **before** submission, as JSON on stdin to `start_workers.py --compute-event intent`: `{"task":"compute/20261219-75","host":"topas","kind":"htcondor","key":"a100q-01-entry"}`. The key equals `+PbcKey` in the ad, so the next round can look it up;
3. makes one `condor_submit -terse`;
4. journals `submitted`, with the same fields plus `"remote_id":"<cluster.proc>"`.

An ambiguous submit is reconciled by `+PbcKey` and never resubmitted.

**The script refuses to run** while either of these holds:
- there is no `SCIENCE_ACCEPT_A100Q.txt`;
- the `ROUTE` line is unfilled. This worker does not know the Coordinator's route and does not invent one.

## 8 · Still open

- Live reads before dispatch: `PERIODIC_EXPR_INTERVAL` (≤ 120 s), vacate latency, the `+RequestWalltime` clock and the pool attribute.
- Whether `condor_chirp` is present in the container.
- Not established by anything here: enforceable isolation and continuity, meaning no preemption, no reassignment before verified idle, and the lease through settlement.
- Both long GPU proofs stay binding, and the Ada-bound identities and STOPs are preserved.
