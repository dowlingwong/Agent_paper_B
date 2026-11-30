# GridKa GPU route: A100 flocking PASS; V100S not matched; D.3 preflight queued — `compute/20261130-02`

**Task:** `compute/20261130-02` (correction of the HTCondor pool reading; V100S probe via flocking;
D.3 single-card preflight; 3-hourly pool-read rewrite). **Base:** `origin/main`
`2872041548bc27bfe69e40d4bc27eb10692fe5ff`.
**Deliverable branch:** `compute-20261130-02-gridka-route`.

**Result: the A100 flocking route works; the V100S slots are drained and did not match; the D.3
container preflight is queued, not verified.** Job `760178` ran a single-GPU probe on
`slot1_6@c03-001-167.gridka.de` with `AssignedGPUs = GPU-2bf0c296` (NVIDIA A100-PCIE-40GB, capability
8.0, driver 610.57.04), `CUDA_VISIBLE_DEVICES` set to that UUID, `torch 2.5.1+cu121` seeing exactly
one A100, exit 0 (6 s execute, 10 s slot busy). The two V100S probes (`760177` machine-restricted,
`760179` any V100S) stayed **Idle**; the pool's own
`condor_q <job> -better-analyze -pool c03-001-140.gridka.de` reports **6–7 slots would match if
drained** and **0 match and willing**, and the slot `Requirements`/`WithinResourceLimits` evaluate to
`error`/`false`. That is a **drain/admission condition**, not a request-shape mismatch. The D.3
preflight `760180` is **Idle** because `c03-001-167` had 0 free CPUs/GPUs at the read (all resources
in claimed dynamic slots), `c03-001-175` is `Start = false`, and `-179` also had 0/0; the pinned v2.2
container therefore did not start and its in-container input hashes remain unverified. This is a
capacity / pool-condition finding, not a STOP of evidence; no evidence run was scheduled on this
route.

## Submissions (all from the deepthought schedd, `dwong`, flocking to `c03-001-140.gridka.de`)

| Job | Purpose | Request | Outcome |
|---|---|---|---|
| `760177` | V100S probe, machine restricted to `c03-001-159` | 1 GPU, 1 CPU, 2,048 MB, 2,000,000 KB, Docker, `+RequestWalltime 120` | **Idle**, no match (submitted 00:29:29Z; still Idle at 00:52Z) |
| `760178` | A100 probe on `c03-001-167` | same shape | **PASS**: ran on `slot1_6@c03-001-167`, `GPU-2bf0c296`, exit 0 |
| `760179` | V100S probe, any V100S slot | same shape, no machine restriction | **Idle**, no match (00:33:02Z; still Idle at 00:52Z) |
| `760180` | D.3 single-card preflight, pinned v2.2 image, inputs by file transfer | 1 GPU, 4 CPUs, 32,000 MB, 20,000,000 KB, target `c03-001-167` | **Idle**, no free A100 slot (00:34:16Z; still Idle at 00:52Z) |

The request shape is the corrected one used by the completed P4 jobs: `Arch == X86_64`,
`HasDocker`, `HasFileTransfer`, resource comparisons, `+RemoteJob = true`. The `condor_status -af`
`Start` value is `undefined` on these slots and is **not** false. The schedd log timestamps are CET;
all times here are UTC (the schedd log's `01:29:29` is `00:29:29Z`). The A100 observation proves
flocking itself works. The pool-aware analysis is the authority: `condor_status -af Start` alone is
job-dependent, and `condor_q -better-analyze -pool c03-001-140.gridka.de` is the analysis that
reports the drained/willing split.

## A100 probe capture (`760178`)

| Item | Value |
|---|---|
| Slot / GPU | `slot1_6@c03-001-167.gridka.de`; `AssignedGPUs = GPU-2bf0c296` (UUID `2bf0c296-e7d9-3afb-54c6-d04540381f99`) |
| GPU | NVIDIA A100-PCIE-40GB, 40,960 MiB, capability 8.0, driver 610.57.04 |
| Visibility | `CUDA_VISIBLE_DEVICES=GPU-2bf0c296-…`; `torch.device_count() == 1` and `torch.cuda.get_device_name(0)` is the A100 |
| Runtime | start `00:31:41Z`, end `00:31:45Z`; execute 6 s, slot busy 10 s; exit 0 |
| Image | `pytorch/pytorch:2.5.1-cuda12.1-cudnn9-runtime` (probe only; the D.3 candidate is v2.2) |
| Capture | `a100.out` sha256 `dfe2b547045356b11237e6a651b1820423f8def9cb729bed58c02df14ecf695e` |

Two caveats are recorded: `nvidia-smi -L` lists all eight host GPUs (it ignores
`CUDA_VISIBLE_DEVICES`), while `nvidia-smi -i "$GPU_UUID"` and torch see the one assigned card; and
the container's `hostname -f` fails with `Name or service not known` (`a100.err`), so the probe's
`host` field is empty (`a100.out`); `submit/probe.sh` still calls `hostname -f`. The D.3 preflight script was adjusted to count the **assigned** GPU via
`AssignedGPUs`/`CUDA_VISIBLE_DEVICES` rather than all host GPUs (otherwise the prior script's
`expected exactly one visible GPU` check would falsely STOP on an eight-GPU host).

Foreign compute processes were visible in `nvidia-smi` on the host (PIDs 2611521, 1946655, 1336653);
none was touched or inspected beyond count/memory.

## V100S finding and the correction

The coordinator's correction (only `c03-001-175` has `Start=false`; `-159`/`-167`/`-179` are
job-dependent) is right about the meaning of `undefined`, and the A100 leg confirms that flocking can
match a GridKa slot. For `-159`, the pool's own analysis is more specific than the requirement-level
query: `condor_q -better-analyze -pool c03-001-140.gridka.de` reports 6–7 V100S slots **would match
if drained** and **0 match and willing**, and the pslot `Requirements`/`WithinResourceLimits` evaluate
to `error`/`false` (the `-159` machine is in a drain/retire admission state). So the V100S class is
**drained now**, not proven unusable and not a request-shape problem. The next round should re-run the
pool-aware analysis and, if the drain lifts, the queued probe can match; the jobs are left queued as
`760177`/`760179` and no request was edited.

## D.3 preflight status and the requested shape

The inherited P.4/D.3 request shape (8 CPUs, 131,072 MB, 150,000,000 KB) has **no matching unclaimed
slot** at this read: the `-167` pslot advertises `Cpus = 0`, `GPUs = 0`; the V100S pslots have
13–14 CPUs but only 90–112 GB; `-175` is `Start = false`; `-179` is 0/0. The queued `760180` therefore
uses the proven P4 shape (4 CPUs, 32,000 MB, 20,000,000 KB) and still cannot match while `-167` has
no free resources. The candidate v2.2 image and the transferred-input hash check are **unverified**
this round. Next round: re-check `760180`; if it matches, collect `handback/` and verify the input
hashes and `/opt/r1/VERSIONS.txt`. If `-167` stays full, the queued JDL pins `-167`/A100, so a
V100S preflight would be a new submission (not the same job); the request shape is not a signed
evidence condition for this engineering preflight. The queued JDL also changes the prior
`universe = container`/`container_image` to `universe = docker`/`docker_image` because the proven P4
jobs ran as `JobUniverse 5`; that change is disclosed here and the image digest is unchanged.

## Pool-read rewrite (item 3)

`submit/pool_read_20261130.sh` replaces the flat `-af Start` read. It reports a **per-machine**
summary (unique machine GPUs from `TotalGPUs / pslot_count`, not the pslot-sum view; pslot count,
unclaimed pslots, advertised unclaimed pslot GPUs, CPUs, memory, states), the raw `Start` and
`Requirements`/`WithinResourceLimits` expressions per slot, and for each supplied job id the
`condor_q` state, `condor_history` fallback, the observed `RemoteHost`/`AssignedGPUs` (`observed_match`),
and the **pool-aware** `condor_q <job> -better-analyze -pool c03-001-140.gridka.de` output. The
pool-aware form is the one that reports "would match if drained" and "0 match and willing"; the local
submit-pool analysis alone is not enough for a flocked job. `condor_status -af Start` prints
`undefined` (job-dependent, not false), so the script prints the raw expression and relies on the
pool analysis and the observed match, never on `undefined = false`.
Capture: `pool_read_20261130.txt` sha256 `927decfc08a411182d14fb72ed22036f2b5e119ce4785c92d3b67c94e33bf545`
(261 lines, 2026-11-30T00:53:15Z).

## Pins and inputs

| Item | sha256 |
|---|---|
| `submit/probe.sh` | `6540c5b002a883b71db6c373f9c6eea4eb6c2ee31c3d18915934e7e3e91d07a4` |
| `submit/probe_v100s.jdl` | `13176329737aa737066e7dde668b7f049899b7f875f695c8f551c31351c2bbb3` |
| `submit/probe_a100.jdl` | `214c49c9ec08ee8c8239a3ce66af1cf39b9374ab83695e0919d012430d376c3d` |
| `submit/probe_v100s_any.jdl` | `e7fac6c71c0dfc2c353a2524a5e33ab651d6c65f7fd7946b9da59534f2b37522` |
| `submit/preflight.sh` | `bf3e136c55ae7979f920066b852260e801c3b8def0922ec9efa361f2766a8fa5` |
| `submit/preflight_a100.jdl` | `072380a251f28f66357f96cbe1739ac5330e7726e3cab9de30766c7a2138e6b7` |
| `submit/pool_read_20261130.sh` | `c5cb635b72a0b1244a3f389d1f4f42b0e6eb7670fd7c678758df88cfb246fb92` |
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

**First review: `NOT ACCEPTED`** (fresh reviewer, read-only). The material defects were: (1) the
pool-read script claimed to print the raw `Start` but only printed `-af Start`; (2) it limited
`-better-analyze` to the local pool although `condor_q <job> -better-analyze -pool
c03-001-140.gridka.de` works and reports the drained/willing split; (3) the record attributed the
V100S idle jobs to the route rather than to the slot drain; (4) the per-slot GPU sum overstates the
machine's GPUs; (5) the schedd log times are CET, not UTC, and the probe's `hostname -f` error was
misdescribed; (6) the queued `-167`/A100 JDL cannot target a V100S slot; (7) some JDL hashes were
truncated and the `universe = container` → `docker` change was not disclosed. All are fixed above:
the rewritten pool read uses `-pool` for the analysis and per-machine `TotalGPUs / pslot_count`, the
record states the drain finding, the times are UTC, the probe caveat is corrected, the JDL-target
point is corrected, the hashes are full, and the universe change is disclosed. The queued `760180`
JDL/script were deliberately **not** edited after submission; its staged copy is `bf3e136c…`.

## Decided alone

To probe with the known-cached `pytorch` runtime image and reserve the v2.2 candidate for the D.3
preflight; to target `-167`; to use the matching 4 CPU/32 GB/20 GB shape for the engineering
preflight rather than the unmatched inherited 8 CPU/131 GB shape; to leave the idle jobs queued and
report their IDs instead of deleting them. No evidence run, signed request, input or cap was changed.

## Files

`RECORD.md`, `a100.out`, `a100.err`, `a100.log`, `v100s.log`, `v100s_any.log`, `pool_read_20261130.txt`,
`job_760177.ad`, `submit/` (JDLs, scripts, `inputs/`), `preflight/` (queued preflight JDL, script,
inputs, submit output and log).
