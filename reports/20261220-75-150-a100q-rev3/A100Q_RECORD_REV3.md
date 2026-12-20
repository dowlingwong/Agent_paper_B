# A100-Q record rev 3 (compute -75 add. 150 + add. 151 item 2). Draft, inactive, nothing submitted

- **Inputs:** owner-supplied ETP rules and the 21:56 slot read (`reports/20261220-isolation/ETP_HTCONDOR_RULES_AND_SLOTS_2156_20261220.md`); owner decision B4F-TOPAS-1350-20 and the allowance file; rev 2 (`23fb34ffc`, code `ccfb8f42e`).
- **Code:** branch `compute-20261219-75-b4f-launch-binding` fast-forwarded `6f3876b59` → **`20a69c03ae064d78d01a98a81f5853c546241f77`**.
  - Changed: `r1/c3/b4f_a100q_jobs.py`, `r1/c3/b4f_a100q_probe.py` and `r1/tests/test_b4f_a100q.py`, nothing else.
  - Tests: **34 passed**, 0 skipped (`t150-a100q.log`). Rev 2 had 20.
  - Nothing on any launch path imports these modules.
- **Funding:** the ledger line is published (`c7306055d`). The earmarks are `a100q-01-entry` 720 and then `a100q-02-vacate` 720, leaving 0.746 free.
- **No HTCondor query, contact or submission.** Submission happens only after all of the following:
  - Science accepts A100-Q (`20261220-4f-topas-wholecard-staged`);
  - the technical, PLAN, unique-identity, isolation, budget and live-capacity checks pass;
  - **the Coordinator submits**, because this sandbox has no DeepThought route (G1).

## 1 · The rev 2 defect found while mapping the layers (add. 150 item 1)

- Rev 2 started the in-job dead-man (420 s) at the **in-job start**. The schedd `periodic_hold` (540 s) counts from `JobCurrentStartDate`.
- The 19 Dec r4 job spent **274 s** in input transfer. A job like that would reach its dead-man at claim + 694 s, **after** the hold at claim + 540 s, so the hold would pre-empt the dead-man.
- **Rev 3 anchors the dead-man at `JobCurrentStartDate` + 480 s**, read from the job ad. A real-time interval timer covers every step, entry mode included. On firing, the probe fsyncs a `DEADMAN` record and exits 4.
- If the job ad has no claim start, the probe exits 3 **before any GPU library**. This fails closed and is tested.

## 2 · The layers on one clock (seconds after `JobCurrentStartDate`; `layer_map`, no violations)

| Layer | Setting | Fires | Check |
|---|---|---|---|
| 1 in-job dead-man | `--deadman-claim-s 480` | 480; stopped by 510 | it leaves ≥ 120 s of run after a 300 s input-transfer bound |
| 2 `allowed_job_duration` | 510 (execution-relative) | ≥ 510 claim-relative (510 + transfer at the latest) | never before layer 1 ends |
| 3 `periodic_hold` | `time() − JobCurrentStartDate > 540` | raised in [540, 600] (interval 60, **TOpAS value unread**); removed by 660 (vacate 30, output 30) | add. 140 F1: never inside layer 1's stop |
| 4 `+RequestWalltime` | **720** | the site's outer bound | ≥ 660 (covers transfer + run + hold + vacate + output); ≤ the 720 reserve |

- The worst billable time is 660 GPU-s against the 720 reserve (margin 60). The bound holds only for a live `PERIODIC_EXPR_INTERVAL` ≤ 120 s, which must be read before submission.
- Whether the site counts `+RequestWalltime` from the claim or from execution start is unread. It is checked on the claim clock, the earlier reading. If it counts from execution start, layer 4 ends later but layer 3 still removes the job by 660.

## 3 · Both ads (`a100q-01-entry.sub` `85047a51…`, `a100q-02-vacate.sub` `ee9d8573…`)

`check_ad` runs on each rendered ad (final transform = the rendered text itself; no submit-time macros) and refuses (10 tests):

| add. 150 item | Rev 3 |
|---|---|
| 1 `+RequestWalltime` | `+RequestWalltime = 720`, a positive integer (§2) |
| 2 no `+RequestGPUMemoryMB` | absent. Its presence is refused (it would opt into sharing). `GPUMemoryMB` is undefined on the A100 slots: noted, and **nothing is assumed from it** |
| 3 whole card | `request_gpus = 1` exactly (fractions and 2 refused); `+RemoteJob = True` |
| 4 `NVIDIA_VISIBLE_DEVICES` | the ad sets no environment and no `getenv`, and the probe never sets it. **E1 reads it.** E1 passes only if it names exactly one card, equals `AssignedGPUs`, and is a prefix of the machine-ad UUID. The evaluator turns a mismatch into STOP |
| 5 site pin | `requirements = (MY.NumJobStarts == 0) && (TARGET.GPUs_DeviceName =?= "NVIDIA A100-PCIE-40GB") && regexp("^c03-[0-9]+-[0-9]+\\.gridka\\.de$", TARGET.Machine) && …` (the 19 Dec r3 pin form). **NEMO2 and every other flocked pool are excluded.** The exact TOpAS pool attribute is unread, so the Coordinator's live slot read confirms the pattern before submission |
| 6 three separate properties | `evaluate` returns `separation`: **scheduler allocation** (observed or not), **enforceable isolation** ("NOT ESTABLISHED", which no in-job observation can establish) and **continuity** (one job's start count only; preemption, reassignment and the lease through settlement are not established) |

Unchanged from rev 2:
- single use, `max_retries = 0`, and a hold on the first eviction, on a second start and on the wall bound;
- `ON_EXIT_OR_EVICT`;
- G0 before any GPU library (non-assigned `/dev/nvidiaN` is stat-only and never opened; a present node or an unknown policy means HOLD);
- `nvidia-smi -i <UUID>` only;
- accounting from the job record (`RemoteWallClockTime × RequestGPUs`), debited once.

## 4 · CPU rehearsal of the exact payload (`cpu-rehearsal.log`)

- **Frozen copy:** `.compute-supervisor/a100q-rev3-payload/` (mode 0444): both ads and `b4f_a100q_probe.py` `b089cd76…`, which equals the pin.
- **Run on the Mac** with synthetic ads and `NVIDIA_VISIBLE_DEVICES` set:
  - `entry` and `vacate` both write E1 → DEADMAN-armed → E4 → G0 HOLD → EXIT and return rc 3, with no GPU library loaded;
  - with no claim start, the record is E1 → EXIT and rc is 3.
- **Limit:** the CPU rehearsal covers the gate, the anchoring and the refusals. The GPU path (E2–E7, V1) cannot run on CPU. It is covered only by the unit tests' fixtures.

## 5 · Submit-and-record script for the Coordinator (`submit_and_record_a100q01.sh`)

- It is one literal script for `a100q-01-entry` only. In order, it:
  1. verifies both digests;
  2. journals the `intent` (task, host `topas`, kind `htcondor`, key `a100q-01-entry` = `+PbcKey`) **before** submitting;
  3. makes one `condor_submit`;
  4. journals `submitted` with the job id.
- An ambiguous submit is reconciled by `+PbcKey` and never resubmitted.
- **It refuses to run** until a Science acceptance file exists **and** the Coordinator has written its existing authorized route into the `ROUTE` line. This worker does not know that route and must not invent one.
- `a100q-02-vacate` gets its own copy only after 01 passes.

## 6 · Still open

- The live `PERIODIC_EXPR_INTERVAL` and vacate latency on TOpAS (G4).
- The `+RequestWalltime` clock.
- The pool attribute for the site pin.
- G1 (route).
- Enforceable isolation and continuity, which are not established by anything here.
- Both long GPU proofs stay binding, and the Ada-bound identities and STOPs are preserved.
