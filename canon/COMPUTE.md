# Compute resources

**Original inventory 26 Nov 2026. AI-assisted (coordinating chat, Claude). Dual V100 entry added 16 Dec 2026.** Facts with their sources in the repository; a value no
record supports is marked *to verify* and is filled by the agent that works on the host (a read-only command set, no
`sudo`). PLAN §10 rows decide which host a table may use.

**This repository is public.** This file holds host names, account names and private-range addresses only, all of
which already appear in committed records. No password, key, token or content of a credential file is ever written
here, and no agent reads one (`~/.config/r1/secrets.env`, `~/.ssh` keys, `~/.docker/config.json`, `.docker-config`).

## Parallel allocation on 19 December

[R1-BC-PARALLEL-DEC19](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#parallel-experiments-and-budgets) takes precedence over earlier availability snapshots.
Keep the active §4A pair, relay and copy intact. Test §4F separately on one NEMO2 H200,
with TOpAS A100 as fallback. Verify actual GPU assignment and remaining time inside HTCondor.
Use TASL-7 for C SGD-DL when its GPU is free, and TASL-2 plus TASL-7 for D.3c after recovery.
Keep the Mac on dispatch, copying and short analyses. Charge attempts to the named allocation.

## 1. Hosts

| Host | Address, account | CPU, memory | GPU | Storage | Shared? | Used for |
|---|---|---|---|---|---|---|
| **deepthought** | `deepthought.etp.kit.edu`, user `dwong`; no VPN needed | 40 logical CPUs (2 × Xeon E5-2630 v4), 503 GiB RAM | 4 × GTX TITAN X 12 GB (sm_52), usually held by other users' processes | code under `/ceph/dwong`, `/work/dwong`; project data `/ceph/srv/dwong/paperb`, `/work/dwong/paperb` | Yes. At least 10 of 40 cores stay free; audits use 16 workers | T0 audits, sweep-1 host, HTCondor submit host (schedd), D.3 audits |
| **deepthought2** | `deepthought2.etp.kit.edu`, user `dwong` | 128 logical CPUs (2 × EPYC 9335), 1,006 GiB RAM | 2 × L40S 46 GB, shared with other users' processes; one is offered through the HTCondor pool | as deepthought | Yes | pool GPU; has Apptainer; no docker group for the account |
| **ETP HTCondor pool** | submitted from deepthought; collectors `f03-001-140-e.gridka.de` (ETP + NEMO2) and `c03-001-140.gridka.de` (TOpAS) | about 1,100 slots, heavily used | **On 26 Nov the pool advertised no H200, H100 or A100 at all**: NEMO2's H200 (`g4402.nemo.privat`) has been absent since 24 Nov and no NEMO2 L40S is listed. What remains is one L40S slot on deepthought2 and two TITAN X on deepthought, both in state Owner. TOpAS (other collector): V100S 32 GB, A100 40 GB | `/work` and `/ceph` are mounted on ETP workers; **not** on TOpAS workers; NEMO2 jobs run under Apptainer (no Docker) | Yes, opportunistic | sweeps, Track P (P.4), D.3 proposer |
| **TASL-2** (zhixu portal) | SSH alias `portal_zhixu`, Tailscale `100.120.160.70`, user `dowling` (uid 1008) | i9-14900KF, 32 logical CPUs, 62 GiB RAM. **CPUs 8-11 are not used** (R1-TASL2-CPU) | 1 × RTX 4090, 24,564 MiB, driver 535 | local NVMe, 2.0 TB, about 837 GiB free on 26 Oct; work under `/home/dowling/r1_tracks/` and `/home/dowling/r1_trackp/` | Another user's desktop session; GPU exclusive to the author by agreement | T1 worker card: G.1b, G.4b, G.5, expansion nodes (CPU) |
| **TASL-7** | SSH alias `tasl7`, Tailscale `100.106.74.51` (`tasl-7.tail119748.ts.net`), user `dowling` (uid 1011); no `sudo` | Ryzen 9 7900X, 24 logical CPUs, 62 GiB RAM; all six 4-CPU groups pass the stability check | 1 × RTX 4090, 24,564 MiB, driver 580 | local NVMe, 1.9 TB, 965 GiB free on 26 Oct; same work paths as TASL-2 | Declared exclusive, but users `tianyu` and `jiachenl` have sessions; **a job of `jiachenl` held the GPU on 26 Nov** | T1 proposer server; G.5 audit chunks for seven nodes |
| **Ada** (zhixu experiment) | SSH alias `experiment_zhixu`, hostname `ucrtasl`, user `dowling` | *to verify* | 8 × RTX 6000 Ada 48 GB | `/data1/dowling` | Yes; jobs may be interrupted | census, overflow, whole-table fallback |
| **HoreKa 2** | `hk2-x86.scc.kit.edu`, user `ka_ir7683`; needs the KIT VPN, which cannot run beside Tailscale on the Mac | Slurm | H100, H200 | *to verify* | Project allocation; downtime 23 Nov to 4 Dec per the author's notes | not in use for Paper B tables |
| **HoreKa (legacy)** | `horeka.scc.kit.edu`, user `ir7683` | Slurm | A100 | — | login-only in December, retired 31 Dec 2026 | not in use |
| **Dual V100** | dual-v100 | 40 logical CPUs, 121 GiB visible RAM | 2 × V100, 16 GB each | /data, 351 GiB available on 16 Dec | Desktop reserved | [CPU work and GPU1 checks](#dual-v100-qualification). B has priority. |
| **Mac** | the author's M1 Max MacBook Pro, 64 GB | — | no model work when another machine can do it | `~/Documents/agent_paper_B`; deliveries in `Claude outputs/` | — | desk work only: code, specs, notes, reviews |

### Dual V100 qualification

R1-BC-ICML-FOCUS adds a separate owner-reported machine. Keep it distinct from the TOpAS V100S
pool. The [16 Dec inventory](https://github.com/dowlingwong/Agent_paper_B/blob/d08ce297b5b29bf6583392f121733fc454a14c23/reports/20261216-01-resource-inventory-dual-v100/HOST_RESOURCE_TABLE_20261216.md)
identified 36 logical CPUs in four-CPU groups and GPU1 for compatible small jobs.
Reserve CPUs 0–3 and GPU0 for the desktop. Recheck leases, workload fit and free space at use.

**Storage on dual-v100 (19 Dec).** Keep the smaller SATA SSD for the OS. Use the
512 GB FIKWOT FX815 mounted at `/data` for container images, environments, checkouts,
job inputs, outputs, checkpoints and caches. Check the mount, underlying disk and
free space before each launch. Stop if the mount is missing or points to the OS
disk. Device letters can change. Run the [read-only storage check](../tools/dual_v100_storage.py)
from the Mac with `python3 -B tools/dual_v100_storage.py`. The owner can initialize a
fresh rootless Podman store with `--setup`. Verify its graph root on the data disk
before pulling. Use `/data/dowling/containers/storage` for the store and
`/data/dowling/papers/{A,B,C}` for separate workspaces. Set
`TMPDIR=/data/dowling/tmp` and `XDG_CACHE_HOME=/data/dowling/cache` for pulls and
jobs. Keep existing shared weights at `/data/models`. Do not stage new work in
`~/paperb` or `~/paper-a`. Preserve existing files until a separate migration
has checked active users, contents and the replacement environment.

1. Confirm the access route privately, CPU topology, available RAM, usable project path, free disk
   after reservations, permitted data transfers and current workload. Record CPU eligibility
   separately so cleared audits can use the host even if GPU qualification is pending.
2. Check both device IDs, driver and runtime support, actual free memory, leases and isolation.
   Budget each device at 16 GB before overhead. Do not assume a single 32 GB allocation.
   Check the intended model, precision and peak memory on one explicitly selected card using
   cleared development inputs before scheduling that workload. Keep the other card isolated.
3. Record eligibility and measured capacity in the existing resource report. Give B first use
   for grouped checks, offline replay and small-model diagnostics that fit. Retain the specified
   host for pinned stages, including the proposed LeadingOnes B preflight. Follow §4 for
   matched runs. C may use only spare capacity for low-cost work under the
   [joint work order](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md#research-scope-and-resource-priority).

## 2. File systems and transfer

- deepthought, deepthought2 and the ETP workers share `/work` and `/ceph`. TASL-2, TASL-7, Ada and the Mac share
  nothing with them or with each other. Everything else moves through git (branches on GitHub) or `scp`.
- Container images for HTCondor are built by GitHub Actions and pulled by digest from `ghcr.io/dowlingwong/r1-htc-gpu`;
  the current Track P image is v2.2 (R1-TRACKP-IMAGE-V22-B). Sweep 2 used the v1 digest, and the D.3 draft proposes it.
- The sealed label trees live under `/ceph/srv/dwong/paperb/`. Test and evaluation partitions are read only after
  their release rows.

### Deployment and retention

**Compute staging · 2026-12-20** applies to new deployments only. Preserve existing
jobs, pinned paths, evidence, data boundaries, budgets and recovery procedures.

- Build one allowlisted code archive per pinned revision and manifest digest. Exclude
  Git metadata, old outputs, caches and credentials. Record the archive SHA-256,
  modes, input versions and required paths. Prefer reusing a verified read-only
  copy keyed by that digest within the same access boundary. Never update it in place.
- Transfer the package once. Check node-local free bytes and inodes for concurrent
  unpacked copies and outputs. Verify its digest before unpacking into private job
  scratch on local storage. Reject traversal and escaping links. Isolate writable
  caches and outputs. Never expand one source tree per seed or job on Ceph.
- Before staging check ceph.dir.rentries against ceph.quota.max_files and include
  concurrent reservations, peak bytes and return files. If local scratch is unavailable,
  prefer a verified shared read-only version. Document any necessary exception and
  its projected entry count before launch. Pack small returns with a manifest and
  verify durable receipts before releasing job scratch. Retain all required evidence.

**ABC-STORAGE-20261219** applies to new staging for Papers B and C. Leave running, queued,
pinned, recovery and replay paths untouched. No change to
experimental inputs, releases or budgets.

1. Compute stages a fresh sparse checkout at the pinned revision or a manifest-built source
   bundle. List required code, relative inputs, configuration, executable bits, digests and
   the isolated output path. Never ship a working directory wholesale. Preserve the original
   launch commit and the provenance and isolation checks required by the job.
2. Exclude `docs/`, `results/` and `archive/` by default, including historical copies inside
   subprojects. Allow only specific required files named with purpose and digest in the
   manifest. Check the actual payload, including links, against the list. Exclude credentials,
   private runtime state and data without read and transfer clearance. Test the entry point
   with cleared fixtures. A signed requirement takes priority over an optimization.
3. Reuse an immutable, read-only environment or model only for the same platform, runtime,
   dependency lock, build or image digest, model revision and verified shard hashes, within
   the same access boundary. Verify link targets. On mismatch build separately, publish
   under a new digest and keep the old version. Use per-run scratch, writable caches and
   outputs. Keep evidence checkouts isolated. Before staging compare peak bytes and entries
   including concurrent reservations with live headroom. On Ceph use the user's
   `ceph.dir.rentries` and `ceph.quota.max_files`, including subdirectories.
4. After final collection and accounting, Compute automatically queues a recoverable bundle
   for each closed, transfer-cleared run. Include the manifest, exact code or recoverable
   revision and local changes, environment and weight references, commands, seeds, receipts,
   failure logs and authorized outputs. Inventory external links and Git worktree dependencies.
   Verify the source stayed stable, read back the destination SHA-256, check every member
   against the manifest and test recovery in isolation without executing archived code.
   Record location, bytes, counts, hashes, dependencies and verification on the original card.
   Reuse matching verified archives. Keep originals even after verification. No deletion,
   moving, repointing or pruning without separate owner approval.

Coordinator includes the input list, version references, peak storage, archive owner and
destination in the existing card. Check active jobs, readers, recovery needs and storage
before archival. Keep collection and refills first. Defer I/O on contention or uncertain
permissions, changing sources, missing mounts or failed verification. Record the precise
hold and continue independent work. Archival is never a new science or launch approval.
This policy does not grant access to new data or hosts.

## 3. Limits

| Limit | Value | Source |
|---|---|---|
| `/work` | 1.4 TB file system, 950 GB free on 26 Nov; no per-user quota is reported by `quota -s` | `reports/cluster_resource_card_20261126/RESOURCE_CARD.md` |
| `/ceph/dwong` | 1,500,000 entries on 19 Dec. Read live user limits before staging. | CephFS quota and recursive directory counters |
| HTCondor request shapes in use | P.4: 8 CPUs, 131,072 MB, 150,000,000 KB disk, 1 H200; probe jobs: `request_disk` 35,000,000 KB. Larger disk requests left jobs idle (R1-TRACKP-I2-DISK) | P.4 host config; R1-TRACKP-I2-DISK |
| deepthought CPU | at most 16 audit workers, 10 of 40 cores free | R1-SWEEP2-B2-GO |
| TASL cards | our own jobs by lease (`gpu0.lock`); CPU jobs take `cpus-<set>.lock`. The reviewed G.1b and G.5 launch code also refuses to start beside another user's compute process, until a reviewed unit changes it (R1-CARD-SHARE (5)) | G.1b and G.5 specs |
| GPU-hour figures | reporting thresholds, see `PAPER_B_PLAN.md` §5 | R1-NO-TIMEOUT (3) |
| HoreKa budget, Ada limits | *to verify* | — |

## 4. Known conditions

- **deepthought2 and `/work` (17 Dec 2026):** `/work` and `/home` are NFS mounts on both ETP hosts. Since 16 Dec
  opening a file on `/work` at times hangs on deepthought2 while `stat` answers and deepthought reads the same file at
  once. The kernel log there repeats `nfs4_schedule_state_manager: kthread_run: -4`. Only the host's administrator can
  clear it. Test an `open` with a time limit before a job there relies on `/work`. Long runs keep the files they
  open on the local disk (`/var/tmp`, 585 GB free on 17 Dec, files kept 30 days) and copy finished records out.
- **Batch GPUs:** the last committed NEMO2 snapshot on 26 Nov advertised no GPU, and the H200 request was
  idle. Under R1-P4-D3-GPU-PREFLIGHT, the P.4 probe uses the direct Ada path while Compute checks the D.3
  batch route on one ETP L40S or TOpAS A100. Verify actual job matching before assigning work to a listed slot.
- **TASL-2:** CPUs 8-11 (physical cores 4 and 5) crash under load; no job uses them.
- **TASL-7:** the GPU is not always free of other users; a lease check refuses to start beside a foreign compute
  process.
- **Placement (R1-HOST-FREE):** a job runs on any host and card that fits it. Bound to one hardware class are only
  runs that are compared with each other: a determinism check, the two audits of one proposal, the two audits of one
  campaign; a node moves to a second host with a cross-host PASS; all arms of one closed-loop instance share a GPU
  model. A run under a signed note stays where the note puts it. This replaces the 24 Oct rule of one GPU model per
  table for work not yet under a signed note.
- **Sharing a card (R1-CARD-SHARE):** a job may run beside another process when its memory fits; an empty card is
  taken first. An attempt lost to the card or the host is repeated and is never an outcome. Each job record names
  the other compute processes on its card at start and end (count and memory only).
- **Time (R1-NO-TIMEOUT):** no wall-clock limit decides a check or an outcome; a proposal's run budget decides only
  on an attempt that had its card to itself.

## 5. Resource card (the compute agent, first task under this file)

Read-only, per host it works on: `hostname`, `id -un`, `nproc`, `lscpu | head -20`, `free -g`, `nvidia-smi`
(model, memory, driver, compute processes with their users), `df -h` of the work paths, `quota -s` where it exists,
and for the pool `condor_status` per GPU model (machines, GPUs, free now). The agent sends the values; the coordinator
replaces every *to verify* above.

## 6. Next-phase placement and capacity

These are the latest committed observations reviewed for the
[next-phase runbook](../docs/r1/runbooks/AUTOML_AS_DAC_NEXT_PHASE_20261126.md). A hardware listing is capacity.
A dated observation or lease is evidence of availability.

| Lane | Verified layout and limits | Last observation or dependency |
|---|---|---|
| T0 audit and D.3 CPU work | deepthought: 40 logical CPUs, 503 GiB total RAM, up to 16 audit workers while keeping at least 10 CPUs free. Use the shared ETP work paths for staged inputs and sealed outputs. | At 13:08 CET on 26 Nov the host had 451 GiB available RAM. The TITAN X cards had foreign compute processes. The CPU and GPU observations are separate. |
| P.4 probe | One RTX 6000 Ada by direct launch, with the approved account, checked GPU environment and reviewed host configuration. The existing HTCondor request is for one H200, 8 CPUs, 131,072 MB RAM and 150,000,000 KB disk. | Ada's environment smoke passed in the 27 Nov compute report. Record the fit and timings in the synthetic probe before preparing the phase-1 note. |
| D.3 batch proposer preflight | One ETP L40S or one TOpAS A100. Check the actual scheduler request, pinned container and input hashes inside the job. | ETP workers share `/work` and `/ceph`. TOpAS needs explicit input staging into the sandbox. Report the match, runtime and input checks separately from the later per-arm smoke. |
| T1 G.5 workers and audits | TASL-2 and TASL-7 each have one RTX 4090 with 24,564 MiB. Use the reviewed per-node placements, one GPU lease at a time, and the pinned CPU lease groups. Exclude TASL-2 CPUs 8–11. Approved TASL-7 audit scope covers seven nodes. | On 26 Nov TASL-2 passed the G.5 pilot-basis check. Houseprice's first CPU-set attempt completed and matched the reference, but the current procedure cannot produce the other two required attempts. TASL-7's card was occupied in the recorded snapshot. |
| Dual V100 · B development | [Qualify CPU and each GPU separately](#dual-v100-qualification). Keep paired runs on the approved hardware class. | Use the 16 Dec inventory above. Confirm input staging and job-specific fit. |
| Paper C memory-capped census | Candidate placement is one spare TASL 4090 lease or one Ada 48 GB card, with the memory cap stated explicitly and one layout for all four comparison cells. Reserve no live capacity until the owner confirms the slot and its note is accepted. | Design and smoke preparation can proceed on the desk. Ada's available memory, CPU limits and free disk remain to verify. No Paper C slot or GPU-hour allocation is assumed. |
| Mac and scratch | Design, manuscript builds, E-SYN setup and local code review. Launch scripts and inputs use the existing deployment path. | The Mac has no shared filesystem with ETP, TASL or Ada. Copy only the declared code, outputs and metadata through the appropriate channel. |

Reference observations are the [ETP cluster card](../docs/r1/reports/cluster_resource_card_20261126/RESOURCE_CARD.md)
and [G.5 TASL preparation](../docs/r1/reports/tasl_chain_20261122/G5_TASL_PREP_20261126.md).
When an operator refreshes capacity for a runbook, record time, device model and driver, total and currently
usable memory, foreign occupancy and lease, usable CPU groups, filesystem visibility and free space, and the
scheduler match against the exact request. Capture compute estimates and evidence results separately.
