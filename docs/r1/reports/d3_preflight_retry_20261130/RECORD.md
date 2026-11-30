# compute/20261130-02b — D.3 HTCondor preflight retry: attempt 760180 script failure and attempt 760181

**Task:** `compute/20261130-02` item 2 (D.3 single-card preflight, ENGINEERING_ONLY), continued after the
long-Idle job `760180` matched and completed. This is a new attempt after an engineering failure, not a
resubmission of an unchanged request.
**Base:** `origin/main` `e42e2c2c80b5598bad71527b8b073604ff35ed10`.
**Authority:** the v2.2 Track P image (`ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`),
the transferred non-sealed preflight inputs, and `compute/20261130-02` item 2. No signed evidence
condition is touched: this is capacity/container information for D.3b and P.4 phase 2; D.3a stays on Ada
under revision 7.

## Attempt `760180` — matched, container started, script aborted

| Field | Value |
|---|---|
| Job | `760180.0`, submitted 00:34:16Z, matched `slot1_3@c03-001-167.gridka.de` |
| Host / GPU | A100-PCIE-40GB, `GPU-bd60eeb4`, compute capability 8.0, driver 610.57.04 |
| Request | 4 CPUs, 32,000 MB, 20,000,000 KB, 1 GPU, walltime 4000 |
| Container | v2.2 digest `49dd9900…5949`; container started and produced `/opt/r1/VERSIONS.txt` |
| Execution | started 05:14:18Z, terminated 05:17:35Z (208 s slot busy), exit **1** |
| Handback | `handback/` transferred: `exit_status.txt` 1, `job-ad.txt`, `preflight.log`, `VERSIONS.txt`, `VERSIONS.sha256` |
| Image identity | `/opt/r1/VERSIONS.txt` sha256 `aaa1a304c2230466f603e63c96d7259d631f0668fa2d8b6486772fef22f0117a`; env3 freeze `50238e5a…`; torch 2.6.0+cu124; Python trackp 3.12.15 |

Times above are UTC. The HTCondor daemon log on this pool prints local CET (UTC+1); the epochs
`JobStartDate 1796015647` and `CompletionDate 1796015855` confirm 05:14:07Z and 05:17:35Z. The JDL
sets `+RequestWalltime = 3600`; the pool ad reports the normalised effective value
`RequestWalltime = 4000` with `RequestWalltime_RAW = 3600`, which is the value cited here.

**Cause (from the captured log, not inference):** the script has `set -euo pipefail` and this line:

```sh
ASSIGNED=$(grep -Ei '^AssignedGPUs *=' "$_CONDOR_JOB_AD" | head -1 | sed -E ...)
```

The container's `_CONDOR_JOB_AD` carries the request fields but **no `AssignedGPUs` line** (the captured
`job-ad.txt` is exactly `RequestCpus/RequestDisk/RequestGPUs/RequestMemory/RequestWalltime`), so `grep`
returned 1; `pipefail` propagated it and `set -e` exited before the script printed
`assigned_gpu_from_ad=...`. The log stops immediately after the request grep. The container therefore
verified its OS, image digest and VERSIONS, but the GPU, input-hash and torch checks never ran. This is an
engineering script failure; it is **not** a STOP of D.3 and says nothing against the image or the A100.

Captured: `captures/attempt_760180/` (`preflight.out`, `preflight.err` empty, `preflight_a100.log`,
`handback_preflight.log`, `handback_job-ad.txt`, `handback_exit_status.txt`, `handback_VERSIONS.*`,
`condor_history.txt`, original `preflight.sh`/JDL).

## Fix and new attempt `760181`

The fixed `preflight.sh` (sha256 `8cfdae56adf874bd943174e4845653fdea60e0b0a695816f6459187de144f725`):

1. makes the `AssignedGPUs` parse non-fatal (`|| true`) and guards `_CONDOR_JOB_AD` being unset;
2. prints `_CONDOR_JOB_AD`, `CUDA_VISIBLE_DEVICES`, `NVIDIA_VISIBLE_DEVICES` and the selected UUID;
3. if the ad has no UUID and `CUDA_VISIBLE_DEVICES` is unset, accepts **only** the sole
   `nvidia-smi --query-gpu=uuid` visible GPU; zero or more than one is a STOP (`exit 2`);
4. keeps every original check: exactly one assigned GPU, expected name and compute capability,
   `sha256sum -c PREFLIGHT_INPUTS.sha256`, and the env3 torch/CUDA assertions.

New JDL `preflight_v100s.jdl` (sha256 `4e9947f62fdbc2969ef25c014ad0062cc7b53eca7d598664882de030071c2bbb`):
V100S `Tesla V100S-PCIE-32GB`, capabilities 7.0, 4 CPUs / 32,000 MB / 20,000,000 KB / 1 GPU, v2.2 image,
same four transferred inputs, `+PaperBKey = "d3-preflight-v100s-20261130-b"`.

| Field | Value |
|---|---|
| Job | **`760181.0`**, submitted 05:27:52Z from the deepthought schedd, flock TOpAS |
| Remote key | `d3-preflight-v100s-20261130-b` in the ClassAd and in the submit directory name |
| Submit dir | `/work/dwong/gridka_route_20261130/preflight_v100s_20261130` |
| State at 05:32Z | **Idle**; `condor_q -better-analyze -pool c03-001-140.gridka.de`: 0 willing, 7 V100S slots would match if drained; queue wait, not a drain conclusion |
| Evidence | `captures/preflight_v100s.submit`, `captures/preflight_v100s.jdl`, fixed script in this record |

The request shape is engineering capacity information (card item 2), not a signed D.3 condition. The
V100S route is explicitly allowed by the card. No request was edited to obtain a slot; the new job is a
separate attempt after an engineering failure, and the failed job's scene is preserved.

## What next

- Next round: re-check **`760181.0`** by exact ID and `PaperBKey`; on match collect `handback/`, verify
  `PREFLIGHT_INPUTS.sha256` and `/opt/r1/VERSIONS.txt` inside the container, and report GPU/name/cap,
  torch/CUDA, input hashes and exit status. Do not submit a duplicate while it is Idle.
- If it does not match, the A100 shape is already proven to match (`760180`); a fixed A100 retry is the
  fallback. No signed D.3 condition depends on this engineering preflight.
- No STOP: `760180` is an engineering script failure; the container and the A100 allocation were fine.
  The D.3a production run stays on Ada under revision 7 and was not touched.

## Hashes and review

The fixed script and JDL hashes are above; the full file list is in `captures/SHA256SUMS.txt`.
Run `shasum -a 256 -c captures/SHA256SUMS.txt` from this record directory (its paths are relative to
it). The independent review is on branch
`compute-20261130-02b-d3-preflight-retry-review` (see `REVIEW.md` there). The inherited
`gpu_count` query is unchanged; the strict guard added by the fix is the exact-one-visible-GPU
fallback. The flock target is `c03-001-140.gridka.de`; "TOpAS" is the pool label, not an ad field.
