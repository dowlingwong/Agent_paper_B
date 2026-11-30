# D.3b loader stacks and deployment route — v1 vs Track P v2.2 vs the Ada direct route

**Task:** `compute/20261130-05`, acceptance item 2 of
`docs/r1/proposals/D3B_SIDECAR_CHECKS_20261130.md` (§13 item 16).
**Base (branch point):** `origin/main` `4facbb96aaeaec7d0b07ec8c4e0c9cd43e38fac4`, published when
the task started. `main` advanced to `9f8edcc12a313fba89b58c31ead4b6b34982ff72` during delivery; the
intervening commits (the A3 record and `papers/manuscript`) are disjoint from this record, so a merge
is clean. The delivery is not rebased, to keep the reviewed diff stable.
**Scope:** ENGINEERING, label-free, no model forward on real data, no GPU job and no lease.
**Result: PASS (comparison complete). No STOP.**

The D.3b A5/A6 sidecar environment is still open under §12 G9 / §13 item 16. This record
measures the loader stacks and the deployment options; it does not choose the sidecar route
and does not authorise a D.3b launch.

## Candidate images

| Candidate | Digest | Provenance |
|---|---|---|
| v1 GPU | `ghcr.io/dowlingwong/r1-htc-gpu@sha256:69b06b35f093b4064525efa6fbd8bda48253f56f3b81baab6f21b7c93cc05296` | build commit `74820315`, workflow run 2026-11-14; actual `/opt/r1/VERSIONS.txt` captured in s5 job 759694 (`captures/v1_versions_s5_identity.txt`) |
| Track P v2.2 GPU | `ghcr.io/dowlingwong/r1-htc-gpu@sha256:49dd9900e0bbb004fe1f45573583cf0cffeb9fe3d98f0ef6d3aa16fb4fe75949` | build commit `3c54a0e8` / `667bb9c2`, tag `20261124-v2.2-667bb9c2`; `captures/v22_build_record.md`, Dockerfile sha256 `40c35e2c…` |

Track P provenance is preserved, not re-run here: I2 `759993` PASS, I3 `759994` PASS, staged
H200 smoke `759997` PASS, E0 `760000` equivalent.

## Actual loader stacks

**v2.2 was read from the image's extracted env3 tree**, not from the build recipe: a pull on
deepthought2 reached a partial final-stage extraction of the OCI image, and the trackp environment was
executed read-only through `apptainer exec` (`captures/v22_image_runtime_check.txt`). The extraction
stopped after the `COPY --from=build /opt/r1/envs /opt/r1/envs` layer, so `/opt/r1/VERSIONS.txt`,
`/opt/r1/harness`, `/opt/r1/llama` and `/usr/bin/nvidia-smi` are **not** present in the partial tree;
the final image copies the same env3 tree unchanged, and the package table below is from that env3
tree. The SIF build was stopped after the stack was captured; no SIF is claimed. The first pull attempt
under `/work` failed with `disk quota exceeded` (log kept); the `/ceph` retry produced the env3 tree.

| Item | v1 GPU (actual VERSIONS + build freeze) | Track P v2.2 GPU (extracted env3 tree) | Ada P.4 venv (actual, read-only) |
|---|---|---|---|
| Python (trackp env) | **3.12.16** | **3.12.15** | **3.12.10** |
| torch | **2.6.0+cu124** | **2.6.0+cu124** | **2.6.0+cu124** |
| transformers | 5.19.0 (build freeze) | **5.19.0** | **5.19.0** |
| peft | 0.21.2 (build freeze) | **0.21.2** | **0.21.2** |
| accelerate | 1.15.0 (build freeze) | **1.15.0** | **1.15.0** |
| safetensors | 0.8.0 (build freeze) | **0.8.0** | **0.8.0** |
| tokenizers | 0.23.3 (build freeze) | **0.23.3** | **0.23.3** |
| causal-conv1d | **absent** | **1.7.0** (source-built) | **1.7.0** |
| numpy / scipy / scikit-learn | 2.4.4 / 1.17.1 / 1.8.0 | **2.4.4 / 1.17.1 / 1.8.0** | **2.4.4 / 1.17.1 / 1.8.0** |
| other Track P packages | CPU-freeze set | `flash-linear-attention 0.5.2`, `fla-core 0.5.2`, `einops 0.8.2`, `ninja 1.13.2` | same four versions |

v1's env3 was built from the CPU freeze at sha256 `17da9a3a…` (`captures/v1_pip_freeze_trackp-cpu.txt`)
with `torch==2.6.0+cu124` installed after the pinned set; its committed VERSIONS records
`python_trackp=3.12.16`, `torch_actual=2.6.0+cu124`, `trackp_freeze_sha256=17da9a3a…`.
v2.2's env3 is built from the GPU freeze at sha256 `50238e5a…`
(`captures/v22_pip_freeze_trackp-gpu.txt`); the actual extracted env3 tree confirms the table.

**The two image loader stacks are version-identical on the core four (torch, transformers, peft,
accelerate) and on the numerical stack.** v2.2 differs most importantly by the source-built
`causal-conv1d 1.7.0` and the optimized FLA path, and by Python **3.12.15** instead of **3.12.16**.
v1 has no `causal-conv1d`/FLA, so a `transformers` model would take its reference convolution path;
v1 is version-compatible but not performance-identical. The pinned freezes also differ in
`filelock` 4.1.1 vs 4.2.4, `setuptools` 84.0.0 vs 84.2.1 and `sympy` 1.14.0 vs 1.13.1, and v2.2
adds the `nvidia-*`, `triton` and `wheel` lines (the v1 freeze's `torch==2.14.1+cpu` line is removed
before the same `torch==2.6.0+cu124` is installed). These do not change the A5 loader versions.

## `r1.c3.serve` and the pinned loader

`r1/c3/serve.py` at the checked code (`8af98215e`, sha256
`be6055b3d5d777ff00304e868ee263571d3d286d014b2956d373155cfab00295`) imports and exposes
`TorchLoraLoader` in both runnable stacks:

| Stack | `import r1.c3.serve` | `TorchLoraLoader` |
|---|---|---|
| Track P v2.2 extracted rootfs + repo bind | **OK** (`serve_file /repo/r1/c3/serve.py`) | **True** |
| Ada P.4 venv + repo at `29099c4b` | **OK** (`serve_file …/paper/r1/c3/serve.py`) | **True** |
| Ada campaign venv (D.3a) | **not available**: Python 3.11.12, `ModuleNotFoundError: torch` | — |

No model was loaded and no forward call was made; the check stops at import and class
presence. The A5 wrapper, calibration binding and serialized-view gap are the separate
`local/20261130-12` unit and remain open.

## Proposer pins on the rev 7 Ada direct route

The standing D.3a a02 server was inspected read-only; no new server was started and no card
was leased for this check.

| Pin | Observed |
|---|---|
| Card / host | Ada `ucrtasl`, account `zli538`; card 7 `GPU-3719bd35-06de-4674-7c7a-e56136fed589` is the running D.3a a02 card, 21,697 MiB used; cards 2/4/5/6 were empty |
| Driver | 545.23.08 on all eight RTX 6000 Ada cards |
| GGUF | `google_gemma-4-31B-it-Q4_K_M.gguf`, sha256 `2959c1b0a4f792493bb0092846ea06aec54547e47be979c282634d938d501b75` |
| llama-server | sha256 `1d01aca71c670ddf8a11034ed072c02d1684bc690c0e82f2855421638d356609`; `0.7.0-dev (build 11669, commit 620d2225c)` |
| Runner args | `-m <GGUF> --host 127.0.0.1 --port 8095 -ngl 999 -c 32768 -np 1 --jinja --chat-template-kwargs {"enable_thinking":false} --cache-type-k q8_0 --cache-type-v q8_0 --no-webui` — matches rev 7 §2 |
| Audit shim | `/data1/zli538/paperb_d3a_20261129/pydeps_audit_ada`, tree sha256 `b69a44d009d204c44f6c066b630c11a7e7ec96364f421d236fd7be76ec6c0804` recomputed with the recorded pipeline; pandas 3.0.3, scikit-learn 1.8.0, NumPy 2.4.4, SciPy 1.17.1 |
| Campaign venv | `/data1/zli538/paperb_d3a_20261129/venv/bin/python`, Python 3.11.12; no torch (expected: proposer/campaign only) |

## Deployment options on the Ada direct route

1. **Image as a container on Ada — not available to this account.** `docker info` returns rc 1
   with `permission denied ... /var/run/docker.sock`; there is no accessible container runtime
   on Ada. The v1/v2.2 images are HTCondor/GridKa artifacts, not an Ada direct-route option.
2. **HTCondor/GridKa image route — capacity only.** It remains the batch route; using it in
   place of the Ada direct route needs the applicable author decision (§13 item 16), and the
   queued A100 preflight `760180` was still Idle at the 02:10Z live read
   (`condor_q 760180 -pool c03-001-140.gridka.de`, 0 willing / 1 drained on `-167`); a second
   `-pool` read at **02:38:29Z** still shows job `760180` (owner `dwong`, JobStatus 1 Idle), captured
   in `captures/gridka_760180_read.txt`. A local-schedd-only query is not the pool view.
3. **Ada direct venv — the only runnable loader stack today.** The campaign venv lacks torch,
   so A5 needs a **separate loader venv**. The P.4 venv
   `/data1/zli538/paperb_p4_20261127/venv` is a full v2.2-quality loader stack (table above;
   only the Python patch differs, 3.12.10 vs 3.12.15) and imports `r1.c3.serve`. It is a
   candidate, not a binding: it is a P.4 environment, and using it for D.3b needs its own
   reviewed/pinned environment receipt and the §13 item 16 disposition. The D.3a campaign venv
   and the audit shim stay as signed.

## What this means for the next step

- The loader-stack risk is narrowed: v1 and v2.2 carry the same torch/transformers/peft stack;
  the P.4 venv can reproduce that stack on Ada and run the pinned loader import.
- The open items are not loader-version gaps: the A5 serialized-view/calibration wrapper
  (`local/20261130-12`), the sidecar deployment route and §13 item 16, and the signed
  environment binding for whichever Ada venv is chosen.
- No image execution or model forward on Ada was possible or attempted; this is not a
  same-job sidecar smoke and not a D.3b launch authorization.

## Captures

| File | Content |
|---|---|
| `captures/ada_route_check.txt` | Ada identity, docker denial, campaign/P.4 venv stacks, shim tree, server args, proposer hashes |
| `captures/v22_image_runtime_check.txt` | actual v2.2 env3 versions and `r1.c3.serve` import |
| `captures/v22_pull_and_import_provenance.txt` | OCI reference/digest, pull command, partial-extraction caveat, repo commit and `serve.py` hash for the import |
| `captures/v1_versions_s5_identity.txt` | actual v1 `/opt/r1/VERSIONS.txt` and job ad |
| `captures/v1_pip_freeze_trackp-cpu.txt` | v1 env3 build freeze, sha256 `17da9a3a…` |
| `captures/v22_pip_freeze_trackp-gpu.txt` | v2.2 env3 freeze, sha256 `50238e5a…` |
| `captures/v22_build_record.md`, `captures/v22_Dockerfile.txt` | v2.2 build record and Dockerfile (sha256 `40c35e2c…`) |
| `captures/pull_v22_work_quota_failure.log` | first pull attempt, `/work` quota failure |
| `captures/pull_v22_ceph.log` | `/ceph` pull/extraction log up to the env3 evidence |
| `captures/gridka_760180_read.txt` | timestamped `condor_q` read of the A100 preflight at 02:38:29Z |

`SHA256SUMS.txt` covers the captures and this record.

**Decided alone:** pulling the v2.2 image on deepthought2 to read its extracted env3 tree; stopping
the SIF build after the stack was captured; using the P.4 venv only as a read-only candidate.
No signed condition, evidence request, cap, lease or input was changed. No real data, label,
test or evaluation value was read; no other user's process was touched.

## Review minors applied

The independent review (`REVIEW.md`, `bfbad6761`) is **ACCEPTED WITH MINORS**. This revision applies
the documentation minors:

- **M1** — the v2.2 tree is a partial final-stage extraction; the text now says "extracted env3
  tree", explains the absent `/opt/r1/VERSIONS.txt`/harness/llama tree, and limits the claim to the
  env3 tree the final image copies unchanged.
- **M2** — `captures/v22_pull_and_import_provenance.txt` now records the OCI reference/digest, the
  pull command, the partial-extraction caveat, the bound repo commit and `serve.py` sha256.
- **M3** — the freeze-difference list now names `filelock`, `setuptools`, `sympy`, the `nvidia-*`/
  `triton`/`wheel` lines and the v1 `torch==2.14.1+cpu` removal, not only causal-conv1d/FLA.
- **M4** — the `760180` claim now cites the `-pool c03-001-140.gridka.de` query and the
  02:38:29Z read, with the raw output in `captures/gridka_760180_read.txt`; the earlier
  unpinned "02:44Z" sentence is removed.
- **M5** — the base line now says "branch point" and records that `main` advanced to `9f8edcc12`
  during delivery; the branch is not rebased so the reviewed diff stays stable.
- **M6** — "materially identical" is now "version-identical on the core four", with the v1
  reference-convolution path and the v2.2 optimized kernel path stated.
