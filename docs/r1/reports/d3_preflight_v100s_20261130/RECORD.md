# compute/20261130-02 item 2 — D.3 HTCondor single-card preflight on a GridKa V100S: **PASS**

**Task:** `compute/20261130-02` item 2 (D.3 single-card preflight, ENGINEERING_ONLY), continued from
`compute/20261130-02b` (attempt `760180` matched an A100 but the script aborted before the GPU, input and
torch checks). This is a new V100S submission, `760181`: the `request_*` fields and image digest are
unchanged from `760180`, but the `Requirements` target the V100S pool instead of the A100
`c03-001-167`. It is not a resubmission of an unchanged request; it matched and completed.
**Base:** `origin/main` `ca54810e068a42f6c14a6e3158e6a7b07061cfbd` (published; the base of this branch).
**Authority:** `compute/20261130-02` item 2; R1-P4-D3-GPU-PREFLIGHT; the v2.2 Track P image
`ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949`.
No signed D.3 evidence condition is touched: D.3a stays on Ada under revision 7. This is capacity and
container information for D.3b and P.4 phase 2.
**Result: PASS.** All in-container checks passed, exit 0, and the job matched the intended single V100S card.

## Job and match

| Field | Value |
|---|---|
| Job | **`760181.0`**, submitted 2026-11-30T05:27:52Z from the deepthought schedd, flock to the TOpAS collector `c03-001-140.gridka.de` |
| Remote key | `d3-preflight-v100s-20261130-b` in `+PaperBKey` and in the submit directory name |
| Submit dir | `/work/dwong/gridka_route_20261130/preflight_v100s_20261130` |
| Match | `slot6_4@c03-001-159.gridka.de`; `GPUs_GPU_a0d57069` = `Tesla V100S-PCIE-32GB`, capability 7.0, driver 580.173.02; slot-ad `GlobalMemoryMb = 32,494` |
| Request | 4 CPUs, 32,000 MB RAM, 20,000,000 KB disk, 1 GPU; `+RequestWalltime = 3600`, pool-normalised `RequestWalltime = 4000` |
| Times | start 2026-11-30T06:06:37Z (`JobStartDate 1796018797`); completion 2026-11-30T06:09:35Z (`CompletionDate 1796018975`); 178 s slot-busy, 2 s in-container script |
| Terminal state | `JobStatus = 4` (Completed), **`ExitCode = 0`**, normal termination (return value 0) |
| Container | v2.2 digest started; `/opt/r1/VERSIONS.txt` sha256 `aaa1a304c2230466f603e63c96d7259d631f0668fa2d8b6486772fef22f0117a` |
| GPU identity | assigned UUID `GPU-a0d57069-ea24-faba-80a3-3f793a9d6584`; `CUDA_VISIBLE_DEVICES` names that UUID; `torch.cuda.device_count() = 1` |

The daemon log on this pool prints local CET (UTC+1); the epochs above are the UTC conversion. The
submit side carried the same `PaperBKey` as the intended attempt, and no request field was edited to
obtain the match.

## In-container checks (from `handback/`, not inferred)

| Check | Result |
|---|---|
| Assigned GPU | `_CONDOR_JOB_AD` has no `AssignedGPUs` line (the same pool behaviour that stopped `760180`); `CUDA_VISIBLE_DEVICES = GPU-a0d57069…` and the fixed script selected that UUID; `assigned_gpu_count = 1` |
| GPU model / capability | `Tesla V100S-PCIE-32GB`, capability 7.0, driver 580.173.02; `nvidia-smi` reports 32,768 MiB total / 32,491 MiB free (the slot-ad `GlobalMemoryMb = 32,494` above is a separate field) |
| `nvidia-smi` visibility | The host enumerates seven V100S cards (GPUs 0–6). This is normal; assignment is enforced through `CUDA_VISIBLE_DEVICES`, and torch sees exactly one device. The line `5, GPU-a0d57069…` is the selected card. |
| Transferred inputs | `sha256sum -c PREFLIGHT_INPUTS.sha256`: `trackp_ada_v1.json: OK`, `p4_probe_spec.json: OK`, `D3_PREDECL_R4_20261127.md: OK` (3/3) |
| Input hashes | `trackp_ada_v1.json` `c249b27e57466181618c57562f956e6c1adfced9fb2534bd747ede0b190695e5`; `p4_probe_spec.json` `45ac32a50b4d1de826c94800907049c45426505ad06c193dd3b632cba9039d9e`; `D3_PREDECL_R4_20261127.md` `68f56dc2cb4768ca1729486510c695870aa8e19a08e0194ef99f3b835c3d5001` |
| Image identity | `aaa1a304…f0117a  /opt/r1/VERSIONS.txt`; image `r1-htc-gpu`, build 2026-11-24T00:30:00Z; `python_trackp 3.12.15`; `torch_pin=torch==2.6.0+cu124`, `torch_actual=2.6.0+cu124` |
| env3 freeze | `trackp_gpu_freeze_sha256 = 50238e5a07ca259c0dede08adfc42cc3473d29c222157994b6f284dabe0b9a08`; `env3_sorted_diff=empty` |
| torch / CUDA | `cuda_available: true`, `cudnn 90100`, `device_count: 1`, `device_name: Tesla V100S-PCIE-32GB`, `torch: 2.6.0+cu124` |
| Exit | `exit_status.txt` = `0`; `preflight.err` is empty (sha256 `e3b0c442…b855`, the empty-file hash) |
| Script | fixed `preflight.sh` sha256 `8cfdae56adf874bd943174e4845653fdea60e0b0a695816f6459187de144f725` |
| JDL | `preflight_v100s.jdl` sha256 `4e9947f62fdbc2969ef25c014ad0062cc7b53eca7d598664882de030071c2bbb` |

`preflight.out` is byte-identical in its check section to `handback/preflight.log`; both end with
`D.3 HTCondor preflight end 2026-11-30T06:09:34Z`.

## What this establishes

- A TOpAS V100S slot accepts the exact request shape (4 CPUs / 32 GB / 20 GB disk / 1 GPU), starts the
  pinned v2.2 container from the published digest, injects the host NVIDIA user-space driver, transfers
  the three non-sealed inputs, and checks their hashes inside the job.
- The assigned-card selection works without an `AssignedGPUs` field in the in-container job ad: the
  `CUDA_VISIBLE_DEVICES` UUID is the card recorded by the slot ad (`GPU-a0d57069`), and torch sees one
  device.
- This is engineering capacity information only. It does not assert an A100 in-container pass: `760180`
  matched an A100 and started the image, but its GPU/input/torch checks never ran. If an A100-specific
  preflight is needed later, a fixed A100 retry is the fallback; the V100S route is proven here.

## What next

- D.3a remains on Ada under revision 7; no D.3a parameter, image or host changes from this record.
- D.3b / P.4 phase 2 may cite this as a verified single-GPU GridKa route. Sealed inputs were not used;
  any later production job stages its own approved inputs and repeats the in-container hash checks.
- No duplicate V100S preflight is queued. `760181` is terminal (exit 0); the submit directory and
  handback are preserved.

## Tests and review

No repository code changed, so no `r1/tests` suite applies. The independent checks are the in-container
preflight checks above, `sha256sum -c` over the inputs inside the job, and the capture manifest in
`captures/SHA256SUMS.txt` (`shasum -a 256 -c captures/SHA256SUMS.txt` from the report directory; the
committed tree resolves all 19 entries). The `*.log`/`*.out` repository ignore rules are why the three
primary logs were force-added (`git add -f`) rather than added normally. An independent reviewer that did
not write this record checked the job ID, match, handback bytes, hashes and the PASS claim; its verdict is
in `REVIEW.md` on the review branch named in the round report.

**Decided alone:** used the card's allowed V100S route and the reviewed retry job; did not edit or widen
the request; watched the job by exact ID and `PaperBKey`; no new submission.
