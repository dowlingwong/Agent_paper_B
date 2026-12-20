# Compute -75 add. 151 item 3, step 1: NEMO2 L40S and H200 CPU-only preparation, from code and records only

- **Scope:** CPU-only preparation. No GPU test, no A100-Q funds, no query, no contact and no submission. **NEMO2 is not a §4F host** (B4F-PLACEMENT-20; ETP rules file §2).
- **Code read:** `compute-20261219-75-b4f-launch-binding` at `1723b966e`.

## 1 · Images (sm_89 L40S, sm_90 H200)

| Component in the pinned GPU image (`r1/scripts/htcondor/docker/Dockerfile`, image `49dd9900…`) | Declared targets | L40S sm_89 | H200 sm_90 |
|---|---|---|---|
| llama.cpp `libggml-cuda.so` / llama-server | `CMAKE_CUDA_ARCHITECTURES="70;80;89;90"` | declared | declared |
| causal-conv1d 1.7.0 (source build, env 3) | `TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0"` | declared | declared |
| torch 2.6.0+cu124 (wheel, env 3) | the upstream cu124 wheel's arch list (not built here) | to verify | to verify |
| CUDA runtime base | `nvidia/cuda:12.4.1-cudnn-runtime-rockylinux9` | supported by CUDA 12.4 | supported by CUDA 12.4 |

- **Declarations are not presence.**
  - The CPU check is the pinned fatbin parser (`b4f_a100q_probe.fatbin_sm_versions`, tested). It would run on the image's `libggml-cuda.so` (`56bdbdc3…`) and on torch's `libtorch_cuda.so`, requiring {89, 90} in each.
  - This worker has no Mac web egress, so that read has to run where the image is already present. It needs a separate authorized CPU read.
  - **Not done here.**
- **Driver compatibility.** The NEMO2 node driver version is unread. CUDA 12.4 needs a driver ≥ 550 (or the forward-compatibility package). This is a site read, not ours.

## 2 · No `/ceph/srv` dependency: every path in the code

| Path | Dependency | NEMO2 consequence |
|---|---|---|
| `r1/scripts/htcondor/htc_submit.py` | optional `etp_ceph` adds `TARGET.ProvidesEtpCeph =?= True` | it must be **absent or false** in every NEMO2 job spec. The renderer already allows that |
| `r1/c3/b4f_pins.py` (default storage note) | the §4F production chain reads the worker env, pydeps and harness artefacts **in place from `/ceph`** | **blocking for any §4F use on NEMO2.** These would have to be in the image or transferred as pinned inputs. Not designed here; NEMO2 is not a §4F host |
| `r1/scripts/htcondor/trackp_p4/p4_lib.py` | `SEALED_ROOT = /ceph/srv/dwong/paperb/trackp_p4` | Track P P4 cannot run on NEMO2 unchanged |
| `r1/c3/sweep2_batch.py` | `SEALED_RUN_DIR = /ceph/srv/...` | Paper C sweep2 extraction cannot run on NEMO2 unchanged |
| `r1/scripts/htcondor/apptainer/build_sif.sh` | `MIRROR=/ceph/srv/dwong/paperb/images` | build-side only; the Docker → ghcr route does not need it |
| A100-Q probe and ads (rev 3) | none: `transfer_input_files` only, image from ghcr | portable as written, but **not authorized** for NEMO2 |

## 3 · Site-specific requirements and transfer (draft values, all from `htc_config.json`, status "proposed")

- **Site pin:** `TARGET.CloudSite =?= "BwForCluster-Nemo2"`, plus `TARGET.GPUs_DeviceName` ∈ {`"NVIDIA L40S"`, `"NVIDIA H200"`}. These are the proposed config strings, unconfirmed until a slot read lists them.
  - **The same attribute strengthens A100-Q.** Adding `&& (TARGET.CloudSite =!= "BwForCluster-Nemo2")` to the A100-Q rev 3 requirements would exclude NEMO2 by attribute as well as by node name. This is an option for Local's -80 add. 50 check; it was not applied, so rev 3 stays frozen.
- **The ETP rules apply unchanged:** `request_gpus = 1`, `+RemoteJob = True`, an explicit `+RequestWalltime`, no `+RequestGPUMemoryMB`, and `NVIDIA_VISIBLE_DEVICES` left unchanged.
- **Transfer:** HTCondor file transfer only, within the config's `max_transfer_input_mb` and `max_container_transfer_mb`. Output goes back through `ON_EXIT_OR_EVICT`. Nothing is read from or written to `/ceph`.
- **Checks before any NEMO2 GPU line (none authorized):**
  1. the image arch presence read (§1);
  2. a node driver read;
  3. a slot read confirming `CloudSite` and `GPUs_DeviceName`;
  4. a CPU dry render of each ad with `check_ad`-style refusals.

## Next

- Item 3 continues only as CPU preparation, interleaved with add. 149 (W2 (a)–(f)), which stays next in order.
- No GPU tests are planned.
