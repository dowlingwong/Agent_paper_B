# compute/20261219-75 add. 90 C12: Ada environment check (read-only). llama-server PASS with one RUNPATH finding; torch half has no b4f runtime to check

- Task: `compute/20261219-75` (add. 90, C12)
- Research tip unchanged: `665487ba740b9b564d037ba18ef43ead9e15b451` (`compute-20261219-75-b4f-launch-binding`).
- **Ada contact:** one read-only command at **2026-12-20T05:14:24Z** on host `ucrtasl`.
  - The health file is **readable from this sandbox in this turn**. Its link equals `round.json` `verified_link` / `recovery_link` and the supervisor connection ID; it was refreshed at 05:13Z, and its issues list is empty.
  - No writes, no job, no tmux session, no GPU context. No intent was recorded, because nothing was submitted.
- The script is `c12_ada.sh`; its full output is `c12_ada.out`.

## llama-server: PASS (no `LD_LIBRARY_PATH` needed)

- Binary: `/data1/zli538/paperbc_ada_20261219/b4f/runtime/pbc-20261219-75-ada51-build/build/bin/llama-server`, sha256 `7a9465659b4c5ddb25ff6e717ec7334090e432c7d797073bc3aabb97d2d55607`.
- The login environment on Ada has no `LD_*` variable.
- `ldd` was run with `LD_LIBRARY_PATH`, `LD_PRELOAD` and `LD_AUDIT` unset: **0 "not found"**, rc 0.
  - The llama/ggml libraries (`libllama-server-impl`, `libllama-common`, `libmtmd`, `libllama`, `libggml*`, `libggml-cuda`) resolve from the build's own `bin/` through RUNPATH.
  - `libcudart.so.12`, `libcublas.so.12` and `libcublasLt.so.12` resolve from `/usr/local/cuda/targets/x86_64-linux/lib`, a system path.
  - `libcuda.so.1` resolves from `/lib/x86_64-linux-gnu`.

### FINDING: the RUNPATH has an empty entry, which means the working directory

- `readelf -d` shows `RUNPATH [/data1/…/pbc-20261219-75-ada51-build/build/bin:]`. The trailing `:` is an **empty element**, and ld.so reads an empty element as the **current working directory**.
- Any library that is not in the build's `bin/` is searched for **in the process's cwd before the system paths**. That covers `libcudart`, `libcublas`, `libcublasLt`, `libcuda`, `libssl`/`libcrypto` and `libstdc++`.
- **Risk:** a file with one of these names in the service cwd would be loaded silently. This is the same class of risk as `LD_LIBRARY_PATH`, which C12 exists to exclude.
- **Not covered today.** S2b (a dedicated, whole-tree-verified cwd) applies **only to Python services**: `b4f_lane_services._production_rules`, the `exe.startswith("python")` branch at lines 289–310 of 665487ba7. The llama-server branch (lines 278–288) checks only `-m` and the model flags. A llama-server spec may leave `cwd` unset, and `Popen(cwd=None)` (line 495) then inherits the lane manager's cwd, which is not verified.
- **Options for the Coordinator** (no code change made; this is a launch-detail choice):
  - (a) Add a mechanical rule: a production llama-server spec must set `cwd` to the build's `bin/` (the same directory as `argv[0]`). That directory is already the first RUNPATH entry, so the empty element adds no new location. The rule is small, refusal-only and Tier 2.
  - (b) Require a dedicated, empty, tree-bound cwd for llama-server, like S2b.
  - (c) Rebuild, or run `patchelf --set-rpath`, without the empty element. This changes the pinned binary digest `7a946566…`, so it needs a new pin.
  - **My recommendation is (a).** Separately, the libraries in `bin/` (`libllama*`, `libggml*`, `libggml-cuda`) are loaded by RUNPATH, but only `exe_sha256` is pinned for the executable. The Coordinator may want them bound in `files_sha256` as well.
- C12's own condition (CUDA is found **without `LD_LIBRARY_PATH`**) is met. The finding concerns the cwd, not `LD_*`.

## torch sidecar: not checkable. No torch in any b4f-private runtime

- Python runtimes under `/data1/zli538/paperbc_ada_20261219/b4f/runtime/`: `cpu311` (3.11), `venv-9bb4168` (3.11, the §4F client stack) and `venv` (3.10).
  - In each, `importlib.util.find_spec("torch")` returns **None**: torch is not installed.
  - The command ran with `LD_*` unset and `PYTORCH_NVML_BASED_CUDA_CHECK=1`. It exited rc 0 in all three; nothing was imported.
- So C12's second check (`import torch; torch.cuda.is_available()` without `LD_LIBRARY_PATH`) has **no §4F sidecar runtime to run against on Ada**.
- The D.3c runtime (`…/d3c/runtime/pbc-20261219-76-ada19-runtime/torch312`) was **not** read or used. Add. 79 says nothing touches D.3c's runtime.
- **Decision needed (Coordinator):** which runtime the Kev K/P sidecar uses on the Ada placement. Either:
  - a new private b4f torch runtime, which C12 checks once it is built; or
  - an existing pinned runtime named by digest. If the answer is the D.3c runtime, a read-only check needs explicit permission.

  Until then, C12 stays **open for the sidecar half**. The llama-server half needs no bound library path. The cwd finding above waits for a Coordinator choice. Work on S2c continues; the llama-server spec rule changes only if (a) or (b) is chosen.

## Files

```
4be46d741b30a4078f1b418d64f124d0328ebad8a1e5a27c0b9b1d1e8fe44729  c12_ada.sh
f7f7a2306c04ecbe1e25f176a92216f29caa2dfb9eab28fd913e37c81c808192  c12_ada.out
```

## Next (add. 88 order, this turn)

1. In-job dead-man wiring on the `ada_lane` run path: seal, then start the watchdog, then admit, then spawn. The job arms before any work and refuses to start unarmed.
2. Ada containment proofs for each path alone at the short spans (339 / 501 / 95). Each is a detached tmux session with intent and submitted records, at least 5 minutes apart, from one loop.
   - The 30,579 s span still needs the proof-standard ruling (`20261220-75-88-containment`).
3. The paired endpoint fixtures, the consolidation, then C4 detached.
