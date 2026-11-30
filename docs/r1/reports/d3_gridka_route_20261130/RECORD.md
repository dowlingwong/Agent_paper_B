# GridKa GPU route: A100 and V100S flocking probes PASS; D.3 preflight queued — `compute/20261130-02`

**Task:** `compute/20261130-02` (correction of the HTCondor pool reading; V100S probe via flocking;
D.3 single-card preflight; 3-hourly pool-read rewrite). **Base:** `origin/main`
`2872041548bc27bfe69e40d4bc27eb10692fe5ff`.
**Deliverable branch:** `compute-20261130-02-gridka-route`.

**Result: both GridKa flocking probes PASS; the D.3 container preflight is queued, not verified.**
All three probe jobs ran and exited 0. Job `760178` ran on `slot1_6@c03-001-167.gridka.de` with
`AssignedGPUs = GPU-2bf0c296` (NVIDIA A100-PCIE-40GB, capability 8.0, driver 610.57.04, 6 s execute,
10 s slot busy). Jobs `760177` (machine-restricted) and `760179` (any V100S) both ran on
`slot5_1@c03-001-159.gridka.de` with `AssignedGPUs = GPU-d253f763` (Tesla V100S-PCIE-32GB, capability
7.0, driver 580.173.02, 32,768 MiB, 3 s execute; 59 s / 5 s slot busy). In every case
`CUDA_VISIBLE_DEVICES` was the assigned UUID and `torch 2.5.1+cu121` saw exactly one GPU of the
expected name and capability. The two V100S jobs were **Idle** from submission (00:29Z/00:33Z) and
terminated at **00:55:37Z/00:55:43Z** (the probe processes ended 00:55:36Z/00:55:42Z); the wait was a
normal queue/negotiation wait, not a permanent drain. The D.3 preflight `760180` is **Idle**: it
targets only `c03-001-167`, which had 0 free CPUs/GPUs at the read (all resources in claimed dynamic
slots); `c03-001-175` (`Start = false`) and `-179` (0/0) are context, not causes; the pinned v2.2
container therefore did not start and its in-container input hashes remain
unverified. This is a capacity finding, not a STOP of evidence; no evidence run was scheduled on
this route.

## Submissions (all from the deepthought schedd, `dwong`, flocking to `c03-001-140.gridka.de`)

| Job | Purpose | Request | Outcome |
|---|---|---|---|
| `760177` | V100S probe, machine restricted to `c03-001-159` | 1 GPU, 1 CPU, 2,048 MB, 2,000,000 KB, Docker, `+RequestWalltime 120` | **PASS**: `slot5_1@c03-001-159`, `GPU-d253f763`, exit 0 (idle 00:29–00:55Z, then ran) |
| `760178` | A100 probe on `c03-001-167` | same shape | **PASS**: ran on `slot1_6@c03-001-167`, `GPU-2bf0c296`, exit 0 |
| `760179` | V100S probe, any V100S slot | same request values, simpler requirements (no explicit resource comparisons), no machine restriction | **PASS**: `slot5_1@c03-001-159`, `GPU-d253f763`, exit 0 |
| `760180` | D.3 single-card preflight, pinned v2.2 image, inputs by file transfer | 1 GPU, 4 CPUs, 32,000 MB, 20,000,000 KB, target `c03-001-167` | **Idle**, no free A100 slot (00:34:16Z; still Idle at 00:58Z) |

The request shape is the corrected one used by the completed P4 jobs: `Arch == X86_64`,
`HasDocker`, `HasFileTransfer`, resource comparisons, `+RemoteJob = true`. The `condor_status -af`
`Start` value is `undefined` on these slots and is **not** false. The schedd log timestamps are CET;
all times here are UTC (the schedd log's `01:29:29` is `00:29:29Z`). The probes prove flocking works
for both the A100 and V100S classes. At 00:51Z the pool-aware analysis still reported "7 would match
if drained / 0 match and willing" for the V100S job, but the job then matched and completed at
00:55Z; an "if drained" category is not a permanent state, and the observed completion is the
authoritative result.

## A100 probe capture (`760178`)

| Item | Value |
|---|---|
| Slot / GPU | `slot1_6@c03-001-167.gridka.de`; `AssignedGPUs = GPU-2bf0c296` (UUID `2bf0c296-e7d9-3afb-54c6-d04540381f99`) |
| GPU | NVIDIA A100-PCIE-40GB, 40,960 MiB, capability 8.0, driver 610.57.04 |
| Visibility | `CUDA_VISIBLE_DEVICES=GPU-2bf0c296-…`; `torch.device_count() == 1` and `torch.cuda.get_device_name(0)` is the A100 |
| Runtime | start `00:31:41Z`, end `00:31:45Z`; execute 6 s, slot busy 10 s; exit 0 |
| Image | `pytorch/pytorch:2.5.1-cuda12.1-cudnn9-runtime` (probe only; the D.3 candidate is v2.2) |
| Capture | `a100.out` sha256 `dfe2b547045356b11237e6a651b1820423f8def9cb729bed58c02df14ecf695e` |

Two caveats are recorded: `nvidia-smi -L` (and the probe's full `--query-gpu`) lists all eight host
GPUs because it ignores `CUDA_VISIBLE_DEVICES`; the D.3 `preflight.sh` uses `nvidia-smi -i
"$GPU_UUID"` to see the one assigned card, while the probe PASS rests on `CUDA_VISIBLE_DEVICES` and
torch's `device_count: 1`. The container's `hostname -f` fails with `Name or service not known`
(`a100.err`; the V100S `.err` files carry the same error and their `host` fields are empty too), so
the probe's `host` field is empty; `submit/probe.sh` still calls `hostname -f`. The D.3 preflight script was adjusted to count the **assigned** GPU via
`AssignedGPUs`/`CUDA_VISIBLE_DEVICES` rather than all host GPUs (otherwise the prior script's
`expected exactly one visible GPU` check would falsely STOP on an eight-GPU host).

## V100S probe capture (`760177`, `760179`)

| Item | Value |
|---|---|
| Slot / GPU | both on `slot5_1@c03-001-159.gridka.de`; `AssignedGPUs = GPU-d253f763` (UUID `d253f763-fe7e-c5a3-6bec-786eedfe5730`) |
| GPU | Tesla V100S-PCIE-32GB, 32,768 MiB, capability 7.0, driver 580.173.02 |
| Visibility | `CUDA_VISIBLE_DEVICES=GPU-d253f763-…`; `torch 2.5.1+cu121` sees exactly one V100S |
| Runtime | `760177` start `00:55:34Z`, end `00:55:36Z` (3 s execute, 59 s slot busy); `760179` start `00:55:40Z`, end `00:55:42Z` (3 s execute, 5 s slot busy); both exit 0 |
| Capture | `v100s.out` `010ce1b8…`; `v100s_any.out` `39c74e20…` |
| Wait | both jobs were Idle from 00:29/00:33Z until they matched and ran at 00:55Z; no request edit or resubmission |

Foreign compute processes were visible in `nvidia-smi` on the host (PIDs 2611521, 1946655, 1336653);
none was touched or inspected beyond count/memory.

## V100S finding and the correction

The coordinator's correction is confirmed: `undefined` is job-dependent, not false, and the V100S
class is usable. The two V100S probes waited in the queue and then ran on
`slot5_1@c03-001-159` with `GPU-d253f763`, capability 7.0, driver 580.173.02, 32,768 MiB, and torch
seeing exactly one V100S; both exited 0. The `-159` pslots show `Requirements = error` /
`WithinResourceLimits = error` in the ad display, which is the job-dependent-expression artifact, and
the pool-aware `-better-analyze` at 00:53:15Z (capture in commit `125bd1a4`; the final 00:58:15Z
capture has empty analysis for the completed probes) reported "6–7 would match if drained / 0 match
and willing" for the then-Idle V100S job; the actual match at 00:55Z is the authoritative evidence. No request was edited, and no job was
removed.

## D.3 preflight status and the requested shape

The inherited P.4/D.3 request shape (8 CPUs, 131,072 MB, 150,000,000 KB) has **no matching unclaimed
slot** at this read: the `-167` pslot advertises `Cpus = 0`, `GPUs = 0`; the V100S pslots have
14 CPUs but only 90–112 GB; `-175` is `Start = false`; `-179` is 0/0. The queued `760180` therefore
uses the proven P4 shape (4 CPUs, 32,000 MB, 20,000,000 KB) and still cannot match while `-167` has
no free resources. The candidate v2.2 image and the transferred-input hash check are **unverified**
this round. Next round: re-check `760180`; if it matches, collect `handback/` and verify the input
hashes and `/opt/r1/VERSIONS.txt`. If `-167` stays full, the queued JDL pins `-167`/A100, so a
V100S preflight would be a new submission (not the same job); the request shape is not a signed
evidence condition for this engineering preflight. The queued JDL also changes the prior
`universe = container`/`container_image` to `universe = docker`/`docker_image` because the proven P4
jobs ran as `JobUniverse 5`; that change is disclosed here and the image digest is unchanged. The
V100S probes show the same `universe = docker` shape works on `-159`.

## Pool-read rewrite (item 3)

`submit/pool_read_20261130.sh` replaces the flat `-af Start` read. It reports a **per-machine**
summary (unique machine GPUs from `DetectedGPUs`, not the pslot-sum or `TotalGPUs / pslot_count`
view; pslot count,
unclaimed pslots, advertised unclaimed pslot GPUs, CPUs, memory, states), the raw `Start` and
`Requirements`/`WithinResourceLimits` expressions per slot, and for each supplied job id the
`condor_q` state, `condor_history` fallback, the observed `RemoteHost`/`AssignedGPUs` (`observed_match`),
and the **pool-aware** `condor_q <job> -better-analyze -pool c03-001-140.gridka.de` output. The
pool-aware form is the one that reports "would match if drained" and "0 match and willing"; the local
submit-pool analysis alone is not enough for a flocked job. `condor_status -af Start` prints
`undefined` (job-dependent, not false), so the script prints the raw expression and relies on the
pool analysis and the observed match, never on `undefined = false`.
Capture: `pool_read_20261130.txt` sha256 `c40b39f66e9899bac099aa661ead8bd340101949f7b3b3c39a4bc668d654bc08`
(261 lines, 2026-11-30T00:58:15Z).

## Pins and inputs

| Item | sha256 |
|---|---|
| `submit/probe.sh` | `6540c5b002a883b71db6c373f9c6eea4eb6c2ee31c3d18915934e7e3e91d07a4` |
| `a100.out` | `dfe2b547045356b11237e6a651b1820423f8def9cb729bed58c02df14ecf695e` |
| `v100s.out` / `v100s_any.out` | `010ce1b85b5e251a0b16414ebc03f6d8c05a197b65960a507dfe8e2c96bb2e99` / `39c74e201abf85e88fffa79884e52d9453b093a34033e66793a0201a17499dc2` |
| `submit/probe_v100s.jdl` | `13176329737aa737066e7dde668b7f049899b7f875f695c8f551c31351c2bbb3` |
| `submit/probe_a100.jdl` | `214c49c9ec08ee8c8239a3ce66af1cf39b9374ab83695e0919d012430d376c3d` |
| `submit/probe_v100s_any.jdl` | `e7fac6c71c0dfc2c353a2524a5e33ab651d6c65f7fd7946b9da59534f2b37522` |
| `submit/preflight.sh` | `bf3e136c55ae7979f920066b852260e801c3b8def0922ec9efa361f2766a8fa5` |
| `submit/preflight_a100.jdl` | `072380a251f28f66357f96cbe1739ac5330e7726e3cab9de30766c7a2138e6b7` |
| `submit/pool_read_20261130.sh` | `a5a20329be5555f7c0e7adfb8738acdfe2a932399a7d91333cea1eccdef59b0d` |
| Preflight input `trackp_ada_v1.json` | `c249b27e57466181618c57562f956e6c1adfced9fb2534bd747ede0b190695e5` |
| Preflight input `p4_probe_spec.json` | `45ac32a50b4d1de826c94800907049c45426505ad06c193dd3b632cba9039d9e` |
| Preflight input `D3_PREDECL_R4_20261127.md` | `68f56dc2cb4768ca1729486510c695870aa8e19a08e0194ef99f3b835c3d5001` |

The three inputs are the 27 Nov preflight copies (non-sealed fixtures) whose `PREFLIGHT_INPUTS.sha256`
verifies locally; the deepthought submit directory retains the same manifest and inputs. The current
`main` versions of two of them differ from that manifest, so the exact 27 Nov copies are used and
recorded here. The pinned candidate container is
`ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`
(v2.2, R1-TRACKP-IMAGE-V22-B).

## Independent review

**Final review: `ACCEPTED WITH MINORS`**, by a fresh compute subagent that did not write the unit
(read-only; `REVIEW.md` in this directory, review commit `fbca5749f33642c919667fcc4f1f6af01a4794a7`).
It re-checked the task card, every capture and hash, the three exit-0 termination events, the assigned
GPUs/models/drivers, the Idle `760180` and its pool-aware analysis, the per-machine/free-GPU pool read,
the absence of post-submission edits, and the container→docker and probe-vs-candidate image
disclosures. It found **no material defect**. Ten minors were recorded; M1, M2, M4, M5, M6, M7, M8
and M9 are prose/time corrections applied in this record. M3 is a cosmetic unescaped-backtick bug in
`pool_read_20261130.sh` (the evaluated table is correct; the capture carries a `undefined: command not
found` line) and is left for the next 3-hourly run. M10 notes that earlier review rounds are
prose-only provenance: no prior `REVIEW.md` was committed, so this section does not claim one.

The first independent round's defects (pool-aware analysis, per-machine GPU count and free-GPU column,
drain finding, CET/UTC conversion, full pins, JDL target and universe disclosure) are fixed in the
branch history before the final review. The queued `760180` JDL/script were deliberately **not**
edited or resubmitted after submission; its staged copy is `bf3e136c…`.

## Decided alone

To probe with the known-cached `pytorch` runtime image and reserve the v2.2 candidate for the D.3
preflight; to target `-167`; to use the matching 4 CPU/32 GB/20 GB shape for the engineering
preflight rather than the unmatched inherited 8 CPU/131 GB shape; to leave the idle jobs queued and
report their IDs instead of deleting them. No evidence run, signed request, input or cap was changed.

## Files

`RECORD.md`, `a100.out`, `a100.err`, `a100.log`, `v100s.out`, `v100s.err`, `v100s.log`,
`v100s_any.out`, `v100s_any.err`, `v100s_any.log`, `pool_read_20261130.txt`,
`job_760177.ad`, `submit/` (JDLs, scripts, `inputs/`), `preflight/` (queued preflight JDL, script,
inputs, submit output and log).
