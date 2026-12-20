# compute/20261219-75 add. 100: hidden import error found (CPU-only torch 2.6 accelerator probe, not numpy/sklearn); `causal_conv1d` on Ada = transformers' reference PyTorch path, the image ran the compiled kernel → timing basis differs, Coordinator decision; R13 + R14 + S2c fixed offline values at `2c5998e64`

**Task:** compute/20261219-75, add. 100 (Coordinator `8780801935`).
**Base:** `coord/compute` `1f1397fc1`. **Research tip:** `e7bb7cf88` → **`2c5998e6498ad1fd793ff7fc55c8f975dadc7c7a`** on `compute-20261219-75-b4f-launch-binding`, fast-forward and not forced.
**Receipt:** `receipt-0737`. round.json `verified_link` equals the receipt's link.
**Ada contacts:** two this turn, both read-only, both cleared by the spacing guard:
- 07:41:14Z (r164, ~19 s);
- 07:47:54Z (r165, under 1 s).

No job was submitted. No intent was recorded, because nothing ran detached.

## Item 1: the hidden `AutoModel` error, surfaced read-only (`run164.sh`, `run164.out`)

**How it ran:**
- Same runtime as r163: `trackp-gpu-50238e5a`, CPython 3.12.10.
- Fully offline: `HF_HUB_OFFLINE=1`, `TRANSFORMERS_OFFLINE=1`, `env -i`, inside `unshare -rn` (no network at all).
- `python -B`, `TRANSFORMERS_VERBOSITY=debug`, `CUDA_VISIBLE_DEVICES=` (empty, as in the r163 trace).
- Nothing was installed. The only files written are in the new directory `b4f/pbc-20261220-75-r164-diag/` (`diag.py` plus empty `tmp/` and `hf/`).
- S2a before and after is unchanged at **`1988f8558f51…`**, and no `.pyc` appeared under site-packages.

**Root cause:** `RuntimeError: Cannot access accelerator device when none is available.` The chain is:
1. `transformers/generation/utils.py:48` imports `masking_utils`.
2. `masking_utils.py:32` calls `is_torch_flex_attn_available()`.
3. That calls `import_utils.py:766` `get_device_type()`.
4. `import_utils.py:339` runs `torch.accelerator.current_accelerator() or torch.device("cpu")`.
5. torch 2.6.0's `current_accelerator()` **raises** when no accelerator is visible; its own docstring says so.

So transformers 5.19.0 expects a `None` that torch 2.6.0 does not return. transformers' lazy loader then re-wraps the error twice: as "Could not import module 'GenerationMixin'" and then as "… 'AutoModel'".
- **It is not the numpy/sklearn conflict, and not kev.** kev imports fine. numpy 2.4.4 and sklearn 1.8.0 import fine.
- It is specific to **no visible accelerator**. With the bound card visible, `current_accelerator()` returns `cuda`. The image's timing job (760181) ran this torch/transformers pairing on a GPU.
- `peft` fails to import for the same reason.
- **Consequence:** in this runtime, a CPU-only trace "through model construction" cannot import the modeling stack. Nothing was changed.

## Item 2: which `causal_conv1d` path is taken with the hub disabled (Coordinator decision needed before anything further on the sidecar)

Evidence: `run164.out` (`find_spec` and static lines) and `read165.out` (source, with file sha256s: `hub_kernels.py` `512f13b0…`, `modeling_qwen3_5.py` `aac2a1bc…`).

- **The `kernels` package is not installed** (`find_spec('kernels')` is None). transformers therefore uses its **stub** decorators (`hub_kernels.py`, the `else:` branch: `_kernels_enabled = False`, decorators return the class unchanged). **No hub kernel can load in this runtime**, whatever `USE_HUB_KERNELS` says.
- **`causal_conv1d_fn` and `causal_conv1d_update`** are decorated `use_kernel_func_from_hub_with_fallback(…, "causal_conv1d")`. The priority order is hub kernels, then the original package, then the torch-only path.
  - `importlib.import_module("causal_conv1d")` fails (`causal_conv1d` and `causal_conv1d_cuda` are both absent; the lock STOP left it unbuilt).
  - So the implementation is **the torch function defined in `modeling_qwen3_5.py` itself (lines 239–290), transformers' reference PyTorch path.** transformers logs: "falling back to its reference PyTorch implementation … much slower".
- **`chunk_gated_delta_rule` and `fused_recurrent_gated_delta_rule`** (package `fla`): `fla` **is installed** (`flash-linear-attention` / `fla-core` 0.5.2, from the lock), so they resolve to `fla.ops.gated_delta_rule`, the same package as the image.
- **What the image ran:** freeze `50238e5a` is the v2.2 env3. Under PLAN `R1-TRACKP-IMAGE-V22-B`, env3 built `causal_conv1d` 1.7.0 from source against torch 2.6.0+cu124 (`-D_GLIBCXX_USE_CXX11_ABI=0`, `TORCH_CUDA_ARCH_LIST="8.0;8.9;9.0"`), and a build step that imports `causal_conv1d_cuda, causal_conv1d` failed the build on any error. **So the image ran the compiled CUDA `causal_conv1d`, and Ada, as built, would run the PyTorch reference path. The timing basis differs** (both the conv prefill and the per-token cached-decode update).
- **Options, listed only; the Coordinator decides, probably with Science:**
  - (i) Build `causal_conv1d` 1.7.0 on Ada from the pinned source with the V22-B flags. That is not byte-identical to the image's build.
  - (ii) Reuse the already-built Ada wheel from the PLAN-bound P.4 venv (`/data1/zli538/paperb_p4_20261127/causal_wheel`, HOLD in the scratch clearance; built 27 Nov from pinned source against torch 2.6.0+cu124). It would need an ABI and import check in this runtime first.
  - (iii) Keep the reference path, with a Science ruling on the timing basis.
- **Not done:** no build, no install, no download.

## Code (Tier 2) at `2c5998e64`

- **R13:** on Linux, **every** plan without `lane_cgroup` is refused, proof or production:
  - `launch_contained` (now checked before the external-disabled early return);
  - `admit`;
  - the proof-job admission: `B4FContainmentProofJob.__init__`, plus its `admitted.json` check, which must record the job sub-cgroup.
  - The non-cgroup branch is Mac-only.
- **R14:** llama-server `bin/` must be bound **as a whole tree** in `trees_sha256`, so `verify_pins` re-hashes every entry of `bin/` at each start. The C12 per-library `files_sha256` check stays.
- **add. 100, S2c:** `ENV_FIXED = {HF_HUB_OFFLINE: "1", TRANSFORMERS_OFFLINE: "1", USE_HUB_KERNELS: "NO"}` is enforced in every lane-service child environment. A spec may repeat these names only with exactly these values; any other value is refused. The real spawned child is checked to carry them.
- **Tests:** 8 new. Affected tests: 170 pass, 2 skip (`aff166.log`). **b4f suite on the final code: 576 pass, 2 skip** (`b4f-all166.log`; the skips are the two Linux-only cgroup and subreaper cases).
- **Not yet done:** N18 (pidfd or start-identity host watch at ≤ 1 s, `O_CLOEXEC`, Local's forked-worker test), N19, N20 and N21 (`exec` leader, enforced). They follow on this branch; Local's single re-check comes on the tip that closes R13, R14, N18 and N21.

## Next (Compute)

1. N18, N21, N19 and N20 code, then one fix tip for Local.
2. Sidecar items (the full trace, C12 torch half, `ldd`) **wait for the Coordinator's `causal_conv1d` decision**.
   - The CPU-only trace through model construction also needs a choice: a visible card (the first approved GPU proof), or a disclosed trace-only probe override. Item 1 shows CPU-only import cannot pass in this pairing.

**Job IDs:** none running. r164 and r165 were inline read-only contacts. r163 (2687679) was finished and read earlier. **Branches and worktrees:** no local branch or worktree was added. The work used a scratch export only (`.compute-supervisor/r166_src`).
