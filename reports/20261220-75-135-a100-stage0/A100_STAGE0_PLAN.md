# compute/20261219-75 add. 135/136 · A100 (TOpAS HTCondor) migration · Stage 0 plan, read-only facts and gaps

Owner decision B4F-A100-20; Science design ACCEPT `B4F_A100_MULTICARD_SCIENCE_RULING.md` (design only, **no stage
accepted**). This is a separate short item. Add. 132 step 5 (Ada CPU A/S/δ) and add. 133/134 (clocks, coord/compute
7a8bdbfe0) continue apart from it. No GPU submission, no HTCondor query, no administrator contact, no spending in this
commit. The Ada path stays available as the fallback. No Ada proof (1b, 2b, 01c/02c, 3b–6b) is carried over.

## 1. Access (Stage 0 item "actual worker access through DeepThought") — STOPPED for this worker

- This worker's sandbox reaches **only the Ada control socket** (the supervisor provisions `ADA_SOCKET_FILE`
  and nothing else; the network allowlist has that one Unix socket). There is **no DeepThought route** in this
  round. The Coordinator's 20 Dec 14:59 note says the same ("HTCondor not reachable from Compute").
- I did not try another route, read keys, or ask anyone for credentials.
- **Missing:** a supervisor-provisioned DeepThought control socket (a literal transport line, the same pattern as
  Ada) for the authorized §4A/-75 submit account, plus its health/identity check. The Coordinator decides; the
  owner's host record (`topas-20261220-0lZ7nT.slots`) is not repeated and none of its network details are copied here.
- Until then every live item below (enforcement in a job, live slot ads, history records) stays **not observed**.

## 2. Facts reusable from published -75 A100 work (19 Dec, TOpAS `c03-001-175`, all CPU-read from coord/compute)

| Item | Fact | Source | Reuse status |
|---|---|---|---|
| Submit route | deepthought ETP schedd → TOpAS (flocking); `+RemoteJob = True`; container universe; sandbox transfer (no `/work` staging: 15 GB free) | `20261219-75-a100-probe-submitted.md` | route **design** reusable; access now missing (§1) |
| Card | A100-PCIE-**40GB**, 40,464 MiB; dynamic slots, 1 GPU per job; Start needs remaining CPUs ≥ remaining GPUs (2 CPUs matched at 3 free GPUs) | same; add. 3–5 | reusable as of 19 Dec; owner 20 Dec: 3 nodes × 8 A100, 0 allocatable at 18:46 |
| Assignment | `AssignedGPUs = "GPU-adfd71c5"`, one CUDA-visible device whose full UUID matched (fail-closed check before any GPU use) | job 760395 history, `receipt/result.json` | the **check** is reusable; it shows assignment, **not exclusion** (Science item 4) |
| Runtime | image `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900…5949` (Track P v2.2 multiarch, llama.cpp `620d2225c` build 11669, sm_70/80/89/90); `libggml-cuda.so` `56bdbdc3…859a`; Python 3.12 + pinned `pydeps` | same | reusable **as engineering identity**; pins re-verified at A100-Q |
| Models | Gemma 4 31B Q4_K_M `2959c1b0…1b75` (19,598,489,952 B); Qwen3.5-4B-Base 13 files (pinned map in `DEPLOYMENT_PINS.json`); sidecar `bind_d3c_a5`, record `4818c70b…`, composite `a27ed3f1…` | same | reusable (hash-verified in job) |
| Memory | isolated proposer peak 21,583 MiB; isolated sidecar peak 9,129 MiB (sum ≈ 30.7 GiB < 40,464 MiB); co-resident not reached | `20261219-75-a100-qualification-r3-stop.md` | indicative only; co-resident peak **unmeasured** |
| Accounting | job record `RemoteWallClockTime` 422 s with 1 GPU; `CumulativeSlotTime` 844 s is CPU-weighted (`SlotWeight` = 2 CPUs) | `condor_history_760395.txt` | rule: GPU-s = `RemoteWallClockTime` × `RequestGPUs` from the record, never `CumulativeSlotTime` |
| Watchdog / no restart | `periodic_hold = NumJobStarts > 1 …`, walltime hold at 2,280 s, queue age 2,700 s, `Requirements` pin `NumJobStarts == 0` | same | reusable pattern; the §4F held-card ceiling and ladder must be mapped onto it (§4) |
| Known defects | port probe without `SO_REUSEADDR` (EADDRINUSE on reuse); Triton 3.2 / FLA CPU-fallback warnings in the sidecar | r3 STOP | fix the probe before A100-Q; FLA kernel path to be pinned (§5) |
| Spent | 19 Dec A100 engineering 2,411 s, already inside the engineering ledger | r3 STOP | not re-charged; counted once |

## 3. Proposed placement (for Science; nothing dispatched)

- One full A100 per lane, both services on that card (the 19 Dec single-card design). Bound by UUID, PCI address,
  major/minor, slot and job id, recorded at entry and at release.
- Distinct starts on distinct cards concurrently. All four arms of a start on one card, one image, one build.
  Assignment prebound before dispatch from the frozen roster order, independent of outcomes. No pooling with Ada
  results without Science's comparability acceptance.
- **One durable atomic claim per start across both routes** (Ada lane journal + HTCondor key). A start claimed on
  one route cannot be dispatched on the other until its claim is released and reconciled.
- Global caps enforced by one shared ledger: before dispatch, atomically reserve worst-case outstanding liability
  (queue time is not charged but bounds the ladder; startup, pauses, restore, eviction and hand-back are). Actual
  charges counted once from the job record.

## 4. Gap list (each must close before A100-Q can be drafted or run)

| # | Gap | Needs | Owner |
|---|---|---|---|
| G1 | DeepThought access from the worker | provisioned socket (§1) | Coordinator |
| G2 | Device enforcement inside a job (cgroup device list, `/dev/nvidia*` visibility, other jobs and local sessions, containers, privileged paths, existing handles, device recreation) | controlled authorized in-job tests (A100-Q item 4); startd config unreadable from outside (owner 18:46) | A100-Q |
| G3 | Outer exclusion from clean entry to idle after release, incl. eviction and early reassignment | an independent observer (not `AssignedGPUs`, masks or idle snapshots) | A100-Q / Science |
| G4 | Eviction / hold semantics on TOpAS (vacate signal, grace, whether files return, `NumJobStarts` growth) | read the live config through G1; until then assume evict = unit STOP, charged to the bound | Compute after G1 |
| G5 | Map the §4F held-card ceiling and ladder (F, B, `B − A`, `F + 21 ≤ t0 + R`) onto `periodic_hold`/`allowed_job_duration` and the in-job dead-man (clock map 7a8bdbfe0) | code, inactive | Compute (CPU) |
| G6 | Driver build and CUDA compatibility on the current nodes; sm_80 cubins present in the pinned `libggml-cuda.so` | `cuobjdump` on the pinned library (CPU) + driver read in job | Compute (CPU part now) |
| G7 | kev / `causal_conv1d` / FLA kernels for sm_80 (Triton 3.2 fallback seen on 19 Dec) | the pinned runtime decision; no build switch without Science | Compute + Science |
| G8 | Co-resident peak memory on 40 GB | first A100-Q measurement | A100-Q |
| G9 | Allowance: exact GPU-s for A100-Q **within the unchanged 64.096111 GPU-h cap**; the 90.746 GPU-s headroom is earmarked for Ada | stated in the A100-Q draft | Coordinator → Science/owner |
| G10 | Port-probe fix (`SO_REUSEADDR` or no pre-bind probe) with a CPU stop/restart test | code | Compute (CPU) |

## 5. Next (CPU, no submission)

G5, G6 (library part) and G10 now, alongside the clock work; then the A100-Q draft (fresh identities, the
allowance line, failure rules, independent checks, the item 4 exit). **No A100 GPU submission, including a one-card
engineering probe, before Science accepts A100-Q** and G1–G3 hold.
