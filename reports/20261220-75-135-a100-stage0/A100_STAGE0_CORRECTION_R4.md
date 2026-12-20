# compute/20261219-75 add. 135/136 · A100 Stage 0 plan · correction from the published r4 PASS (CPU read only)

Base: `origin/coord/compute` 8683aad3d (Stage 0 plan 03b5c9ad9). Coordinator tip c4821ee96, `PAUSED` absent, holder
76a2b79d. No GPU submission, no HTCondor query, no Ada contact, no spending. Every fact below is read from our own
published receipts on `coord/compute`; nothing comes from the owner's local host record.

## What 03b5c9ad9 got wrong

The plan's §2 table reused the **r3 STOP** (760395) and missed the **r4 PASS** (760398.0,
`reports/20261219-75-addendum-23-r4-pass.md`, report base fedc23117). Corrections:

| Plan row / gap | 03b5c9ad9 said | Correct (r4 PASS, same card class) | Source in r4 report dir |
|---|---|---|---|
| Memory / G8 | co-resident peak unmeasured | co-resident peak **30,709 MiB** (`co_ba`; `co_ab` 30,699), min free 9,756 MiB of 40,464 MiB; isolated proposer 21,583, sidecar 9,119; baseline/after 4 MiB | `receipt/monitor.jsonl`, report "Memory" |
| Known defects / G10 | port probe without `SO_REUSEADDR`; fix before A100-Q | **fixed in r4** (`replay75.py` d0aa7e6c, `launch()` sets `SO_REUSEADDR` before the probe bind; a listening socket is still refused). Fixed ports 18097/18098 stopped and restarted cleanly isolated → `co_ab` → `co_ba`, all stops `exit 0`, no forced kill | report "Services / phases" |
| Spent | 2,411 s | **3,024 s** (2,411 s r1–r3 + 613 s r4), already in the engineering ledger (the add. 131 ledger file cites the same 3,024 s pre-increment). Not re-charged | report "Charge / budget" |
| Runtime / G6 (driver) | driver build to be read in job | 19 Dec slot ad of the assigned card: `Capability = 8.0`, `NvidiaDriver = "610.57.04"`, `DriverVersion = 13.3`, `MaxSupportedVersion = 13030`, ECC on, 40,464 MB; image CUDA 12.4.1 needs driver ≥ 550.54.14, so compatible **on that node on 19 Dec**. Torch 2.6.0+cu124, `cuda_device_count = 1` | `pbc-20261219-75-a100-qual-r4.log`, `receipt/placement_*.json` |
| Runtime / G6 (sm_80) | `cuobjdump` on the pinned library | **build-declared and run-observed, not binary-listed.** image 49dd9900 is the Track P v2.2 build (`docs/r1/reports/trackp_v22_20261123/V22_BUILD_20261124.md`); its recipe `r1/scripts/htcondor/docker/Dockerfile` (3c54a0e89) builds llama.cpp 620d2225c with `CMAKE_CUDA_ARCHITECTURES="70;80;89;90"` (line 143) and causal_conv1d with `TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0"` (line 121), whose gencode `compute_80,code=sm_80` was checked in `TRACKP_V22_IMAGE_REVIEW_20261124.md` M1. r4 ran both services on the A100 (proposer ~35 tok/s on 31B Q4_K_M; sidecar `ampere_bf16_s16816gemm…` ×96, all 4,239,535,169 params on `cuda:0`) | as cited |
| G7 (FLA / Triton) | open | unchanged and **observed, not fixed**: Triton 3.2.0 < 3.3.0; `fla` rolls back to CPU; `chunk_gated_delta_rule` uses reference PyTorch. Outputs matched (8+8 rows, max abs ≤ 1e-5) and `sidecar_fallbacks = 0`. Any kernel switch is a Science decision | report "Placement / kernel evidence" |
| Costs (bounded) | not stated | one r4-shaped qualification job = **613 s** `RemoteWallClockTime` × 1 GPU (274 s input transfer, proposer start 11.09 s, sidecar start 44.17 s). Per-campaign engineering estimate c = 0.056427638 GPU-h (reported, never used for exposure) | report "Memory / timing / charge" |

## What the r4 PASS does **not** give (unchanged, per the Science ruling item 4)

- It is **assignment** evidence (`CUDA_VISIBLE_DEVICES` = the full UUID, one device), **not exclusion**. G2 (in-job
  device denial) and G3 (independent outer exclusion through post-release idle) stay open for A100-Q.
- It is the 19 Dec configuration on one node and one card. Driver, nodes and slot shape must be re-read live at
  A100-Q (G1 first). It is not an A100-Q stage, and no Ada proof or receipt is carried across.
- The `sm_80` cubin list of the pinned `libggml-cuda.so` (56bdbdc3…) is still not binary-listed. This worker has
  neither the image layer nor a CUDA toolkit. Proposed for A100-Q as one CPU step inside the job:
  `cuobjdump --list-elf` on the pinned library, compared against its recorded sha256.

## Gap list after this correction

| # | Status |
|---|---|
| G1 access | **open** (Coordinator: provisioned DeepThought socket) |
| G2 in-job enforcement, G3 outer exclusion | **open** (A100-Q) |
| G4 eviction/hold semantics | open, needs G1 |
| G5 ladder/ceiling → `periodic_hold` mapping | open (Compute, CPU, inactive code) |
| G6 | driver read **closed for 19 Dec** (re-read live at A100-Q); sm_80 **declared + run-observed**, binary listing proposed for A100-Q |
| G7 | open, Science |
| G8 co-resident peak | **closed as engineering fact** (30,709 MiB); re-measured inside A100-Q as usual |
| G9 allowance | open (Coordinator → Science/owner) |
| G10 port probe | **closed** (fixed in r4 and exercised on the real A100 path) |

Next for Compute: G5 (CPU, inactive). The A100-Q draft waits for G1. Add. 132 step 5 attempt 2 stays held for
the Coordinator (8683aad3d).
